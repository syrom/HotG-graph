"""Step 3 - Resolve surface forms into canonical entities with stable ids.

Each season has its own registry.json. It persists between runs, so ids stay stable
and only new names cost a model call. Hand corrections live in the season's
overrides.json and always win. With "name_merging": "manual" in season.json no model
is called: only identical names are joined, and overrides.json does the rest.
"""
import re
import unicodedata
from collections import Counter, defaultdict

from . import llm
from .paths import read_json, write_json
from .schema import ENTITY_TYPES, ResolvedClusters

PROMPT = """Below are {etype} entities extracted from a podcast on {subject}. Some lines are different surface forms of the same real-world entity.

<entities>
{items}
</entities>

Return only the clusters that contain two or more lines. Every line you leave out stays a separate entity.
- members: the line numbers. A line may appear in at most one cluster.
- canonical: the most complete, unambiguous form, in the podcast's usual spelling (e.g. "Albrecht I von Habsburg", "Karl IV", "Kingdom of Bohemia").
- Merge spelling, language and title variants (Henry/Heinrich, John/Johann, Louis/Ludwig, Charles/Karl), and a person before and after gaining a title, when names and descriptions agree.
- For LOCATION, merge a territory with its short name ("Bohemia", "Kingdom of Bohemia") but keep cities, castles and the principalities named after them apart.
- For EVENT, merge only the same single occurrence. Keep separate elections, campaigns, sieges and battles apart, and keep an event apart from the wider war containing it.
- For ORGANIZATION, keep cadet branches, individual bishoprics and single offices apart from the larger body.
- Many medieval people share names. Use regnal numbers, dates, territories and relatives in the descriptions. Rudolf I, II and III of Habsburg are different people. If unsure, do not merge."""


def norm(name):
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"\b(the|of|von|de)\b", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def slug(name):
    s = unicodedata.normalize("NFKD", name.replace("ß", "ss")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def episodes(season, raw=False):
    """Read all extraction records in broadcast order, with episode-scoped name corrections applied.

    raw=True skips the corrections; clustering uses it so that editing overrides costs no model call.

    One written name can mean different people in different episodes, so the
    "mention" overrides rename an entity and its relations within one episode only.
    """
    fixes = defaultdict(dict)
    for m in [] if raw else season.overrides.get("mention", []):
        fixes[m["episode"]][m["name"]] = m
    for ep in season.load_extractions():
        fix = fixes.get(ep["episode"], {})
        for c in ep["chunks"]:
            for e in c["entities"]:
                if e["name"] in fix:
                    f = fix[e["name"]]
                    e["name"], e["type"] = f["as"], f.get("type", e["type"])
            for r in c["relations"]:
                for side in ("source", "target"):
                    if r[side] in fix:
                        r[side] = fix[r[side]]["as"]
        yield ep


def mentions(season, raw=False):
    """Yield (episode record, chunk number, entity) in broadcast order."""
    for ep in episodes(season, raw):
        for n, c in enumerate(ep["chunks"]):
            for e in c["entities"]:
                yield ep, n, e


def run(season):
    ov = season.overrides
    retype = ov.get("retype", {})
    groups = defaultdict(lambda: {"names": Counter(), "desc": [], "eps": set()})
    type_votes = defaultdict(Counter)
    for ep, _, e in mentions(season, raw=True):
        type_votes[norm(e["name"])][retype.get(e["name"], e["type"])] += 1
    name_type = {}
    for ep, _, e in mentions(season, raw=True):
        k = norm(e["name"])
        # the same name under two types becomes one node of the majority type
        t = retype.get(e["name"]) or type_votes[k].most_common(1)[0][0]
        name_type[e["name"]] = t
        g = groups[(t, k)]
        g["names"][e["name"]] += 1
        g["desc"].append(e["description"])
        g["eps"].add(ep["episode"])

    old = read_json(season.registry)["entities"] if season.registry.exists() else []
    known = {n for ent in old for n in ent["names"]} | (set(ov.get("drop", [])) if old else set())
    items = {t: [] for t in ENTITY_TYPES}
    for ent in old:
        items[ent["type"]].append({"id": ent["id"], "names": set(ent["names"]), "label": ent["name"],
                                   "desc": ent["hint"], "eps": ""})
    for (t, _), g in sorted(groups.items()):
        if set(g["names"]) <= known:
            continue
        desc = sorted(set(g["desc"]), key=lambda x: (-len(x), x))[:3]
        items[t].append({"id": None, "names": set(g["names"]), "label": g["names"].most_common(1)[0][0],
                         "desc": " / ".join(desc)[:420], "eps": f" [ep {', '.join(map(str, sorted(g['eps'])))}]"})
    jobs = [(t, PROMPT.format(etype=t, subject=season.config.get("subject", "German history"), items="\n".join(
        f"{i}. {x['label']}{x['eps']}: {x['desc']}" for i, x in enumerate(xs))))
        for t, xs in items.items() if any(x["id"] is None for x in xs)]
    if season.config.get("name_merging") == "manual":
        res = {}
    else:
        res = llm.run_jobs("resolve", jobs, llm.SYNTHESIS_MODEL, ResolvedClusters, season.logs, max_tokens=32000)

    entities = []
    for t, xs in items.items():
        used = set()
        for c in (res[t].clusters if t in res else []):
            m = [i for i in dict.fromkeys(c.members) if 0 <= i < len(xs) and i not in used]
            if len(m) < 2:
                continue
            used.update(m)
            prior = [xs[i] for i in m if xs[i]["id"]]
            entities.append({"id": prior[0]["id"] if prior else None, "type": t,
                             "name": prior[0]["label"] if prior else c.canonical,
                             "names": set().union(*(xs[i]["names"] for i in m)), "hint": xs[m[0]]["desc"]})
        for i, x in enumerate(xs):
            if i not in used:
                entities.append({"id": x["id"], "type": t, "name": x["label"], "names": x["names"],
                                 "hint": x["desc"]})

    entities = apply_overrides(entities, ov)
    ids = Counter()
    for e in sorted(entities, key=lambda e: (e["id"] is None, e["type"], e["name"])):
        if e["id"] is None:
            base = f"{e['type'].lower()}:{slug(e['name'])}"
            e["id"] = base if not ids[base] else f"{base}-{ids[base] + 1}"
            ids[base] += 1
        else:
            ids[e["id"]] += 1
        e["names"] = sorted(e["names"])
    entities.sort(key=lambda e: e["id"])
    write_json(season.registry, {"entities": entities})
    print(f"{len(groups)} distinct names -> {len(entities)} entities: "
          f"{dict(Counter(e['type'] for e in entities))}")


def apply_overrides(entities, ov):
    """Apply split, merge, rename and drop, in that order (see docs/DATA_MODEL.md)."""
    def find(name):
        return next((e for e in entities if e["name"] == name),
                    next((e for e in entities if name in e["names"]), None))
    for m in ov.get("mention", []):  # a corrected name may be new to the registry
        if not find(m["as"]):
            entities.append({"id": None, "type": m.get("type", "PERSON"), "name": m["as"],
                             "names": {m["as"]}, "hint": f"Hand-separated from {m['name']}, episode {m['episode']}"})
    for s in ov.get("split", []):
        for n in s["names"]:
            for e in entities:
                e["names"].discard(n)
        base = find(s["name"]) or {}
        entities.append({"id": None, "type": s.get("type") or base.get("type", "PERSON"), "name": s["name"],
                         "names": set(s["names"]), "hint": s.get("hint", "")})
    for m in ov.get("merge", []):
        target = find(m["into"])
        for n in m["names"]:
            e = find(n)
            if target and e and e is not target:
                target["names"] |= e["names"]
                entities.remove(e)
    for a, b in ov.get("rename", {}).items():
        e = find(a)
        if e:
            e["name"], e["id"] = b, None
    drop = set(ov.get("drop", []))
    return [e for e in entities if e["names"] and e["name"] not in drop]

