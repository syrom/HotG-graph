"""Step 7 - Export: JSON Graph Format, matplotlib overview and the standalone viewer."""
import json
from datetime import date

import matplotlib
import networkx as nx

from .paths import VIEWER, read_json, write_json

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patheffects import withStroke  # noqa: E402
from matplotlib.transforms import Bbox  # noqa: E402

# Heraldic tinctures: azure, purpure, vert, gules, or
STYLE = {
    "PERSON": ("#2b5c9e", "o"), "ORGANIZATION": ("#7b4a94", "s"), "LOCATION": ("#2f7d5b", "h"),
    "EVENT": ("#b3322c", "D"), "ARTIFACT": ("#b98313", "^"),
}


def page_title(number):
    return f"History of the Germans - Season {number} Graph"


def simple(G):
    """Undirected weighted projection used for layout and metrics."""
    S = nx.Graph()
    S.add_nodes_from(G.nodes)
    for u, v, d in G.edges(data=True):
        w = S.get_edge_data(u, v, {"weight": 0})["weight"]
        S.add_edge(u, v, weight=w + 1)
    return S


def layout(G, seed=42):
    """ForceAtlas2 on the main component; small components sit on an outer ring."""
    import math
    S = simple(G)
    comps = sorted(nx.connected_components(S), key=lambda c: (-len(c), min(c)))
    main = S.subgraph(sorted(comps[0]))
    size = {n: 1 + main.degree(n) ** 0.5 for n in main}
    init = nx.spring_layout(main, seed=seed, iterations=60, weight=None)
    pos = nx.forceatlas2_layout(main, pos={n: p * 100 for n, p in init.items()}, max_iter=600, seed=seed,
                                scaling_ratio=6.0, gravity=1.2, node_size=size, linlog=False, weight=None)
    cx = sum(p[0] for p in pos.values()) / len(pos)
    cy = sum(p[1] for p in pos.values()) / len(pos)
    radii = sorted(math.hypot(p[0] - cx, p[1] - cy) for p in pos.values())
    k = 1000 / radii[int(len(radii) * 0.97)]
    out = {}
    for n, p in pos.items():
        x, y = (p[0] - cx) * k, (p[1] - cy) * k
        r = math.hypot(x, y)
        if r > 1000:  # pull far outliers in without reordering them
            f = (1000 + 120 * math.log1p((r - 1000) / 120)) / r
            x, y = x * f, y * f
        out[n] = (x, y)
    rest = comps[1:]
    for i, c in enumerate(rest):
        a = 2 * math.pi * i / max(1, len(rest))
        for j, n in enumerate(sorted(c)):
            b = 2 * math.pi * j / len(c)
            off = 0 if len(c) == 1 else 16
            out[n] = (1330 * math.cos(a) + off * math.cos(b), 1330 * math.sin(a) + off * math.sin(b))
    return {n: (round(float(x), 1), round(float(y), 1)) for n, (x, y) in out.items()}


def to_jgf(season, G, pos, generated=None):
    listing = {"season": season.number, "title": season.config["title"], "episodes": [
        {k: e[k] for k in ("episode", "episode_to", "title", "url", "published") if k in e}
        for e in season.load_extractions()]}
    S = simple(G)
    nodes = {n: {"label": d["label"], "metadata": {
        **{k: v for k, v in d.items() if not k.startswith("_") and k != "label"},
        "connections": S.degree(n), "x": pos[n][0], "y": pos[n][1]}} for n, d in sorted(G.nodes(data=True))}
    edges = [{"id": f"e{i}", "source": u, "target": v, "relation": d["predicate"],
              "directed": d["predicate"] not in ("was married to", "was sibling of"),
              "metadata": {k: d[k] for k in ("category", "start_year", "end_year", "evidence")}}
             for i, (u, v, d) in enumerate(sorted(
                 G.edges(data=True), key=lambda e: (e[0], e[1], e[2]["predicate"])))]
    return {"graph": {
        "id": f"hotg-season-{season.number:02d}", "label": page_title(season.number), "type": "knowledge graph",
        "directed": True,
        "metadata": {
            "format": "JSON Graph Format v2, https://jsongraphformat.info",
            "source": "History of the Germans Podcast by Dirk Hoffmann-Becking, https://historyofthegermans.com",
            "generated": generated or date.today().isoformat(),
            "entity_types": list(STYLE), "seasons": [listing]},
        "nodes": nodes, "edges": edges}}


def from_jgf(path):
    """Load the export back into NetworkX."""
    g = read_json(path)["graph"]
    G = nx.MultiDiGraph(**g["metadata"])
    for n, d in g["nodes"].items():
        G.add_node(n, label=d["label"], **d["metadata"])
    for e in g["edges"]:
        G.add_edge(e["source"], e["target"], predicate=e["relation"], **e["metadata"])
    return G


def draw(G, path, title, top=80):
    """matplotlib overview of the best-connected entities."""
    S = simple(G)
    keep = sorted(S, key=lambda n: (-S.degree(n), n))[:top]
    H = nx.Graph()
    H.add_nodes_from(sorted(keep))
    H.add_edges_from(sorted(S.subgraph(keep).edges))
    # an entry whose links all fall outside the selection would drift off and waste half the page
    H.remove_nodes_from(set(H) - max(nx.connected_components(H), key=lambda c: (len(c), min(c))))
    # own layout: the backbone alone reads better than a crop of the full map
    p = nx.spring_layout(H, k=3.4 / len(H) ** 0.5, seed=42, iterations=500, weight=None)
    mid = sum(p.values()) / len(p)
    far = max(np.linalg.norm(v - mid) for v in p.values())
    p = {n: (v - mid) * (np.linalg.norm(v - mid) / far + 1e-9) ** -0.35 for n, v in p.items()}
    # positions in points on a 22 x 15 inch page, so symbols and text can be kept apart
    names, xy = list(p), np.array(list(p.values()))
    xy = (xy - xy.min(0)) / np.ptp(xy, axis=0) * [1400, 900]
    area = {n: 30 + 9 * S.degree(n) for n in H}
    # each symbol reserves room for its name below it: half width, room above, room below
    big = {n for n in H if S.degree(n) >= 40}
    room = []
    for n in names:
        h, size = area[n] ** 0.5 / 2, 15 if n in big else 11
        room.append((max(h, len(G.nodes[n]["label"]) * size * (0.36 if n in big else 0.29)) + 3, h + 3, h + size * 1.3 + 5))
    for _ in range(600):
        moved = False
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                (wi, ui, di), (wj, uj, dj) = room[i], room[j]
                ox = wi + wj - abs(xy[i, 0] - xy[j, 0])
                oy = min(xy[i, 1] + ui, xy[j, 1] + uj) - max(xy[i, 1] - di, xy[j, 1] - dj)
                if ox > 0 and oy > 0:
                    k = 0 if ox < oy else 1
                    step = (min(ox, oy) / 2 + 0.5) * (1 if xy[i, k] >= xy[j, k] else -1)
                    xy[i, k] += step
                    xy[j, k] -= step
                    moved = True
        if not moved:
            break
    p = dict(zip(names, xy))
    fig, ax = plt.subplots(figsize=(22, 15), facecolor="#f6f5f0")
    nx.draw_networkx_edges(H, p, ax=ax, edge_color="#5a5f66", alpha=0.13, width=0.8)
    for t, (color, marker) in STYLE.items():
        ns = [n for n in H if G.nodes[n]["type"] == t]
        nx.draw_networkx_nodes(H, p, nodelist=ns, ax=ax, node_color=color, node_shape=marker,
                               node_size=[area[n] for n in ns], edgecolors="#f6f5f0", linewidths=0.8)
        ax.plot([], [], marker, color=color, markersize=11, label=t.title())
    ax.axis("off")
    ax.set_position([0, 0, 1, 0.94])
    w, h = fig.get_size_inches() * 72 * [1, 0.94]
    cx, cy = (xy.min(0) + xy.max(0)) / 2
    ax.set_xlim(cx - w / 2, cx + w / 2)
    ax.set_ylim(cy - h / 2, cy + h / 2)
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    pt = fig.dpi / 72
    # node boxes block labels too, so a name never sits on somebody else's symbol
    boxes = {}
    for n in H:
        x, y = ax.transData.transform(p[n])
        h = area[n] ** 0.5 / 2 * pt
        boxes[n] = Bbox([[x - h, y - h], [x + h, y + h]])
    for n in filter(H.has_node, keep):
        off = area[n] ** 0.5 / 2 + 2
        for dx, dy, ha, va in ((0, -off, "center", "top"), (0, off, "center", "bottom"),
                               (off, 0, "left", "center"), (-off, 0, "right", "center")):
            t = ax.annotate(G.nodes[n]["label"], p[n], xytext=(dx, dy), textcoords="offset points", ha=ha, va=va,
                            fontsize=15 if n in big else 11, color="#1d2126", fontweight="bold" if n in big else "normal",
                            path_effects=[withStroke(linewidth=3, foreground="#f6f5f0")])
            b = t.get_window_extent(r)
            if any(b.overlaps(x) for k, x in boxes.items() if k != n):
                t.remove()
                continue
            boxes["label " + n] = b
            break
        else:
            print("no room for the label of", G.nodes[n]["label"])
    for corner in ("upper left", "upper right", "lower left", "lower right", "upper left"):  # the first free corner
        key = ax.legend(loc=corner, frameon=False, fontsize=14).get_window_extent(r)
        if not any(key.overlaps(b) for b in boxes.values()):
            break
    ax.set_title(title, fontsize=22, loc="left", color="#1d2126", pad=14)
    fig.savefig(path, dpi=130, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)


def write_viewer(jgf, path):
    v = VIEWER
    html = (v / "template.html").read_text(encoding="utf-8")
    data = json.dumps(jgf, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    for tag, text in (("<!--TITLE-->", jgf["graph"]["label"]), ("/*FONTS*/", (v / "vendor" / "fonts.css").read_text(encoding="utf-8")),
                      ("/*CSS*/", (v / "viewer.css").read_text(encoding="utf-8")),
                      ("/*D3*/", (v / "vendor" / "d3.min.js").read_text(encoding="utf-8")),
                      ("/*JS*/", (v / "viewer.js").read_text(encoding="utf-8")),
                      ("/*DATA*/", data)):
        if tag not in html:
            raise ValueError(f"placeholder {tag} is missing in template.html")
        html = html.replace(tag, text)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(html, encoding="utf-8")


def run(season, G):
    jgf = to_jgf(season, G, layout(G))
    write_json(season.graph, jgf)
    draw(G, season.image, f"History of the Germans, season {season.number}: the best-connected people, places and events")
    write_viewer(jgf, season.viewer)
    return jgf
