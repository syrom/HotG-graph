"""Step 4 - Build a NetworkX MultiDiGraph from extractions and the registry."""
import re
from collections import Counter, defaultdict

import networkx as nx

from .paths import read_json
from .resolve import episodes, mentions

TITLES = set("king queen emperor empress pope duke duchess count countess archbishop bishop margrave landgrave "
             "saint prince princess lord sir the of von de cardinal burgrave elector electors holy father".split())
FLIP = re.compile(r"^was (?:the )?(?:\w+ )?(?:son|daughter|child) of$")
PARENT = re.compile(r"^was (?:the )?(?:father|mother|parent) of$|^fathered$|^gave birth to$")
SPOUSE = re.compile(r"^(?:was )?(?:re)?married(?: to)?$|^was (?:the )?(?:husband|wife|spouse) of$")
SIBLING = re.compile(r"^was (?:the )?(?:\w+ )?(?:brother|sister|sibling|half-brother|half-sister) of$")


def squash(s):
    return re.sub(r"\W+", " ", s.lower()).strip()


def canonical_relation(src, pred, tgt):
    """Fold inverse and symmetric family relations so one fact is one edge."""
    p = pred.strip().rstrip(".")
    low = p.lower()
    if FLIP.match(low):
        return tgt, "was parent of", src
    if PARENT.match(low):
        return src, "was parent of", tgt
    if SPOUSE.match(low):
        a, b = sorted((src, tgt))
        return a, "was married to", b
    if SIBLING.match(low):
        a, b = sorted((src, tgt))
        return a, "was sibling of", b
    return src, p, tgt


def same_relations(ov):
    """Hand-listed wordings of one fact: (names of both ends, written predicate) -> (source, predicate, target)."""
    return {(frozenset((m["source"], m["target"])), p.lower()): (m["source"], m["predicate"], m["target"])
            for m in ov.get("same_relation", []) for p in m["also"]}


def merge_dates(etype, dates, edge_years):
    births = Counter(d["start_year"] for d in dates if d["kind"] == "birth" and d["start_year"])
    deaths = Counter(d["start_year"] for d in dates if d["kind"] == "death" and d["start_year"])
    birth = births.most_common(1)[0][0] if births else None
    death = deaths.most_common(1)[0][0] if deaths else None
    own = [y for d in dates if d["kind"] not in ("birth", "death") for y in (d["start_year"], d["end_year"]) if y]
    if etype == "EVENT" and own:
        first = next(d for d in dates if d["kind"] not in ("birth", "death") and (d["start_year"] or d["end_year"]))
        s, e = first["start_year"], first["end_year"]
        return {"birth": None, "death": None, "start": s or e, "end": e or s}
    years = own + edge_years
    if etype == "PERSON":
        years = [y for y in years if (not birth or y >= birth) and (not death or y <= death)]
    return {"birth": birth, "death": death, "start": min(years, default=None), "end": max(years, default=None)}


def describe_dates(etype, d):
    """Return (basis, display) for the four date fields."""
    def span(a, b):
        return str(a) if a == b or b is None else str(b) if a is None else f"{a}–{b}"
    b, x, s, e = (d[k] for k in ("birth", "death", "start", "end"))
    if etype == "PERSON":
        if b and x:
            return "lifespan", f"{b}–{x}"
        if b or x:
            part = f"b. {b}" if b else f"d. {x}"
            return "partial_lifespan", part + (f" (appears {span(s, e)})" if s and s != x else "")
        return ("appears", f"appears {span(s, e)}") if s else ("unknown", "")
    if s is None and e is None:
        return "unknown", ""
    if etype == "EVENT":
        return "event", span(s, e)
    return "narrative", f"appears {span(s, e)}" if etype != "ARTIFACT" else span(s, e)


def infer_from_events(G):
    """Give undated entries the years of dated events they are directly linked to, marked as inferred."""
    found = {}
    for n, d in G.nodes(data=True):
        if d["dates"]["basis"] != "unknown" or d["dates"].get("corrected") or d["type"] == "EVENT":
            continue
        ys = []
        for m in set(G.successors(n)) | set(G.predecessors(n)):
            x = G.nodes[m]
            if x["type"] == "EVENT" and x["dates"]["basis"] == "event" and x["dates"]["end"] - x["dates"]["start"] <= 10:
                ys += [x["dates"]["start"], x["dates"]["end"]]
        if ys:
            found[n] = (min(ys), max(ys))
    for n, (s, e) in found.items():
        G.nodes[n]["dates"].update(start=s, end=e, basis="inferred_from_events",
                                   display=f"c. {s}" if s == e else f"c. {s}–{e}")
    return len(found)


def label_years(label, texts):
    """Year in an event's label, accepted only if a transcript that mentions the event contains it."""
    m = re.search(r"\((\d{3,4})(?:[–-](\d{3,4}))?\)$", label)
    ys = [int(y) for y in m.groups() if y] if m else []
    return ys if ys and all(any(str(y) in t for t in texts) for y in ys) else []


def text_matcher(entities, surface):
    """Unambiguous written forms -> entity id, used to complete the episode lists."""
    owners = defaultdict(set)
    for eid, forms in surface.items():
        for f in forms:
            owners[f].add(eid)
    kind = {e["id"]: e["type"] for e in entities}
    ok = {}
    for f, ids in owners.items():
        if len(ids) != 1:
            continue
        eid = next(iter(ids))
        words = [w for w in re.findall(r"[^\W\d_][\w'’-]*|\d+", f) if w.lower() not in TITLES]
        caps = [w for w in words if w[0].isupper()]
        if (kind[eid] == "LOCATION" and caps and len(f) >= 4) or len(caps) >= 2:
            ok[f] = eid
    if not ok:
        return None, ok
    rx = re.compile(r"(?<!\w)(" + "|".join(re.escape(f) for f in sorted(ok, key=len, reverse=True)) + r")(?!\w)")
    return rx, ok


def build(season):
    ov = season.overrides
    entities = read_json(season.registry)["entities"]
    owner = {n: e["id"] for e in entities for n in e["names"]}
    corpus = {d["episode"]: d for d in season.load_corpus()}
    info = {e["id"]: {"desc": [], "dates": [], "eps": {}, "aliases": Counter(), "mentions": 0} for e in entities}
    for ep, _, m in mentions(season):
        eid = owner.get(m["name"])
        if not eid:
            continue
        i = info[eid]
        if m["description"].strip().lower() != "placeholder":
            i["desc"].append((ep["episode"], m["description"]))
        i["dates"] += [{**d, "episode": ep["episode"]} for d in m["dates"]]
        i["eps"][ep["episode"]] = (ep["season"], "extracted")
        i["aliases"].update([m["name"], *m["aliases"]])
        i["mentions"] += 1

    stats = Counter()
    edges = {}
    label = {e["id"]: e["name"] for e in entities}
    same, by_label = same_relations(ov), {v: k for k, v in label.items()}
    for ep in episodes(season):
        paras = [squash(x) for x in corpus[ep["episode"]]["paragraphs"]] if ep["episode"] in corpus else None
        for c in ep["chunks"]:
            for r in c["relations"]:
                stats["raw_relations"] += 1
                a, b = owner.get(r["source"]), owner.get(r["target"])
                if not a or not b or a == b:
                    stats["dropped_unresolved_or_self"] += 1
                    continue
                if paras is not None:
                    q, n = squash(r["evidence"]), r["paragraph"]
                    if not (0 <= n < len(paras) and q in paras[n]):
                        n = next((k for k, t in enumerate(paras) if q and q in t), None)
                    if n is None:
                        stats["dropped_quote_not_found"] += 1
                        continue
                    r["paragraph"] = n
                a, pred, b = canonical_relation(a, r["predicate"], b)
                hit = same.get((frozenset((label[a], label[b])), pred.lower()))
                if hit:
                    a, pred, b = by_label[hit[0]], hit[1], by_label[hit[2]]
                    stats["joined_by_hand"] += 1
                e = edges.setdefault((a, b, pred.lower()), {
                    "predicate": pred, "category": Counter(), "years": [], "evidence": []})
                e["category"][r["category"]] += 1
                e["years"] += [y for y in (r["start_year"], r["end_year"]) if y]
                e["evidence"].append({"season": ep["season"], "episode": ep["episode"],
                                      "paragraph": r["paragraph"], "quote": r["evidence"]})
    edge_years = defaultdict(list)
    for (a, b, _), e in edges.items():
        for n in (a, b):
            edge_years[n] += e["years"]

    rx, forms = text_matcher(entities, {k: set(v["aliases"]) for k, v in info.items()})
    for n, d in corpus.items():
        for hit in set(rx.findall("\n".join(d["paragraphs"]))) if rx else ():
            info[forms[hit]]["eps"].setdefault(n, (d["season"], "text_match"))

    full = {n: "\n".join(d["paragraphs"]) for n, d in corpus.items()}
    wrong = {(r["source"], r["predicate"].lower(), r["target"]) for r in ov.get("drop_relations", [])}
    for k in [k for k in edges if (label[k[0]], k[2], label[k[1]]) in wrong]:
        del edges[k]
        stats["dropped_by_hand"] += 1

    G = nx.MultiDiGraph()
    for e in entities:
        i = info[e["id"]]
        if not i["mentions"]:
            continue
        dates = merge_dates(e["type"], i["dates"], edge_years[e["id"]])
        texts = [full[n] for n, _ in i["desc"] if n in full]
        if e["type"] == "EVENT" and dates["start"] is None and (ys := label_years(e["name"], texts)):
            dates.update(start=min(ys), end=max(ys))
        # years the model worked out ("two years later") rather than read in the text
        calculated = sorted({y for y in dates.values() if y and full and not any(str(y) in full[n] for n in i["eps"] if n in full)})
        basis, display = describe_dates(e["type"], dates)
        G.add_node(e["id"], label=e["name"], type=e["type"],
                   description=max((t for _, t in i["desc"]), key=len, default=""),
                   notes=[{"episode": n, "text": t} for n, t in dict.fromkeys(i["desc"])],
                   aliases=sorted(a for a in i["aliases"] if a != e["name"]),
                   dates={**dates, "basis": basis, "display": display, "calculated": calculated}, mentions=i["mentions"],
                   appearances=[{"season": s, "episode": n, "source": src}
                                for n, (s, src) in sorted(i["eps"].items())],
                   _desc=i["desc"], _dates=i["dates"], _edge_years=edge_years[e["id"]])
    for (a, b, _), e in edges.items():
        ys = e["years"]
        G.add_edge(a, b, predicate=e["predicate"], category=e["category"].most_common(1)[0][0],
                   start_year=min(ys, default=None), end_year=max(ys, default=None), evidence=e["evidence"])
    for name, fix in ov.get("dates", {}).items():
        n = next((n for n, d in G.nodes(data=True) if d["label"] == name), None)
        if n:
            dates = {"birth": None, "death": None, "start": None, "end": None, **fix}
            basis, display = describe_dates(G.nodes[n]["type"], dates)
            G.nodes[n]["dates"] = {**dates, "basis": basis, "display": display, "calculated": [], "corrected": True}
    stats["dates_inferred_from_events"] = infer_from_events(G)
    stats.update(nodes=G.number_of_nodes(), edges=G.number_of_edges(),
                 components=nx.number_weakly_connected_components(G),
                 isolated=sum(1 for n in G if G.degree(n) == 0))
    return G, dict(stats)
