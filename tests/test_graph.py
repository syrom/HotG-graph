"""Offline tests: no model calls and no transcripts needed. Run: python -m pytest tests"""
import json
from pathlib import Path

import pytest

from hotg_graph import build, corpus, export, extract, llm, pipeline, resolve
from hotg_graph.paths import Season, all_seasons, read_json, write_json
from hotg_graph.query import shortest_path
from hotg_graph.schema import ExtractedGraph, ResolvedClusters
from hotg_graph.schema import ENTITY_TYPES

ROOT = Path(__file__).resolve().parents[1]
BUILT = [s for s in all_seasons() if s.graph.exists()]


@pytest.fixture(scope="module", params=BUILT, ids=lambda s: f"season{s.number}")
def season(request):
    return request.param


@pytest.fixture(scope="module")
def jgf(season):
    return read_json(season.graph)["graph"]


@pytest.fixture(scope="module")
def s8():
    return read_json(Season(8).graph)["graph"]


def test_export_follows_the_json_graph_format_schema(season):
    import jsonschema
    schema = json.loads((ROOT / "tests" / "jgf-schema-v2.json").read_text(encoding="utf-8"))
    jsonschema.validators.validator_for(schema)(schema).validate(read_json(season.graph))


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


def test_a_graph_holds_one_season_only(season, jgf):
    assert [s["season"] for s in jgf["metadata"]["seasons"]] == [season.number]
    assert jgf["label"] == f"History of the Germans - Season {season.number} Graph"


def test_season_8_is_complete(s8):
    assert [e["episode"] for e in s8["metadata"]["seasons"][0]["episodes"]] == list(range(138, 164))


def test_round_trip_into_networkx(season, jgf):
    G = export.from_jgf(season.graph)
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


def test_namesakes_stay_apart(s8):
    ids = {n["label"] for n in s8["nodes"].values()}
    assert {"Rudolf I von Habsburg", "Rudolf II von Habsburg", "Rudolf III of Habsburg", "Rudolf IV of Habsburg",
            "Heinrich (VII)", "Henry VII of Luxemburg", "St. Wenceslaus", "Wenceslaus IV of Bohemia"} <= ids


def test_corrections_all_apply(season):
    """A typo in overrides.json would otherwise be ignored silently."""
    ov = season.overrides
    raw = {(ep["episode"], e["name"]) for ep, _, e in resolve.mentions(season, raw=True)}
    assert not [m for m in ov.get("mention", []) if (m["episode"], m["name"]) not in raw]
    owner = {n: e["id"] for e in read_json(season.registry)["entities"] for n in e["names"]}
    for m in ov.get("merge", []):
        assert len({owner[n] for n in m["names"] if n in owner}) <= 1, m
    entities = {e["name"]: e["id"] for e in read_json(season.registry)["entities"]}
    edges = {(e["source"], e["relation"], e["target"]) for e in read_json(season.graph)["graph"]["edges"]}
    for m in ov.get("same_relation", []):
        a, b = entities[m["source"]], entities[m["target"]]
        assert (a, m["predicate"], b) in edges, m
        assert not [p for p in m["also"] if (a, p, b) in edges or (b, p, a) in edges], m
    names = {n for _, n in raw}
    assert not [n for s in ov.get("split", []) for n in s["names"] if n not in names]


def test_shortest_path_prefers_telling_links_and_can_avoid_entries():
    import networkx as nx
    G = nx.MultiDiGraph()
    for n, c in {"a": 2, "hub": 90, "small": 2, "b": 2, "x": 2, "y": 2}.items():
        G.add_node(n, connections=c)
    G.add_edges_from([("a", "hub"), ("hub", "b"), ("b", "small"), ("small", "a"), ("a", "x"), ("x", "y"), ("y", "b")])
    assert shortest_path(G, "a", "b") == ["a", "small", "b"]
    assert shortest_path(G, "a", "b", ["small"]) == ["a", "hub", "b"]
    assert shortest_path(G, "a", "b", ["small", "hub"]) == ["a", "x", "y", "b"]


PAGE = """<meta property="og:title" content="Episode 5 - Test"><div data-elementor-type="single-post">
<h1 class="elementor-heading-title">Test</h1><p class="elementor-heading-title">{number}</p>
<div class="elementor-widget-theme-post-content"><p>Show notes</p><h2>Transcript</h2><p>On the 13 th day.</p></div></div>"""


@pytest.mark.parametrize("header, numbers", [("#138", [138]), ("#166&amp;167", [166, 167]), ("#166/167", [166, 167]), ("News", [])])
def test_episode_number_comes_from_the_page_header(header, numbers):
    found, _, paras, _ = corpus.parse_page(PAGE.format(number=header))
    assert found == numbers and paras == ["On the 13th day."]


def small_season(root, number, person):
    """A tiny season with two transcripts, set up exactly like a real one."""
    s = Season(number, root)
    write_json(s.config_file, {"season": number, "title": f"Test {number}", "first_url": "x", "last_url": "y"})
    for ep, year in ((number * 100, 1400), (number * 100 + 1, 1410)):
        write_json(s.corpus / f"ep{ep:03d}.json", {
            "season": number, "season_title": f"Test {number}", "episode": ep, "title": f"Episode {ep}", "url": f"https://e/{ep}",
            "published": "2024-01-01", "paragraphs": [f"In {year} {person} fought at Testburg and won."]})
    return s


def fake_model(person):
    def run_jobs(stage, jobs, model, model_cls, logs, max_tokens=0):
        out = {}
        for jid, prompt in jobs:
            if model_cls is ResolvedClusters:
                out[jid] = ResolvedClusters(clusters=[])
                continue
            year = 1400 if "In 1400" in prompt else 1410
            out[jid] = ExtractedGraph.model_validate({
                "entities": [
                    {"name": person, "type": "PERSON", "aliases": [], "description": "A fighter.",
                     "dates": [{"kind": "activity", "start_year": year, "end_year": year}]},
                    {"name": "Testburg", "type": "LOCATION", "aliases": [], "description": "A castle.", "dates": []}],
                "relations": [{"source": person, "predicate": "fought at", "category": "conflict", "target": "Testburg",
                               "start_year": year, "end_year": year, "paragraph": 0, "evidence": "fought at Testburg"}]})
        return out
    return run_jobs


def test_two_seasons_run_from_the_same_code_and_stay_separate(tmp_path, monkeypatch):
    graphs = {}
    for number, person in ((1, "Otto Test"), (2, "Karl Test")):
        monkeypatch.setattr(llm, "run_jobs", fake_model(person))
        s = small_season(tmp_path, number, person)
        pipeline.run(s, ["extract", "resolve", "evaluate", "export"])
        graphs[number] = read_json(s.graph)["graph"]
        assert s.image.exists() and f"Season {number} Graph" in s.viewer.read_text(encoding="utf-8")
    assert set(graphs[1]["nodes"]) == {"person:otto-test", "location:testburg"}
    assert set(graphs[2]["nodes"]) == {"person:karl-test", "location:testburg"}
    otto = graphs[1]["nodes"]["person:otto-test"]["metadata"]
    assert [a["episode"] for a in otto["appearances"]] == [100, 101]
    assert (otto["dates"]["start"], otto["dates"]["end"]) == (1400, 1410)  # updated across episodes


def test_stored_episodes_are_not_extracted_again(tmp_path, monkeypatch):
    s = small_season(tmp_path, 3, "Otto Test")
    monkeypatch.setattr(llm, "run_jobs", fake_model("Otto Test"))
    extract.run(s)
    seen = []
    monkeypatch.setattr(llm, "run_jobs", lambda stage, jobs, *a, **k: seen.extend(jobs) or {})
    extract.run(s)
    assert not seen


def test_reading_notes_become_records_and_wrong_quotes_are_reported():
    from hotg_graph.notes import parse
    doc = {"paragraphs": ["Intro.", "In 1419 Jan Test led the town’s army to Tabor."]}
    good = ("E|Jan Test|PERSON|Jan Test;Nobody|Leader.|activity:1419\nE|Tabor|LOCATION||Town.|\n"
            "R|Jan Test|led an army to|conflict|Tabor|1419|0|led the town's army to Tabor")
    record, problems = parse(good, doc, range(2))
    assert not problems
    assert record["relations"][0]["paragraph"] == 1 and record["relations"][0]["evidence"] == "led the town’s army to Tabor"
    assert record["entities"][0]["aliases"] == ["Jan Test"]
    assert parse(good + " and won", doc, range(2))[1]


def test_overlong_paragraph_is_split_at_sentence_ends():
    from hotg_graph.corpus import split_long
    text = "The king of Denmark lost the war. " * 100 + "Thanks to all on Patreon."
    parts = split_long(text.strip())
    assert " ".join(parts) == text.strip() and len(parts) > 3
    assert all(p[-1] == "." for p in parts)
    assert split_long("One short line. Another one.") == ["One short line. Another one."]


def test_dates_cleared_by_hand_are_not_inferred():
    import networkx as nx
    none = {"birth": None, "death": None, "start": None, "end": None, "basis": "unknown", "display": ""}
    G = nx.MultiDiGraph()
    G.add_node("war", type="EVENT", dates={**none, "start": 1474, "end": 1475, "basis": "event"})
    G.add_node("witness", type="PERSON", dates=dict(none))
    G.add_node("historian", type="PERSON", dates={**none, "corrected": True})
    G.add_edges_from([("witness", "war"), ("historian", "war")])
    assert build.infer_from_events(G) == 1
    assert G.nodes["witness"]["dates"]["start"] == 1474
    assert G.nodes["historian"]["dates"]["basis"] == "unknown"
