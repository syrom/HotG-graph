"""Shared locations and the season configuration."""
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("HOTG_ROOT", Path(__file__).resolve().parents[2]))
DATA = ROOT / "data"
CORPUS = DATA / "corpus"            # full transcripts: git-ignored (third-party text)
EXTRACTIONS = DATA / "extractions"  # one JSON per episode
RESOLUTION = DATA / "resolution"
GRAPH = DATA / "graph"
SEASONS = json.loads((ROOT / "config" / "seasons.json").read_text(encoding="utf-8"))


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj, indent=1):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


def load_corpus(seasons=None):
    docs = [read_json(p) for p in sorted(CORPUS.glob("ep*.json"))]
    return [d for d in docs if seasons is None or d["season"] in seasons]
