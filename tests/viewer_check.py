"""Browser check of dist/index.html. Run: python tests/viewer_check.py [screenshot folder]"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def shot(page, name):
    if OUT:
        page.wait_for_timeout(700)
        page.screenshot(path=str(OUT / f"{name}.png"))


def state(page):
    return page.evaluate("hotg.state()")


def main():
    errors = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROMIUM") or None)
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((ROOT / "dist" / "index.html").as_uri())
        page.wait_for_timeout(900)
        start = state(page)
        assert start["visible"] > 100 and start["links"] > 100, start
        shot(page, "1-start")

        # search accepts another language's name form and opens the entry
        page.fill("#q", "charles iv")
        assert page.locator("#hits li").count() > 0
        page.fill("#q", "Karl IV")
        page.keyboard.press("Enter")
        page.wait_for_timeout(700)
        assert state(page)["selected"] == "Karl IV"
        assert page.locator("#detail blockquote").count() > 10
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
        x, y = page.evaluate("hotg.at('Ludwig IV the Bavarian')")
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
        page.fill("#y0", "1310"), page.fill("#y1", "1320"), page.keyboard.press("Tab")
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

        # an entry without links is still reachable
        lone = page.evaluate("hotg.nodes.find(n => n.connections === 0).label")
        page.fill("#q", lone)
        page.keyboard.press("Enter")
        assert state(page)["selected"] == lone, (lone, state(page))
        page.click("#reset")

        m = b.new_page(viewport={"width": 375, "height": 740}, has_touch=True, is_mobile=True)
        m.on("pageerror", lambda e: errors.append(str(e)))
        m.goto((ROOT / "dist" / "index.html").as_uri())
        m.wait_for_timeout(900)
        assert m.evaluate("document.documentElement.scrollWidth") <= 375
        shot(m, "6-mobile")
        m.click("#openFilters")
        shot(m, "7-mobile-filters")
        m.click("#closeFilters")
        m.fill("#q", "Cola di Rienzi")
        m.keyboard.press("Enter")
        shot(m, "8-mobile-selected")
        assert m.evaluate("hotg.state().selected") == "Cola di Rienzi"
        top = m.locator("#detail").bounding_box()["y"] - m.locator("#c").bounding_box()["y"]
        assert 0 < m.evaluate("hotg.at('Cola di Rienzi')[1]") < top, "selected entry is hidden by the sheet"
        b.close()
    assert not errors, errors
    print("viewer ok:", start)


if __name__ == "__main__":
    main()
