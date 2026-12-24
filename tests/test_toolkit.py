"""Cross-check local release workflows and the self-contained browser export."""

from io import BytesIO
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

from tools import build_browser, history, managed, render


ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "examples/rill/1.4/release.json"
CURRENT = ROOT / "examples/rill/1.5/release.json"
NODE = shutil.which("node")


class AdoptionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.review = self.folder / "review"
        self.config = self.review / "release.json"
        self.preset = self.folder / "preset.json"

    def cli(self, tool, *args, success=True):
        result = subprocess.run(
            [sys.executable, "-B", ROOT / "tools" / (tool + ".py"), *args],
            cwd=self.folder, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        return result

    def prepare(self, *args, success=True):
        return self.cli("prepare", self.review, "--from", CURRENT, "--release", "1.6",
                        *args, success=success)

    def test_presets_merge_in_order_and_badge_is_checked(self):
        self.preset.write_text('{"entities":["juniper ferry","Éditions","ANTHROPIC, PBC"]}',
                               encoding="utf-8")
        self.prepare("--preset", "anthropic", "--preset", self.preset,
                     "--remove", "Eastmere Works", "--badge")
        self.assertEqual(render.load_release(self.config)["entities"],
                         ["Juniper Ferry", "Anthropic, PBC", "Éditions"])
        self.cli("render", self.config, self.review, "--badge", "--check")
        self.assertIn(managed.BADGE_LINK, (self.review / "README-license.md").read_text("utf-8"))
        (self.review / managed.BADGE).write_bytes(b"changed")
        failed = self.cli("render", self.config, self.review, "--badge", "--check", success=False)
        self.assertIn(managed.BADGE, failed.stderr)

    def test_bad_removals_and_private_or_ambiguous_presets_never_write(self):
        for text in ('{"entities":[],"reason":"private"}', '{"entities":[],"entities":["X"]}',
                     '{"entities":["X","x"]}', '{"entities":[null]}', '{"entities":"X"}', '[]'):
            self.preset.write_text(text, encoding="utf-8")
            failed = self.prepare("--preset", self.preset, success=False)
            self.assertNotIn("private", failed.stderr)
            self.assertFalse(self.review.exists())
        self.preset.write_text('{"entities":["juniper ferry"]}', encoding="utf-8")
        for args in (["--remove", "juniper ferry"],
                     ["--remove", "Juniper Ferry", "--preset", self.preset],
                     ["--remove", "Juniper Ferry", "--deny", "Juniper Ferry"]):
            self.prepare(*args, success=False)
            self.assertFalse(self.review.exists())

    def test_history_uses_exact_names_and_supplied_order(self):
        self.prepare("--remove", "Eastmere Works", "--deny", "Brook Works")
        paths = [OLD, CURRENT, self.config]
        report = json.loads(self.cli("history", *paths, "--json").stdout)
        self.assertEqual(report, {"project": "Rill", "changes": [
            {"from": "1.4", "to": "1.5", "added": ["Juniper Ferry"],
             "removed": [], "unchanged": ["Eastmere Works"]},
            {"from": "1.5", "to": "1.6", "added": ["Brook Works"],
             "removed": ["Eastmere Works"], "unchanged": ["Juniper Ferry"]},
        ]})
        self.assertIn("- Eastmere Works", self.cli("history", *paths).stdout)
        with self.assertRaisesRegex(ValueError, "unique"):
            history.compare([OLD, CURRENT, OLD])
        for key in ("project", "repository"):
            data = {**render.load_release(OLD), key: "https://example.org/elsewhere"}
            self.preset.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "same project"):
                history.compare([CURRENT, self.preset])

    def test_install_check_then_upgrade_without_changing_surrounding_readme(self):
        project = self.folder / "Project"
        project.mkdir()
        readme = project / "README.md"
        readme.write_bytes(b"# First line\n")
        self.cli("install", OLD, project, "--badge")
        self.assertEqual(list(project.iterdir()), [readme])
        self.cli("install", OLD, project, "--badge", "--apply")
        self.cli("check", project, "--badge")
        self.cli("install", CURRENT, project, "--apply")
        self.cli("check", project, "--badge")
        self.assertTrue(readme.read_bytes().startswith(b"# First line\n"))
        self.assertIn("Juniper Ferry", readme.read_text(encoding="utf-8"))
        self.assertEqual(render.load_release(project / managed.CONFIG), render.load_release(CURRENT))


class BuilderTests(unittest.TestCase):
    def test_portable_builder_is_current(self):
        html = build_browser.build()
        self.assertEqual(build_browser.OUTPUT.read_bytes(), html.encode())
        self.assertNotIn("@@DATA@@", html)
        self.assertIn("default-src 'none'", html)
        self.assertNotRegex(html, r'<(?:script|link|img)\b[^>]*(?:src|href)="https?://')
        self.assertIn("SIL OPEN FONT LICENSE", html)

    @unittest.skipUnless(NODE, "Browser engine checks use Node.js 18 or later")
    def test_actual_browser_zip_matches_renderer(self):
        if int(subprocess.check_output([NODE, "-p", "process.versions.node.split('.')[0]"])) < 18:
            self.skipTest("Node.js 18 or later required")
        html = build_browser.OUTPUT.read_text(encoding="utf-8")
        payload = re.search(r'<script id="source" type="application/json">(.*?)</script>', html, re.S)
        source = json.loads(payload[1])
        self.assertEqual(source["preset"], {"entities": ["Anthropic, PBC"]})
        script = (build_browser.SOURCE / "engine.js").read_text(encoding="utf-8") + r"""
const assert = require("node:assert/strict");
const input = JSON.parse(require("node:fs").readFileSync(0, "utf8"));
const data = FiddyCent.parse(JSON.stringify(input.data));
const preset = FiddyCent.parse(JSON.stringify(input.source.preset), true);
assert.deepEqual(preset, input.source.preset);
for (const [first, second] of [["ﬂora", "Flora"], ["Straße", "STRAẞE"], ["ΣΟΣ", "σος"]]) {
  assert.equal(FiddyCent.fold(first), FiddyCent.fold(second));
}
assert.notEqual(FiddyCent.fold("ı"), FiddyCent.fold("I"));
for (const text of ['{"entities":[],"entities":[]}', '{"entities":["A","a"]}',
                    '{"entities":[],"reason":"private"}', '{"entities":["**"]}']) {
  assert.throws(() => FiddyCent.parse(text, true));
}
const files = FiddyCent.render(data, input.source, input.badge);
FiddyCent.zip(files).arrayBuffer().then(buf => process.stdout.write(Buffer.from(buf)));
"""
        for entities, badge in [([], False), (["Éditions", "第二社"], True), (["Anthropic, PBC"], False)]:
            with self.subTest(entities=entities, badge=badge):
                data = {**source["example"], "entities": entities}
                options = {"source": source, "data": data, "badge": badge}
                output = subprocess.check_output([NODE, "-e", script], input=json.dumps(options).encode())
                expected = render.documents(render.template_values(data), readme=True, badge=badge)
                expected["release.json"] = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
                with zipfile.ZipFile(BytesIO(output)) as archive:
                    self.assertIsNone(archive.testzip())
                    self.assertCountEqual(archive.namelist(), expected)
                    for name, text in expected.items():
                        self.assertEqual(archive.read(name), text.encode(), name)


if __name__ == "__main__":
    unittest.main()
