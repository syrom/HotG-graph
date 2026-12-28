"""Run the pipeline: corpus, extract, resolve, build, profile, evaluate, export.

  python -m hotg_graph.pipeline --season 8            everything
  python -m hotg_graph.pipeline --from resolve        redo from one step on
  python -m hotg_graph.pipeline --only export         rebuild the viewer, no model calls
"""
import argparse

from . import build, corpus, evaluate, export, extract, profile, resolve
from .paths import read_json, write_json, GRAPH

STEPS = ["corpus", "extract", "resolve", "profile", "evaluate", "export"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--season", type=int, nargs="+", default=[8])
    ap.add_argument("--from", dest="start", choices=STEPS, default="corpus")
    ap.add_argument("--no-profile", action="store_true",
                    help="skip the model-written summaries and use the rule-based ones")
    ap.add_argument("--only", choices=STEPS)
    a = ap.parse_args()
    steps = [a.only] if a.only else STEPS[STEPS.index(a.start):]
    if a.no_profile:
        steps = [x for x in steps if x != "profile"]
    if "corpus" in steps:
        for s in a.season:
            corpus.run(s)
    if "extract" in steps:
        extract.run(a.season)
    if "resolve" in steps:
        resolve.run()
    if "profile" in steps or "export" in steps:
        G, stats = build.build()
        if "profile" in steps:
            G = profile.run(G)
        elif profile.PROFILES.exists():  # model-written summaries are optional
            G = profile.apply(G, read_json(profile.PROFILES))
        write_json(GRAPH / "stats.json", stats)
        print(stats)
    if "evaluate" in steps:
        evaluate.run()
    if "export" in steps:
        export.run(G)


if __name__ == "__main__":
    main()
