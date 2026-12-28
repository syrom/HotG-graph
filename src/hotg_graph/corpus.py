"""Step 1 - Corpus: find a season's episodes and store their transcripts.

Episodes are discovered through the site's public WordPress API using the season
category, then each public page is read for the episode number in its header.
"""
import argparse
import re
import time

import requests
from bs4 import BeautifulSoup

from .paths import CORPUS, SEASONS, write_json

SITE = "https://historyofthegermans.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (HotG-graph; +https://github.com/syrom/HotG-graph)"}


def get(url, **params):
    r = requests.get(url, headers=HEADERS, params=params, timeout=60)
    r.raise_for_status()
    return r


def season_posts(season):
    cfg = SEASONS[str(season)]
    api = f"{SITE}/wp-json/wp/v2"
    cat = get(f"{api}/categories", slug=cfg["wp_category_slug"]).json()[0]
    posts, page = [], 1
    while True:
        r = get(f"{api}/posts", categories=cat["id"], per_page=100, page=page,
                orderby="date", order="asc", _fields="id,date,link,title")
        posts += r.json()
        if page >= int(r.headers.get("X-WP-TotalPages", 1)):
            break
        page += 1
    return posts


def clean(text):
    text = re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()
    # superscript ordinals arrive as "13 th" / "2 nd"
    return re.sub(r"(\d) (st|nd|rd|th)\b", r"\1\2", text)


def parse_page(html):
    """Return (episode number from page header, title, transcript paragraphs)."""
    soup = BeautifulSoup(html, "html.parser")
    post = soup.select_one('[data-elementor-type="single-post"]') or soup
    number = None
    for el in post.select(".elementor-heading-title"):
        m = re.fullmatch(r"#\s*(\d+)", clean(el.get_text()))
        if m:
            number = int(m.group(1))
            break
    title = clean(soup.select_one("meta[property='og:title']")["content"])
    body = post.select_one(".elementor-widget-theme-post-content")
    for junk in body.select(".pp-podcast, script, style, figure, .sharedaddy, .jp-relatedposts"):
        junk.decompose()
    blocks = body.find_all(["h1", "h2", "h3", "h4", "p", "li", "blockquote"])
    start = next((i + 1 for i, b in enumerate(blocks)
                  if re.fullmatch(r"transcript:?", clean(b.get_text()), re.I)), None)
    has_marker = start is not None
    paras, seen = [], set()
    for b in blocks[start or 0:]:
        if b.find_parent(["li", "blockquote"]):
            continue
        t = clean(b.get_text(" "))
        if t and t not in seen:
            seen.add(t)
            paras.append(t)
    return number, title, paras, has_marker


def run(season, delay=1.0):
    cfg = SEASONS[str(season)]
    out = []
    for post in season_posts(season):
        number, title, paras, marker = parse_page(get(post["link"]).text)
        doc = {
            "season": int(season), "season_title": cfg["title"], "episode": number,
            "title": re.sub(r"\s*[•|].*$", "", title), "url": post["link"],
            "published": post["date"][:10], "transcript_marker": marker,
            "words": sum(len(p.split()) for p in paras), "paragraphs": paras,
        }
        write_json(CORPUS / f"ep{number:03d}.json", doc)
        print(f"#{number}  {doc['words']:>6} words  marker={marker}  {doc['title']}")
        out.append(doc)
        time.sleep(delay)
    got = {d["episode"] for d in out}
    want = set(range(cfg["first_episode"], cfg["last_episode"] + 1))
    print(f"{len(out)} episodes; missing {sorted(want - got)}; unexpected {sorted(got - want)}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--season", type=int, default=8)
    run(ap.parse_args().season)
