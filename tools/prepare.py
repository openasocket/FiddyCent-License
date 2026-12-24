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


def load_preset(source):
    path = Path(__file__).resolve().parents[1] / "presets/anthropic.json" if source == "anthropic" else Path(source)
    preset = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=render.unique_fields)
    if not isinstance(preset, dict) or set(preset) != {"entities"}:
        raise ValueError("A preset must contain only an entities array")
    render.validate_entities(preset["entities"])
    return preset["entities"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="new directory for review")
    parser.add_argument("--from", dest="previous", type=Path,
                        help="carry forward the project and all names from a previous release.json")
    parser.add_argument("--release", help="new release identifier (required with --from)")
    parser.add_argument("--deny", action="append", default=[], metavar="NAME",
                        help="add one public legal name to Schedule A (repeat as needed)")
    parser.add_argument("--preset", action="append", default=[], metavar="NAME_OR_FILE",
                        help="merge anthropic or a custom JSON preset (repeat as needed)")
    parser.add_argument("--remove", action="append", default=[], metavar="NAME",
                        help="remove an exact name from a previous release (repeat as needed)")
    parser.add_argument("--badge", action="store_true", help="include a local badge in the README snippet")
    args = parser.parse_args()
    if args.previous and not args.release:
        parser.error("--from requires --release with a new release identifier")
    if args.remove and not args.previous:
        parser.error("--remove requires --from")
    try:
        if args.directory.exists():
            raise ValueError(f"{args.directory} already exists. Choose a new directory.")
        presets = [load_preset(source) for source in args.preset]
        if args.previous:
            data = render.load_release(args.previous)
            if args.release == data["release"]:
                raise ValueError("Choose a different release identifier to preserve the prior schedule")
            data["release"] = args.release
            for name in args.remove:
                if name not in data["entities"]:
                    raise ValueError("Use the exact name from the earlier Schedule A for --remove")
                data["entities"].remove(name)
        else:
            data = first_release(args.release)
        data["entities"].extend(args.deny)
        seen = {name.casefold() for name in data["entities"]}
        for preset in presets:
            for name in preset:
                if name.casefold() not in seen:
                    data["entities"].append(name)
                    seen.add(name.casefold())
        if any(name.casefold() in seen for name in args.remove):
            raise ValueError("A removed name was also supplied in --deny or --preset")
        render.validate_release(data)
        values = render.template_values(data)
        files = render.documents(values, readme=True, badge=args.badge)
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
