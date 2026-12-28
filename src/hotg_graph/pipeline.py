"""Build one graph per season: corpus, extract, resolve, build, profile, evaluate, export.

  python -m hotg_graph.pipeline --season 8 --no-profile                  everything
  python -m hotg_graph.pipeline --season 8 --from resolve --no-profile   redo from one step on
  python -m hotg_graph.pipeline --season 8 --only corpus                 one step
"""
import argparse

from . import build, corpus, evaluate, export, extract, profile, resolve
from .paths import Season, read_json, write_json

STEPS = ["corpus", "extract", "resolve", "profile", "evaluate", "export"]


def run(season, steps, redo=False):
    if "corpus" in steps:
        corpus.run(season)
    if "extract" in steps:
        extract.run(season, redo=redo)
    if "resolve" in steps:
        resolve.run(season)
    if "profile" in steps or "export" in steps:
        G, stats = build.build(season)
        if "profile" in steps:
            G = profile.run(season, G)
        elif season.profiles.exists():  # model-written summaries are optional
            G = profile.apply(G, read_json(season.profiles))
        write_json(season.stats, stats)
        print(stats)
    if "evaluate" in steps:
        evaluate.run(season)
    if "export" in steps:
        export.run(season, G)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--season", type=int, nargs="+", required=True, help="each season gets its own separate graph")
    ap.add_argument("--from", dest="start", choices=STEPS, default="corpus")
    ap.add_argument("--only", choices=STEPS)
    ap.add_argument("--no-profile", action="store_true",
                    help="skip the model-written summaries and use the rule-based ones")
    ap.add_argument("--redo", action="store_true", help="extract episodes again that already have a result (costs model calls)")
    a = ap.parse_args()
    steps = [a.only] if a.only else STEPS[STEPS.index(a.start):]
    if a.no_profile:
        steps = [x for x in steps if x != "profile"]
    for number in a.season:
        season = Season(number)
        print(f"== Season {number}: {season.config['title']}")
        run(season, steps, a.redo)


if __name__ == "__main__":
    main()
