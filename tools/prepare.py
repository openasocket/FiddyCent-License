"""Stage a first FiddyCent release or carry an existing list into a new release."""

import argparse
import json
from pathlib import Path
import sys

if __package__:
    from . import render
else:
    import render


def first_release(version):
    print("These values will be public. Enter names only, without private reasons.")
    return {
        "project": input("Project name: ").strip(),
        "release": version if version is not None else input("Release or tag: ").strip(),
        "licensor": input("Licensor: ").strip(),
        "repository": input("Public HTTPS repository URL: ").strip(),
        "contact": input("Public email for notices and exceptions: ").strip(),
        "entities": [],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory for review")
    parser.add_argument("--from", dest="previous", type=Path,
                        help="carry forward the project and all names from a previous release.json")
    parser.add_argument("--release", help="new release identifier (required with --from)")
    parser.add_argument("--deny", action="append", default=[], metavar="NAME",
                        help="add one public legal name to Schedule A (repeat as needed)")
    args = parser.parse_args()
    if args.previous and not args.release:
        parser.error("--from requires --release with a new release identifier")
    try:
        if args.directory.exists():
            raise ValueError(f"{args.directory} already exists. Choose a new directory.")
        if args.previous:
            data = render.load_release(args.previous)
            if args.release == data["release"]:
                raise ValueError("Choose a different release identifier to preserve the prior schedule")
            data["release"] = args.release
        else:
            data = first_release(args.release)
        data["entities"].extend(args.deny)
        render.validate_release(data)
        values = render.template_values(data)
        files = render.documents(values, readme=True)
        files["release.json"] = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        render.write_new(args.directory, files)
        print("Review the names in §13 before publishing.")
        print(values["entities"])
        print("Paste README-license.md into your README after reviewing the license.")
    except EOFError:
        parser.error("Missing project details. Run interactively or use --from with --release.")
    except (ValueError, OSError) as error:
        print(f"prepare: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
