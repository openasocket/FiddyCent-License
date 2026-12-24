"""Compare published Schedule A names in chronological order, without writing files."""

import argparse
import json
from pathlib import Path
import sys

if __package__:
    from . import render
else:
    import render


def compare(paths):
    versions = [render.load_release(path) for path in paths]
    if len({(v["project"], v["repository"]) for v in versions}) != 1:
        raise ValueError("Choose releases of the same project and repository")
    if len({v["release"] for v in versions}) != len(versions):
        raise ValueError("Each release identifier must be unique")
    changes = []
    for previous, current in zip(versions, versions[1:]):
        before, after = set(previous["entities"]), set(current["entities"])
        changes.append({
            "from": previous["release"], "to": current["release"],
            "added": sorted(after - before), "removed": sorted(before - after),
            "unchanged": sorted(after & before),
        })
    return {"project": versions[0]["project"], "changes": changes}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("releases", type=Path, nargs="+", help="release.json files, oldest first")
    parser.add_argument("--json", action="store_true", help="print structured changes")
    args = parser.parse_args()
    if len(args.releases) < 2:
        parser.error("provide at least two release.json files")
    try:
        report = compare(args.releases)
    except (ValueError, OSError) as error:
        print(f"history: {error}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(f"{report['project']} · Schedule A")
        for change in report["changes"]:
            print(f"\n{change['from']} -> {change['to']}")
            for field, sign in (("added", "+"), ("removed", "-")):
                for name in change[field]:
                    print(f"  {sign} {name}")
            print(f"  {len(change['unchanged'])} unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
