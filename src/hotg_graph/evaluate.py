"""Step 8 - Evaluate entities and relations against the season's gold.json (cookbook-style P/R/F1)."""
from .paths import read_json, write_json
from .resolve import norm


def prf(tp, n_pred, n_gold):
    p, r = tp / n_pred if n_pred else 0, tp / n_gold if n_gold else 0
    return {"precision": round(p, 2), "recall": round(r, 2), "f1": round(2 * p * r / (p + r), 2) if p + r else 0}


def run(season):
    if not season.gold.exists():
        print("no gold.json for this season, quality not measured")
        return None
    gold = read_json(season.gold)["sections"]
    reg = read_json(season.registry)["entities"]
    owner = {n: e["id"] for e in reg for n in e["names"]}
    forms = {e["id"]: {norm(x) for x in [e["name"], *e["names"]]} for e in reg}
    report = {}
    for sec, g in gold.items():
        ep, chunk = sec[2:].split("-")
        c = read_json(season.extractions / f"ep{int(ep):03d}.json")["chunks"][int(chunk)]
        pred = {owner[e["name"]] for e in c["entities"] if e["name"] in owner}
        match = {}
        for key, names in g["entities"].items():
            want = {norm(n) for n in names}
            hit = next((i for i in sorted(pred) if forms[i] & want and i not in match.values()), None)
            if hit:
                match[key] = hit
        pairs = {frozenset((owner[r["source"]], owner[r["target"]])) for r in c["relations"]
                 if owner.get(r["source"]) and owner.get(r["target"]) and owner[r["source"]] != owner[r["target"]]}
        wanted = [tuple(x) for x in g["relations"]]
        found = [w for w in wanted if all(k in match for k in w) and frozenset(match[k] for k in w) in pairs]
        report[sec] = {"entities": {**prf(len(match), len(pred), len(g["entities"])), "gold": len(g["entities"]),
                                    "extracted": len(pred)},
                       "relations": {"recall": round(len(found) / len(wanted), 2), "gold": len(wanted),
                                     "extracted_pairs": len(pairs)},
                       "missed_entities": sorted(set(g["entities"]) - set(match)),
                       "missed_relations": [list(w) for w in wanted if w not in found],
                       "extra_entities": sorted(pred - set(match.values()))}
    write_json(season.evaluation, report)
    for sec, r in report.items():
        print(f"{sec}: entities F1 {r['entities']['f1']}, relations found {r['relations']['recall']}")
    return report
