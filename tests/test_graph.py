"""Offline tests: no model calls and no transcripts needed. Run: python -m pytest tests"""
import json
from pathlib import Path

import pytest

from hotg_graph import build, export, resolve
from hotg_graph.paths import GRAPH, read_json
from hotg_graph.schema import ENTITY_TYPES

ROOT = Path(__file__).resolve().parents[1]
JGF = GRAPH / "hotg-graph.json"


@pytest.fixture(scope="module")
def jgf():
    return read_json(JGF)["graph"]


def test_export_follows_the_json_graph_format_schema():
    import jsonschema
    schema = json.loads((ROOT / "tests" / "jgf-schema-v2.json").read_text(encoding="utf-8"))
    jsonschema.validators.validator_for(schema)(schema).validate(read_json(JGF))


def test_every_node_has_the_requested_attributes(jgf):
    known = {(s["season"], e["episode"]) for s in jgf["metadata"]["seasons"] for e in s["episodes"]}
    for nid, n in jgf["nodes"].items():
        m = n["metadata"]
        assert m["type"] in ENTITY_TYPES
        assert m["appearances"], nid
        assert all((a["season"], a["episode"]) in known for a in m["appearances"])
        d = m["dates"]
        assert {"birth", "death", "start", "end", "basis", "display"} <= set(d)
        for a, b in (("birth", "death"), ("start", "end")):
            assert d[a] is None or d[b] is None or d[a] <= d[b], nid


def test_every_edge_connects_nodes_and_has_evidence(jgf):
    for e in jgf["edges"]:
        assert e["source"] in jgf["nodes"] and e["target"] in jgf["nodes"]
        assert e["source"] != e["target"]
        assert all(v["quote"] and v["episode"] for v in e["metadata"]["evidence"])


def test_season_8_is_complete(jgf):
    s8 = next(s for s in jgf["metadata"]["seasons"] if s["season"] == 8)
    assert [e["episode"] for e in s8["episodes"]] == list(range(138, 164))


def test_round_trip_into_networkx(jgf):
    G = export.from_jgf(JGF)
    assert G.number_of_nodes() == len(jgf["nodes"]) and G.number_of_edges() == len(jgf["edges"])


def test_family_relations_are_folded():
    f = build.canonical_relation
    assert f("a", "was son of", "b") == ("b", "was parent of", "a")
    assert f("a", "was father of", "b") == ("a", "was parent of", "b")
    assert f("b", "married", "a") == f("a", "was wife of", "b") == ("a", "was married to", "b")
    assert f("a", "defeated", "b") == ("a", "defeated", "b")


def test_person_dates_prefer_lifespan_over_appearances():
    d = build.merge_dates("PERSON", [
        {"kind": "birth", "start_year": 1316, "end_year": 1316},
        {"kind": "activity", "start_year": 1346, "end_year": 1346},
        {"kind": "death", "start_year": 1378, "end_year": 1378}], [1400])
    assert d == {"birth": 1316, "death": 1378, "start": 1346, "end": 1346}
    assert build.describe_dates("PERSON", d) == ("lifespan", "1316–1378")
    assert build.describe_dates("PERSON", {**d, "birth": None, "death": None})[1] == "appears 1346"


def test_label_year_needs_support_in_the_transcript():
    assert build.label_years("Diet of Cologne (1309)", ["in 1309 he went"]) == [1309]
    assert build.label_years("Diet of Cologne (1309)", ["no year here"]) == []


def test_namesakes_stay_apart(jgf):
    ids = {n["label"] for n in jgf["nodes"].values()}
    assert {"Rudolf I von Habsburg", "Rudolf II von Habsburg", "Rudolf III of Habsburg", "Rudolf IV of Habsburg",
            "Heinrich (VII)", "Henry VII of Luxemburg", "St. Wenceslaus", "Wenceslaus IV of Bohemia"} <= ids


def test_corrections_all_apply():
    """A typo in overrides.json would otherwise be ignored silently."""
    ov = resolve.load_overrides()
    raw = {(ep["episode"], e["name"]) for ep, _, e in resolve.mentions(raw=True)}
    assert not [m for m in ov["mention"] if (m["episode"], m["name"]) not in raw]
    owner = {n: e["id"] for e in read_json(resolve.REGISTRY)["entities"] for n in e["names"]}
    for m in ov["merge"]:
        for n in m["names"]:
            if n in owner:
                assert len({owner[n]}) == 1
    names = {n for _, n in raw}
    assert not [n for s in ov["split"] for n in s["names"] if n not in names]
