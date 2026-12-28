"""Step 6 - Query the exported graph.

  python -m hotg_graph.query find "karl iv"
  python -m hotg_graph.query links "Karl IV"
  python -m hotg_graph.query path "Karl IV" "Pope Boniface VIII"
  python -m hotg_graph.query ask "Karl IV" "How did Karl IV secure Brandenburg?"
"""
import argparse

import networkx as nx
from pydantic import BaseModel

from . import llm
from .export import from_jgf, simple
from .paths import GRAPH
from .resolve import norm


class Answer(BaseModel):
    answer: str


def find(G, text):
    q = norm(text)
    hits = [n for n, d in G.nodes(data=True) if any(q in norm(x) for x in [d["label"], *d["aliases"]])]
    return sorted(hits, key=lambda n: (norm(G.nodes[n]["label"]) != q, -G.degree(n)))


def triples(G, nodes):
    out = []
    for u, v, d in G.subgraph(nodes).edges(data=True):
        eps = ", ".join(sorted({f"S{e['season']}E{e['episode']}" for e in d["evidence"]}))
        yr = f" {d['start_year']}" if d["start_year"] else ""
        out.append(f"({G.nodes[u]['label']}) --[{d['predicate']}{yr}]--> ({G.nodes[v]['label']})  [{eps}]")
    return sorted(set(out))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["find", "links", "path", "ask"])
    ap.add_argument("name")
    ap.add_argument("other", nargs="?")
    ap.add_argument("--hops", type=int, default=1)
    a = ap.parse_args()
    G = from_jgf(GRAPH / "hotg-graph.json")
    hits = find(G, a.name)
    if not hits:
        raise SystemExit(f"nothing matches {a.name!r}")
    if a.command == "find":
        for n in hits[:20]:
            d = G.nodes[n]
            print(f"{d['type']:<13}{d['label']}  {d['dates']['display']}  "
                  f"episodes {', '.join(str(x['episode']) for x in d['appearances'])}")
        return
    n = hits[0]
    if a.command == "path":
        path = nx.shortest_path(simple(G), n, find(G, a.other)[0])
        print(*(t for u, v in zip(path, path[1:]) for t in triples(G, [u, v])), sep="\n")
        return
    lines = triples(G, nx.ego_graph(simple(G), n, radius=a.hops))
    if a.command == "links":
        print(*(t for t in lines if G.nodes[n]["label"] in t), sep="\n")
        return
    prompt = ("Answer using only the knowledge graph below. Cite the edges that support each claim, with episode. "
              "Say so if the graph does not contain the answer.\n\n<graph>\n" + "\n".join(lines) +
              f"\n</graph>\n\nQuestion: {a.other}")
    print(llm.run_jobs("ask", [("ask", prompt)], llm.SYNTHESIS_MODEL, Answer, 4000)["ask"].answer)


if __name__ == "__main__":
    main()
