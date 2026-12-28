"""Set up a season from two links. This is the only input a new season needs.

  python -m hotg_graph.new_season --first URL_OF_FIRST_EPISODE --last URL_OF_LAST_EPISODE

Season number and title come from the website and can be overridden.
"""
import argparse

from .corpus import season_label
from .paths import Season, write_json


def create(first, last, number=None, title=None, subject="German history"):
    _, site_number, site_title = season_label(first, last)
    season = Season(number or site_number)
    if season.config_file.exists():
        raise SystemExit(f"Season {season.number} already exists. Edit {season.config_file} to change it.")
    write_json(season.config_file, {"season": season.number, "title": title or site_title, "subject": subject,
                                    "first_url": first, "last_url": last})
    write_json(season.overrides_file, {})
    return season


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--first", required=True, metavar="URL")
    ap.add_argument("--last", required=True, metavar="URL")
    ap.add_argument("--season", type=int, help="number, if it should differ from the website's")
    ap.add_argument("--title")
    ap.add_argument("--subject", default="German history", help="completes 'a podcast on ...' in the model prompts")
    a = ap.parse_args()
    s = create(a.first, a.last, a.season, a.title, a.subject)
    print(f"Season {s.number}: {s.config['title']}\nNext: python -m hotg_graph.pipeline --season {s.number} --no-profile")


if __name__ == "__main__":
    main()
