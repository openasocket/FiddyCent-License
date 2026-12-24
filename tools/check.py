"""Verify a project's FiddyCent release files against the framework templates."""

import argparse
from pathlib import Path
import sys

if __package__:
    from . import managed, render
else:
    sys.dont_write_bytecode = True
    import managed
    import render


def regular_file(path):
    # Managed paths must be physical files under the resolved project directory.
    try:
        return path.resolve() == path and path.is_file()
    except (OSError, RuntimeError):
        return False


def matches_readme(text, snippet, badge):
    if text.count(managed.BEGIN) != 1 or text.count(managed.END) != 1:
        return False
    before, _, rest = text.partition(managed.BEGIN)
    body, end, after = rest.partition(managed.END)
    if not end or (before and not before.endswith("\n")) or (after and not after.startswith("\n")):
        return False
    actual = managed.BEGIN + body + managed.END
    return actual == managed.block(snippet, badge=True) or (
        not badge and actual == managed.block(snippet)
    )


def check(directory, config=None, *, readme=False, badge=False):
    directory = directory.resolve()
    if not directory.is_dir():
        raise ValueError("Project directory is missing or invalid")
    config_label = managed.CONFIG if config is None else "--config"
    if config is None:
        config = directory / managed.CONFIG
    else:
        config = config.parent.resolve() / config.name
    if not regular_file(config):
        raise ValueError(f"Missing or invalid release configuration ({config_label})")

    readme = readme or badge
    try:
        files = render.render(config, readme=readme)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"Invalid release configuration ({config_label})") from error
    except OSError as error:
        raise ValueError("Could not read release configuration or framework templates") from error
    snippet = files.pop("README-license.md") if readme else None
    expected = {name: content.encode("utf-8") for name, content in files.items()}
    if badge:
        source_badge = render.TEMPLATES.parent / "assets" / "badge.svg"
        expected[managed.BADGE] = source_badge.read_bytes()

    failures = []
    for name, content in expected.items():
        target = directory / name
        try:
            matches = regular_file(target) and target.read_bytes() == content
        except OSError:
            matches = False
        if not matches:
            failures.append(name)

    if readme:
        target = directory / "README.md"
        try:
            matches = regular_file(target) and matches_readme(
                target.read_bytes().decode("utf-8").replace("\r\n", "\n"), snippet, badge
            )
        except (OSError, UnicodeError):
            matches = False
        if not matches:
            failures.append("README.md (managed block)")
    if failures:
        raise ValueError("Missing, changed or invalid files: " + ", ".join(failures))
    return len(expected) + int(readme)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", default=Path("."), type=Path,
                        help="project directory, default current directory")
    parser.add_argument("--config", type=Path,
                        help=f"release JSON path, default DIRECTORY/{managed.CONFIG}")
    parser.add_argument("--readme", action="store_true", help="verify the managed README block")
    parser.add_argument("--badge", action="store_true",
                        help="require the canonical badge asset and its managed README link")
    args = parser.parse_args()
    try:
        count = check(args.directory, args.config, readme=args.readme, badge=args.badge)
    except ValueError as error:
        print(f"check: {error}", file=sys.stderr)
        return 1
    except (OSError, RuntimeError):
        print("check: could not access the project or framework files", file=sys.stderr)
        return 1
    print(f"Verified {count} FiddyCent files against the release configuration.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
