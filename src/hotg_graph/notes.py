"""Alternative to step 2 - Turn reading notes into extraction records without a model call.

  python -m hotg_graph.notes --season 9            every episode that has notes
  python -m hotg_graph.notes --season 9 183 184    only these

Notes live in seasons/NN/notes/epNNN.txt, or epNNN-S.txt for section S alone. One line is one fact:

  E|name|TYPE|alias;alias|description|kind:start-end,kind:year
  R|source|predicate|category|target|year or start-end|paragraph|verbatim quote

A record is written only if every line is complete, every relation uses listed names, and every
quote is in the transcript. Needs the stored transcripts (step corpus).
"""
import argparse
import re

from .extract import chunks
from .paths import Season, read_json, write_json
from .schema import ExtractedGraph

SOURCE = "perplexity-computer-reading"
PLAIN = str.maketrans("’‘“”–—\u00a0", "''\"\"-- ")


def squeeze(s):
    return re.sub(r"\s+", " ", s)


def plain(s):
    return squeeze(s).translate(PLAIN)


def years(s):
    if not s:
        return None, None
    a, dash, b = s.partition("-")
    return int(a) if a else None, int(b) if b else None if dash else int(a)


def parse(text, doc, paragraphs):
    """Return (record, problems) for one notes file, checked against the given paragraph numbers."""
    paragraphs = sorted(paragraphs)
    wording = plain("\n".join(doc["paragraphs"][n] for n in paragraphs))
    entities, relations, problems = [], [], []

    def locate(quote, first):
        for n in [first, *(p for p in paragraphs if p != first)]:
            if n in paragraphs:
                p = squeeze(doc["paragraphs"][n])
                at = plain(p).find(plain(quote))
                if at >= 0:
                    return n, p[at:at + len(squeeze(quote))]
        return None

    for line, raw in enumerate(text.splitlines(), 1):
        f = [x.strip() for x in raw.split("|")]
        if f == [""]:
            continue
        if f[0] == "E" and len(f) == 6:
            dates = []
            for x in filter(None, f[5].split(",")):
                kind, _, y = x.partition(":")
                start, end = years(y)
                dates.append({"kind": kind, "start_year": start, "end_year": end})
            entities.append({"name": f[1], "type": f[2], "description": f[4], "dates": dates,
                             "aliases": [a for a in map(str.strip, f[3].split(";")) if a and plain(a) in wording]})
        elif f[0] == "R" and len(f) == 8:
            hit = locate(f[7], int(f[6]))
            if not hit:
                problems.append(f"line {line}: quote not in the transcript: {f[7]}")
                continue
            start, end = years(f[5])
            relations.append({"source": f[1], "predicate": f[2], "category": f[3], "target": f[4], "start_year": start,
                              "end_year": end, "paragraph": hit[0], "evidence": " ".join(hit[1].split()[:20])})
        else:
            problems.append(f"line {line}: {len(f)} fields")
    names = [e["name"] for e in entities]
    problems += [f"listed twice: {n}" for n in sorted(set(names)) if names.count(n) > 1]
    problems += [f"not listed: {n}" for r in relations for n in (r["source"], r["target"]) if n not in names]
    return ExtractedGraph(entities=entities, relations=relations).model_dump(), problems


def run(season, wanted=()):
    folder, failed = season.dir / "notes", []
    for doc in season.load_corpus():
        ep = doc["episode"]
        if not list(folder.glob(f"ep{ep:03d}*.txt")) or (wanted and ep not in wanted):
            continue
        out = season.extractions / f"ep{ep:03d}.json"
        old = read_json(out) if out.exists() else {"chunks": [], "section_models": []}
        whole, parts, sources, problems = folder / f"ep{ep:03d}.txt", [], [], []
        jobs = [(whole, "\n\n".join(chunks(doc)))] if whole.exists() else [
            (folder / f"ep{ep:03d}-{n}.txt", t) for n, t in enumerate(chunks(doc))]
        for n, (path, text) in enumerate(jobs):
            if path.exists():
                record, bad = parse(path.read_text(), doc, map(int, re.findall(r"^\[(\d+)\]", text, re.M)))
                parts.append(record)
                sources.append(SOURCE)
                problems += [f"{path.name}, {b}" for b in bad]
            elif n < len(old["chunks"]):  # a section the model extracted earlier
                parts.append(old["chunks"][n])
                sources.append(old["section_models"][n])
            else:
                problems.append(f"no notes for section {n}")
        if problems:
            failed.append(ep)
            print(f"episode {ep} not written", *problems, sep="\n  ")
            continue
        head = ("season", "season_title", "episode", "episode_to", "title", "url", "published")
        write_json(out, {**{k: doc[k] for k in head if k in doc}, "model": ", ".join(dict.fromkeys(sources)),
                         "section_models": sources, "chunks": parts})
        print(f"episode {ep}: {sum(len(p['entities']) for p in parts)} entities, "
              f"{sum(len(p['relations']) for p in parts)} relations")
    return failed


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--season", type=int, required=True)
    ap.add_argument("episodes", type=int, nargs="*")
    a = ap.parse_args()
    raise SystemExit(1 if run(Season(a.season), a.episodes) else 0)
