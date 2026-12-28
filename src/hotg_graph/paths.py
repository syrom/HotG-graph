"""Where a season keeps its files. Every season is one self-contained folder under seasons/."""
import json
import os
from pathlib import Path

ROOT = Path(os.environ.get("HOTG_ROOT", Path(__file__).resolve().parents[2]))
SEASONS = ROOT / "seasons"
VIEWER = Path(__file__).resolve().parents[2] / "viewer"


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj, indent=1):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=indent) + "\n", encoding="utf-8")


class Season:
    """One season's input, hand corrections and results. Nothing is shared between seasons."""

    def __init__(self, number, root=None):
        self.number = int(number)
        self.dir = Path(root or SEASONS) / f"{self.number:02d}"
        name = f"hotg-season-{self.number:02d}"
        # input
        self.config_file = self.dir / "season.json"
        self.overrides_file = self.dir / "overrides.json"
        self.gold = self.dir / "gold.json"
        # working data; corpus and logs are git-ignored (third-party text)
        self.corpus = self.dir / "corpus"
        self.logs = self.dir / "logs"
        self.extractions = self.dir / "extractions"
        self.registry = self.dir / "registry.json"
        self.profiles = self.dir / "profiles.json"
        # results
        self.graph = self.dir / f"{name}.json"
        self.image = self.dir / f"{name}.png"
        self.viewer = self.dir / f"{name}.html"
        self.stats = self.dir / "stats.json"
        self.evaluation = self.dir / "evaluation.json"

    @property
    def config(self):
        if not self.config_file.exists():
            raise SystemExit(f"Season {self.number} is not set up. Run: python -m hotg_graph.new_season "
                             f"--season {self.number} --first URL --last URL")
        return read_json(self.config_file)

    @property
    def overrides(self):
        return read_json(self.overrides_file) if self.overrides_file.exists() else {}

    def load_corpus(self):
        return [read_json(p) for p in sorted(self.corpus.glob("ep*.json"))]

    def load_extractions(self):
        return [read_json(p) for p in sorted(self.extractions.glob("ep*.json"))]


def all_seasons():
    return [Season(p.parent.name) for p in sorted(SEASONS.glob("[0-9]*/season.json"))]
