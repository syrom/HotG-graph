"""Step 1 - Corpus: read all transcripts between a season's first and last link.

The site's public WordPress API lists the pages of the season both links belong to.
Each page is then read for the episode number in its header.
"""
import html
import re
import time
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup

from .paths import write_json

SITE = "https://historyofthegermans.com"
HEADERS = {"User-Agent": "Mozilla/5.0 (HotG-graph; +https://github.com/syrom/HotG-graph)"}


def get(url, **params):
    r = requests.get(url, headers=HEADERS, params=params, timeout=60)
    r.raise_for_status()
    return r


def posts(**params):
    out, page = [], 1
    while True:
        r = get(f"{SITE}/wp-json/wp/v2/posts", per_page=100, page=page, _fields="id,date,link,categories", **params)
        out += r.json()
        if page >= int(r.headers.get("X-WP-TotalPages", 1)):
            return out
        page += 1


def season_label(first_url, last_url):
    """The website's own season category shared by both pages: (id, season number, title)."""
    shared = None
    for url in (first_url, last_url):
        hit = posts(slug=urlparse(url).path.strip("/").split("/")[-1])
        if not hit:
            raise SystemExit(f"No episode found at {url}")
        cats = set(hit[0]["categories"])
        shared = cats if shared is None else shared & cats
    for c in get(f"{SITE}/wp-json/wp/v2/categories", per_page=100, include=",".join(map(str, shared or {0})),
                 _fields="id,name").json():
        m = re.match(r"Season\s+(\d+)\s*[-–]?\s*(.+)", html.unescape(c["name"]))
        if m:
            return c["id"], int(m.group(1)), m.group(2).strip()
    raise SystemExit("The first and last page do not share a season on the website. Check the two links.")


def clean(text):
    text = re.sub(r"\s+", " ", text.replace("\xa0", " ")).strip()
    # superscript ordinals arrive as "13 th" / "2 nd"
    return re.sub(r"(\d) (st|nd|rd|th)\b", r"\1\2", text)


def split_long(text, limit=500, size=120):
    """Cut a paragraph of more than `limit` words into parts of about `size` words, at sentence ends.

    A page can hold most of its transcript in one paragraph. The supporter filter drops whole
    paragraphs, so without this it would drop the history along with the thank-you.
    """
    if len(text.split()) <= limit:
        return [text]
    parts, cur = [], []
    for sentence in re.split(r"(?<=[.?!][”\"’)])\s+|(?<=[.?!])\s+", text):
        cur.append(sentence)
        if sum(len(x.split()) for x in cur) >= size:
            parts.append(" ".join(cur))
            cur = []
    return parts + ([" ".join(cur)] if cur else [])


def parse_page(page):
    """Return (episode numbers from the page header, title, transcript paragraphs)."""
    soup = BeautifulSoup(page, "html.parser")
    post = soup.select_one('[data-elementor-type="single-post"]') or soup
    numbers = []
    for el in post.select(".elementor-heading-title"):
        # a page can hold two episodes, e.g. "#166&167"
        m = re.fullmatch(r"#\s*(\d+)(?:\s*[&/,+–-]\s*#?(\d+))?", clean(el.get_text()))
        if m:
            numbers = [int(x) for x in m.groups() if x]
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
            paras += split_long(t)
    return numbers, title, paras, has_marker


def read_page(url):
    numbers, title, paras, marker = parse_page(get(url).text)
    return {"episode": numbers[0], **({"episode_to": numbers[-1]} if len(numbers) > 1 else {}),
            "title": re.sub(r"\s*[•|].*$", "", title), "url": url, "transcript_marker": marker,
            "words": sum(len(p.split()) for p in paras), "paragraphs": paras} if numbers else None


def run(season, delay=1.0):
    """Read every episode from the season's first link to its last one."""
    cfg = season.config
    category, _, _ = season_label(cfg["first_url"], cfg["last_url"])
    docs = []
    for post in posts(categories=category):
        doc = read_page(post["link"])
        time.sleep(delay)
        if doc:
            docs.append({"season": season.number, "season_title": cfg["title"], **doc, "published": post["date"][:10]})
        else:
            print(f"skipped, no episode number in the page header: {post['link']}")
    # the site re-posted early seasons, so episode numbers give the order, not dates
    number = {d["url"].rstrip("/"): d["episode"] for d in docs}
    lo, hi = (number[cfg[k].rstrip("/")] for k in ("first_url", "last_url"))
    docs = sorted((d for d in docs if lo <= d["episode"] <= hi), key=lambda d: d["episode"])
    got = set()
    for d in docs:
        write_json(season.corpus / f"ep{d['episode']:03d}.json", d)
        got |= set(range(d["episode"], d.get("episode_to", d["episode"]) + 1))
        print(f"#{d['episode']}  {d['words']:>6} words  {d['title']}")
    print(f"{len(docs)} transcripts; missing episode numbers: {sorted(set(range(lo, max(got) + 1)) - got) or 'none'}")
    return docs
