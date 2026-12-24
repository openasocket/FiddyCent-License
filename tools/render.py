"""Fill the FiddyCent documents or check an existing release. No network calls."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

if __package__:
    from . import managed
else:
    import managed

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
SCHEDULE = "SCHEDULE-A-FORBIDDEN-ENTITIES.md"
FIELDS = {"project", "release", "licensor", "repository", "contact", "entities"}
TOKEN = re.compile(r"{{([a-z_]+)}}")


def unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field")
        result[key] = value
    return result


def plain(value, label):
    if (not isinstance(value, str) or not value or value != value.strip()
            or not value.isprintable() or re.search(r"[<>{}\[\]*`\\~]", value)):
        raise ValueError(f"Use a nonempty, single line of plain text for {label}")
    return value


def validate_entities(entities):
    if not isinstance(entities, list):
        raise ValueError("entities must be an array of public names")
    names = [plain(name, "each entity") for name in entities]
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("Duplicate entity name")


def validate_release(data):
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("Provide exactly these fields: " + ", ".join(sorted(FIELDS)))
    entities = data["entities"]
    for key, value in data.items():
        if key != "entities":
            plain(value, key)
    url = urlsplit(data["repository"])
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or re.search(r"[\s?#]", data["repository"])):
        raise ValueError("Use a public HTTPS repository URL without credentials, query or fragment")
    # Accessing .port also checks that it is numeric and in range.
    _ = url.port
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", data["contact"]):
        raise ValueError("Provide one public contact email address")
    validate_entities(entities)


def load_release(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    validate_release(data)
    return data


def template_values(data):
    entries = "\n".join("- " + name for name in data["entities"])
    return {**data, "entities": entries or "No entities are named for this release."}


def read_release(path):
    """Return the validated release with its entity list formatted for Markdown."""
    return template_values(load_release(path))


def documents(values, *, readme=False, badge=False):
    def fill(filename):
        template = (TEMPLATES / filename).read_text(encoding="utf-8")
        return TOKEN.sub(lambda match: values[match[1]], template)

    license_text = fill("LICENSE.md")
    marker = "### Schedule A: Forbidden Entities\n"
    if license_text.count(marker) != 1:
        raise ValueError("Expected one embedded Schedule A")
    schedule = license_text[license_text.index(marker) + 2:]
    files = {"LICENSE": license_text, SCHEDULE: schedule, "NOTICE.md": fill("NOTICE.md")}
    if readme or badge:
        files["README-license.md"] = fill("README-license.md.tmpl")
    if badge:
        files["README-license.md"] = managed.with_badge(files["README-license.md"])
        files[managed.BADGE] = (TEMPLATES.parent / "assets/badge.svg").read_text(encoding="utf-8")
    return files


def render(path, *, readme=False, badge=False):
    return documents(read_release(path), readme=readme, badge=badge)


def write_new(directory, files):
    directory.mkdir(parents=True, exist_ok=False)
    for name, text in files.items():
        target = directory / name
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as output:
            output.write(text.encode("utf-8"))
    print(f"Created {', '.join(files)} in {directory}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="release.json with public fields only")
    parser.add_argument("directory", type=Path, help="new output directory, or existing one with --check")
    parser.add_argument("--readme", action="store_true", help="also render or check README-license.md")
    parser.add_argument("--badge", action="store_true", help="include the README snippet and its local badge")
    parser.add_argument("--check", action="store_true", help="compare the requested files without writing")
    args = parser.parse_args()
    try:
        files = render(args.release, readme=args.readme, badge=args.badge)
        if args.check:
            different = []
            for name, text in files.items():
                target = args.directory / name
                if not target.is_file() or target.read_bytes() != text.encode("utf-8"):
                    different.append(name)
            if different:
                raise ValueError("Missing or changed: " + ", ".join(different))
            print(f"All {len(files)} documents match the release input and templates.")
        else:
            write_new(args.directory, files)
    except (ValueError, OSError) as error:
        print(f"render: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
