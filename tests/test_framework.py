"""Run from the framework root with python3 -m unittest discover -s tests."""

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

from tools.render import render, SCHEDULE

ROOT = Path(__file__).resolve().parents[1]
RILL = ROOT / "examples" / "rill"


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        self.output = self.directory / "release"
        self.config = self.directory / "release.json"
        self.data = json.loads((RILL / "1.5/release.json").read_text(encoding="utf-8"))
        self.configure()

    def configure(self, **changes):
        self.config.write_text(json.dumps({**self.data, **changes}), encoding="utf-8")

    def run_cli(self, *args):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/render.py"), str(self.config),
             str(self.output), *args],
            cwd=self.directory, capture_output=True, text=True,
        )

    def test_checked_in_packages_reproduce(self):
        for version in ("1.4", "1.5"):
            package = RILL / version
            files = render(package / "release.json")
            self.assertEqual(set(files), {"LICENSE", SCHEDULE, "NOTICE.md"})
            for name, text in files.items():
                with self.subTest(version=version, name=name):
                    self.assertEqual((package / name).read_bytes(), text.encode())
                    self.assertNotIn("{{", text)
            self.assertEqual(files["LICENSE"].split("### Schedule A:", 1)[1],
                             files[SCHEDULE].split("# Schedule A:", 1)[1])
            self.assertEqual("Juniper Ferry" in files[SCHEDULE], version == "1.5")

    def test_no_names_keeps_independent_restrictions(self):
        self.configure(entities=[])
        files = render(self.config)
        self.assertIn("No entities are named", files[SCHEDULE])
        self.assertIn("No recipient may use the Software", files["LICENSE"])
        self.assertNotIn("Eastmere", files["LICENSE"])

    def test_public_fields_propagate(self):
        self.configure(project="See & Say", release="2.0", contact="owner@example.net",
                       licensor="Lumière Co.", entities=["Müller & Co.", "第二社"])
        files = render(self.config)
        for text in files.values():
            for field in ("2.0", "See & Say", "Lumière Co."):
                self.assertIn(field, text)
        self.assertEqual(files["LICENSE"].count("owner@example.net"), 2)
        self.assertIn("- Müller & Co.\n- 第二社", files[SCHEDULE])

    def test_invalid_inputs_fail_before_writing(self):
        for change in ({"entities": ["One", "ONE"]}, {"contact": "name"},
                       {"project": " "}, {"release": 1.5}, {"entities": "name"},
                       {"entities": [{"name": "One", "reason": "private"}]},
                       {"entities": ["Name\n- Another"]}, {"project": "{{release}}"},
                       {"repository": "https://user@example.org/foo"}, {"reason": "private"}):
            with self.subTest(change=change):
                self.configure(**change)
                with self.assertRaises(ValueError):
                    render(self.config)
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("private", result.stderr)
        self.assertFalse(self.output.exists())

    def test_missing_or_repeated_fields(self):
        self.config.write_text("{}", encoding="utf-8")
        with self.assertRaises(ValueError):
            render(self.config)
        self.config.write_text('{"project":"Other",' + json.dumps(self.data)[1:], encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            render(self.config)

    def test_check_detects_drift_without_repairing_or_overwriting(self):
        self.assertNotEqual(self.run_cli("--check").returncode, 0)
        self.assertFalse(self.output.exists())
        self.assertEqual(self.run_cli().returncode, 0)
        self.assertEqual(self.run_cli("--check").returncode, 0)
        (self.output / SCHEDULE).write_bytes(b"changed")
        (self.output / "NOTICE.md").unlink()
        failure = self.run_cli("--check")
        self.assertNotEqual(failure.returncode, 0)
        self.assertIn(SCHEDULE, failure.stderr)
        self.assertIn("NOTICE.md", failure.stderr)
        self.assertNotEqual(self.run_cli().returncode, 0)
        self.assertEqual((self.output / SCHEDULE).read_bytes(), b"changed")
        self.assertFalse((self.output / "NOTICE.md").exists())


class PublicationTests(unittest.TestCase):
    def test_local_links_and_section_map(self):
        docs = [ROOT / "README.md"]
        for folder in ("docs", "templates", "examples"):
            docs.extend((ROOT / folder).rglob("*.md"))
        for doc in docs:
            prose = re.sub(r"```.*?```", "", doc.read_text(encoding="utf-8"), flags=re.S)
            for link in re.findall(r"\]\(([^)]+)\)", prose):
                if link.startswith("https://"):
                    continue
                with self.subTest(document=doc, link=link):
                    path, _, fragment = link.partition("#")
                    target = (doc.parent / path).resolve() if path else doc
                    self.assertTrue(target.is_relative_to(ROOT) and target.exists())
                    if fragment:
                        headings = re.findall(r"^#+ (.*)$", target.read_text(encoding="utf-8"), re.M)
                        self.assertIn(fragment, [re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-")
                                                 for h in headings])
        template = (ROOT / "templates/LICENSE.md").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r"^## (\d+)\.", template, re.M),
                         [str(i) for i in range(1, 14)])

    def test_local_artwork(self):
        assets = ROOT / "assets"
        self.assertEqual((assets / "fiddycent.png").read_bytes()[:8], b"\x89PNG\r\n\x1a\n")
        for svg in assets.rglob("*.svg"):
            with self.subTest(svg=svg):
                drawing = ET.parse(svg).getroot()
                self.assertTrue(drawing.findtext("{*}title"))
                if svg.parent.name == "diagrams":
                    self.assertTrue(drawing.findtext("{*}desc"))
                self.assertTrue(drawing.get("viewBox"))


if __name__ == "__main__":
    unittest.main()
