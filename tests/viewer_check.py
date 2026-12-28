"""Browser check of a season's viewer. Run: python tests/viewer_check.py SEASON [screenshot folder]"""
import json
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

from hotg_graph.paths import Season, read_json

SEASON = Season(sys.argv[1])
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else None


def shot(page, name):
    if OUT:
        page.wait_for_timeout(700)
        page.screenshot(path=str(OUT / f"{name}.png"))


def state(page):
    return page.evaluate("hotg.state()")


def main():
    errors = []
    if OUT:
        OUT.mkdir(parents=True, exist_ok=True)
    # test entries come from the graph, so the check works for every season
    nodes = read_json(SEASON.graph)["graph"]["nodes"].values()
    top = sorted((n for n in nodes if n["metadata"]["type"] == "PERSON"), key=lambda n: -n["metadata"]["connections"])
    hub, second = top[0]["label"], top[1]["label"]
    minor = next(n["label"] for n in top[30:] if n["metadata"]["connections"] > 0)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(SEASON.viewer.as_uri())
        page.wait_for_timeout(900)
        start = state(page)
        assert start["visible"] > 100 and start["links"] > 100, start
        shot(page, "1-start")

        assert page.locator("h1").inner_text() == f"History of the Germans - Season {SEASON.number} Graph" == page.title()
        page.fill("#q", hub)
        page.keyboard.press("Enter")
        page.wait_for_timeout(700)
        assert state(page)["selected"] == hub
        assert page.locator("#detail blockquote").count() > 5
        assert "null" not in page.locator("#detail").inner_text()
        shot(page, "2-selected")

        page.click("#focusBtn")
        page.wait_for_timeout(900)
        focused = state(page)
        assert focused["focus"] and focused["visible"] < start["visible"]
        shot(page, "3-focus")
        page.click("#focusBtn")
        page.wait_for_timeout(600)
        assert state(page)["visible"] == start["visible"]
        page.keyboard.press("Escape")
        page.wait_for_timeout(900)

        # click a node on the canvas
        x, y = page.evaluate(f"hotg.at({json.dumps(second)})")
        box = page.locator("#c").bounding_box()
        page.mouse.click(box["x"] + x, box["y"] + y)
        assert state(page)["selected"] is not None
        page.keyboard.press("Escape")
        page.wait_for_timeout(500)

        def narrower(action, undo):
            action()
            got = state(page)
            assert 0 < got["visible"] < start["visible"], got
            undo()
            assert state(page) == {**start, "selected": None}, state(page)

        person = page.locator("#types input[data-v=PERSON]")
        narrower(person.uncheck, person.check)
        ep = page.locator(".eps button").nth(5)
        ep.click()
        assert 0 < state(page)["visible"] < start["visible"]
        page.click("#arrange")
        page.wait_for_timeout(700)
        shot(page, "4-episode")
        page.click("#reset")
        page.wait_for_timeout(600)
        years = sorted(n["metadata"]["dates"]["start"] or 0 for n in nodes)
        mid = years[int(len(years) * 0.8)]
        page.fill("#y0", str(mid - 5)), page.fill("#y1", str(mid + 5)), page.keyboard.press("Tab")
        page.uncheck("#undated")
        assert 0 < state(page)["visible"] < start["visible"]
        shot(page, "5-years")
        page.click("#reset")
        fam = page.locator("#cats input[data-v=family]")
        assert state(page)["links"] == start["links"]
        fam.uncheck()
        assert state(page)["links"] < start["links"]
        page.click("#reset")
        page.locator("#deg").evaluate("e => { e.value = 10; e.dispatchEvent(new Event('input')) }")
        assert 0 < state(page)["visible"] < start["visible"]
        page.click("#reset")
        assert state(page)["visible"] == start["visible"]

        # typing a full name always finds that entry first, whatever its namesakes
        wrong = page.evaluate("""() => { const q = document.getElementById('q'), bad = [], names = d3.rollup(hotg.nodes, v => v.length, n => n.label);
            for (const n of hotg.nodes) { q.value = n.label; q.oninput(); const got = document.querySelector('#hits span')?.textContent; if (got !== n.label && names.get(n.label) === 1) bad.push([n.label, got]); }
            q.value = ''; q.oninput(); return bad; }""")
        assert not wrong, wrong[:5]

        # shortest path, leaving an entry out, and the way back from an opened entry
        page.click("#openPath")
        page.fill("#pathA", hub), page.keyboard.press("Enter")
        page.fill("#pathB", minor), page.keyboard.press("Enter")
        way = state(page)["path"]
        assert way[0] == hub and way[-1] == minor, way
        assert page.locator("#detail .hop").count() == len(way) - 1
        shot(page, "9-path")
        far = page.evaluate("""a => { const s = hotg.nodes.find(n => n.label === a), d = new Map([[s, 0]]), q = [s];
            for (const n of q) for (const l of n.links) { const m = l.s === n ? l.t : l.s; if (!d.has(m)) { d.set(m, d.get(n) + 1); q.push(m); } }
            return q.at(-1).label; }""", minor)
        page.fill("#pathB", far), page.keyboard.press("Enter")
        way = state(page)["path"]
        assert len(way) > 2, way
        page.locator("#detail .stop .small").first.click()
        again = state(page)["path"]
        assert again is None or way[1] not in again, again
        page.click("text=Use them again")
        assert state(page)["path"] == way
        page.locator("#detail .stop .link").nth(0).click()
        assert state(page)["path"] is None and state(page)["selected"]
        page.click("text=Back to path")
        assert state(page)["path"] == way
        page.keyboard.press("Escape")
        assert state(page) == {**start, "selected": None}, state(page)

        # timeline grows and stops cleanly
        page.click("#openTime")
        page.click("#play")
        first = state(page)
        page.locator("#slide").evaluate("e => { e.value = (+e.min + +e.max) / 2; e.dispatchEvent(new Event('input')) }")
        half = state(page)
        assert first["year"] < half["year"] and first["visible"] < half["visible"] < start["visible"], (first, half)
        shot(page, "10-timeline")
        page.select_option("#speed", "250")
        page.click("#play")
        page.wait_for_timeout(900)
        assert state(page)["year"] > half["year"]
        page.click("#closeTime")
        assert state(page) == {**start, "selected": None}, state(page)

        # an entry without links, if the season has one, is still reachable
        lone = page.evaluate("hotg.nodes.find(n => n.connections === 0)?.label ?? null")
        if lone:
            page.fill("#q", lone)
            page.keyboard.press("Enter")
            assert state(page)["selected"] == lone, (lone, state(page))
        page.click("#reset")

        m = b.new_page(viewport={"width": 375, "height": 740}, has_touch=True, is_mobile=True)
        m.on("pageerror", lambda e: errors.append(str(e)))
        m.goto(SEASON.viewer.as_uri())
        m.wait_for_timeout(900)
        assert m.evaluate("document.documentElement.scrollWidth") <= 375
        shot(m, "6-mobile")
        m.click("#openFilters")
        shot(m, "7-mobile-filters")
        m.click("#closeFilters")
        m.fill("#q", minor)
        m.keyboard.press("Enter")
        shot(m, "8-mobile-selected")
        assert m.evaluate("hotg.state().selected") == minor
        edge = m.locator("#detail").bounding_box()["y"] - m.locator("#c").bounding_box()["y"]
        assert 0 < m.evaluate(f"hotg.at({json.dumps(minor)})[1]") < edge, "selected entry is hidden by the sheet"
        m.locator("#detail .kind .btn").click()
        m.click("#openTime")
        m.click("#play")
        m.locator("#slide").evaluate("e => { e.value = (+e.min + +e.max) / 2; e.dispatchEvent(new Event('input')) }")
        shot(m, "11-mobile-timeline")
        assert m.evaluate("document.documentElement.scrollWidth") <= 375
        m.click("#closeTime")
        m.click("#openPath")
        m.fill("#pathA", hub), m.keyboard.press("Enter")
        m.fill("#pathB", minor), m.keyboard.press("Enter")
        shot(m, "12-mobile-path")
        b.close()
    assert not errors, errors
    print("viewer ok:", start)


if __name__ == "__main__":
    main()
