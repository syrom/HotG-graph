"""Step 6 - Query a season's exported graph.

  python -m hotg_graph.query 8 find "karl iv"
  python -m hotg_graph.query 8 links "Karl IV"
  python -m hotg_graph.query 8 path "Karl IV" "Pope Boniface VIII" --avoid "Holy Roman Empire"
  python -m hotg_graph.query 8 ask "Karl IV" "How did Karl IV secure Brandenburg?"
"""
import argparse
import math

import networkx as nx
from pydantic import BaseModel

from . import llm
from .export import from_jgf, simple
from .paths import Season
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


def shortest_path(G, a, b, avoid=()):
    """Fewest steps from a to b. Among equally short paths, the one through the least-connected
    entries wins, because "both belong to the Holy Roman Empire" says little. The viewer uses the same rule."""
    S = simple(G)
    S.remove_nodes_from(set(avoid) - {a, b})
    return nx.shortest_path(S, a, b, weight=lambda u, v, _: 1 + math.log1p(G.nodes[v]["connections"]) / 1000)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("season", type=int)
    ap.add_argument("command", choices=["find", "links", "path", "ask"])
    ap.add_argument("name")
    ap.add_argument("other", nargs="?")
    ap.add_argument("--hops", type=int, default=1)
    ap.add_argument("--avoid", nargs="*", default=[], help="path: names to route around")
    a = ap.parse_args()
    season = Season(a.season)
    G = from_jgf(season.graph)

    def lookup(name):
        return find(G, name) or ap.error(f"nothing matches {name!r}")
    if a.command in ("path", "ask") and not a.other:
        ap.error(f"{a.command} needs a second argument")
    hits = lookup(a.name)
    if a.command == "find":
        for n in hits[:20]:
            d = G.nodes[n]
            print(f"{d['type']:<13}{d['label']}  {d['dates']['display']}  "
                  f"episodes {', '.join(str(x['episode']) for x in d['appearances'])}")
        return
    n = hits[0]
    if a.command == "path":
        try:
            path = shortest_path(G, n, lookup(a.other)[0], [lookup(x)[0] for x in a.avoid])
        except nx.NetworkXNoPath:
            raise SystemExit("no path between them")
        for u, v in zip(path, path[1:]):
            print(f"{G.nodes[u]['label']} - {G.nodes[v]['label']}", *("   " + t for t in triples(G, [u, v])), sep="\n")
        return
    lines = triples(G, nx.ego_graph(simple(G), n, radius=a.hops))
    if a.command == "links":
        print(*(t for t in lines if G.nodes[n]["label"] in t), sep="\n")
        return
    prompt = ("Answer using only the knowledge graph below. Cite the edges that support each claim, with episode. "
              "Say so if the graph does not contain the answer.\n\n<graph>\n" + "\n".join(lines) +
              f"\n</graph>\n\nQuestion: {a.other}")
    print(llm.run_jobs("ask", [("ask", prompt)], llm.SYNTHESIS_MODEL, Answer, season.logs, 4000)["ask"].answer)


if __name__ == "__main__":
    main()
