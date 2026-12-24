"""Build the portable, offline FiddyCent tool from its source and the release templates."""

import argparse
from base64 import b64encode
import json
from pathlib import Path
import re
import sys

if __package__:
    from . import managed
else:
    import managed

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "builder"
SOURCE = BUILDER / "src"
OUTPUT = BUILDER / "index.html"


def text(path):
    return path.read_text(encoding="utf-8")


def build():
    payload = {
        "templates": {
            target: text(ROOT / "templates" / source)
            for target, source in [
                ("LICENSE", "LICENSE.md"),
                ("NOTICE.md", "NOTICE.md"),
                ("README-license.md", "README-license.md.tmpl"),
            ]
        },
        "badge": text(ROOT / "assets/badge.svg"),
        "badgePath": managed.BADGE,
        "badgeLink": managed.BADGE_LINK,
        "example": json.loads(text(ROOT / "examples/rill/1.5/release.json")),
        "preset": json.loads(text(ROOT / "presets/anthropic.json")),
    }
    font = b64encode((BUILDER / "fonts/host-grotesk.woff2").read_bytes()).decode("ascii")
    parts = {
        "STYLE": text(SOURCE / "style.css").replace("@@FONT@@", font),
        "DATA": json.dumps(payload, ensure_ascii=False).replace("<", r"\u003c"),
        "FONT_LICENSE": text(BUILDER / "fonts/OFL.txt"),
        "ENGINE": text(SOURCE / "engine.js"),
        "APP": text(SOURCE / "app.js"),
    }
    return re.sub(r"@@([A-Z_]+)@@", lambda m: parts[m[1]], text(SOURCE / "page.html.tmpl"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the committed HTML needs a refresh")
    args = parser.parse_args()
    result = build().encode("utf-8")
    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_bytes() != result:
            sys.exit("Run python3 tools/build_browser.py to refresh builder/index.html")
        print("Offline builder is current.")
    else:
        OUTPUT.write_bytes(result)
        print(f"Wrote {OUTPUT.relative_to(ROOT)} ({len(result):,} bytes)")


if __name__ == "__main__":
    main()
