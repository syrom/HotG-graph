"""Step 5 - Profile entities: one summary and one consolidated date range each.

The cookbook profiles only hub nodes. Here every entity mentioned at least twice is
profiled, because the task needs dates updated across all transcripts. The model may
only choose years that the extraction found; anything else is discarded.
"""
from pydantic import BaseModel

from . import llm
from .build import describe_dates
from .paths import DATA, write_json

MIN_MENTIONS, BATCH, MAX_NOTES, MAX_RELATIONS = 2, 10, 14, 24
PROFILES = DATA / "graph" / "profiles.json"


class Profile(BaseModel):
    number: int
    summary: str
    birth_year: int | None
    death_year: int | None
    start_year: int | None
    end_year: int | None


class Profiles(BaseModel):
    profiles: list[Profile]


PROMPT = """Write knowledge-graph profiles for entities from the podcast "History of the Germans". Use only the notes given for each entity, which were extracted from the transcripts.

{blocks}

For every entity return:
- number: the entity's number.
- summary: 1-3 plain factual sentences (at most 70 words) combining the notes. Where notes conflict prefer the most specific. No facts from outside the notes. Do not mention the podcast, notes or episodes.
- Years, chosen only from the years appearing in that entity's notes. Use null when unsupported.
  - PERSON: birth_year and death_year if given; start_year/end_year = first and last year in which the person is shown alive and acting.
  - EVENT: start_year/end_year = when it took place. birth_year and death_year stay null.
  - LOCATION and ORGANIZATION: start_year/end_year = the period in which it plays a part in the narrative, ignoring far-off outliers such as later centuries mentioned in an aside.
  - ARTIFACT: start_year/end_year = when it was made or issued."""


def block(n, G, node):
    d = G.nodes[node]
    lines = [f"## {n}. {d['label']} ({d['type']})"]
    seen = set()
    for ep, text in d["_desc"]:
        if text not in seen and len(seen) < MAX_NOTES:
            seen.add(text)
            lines.append(f"- [ep {ep}] {text}")
    dates = sorted({(x["kind"], x["start_year"], x["end_year"]) for x in d["_dates"]}, key=str)
    if dates:
        lines.append("- dates: " + "; ".join(f"{k} {a}" + (f"-{b}" if b != a else "") for k, a, b in dates))
    rel = []
    for u, v, e in list(G.out_edges(node, data=True)) + list(G.in_edges(node, data=True)):
        yr = f" ({e['start_year']}" + (f"-{e['end_year']}" if e["end_year"] != e["start_year"] else "") + ")" \
            if e["start_year"] else ""
        rel.append((not yr, f"{G.nodes[u]['label']} {e['predicate']} {G.nodes[v]['label']}{yr}"))
    if rel:
        lines.append("- relations: " + "; ".join(t for _, t in sorted(rel)[:MAX_RELATIONS]))
    return "\n".join(lines)


def allowed_years(d):
    ys = {y for x in d["_dates"] for y in (x["start_year"], x["end_year"]) if y}
    return ys | set(d["_edge_years"])


def run(G):
    nodes = sorted((n for n, d in G.nodes(data=True) if d["mentions"] >= MIN_MENTIONS),
                   key=lambda n: (G.nodes[n]["type"], n))
    groups = [nodes[i:i + BATCH] for i in range(0, len(nodes), BATCH)]
    jobs = [(f"profiles-{g[0]}", PROMPT.format(blocks="\n\n".join(block(i, G, n) for i, n in enumerate(g, 1))))
            for g in groups]
    res = llm.run_jobs("profile", jobs, llm.SYNTHESIS_MODEL, Profiles, max_tokens=12000)
    out, rejected = {}, 0
    for (jid, _), g in zip(jobs, groups):
        for p in res[jid].profiles:
            if not 1 <= p.number <= len(g):
                continue
            node = g[p.number - 1]
            d = G.nodes[node]
            ok = allowed_years(d)
            years = {}
            for k in ("birth", "death", "start", "end"):
                y = getattr(p, f"{k}_year")
                if y is not None and y not in ok:
                    rejected += 1
                    y = None
                years[k] = y
            if years["start"] and years["end"] and years["start"] > years["end"]:
                years["start"], years["end"] = years["end"], years["start"]
            if years["birth"] and years["death"] and years["birth"] > years["death"]:
                years["birth"] = None
            if d["type"] != "PERSON":
                years["birth"] = years["death"] = None
            basis, display = describe_dates(d["type"], years)
            out[node] = {"summary": p.summary, "dates": {**years, "basis": basis, "display": display}}
    write_json(PROFILES, out)
    print(f"{len(out)}/{len(nodes)} profiled; {rejected} years rejected as not in the transcripts")
    return apply(G, out)


def apply(G, profiles):
    for n, p in profiles.items():
        if n in G:
            G.nodes[n]["description"] = p["summary"]
            G.nodes[n]["dates"] = p["dates"]
    return G
