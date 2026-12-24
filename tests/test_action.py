"""Exercise the same verifier entry point used by the composite action."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import managed, render


ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "tools" / "check.py"
EXAMPLE = ROOT / "examples" / "anthropic"


class ActionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.workspace = Path(tmp.name)
        self.project = self.workspace / "Project with spaces"
        self.config = self.project / managed.CONFIG
        self.config.parent.mkdir(parents=True)
        self.release = {
            "project": "Example & Co.",
            "release": "1.0",
            "licensor": "Example Foundation",
            "repository": "https://example.org/project",
            "contact": "contact@example.org",
            "entities": ["Müller Labs"],
        }
        self.config.write_text(json.dumps(self.release), encoding="utf-8")
        files = render.render(self.config, readme=True)
        self.snippet = files.pop("README-license.md")
        self.readme = self.project / "README.md"
        self.badge = self.project / managed.BADGE
        for name, text in files.items():
            (self.project / name).write_bytes(text.encode("utf-8"))

    def run_check(self, *args, cwd=None):
        return subprocess.run(
            [sys.executable, str(CHECK), *map(str, args)],
            cwd=cwd or self.project,
            capture_output=True,
            text=True,
            timeout=10,
        )

    def assert_fails(self, result, expected):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(expected, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def write_readme(self, badge=False):
        text = "# Project\n\n" + managed.block(self.snippet, badge) + "\n\nOther information.\n"
        self.readme.write_bytes(text.encode("utf-8"))
        return text

    def test_default_and_explicit_paths_match_renderer(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Verified 3", result.stdout)
        result = self.run_check("examples/anthropic", "--config", "examples/anthropic/release.json",
                                cwd=ROOT)
        self.assertEqual(result.returncode, 0, result.stderr)
        result = self.run_check(EXAMPLE, "--config", EXAMPLE / "release.json")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_reports_missing_and_stale_documents_without_writes(self):
        stale = self.project / render.SCHEDULE
        stale.write_bytes(b"Changed schedule")
        missing = self.project / "NOTICE.md"
        missing.unlink()
        self.assert_fails(self.run_check(), render.SCHEDULE)
        self.assert_fails(self.run_check(), "NOTICE.md")
        self.assertEqual(stale.read_bytes(), b"Changed schedule")
        self.assertFalse(missing.exists())

    def test_invalid_release_configuration_fails(self):
        for value in (b"\xff", b"{", b"{}", b'{"project": "one", "project": "two"}'):
            with self.subTest(value=value):
                self.config.write_bytes(value)
                self.assert_fails(self.run_check(), "Invalid release configuration")
                self.assertEqual(self.config.read_bytes(), value)
        self.config.write_text(json.dumps({**self.release, "internal": "sensitive-value"}),
                               encoding="utf-8")
        result = self.run_check()
        self.assert_fails(result, "Invalid release configuration")
        self.assertNotIn("sensitive-value", result.stderr + result.stdout)
        self.config.unlink()
        self.assert_fails(self.run_check(), "Missing or invalid release configuration")

    def test_readme_accepts_badge_or_plain_block_and_preserves_other_text(self):
        for badge in (False, True):
            with self.subTest(badge=badge):
                text = self.write_readme(badge)
                result = self.run_check(self.project.name, "--readme", cwd=self.workspace)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.readme.read_bytes(), text.encode("utf-8"))
        self.readme.write_bytes(text.replace("\n", "\r\n").encode("utf-8"))
        result = self.run_check("--readme")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_readme_rejects_missing_changed_and_malformed_blocks(self):
        self.assert_fails(self.run_check("--readme"), "README.md")
        original = self.write_readme()
        for invalid in (
            original.replace("Müller Labs", "Some Other Organization"),
            original.replace(managed.BEGIN, "Inline " + managed.BEGIN),
            original.replace(managed.END, managed.END + " trailing text"),
            original + managed.block(self.snippet),
            original.replace(managed.BEGIN + "\n", managed.BEGIN + "\r"),
            original.replace(managed.BEGIN, managed.END, 1),
        ):
            self.assertNotEqual(invalid, original)
            self.readme.write_bytes(invalid.encode("utf-8"))
            self.assert_fails(self.run_check("--readme"), "README.md")
        self.readme.write_bytes(b"\xff")
        self.assert_fails(self.run_check("--readme"), "README.md")

    def test_badge_requires_matching_asset_and_managed_link(self):
        self.write_readme(badge=True)
        self.assert_fails(self.run_check("--badge"), managed.BADGE)
        self.badge.parent.mkdir()
        canonical = (ROOT / "assets" / "badge.svg").read_bytes()
        self.badge.write_bytes(canonical)
        result = self.run_check("--badge")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Verified 5", result.stdout)
        self.write_readme()
        self.assert_fails(self.run_check("--badge"), "README.md")
        self.write_readme(badge=True)
        self.badge.write_bytes(canonical + b"\n")
        self.assert_fails(self.run_check("--badge"), managed.BADGE)

    def test_symbolic_links_cannot_stand_in_for_managed_paths(self):
        notice = self.project / "NOTICE.md"
        alternative = self.workspace / "notice-copy"
        notice.rename(alternative)
        notice.symlink_to(alternative)
        self.assert_fails(self.run_check(), "NOTICE.md")

        original_config = self.workspace / "config-copy"
        self.config.parent.rename(original_config)
        self.config.parent.symlink_to(original_config, target_is_directory=True)
        self.assert_fails(self.run_check(), "Missing or invalid release configuration")


if __name__ == "__main__":
    unittest.main()
