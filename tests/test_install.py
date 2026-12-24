"""Exercise installer planning, preservation and rollback in temporary projects."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

from tools import install, managed, render


ROOT = Path(__file__).resolve().parents[1]
RELEASE = {
    "project": "Example Project",
    "release": "1.0",
    "licensor": "Example Company",
    "repository": "https://example.org/project",
    "contact": "license@example.org",
    "entities": [],
}


class InstallTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)
        self.project = self.directory / "project"
        self.project.mkdir()
        self.release = self.directory / "release.json"
        self.release.write_text(json.dumps(RELEASE), encoding="utf-8")
        self.readme = self.project / "README.md"

    def run_cli(self, *options):
        return subprocess.run(
            [sys.executable, str(ROOT / "tools/install.py"), str(self.release),
             str(self.project), *options],
            capture_output=True, text=True, timeout=10,
        )

    def success(self, *options):
        result = self.run_cli(*options)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def project_files(self):
        return {str(path.relative_to(self.project)): path.read_bytes()
                for path in self.project.rglob("*") if path.is_file()}

    def test_abbreviated_apply_flags_are_rejected(self):
        for option in ("--a", "--appl"):
            with self.subTest(option=option):
                result = self.run_cli(option)
                self.assertEqual(result.returncode, 2)
                self.assertIn("unrecognized arguments", result.stderr)
                self.assertEqual(list(self.project.iterdir()), [])

    def test_alternate_license_names_stop_preview_and_apply(self):
        for name in ("LICENSE.md", "licence.txt", "COPYING", "UNLICENSE", "LICENSE-APACHE"):
            with self.subTest(name=name):
                alternate = self.project / name
                alternate.write_bytes(b"Existing terms")
                for options in ((), ("--apply",)):
                    result = self.run_cli(*options)
                    self.assertEqual(result.returncode, 1)
                    self.assertIn(name, result.stderr)
                    self.assertEqual(self.project_files(), {name: b"Existing terms"})
                alternate.unlink()

    def test_preview_apply_and_repeat(self):
        self.readme.write_bytes(b"# Existing project\r\n\r\nCourse and credits\r\n")
        before = self.project_files()
        preview = self.success("--badge", "--metadata")
        self.assertIn("Preview only", preview)
        self.assertIn("Create LICENSE", preview)
        self.assertIn("Update README.md", preview)
        self.assertIn("Create " + managed.BADGE, preview)
        self.assertEqual(self.project_files(), before)
        self.assertEqual(list(self.project.iterdir()), [self.readme])

        self.success("--apply", "--badge")
        outputs = render.render(self.release, readme=True)
        snippet = outputs.pop("README-license.md")
        expected = dict(before)
        expected["README.md"] += b"\r\n" + managed.block(snippet, True).replace("\n", "\r\n").encode() + b"\r\n"
        expected[managed.CONFIG] = (json.dumps(RELEASE, indent=2) + "\n").encode()
        expected[managed.BADGE] = (ROOT / "assets/badge.svg").read_bytes()
        expected.update({path: text.encode() for path, text in outputs.items()})
        self.assertEqual(self.project_files(), expected)

        timestamps = {path: (self.project / path).stat().st_mtime_ns for path in expected}
        self.assertIn("already match", self.success("--apply"))
        self.assertEqual(self.project_files(), expected)
        self.assertEqual({path: (self.project / path).stat().st_mtime_ns for path in expected},
                         timestamps)

    def test_update_uses_prior_release_and_preserves_badge_and_readme(self):
        original_input = self.release.read_bytes()
        self.success("--apply", "--badge")
        self.readme.write_bytes(b"# Project credits\n\n" + self.readme.read_bytes() + b"\nProject links\n")
        self.readme.chmod(0o640)
        next_release = self.directory / "next.json"
        next_release.write_text(json.dumps({**RELEASE, "release": "2.0",
                                            "entities": ["Example Entity"]}), encoding="utf-8")
        previous = self.release
        self.release = next_release
        self.success("--apply")
        self.assertEqual(previous.read_bytes(), original_input)
        outputs = render.render(next_release, readme=True)
        snippet = outputs.pop("README-license.md")
        self.assertEqual(self.readme.read_bytes(), b"# Project credits\n\n"
                         + managed.block(snippet, True).encode() + b"\n\nProject links\n")
        self.assertEqual(self.readme.stat().st_mode & 0o777, 0o640)
        self.assertTrue((self.project / managed.BADGE).is_file())
        for path, text in outputs.items():
            self.assertEqual((self.project / path).read_bytes(), text.encode())

    def test_conflicting_docs_fail_before_writes(self):
        for name in ("LICENSE", render.SCHEDULE, "NOTICE.md", managed.BADGE):
            with self.subTest(name=name):
                target = self.project / name
                target.parent.mkdir(exist_ok=True)
                target.write_bytes(b"independent project contents\n")
                before = self.project_files()
                result = self.run_cli("--badge", "--apply")
                self.assertEqual(result.returncode, 1)
                self.assertIn(name, result.stderr)
                self.assertEqual(self.project_files(), before)
                target.unlink()

    def test_invalid_or_edited_readme_markers_are_preserved(self):
        self.success("--apply")
        clean = self.readme.read_text(encoding="utf-8")
        for text in (
            clean.replace(managed.END, "Hand edited\n" + managed.END),
            clean.replace(managed.END, ""),
            clean.replace(managed.BEGIN, "inline " + managed.BEGIN),
            clean + managed.BEGIN + "\n",
            managed.END + "\n" + managed.BEGIN,
        ):
            with self.subTest(text=text):
                self.readme.write_text(text, encoding="utf-8")
                before = self.project_files()
                result = self.run_cli("--apply")
                self.assertEqual(result.returncode, 1)
                self.assertIn("README.md", result.stderr)
                self.assertEqual(self.project_files(), before)

    def test_metadata_is_opt_in_and_validated_before_apply(self):
        manifest = self.project / "package.json"
        original = b'{\n  "name": "example",\n  "scripts": {"test": "echo ok"}\n}\n'
        manifest.write_bytes(original)
        preview = self.success("--metadata")
        self.assertIn("Update package.json", preview)
        self.assertIn('license = "SEE LICENSE IN LICENSE"', preview)
        self.assertNotIn("echo ok", preview)
        self.assertEqual(self.project_files(), {"package.json": original})
        self.success("--apply")
        self.assertEqual(manifest.read_bytes(), original)
        self.success("--apply", "--metadata")
        self.assertEqual(json.loads(manifest.read_bytes()), {
            **json.loads(original), "license": "SEE LICENSE IN LICENSE",
        })
        self.assertIn("already match", self.success("--apply", "--metadata"))
        manifest.write_bytes(b'{"name":"sample","license":"MIT"}\n')
        before = self.project_files()
        result = self.run_cli("--apply", "--metadata", "--badge")
        self.assertEqual(result.returncode, 1)
        self.assertIn("package.json", result.stderr)
        self.assertEqual(self.project_files(), before)
        self.assertFalse((self.project / "assets").exists())

    @unittest.skipUnless(sys.version_info >= (3, 11), "TOML edits require Python 3.11")
    def test_metadata_updates_existing_toml_manifests(self):
        cargo = self.project / "Cargo.toml"
        python = self.project / "pyproject.toml"
        cargo.write_text('[package]\nname = "example"\n', encoding="utf-8")
        python.write_text('[project]\nname = "example"\nlicense-files = ["private-*"]\n',
                          encoding="utf-8")
        before = self.project_files()
        preview = self.success("--metadata")
        self.assertIn('[package] license-file = "LICENSE"', preview)
        self.assertIn('[project] license = "LicenseRef-FiddyCent"', preview)
        self.assertIn('[project] license-files includes ["LICENSE",', preview)
        self.assertNotIn("private-*", preview)
        self.assertEqual(self.project_files(), before)
        self.success("--apply", "--metadata")
        self.assertIn('license-file = "LICENSE"', cargo.read_text(encoding="utf-8"))
        python_text = python.read_text(encoding="utf-8")
        self.assertIn('license = "LicenseRef-FiddyCent"', python_text)
        for name in ("LICENSE", render.SCHEDULE, "NOTICE.md"):
            self.assertIn(f'"{name}"', python_text)
        self.assertIn("already match", self.success("--apply", "--metadata"))

    def test_a_second_installer_does_not_write_while_project_is_locked(self):
        root = os.open(self.project, install.DIRECTORY_FLAGS)
        self.addCleanup(os.close, root)
        install.fcntl.flock(root, install.fcntl.LOCK_EX)
        result = self.run_cli("--apply")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Another installer", result.stderr)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_changed_configuration_requires_a_distinct_release(self):
        self.success("--apply")
        self.release.write_text(json.dumps({**RELEASE, "entities": ["Example Entity"]}), encoding="utf-8")
        before = self.project_files()
        result = self.run_cli("--apply")
        self.assertEqual(result.returncode, 1)
        self.assertIn("different release identifier", result.stderr)
        self.assertEqual(self.project_files(), before)

    def test_release_updates_keep_project_and_repository_identity(self):
        self.success("--apply")
        before = self.project_files()
        for field, value in (("project", "Another Example"), ("repository", "https://example.org/other")):
            with self.subTest(field=field):
                release = {**RELEASE, "release": "2.0", field: value}
                self.release.write_text(json.dumps(release), encoding="utf-8")
                result = self.run_cli("--apply")
                self.assertEqual(result.returncode, 1)
                self.assertIn(f"Release {field} does not match", result.stderr)
                self.assertEqual(self.project_files(), before)

    def test_rejects_symlinks_and_non_regular_destinations(self):
        outside = self.directory / "private"
        outside.mkdir()
        sentinel = outside / "release.json"
        sentinel.write_bytes(b"private material")
        for name, target in (("LICENSE", sentinel), ("README.md", outside / "absent"),
                             (".fiddycent", outside), ("assets", outside),
                             ("package.json", sentinel)):
            with self.subTest(name=name):
                destination = self.project / name
                destination.symlink_to(target, target_is_directory=target == outside)
                result = self.run_cli("--badge", "--metadata", "--apply")
                self.assertEqual(result.returncode, 1)
                self.assertIn(name, result.stderr)
                self.assertEqual(list(self.project.iterdir()), [destination])
                self.assertEqual(sentinel.read_bytes(), b"private material")
                destination.unlink()
        pipe = self.project / "LICENSE"
        os.mkfifo(pipe)
        self.assertNotEqual(self.run_cli("--apply").returncode, 0)
        self.assertEqual(list(self.project.iterdir()), [pipe])

    def test_apply_failure_restores_previous_files_and_removes_new_directory(self):
        self.success("--apply")
        before = self.project_files()
        previous_mode = (self.project / "LICENSE").stat().st_mode
        self.release.write_text(json.dumps({**RELEASE, "release": "2.0"}), encoding="utf-8")
        original_replace = os.replace

        def fail_notice(source, dest, **kwargs):
            if dest == "NOTICE.md":
                raise OSError("injected write failure")
            original_replace(source, dest, **kwargs)

        with mock.patch.object(sys, "argv", [
            "install.py", str(self.release), str(self.project), "--apply", "--badge",
        ]), mock.patch.object(install.os, "replace", side_effect=fail_notice), mock.patch("sys.stderr"):
            self.assertEqual(install.main(), 1)

        self.assertEqual(self.project_files(), before)
        self.assertEqual((self.project / "LICENSE").stat().st_mode, previous_mode)
        self.assertFalse((self.project / "assets").exists())


if __name__ == "__main__":
    unittest.main()
