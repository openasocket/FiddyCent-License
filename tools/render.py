"""Fill the FiddyCent documents or check an existing release. No network calls."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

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


def read_release(path):
    data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_fields)
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("Provide exactly these fields: " + ", ".join(sorted(FIELDS)))
    entities = data.pop("entities")
    for key, value in data.items():
        plain(value, key)
    url = urlsplit(data["repository"])
    if (url.scheme != "https" or not url.hostname or url.username is not None
            or url.query or url.fragment or re.search(r"\s", data["repository"])):
        raise ValueError("Use a public HTTPS repository URL without credentials, query or fragment")
    if not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", data["contact"]):
        raise ValueError("Provide one public contact email address")
    if not isinstance(entities, list):
        raise ValueError("entities must be an array of public names")
    names = [plain(name, "each entity") for name in entities]
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("Duplicate entity name")
    data["entities"] = "\n".join("- " + name for name in names) or "No entities are named for this release."
    return data


def render(path):
    values = read_release(path)

    def fill(filename):
        template = (TEMPLATES / filename).read_text(encoding="utf-8")
        return TOKEN.sub(lambda match: values[match[1]], template)

    license_text = fill("LICENSE.md")
    marker = "### Schedule A: Forbidden Entities\n"
    if license_text.count(marker) != 1:
        raise ValueError("Expected one embedded Schedule A")
    schedule = license_text[license_text.index(marker) + 2:]
    return {"LICENSE": license_text, SCHEDULE: schedule, "NOTICE.md": fill("NOTICE.md")}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("release", type=Path, help="release.json with public fields only")
    parser.add_argument("directory", type=Path, help="new output directory, or existing one with --check")
    parser.add_argument("--check", action="store_true", help="compare all three files without writing")
    args = parser.parse_args()
    try:
        files = render(args.release)
        if args.check:
            different = []
            for name, text in files.items():
                target = args.directory / name
                if not target.is_file() or target.read_bytes() != text.encode("utf-8"):
                    different.append(name)
            if different:
                raise ValueError("Missing or changed: " + ", ".join(different))
            print("All three documents match the release input and templates.")
        else:
            args.directory.mkdir(parents=True, exist_ok=False)
            for name, text in files.items():
                with (args.directory / name).open("xb") as output:
                    output.write(text.encode("utf-8"))
            print(f"Created {', '.join(files)} in {args.directory}")
    except (ValueError, OSError) as error:
        print(f"render: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
