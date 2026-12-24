"""Exercise the exception register through its command-line entry point."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / "tools" / "exceptions.py"
APPROVAL = {
    "release": "example-project v1.2 commit abc123",
    "recipient": "recipient-42",
    "scope": "Evaluate build A internally without redistribution. No designation override.",
    "approval_ref": "private-record-101",
    "issued_at": "2026-01-01T00:00:00Z",
    "starts_at": "2026-01-01T09:00:00-05:00",
    "ends_at": "2026-02-01T00:00:00Z",
}
NOTICE = {
    "notice_ref": "private-record-102",
    "effective_at": "2026-01-15T00:00:00Z",
}


class RegisterTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.register = self.root / "private" / "register.json"

    def cli(self, *args, data=None):
        content = json.dumps(data) if data is not None else ""
        return subprocess.run(
            [sys.executable, str(CLI), "--register", str(self.register), *args],
            text=True, input=content, capture_output=True, timeout=10,
        )

    def success(self, *args, data=None):
        result = self.cli(*args, data=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout) if result.stdout else None

    def failure(self, *args, data=None):
        result = self.cli(*args, data=data)
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout, "")
        return result.stderr

    def test_register_for_unknown_home_user_reports_cli_error(self):
        self.register = Path("~nonexistent-test-user-0987654321/store.json")
        result = self.cli("list")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout, "")
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertTrue(result.stderr.startswith("exceptions: "), result.stderr)

    def test_init_and_status_boundaries(self):
        self.assertIn("Run init first", self.failure("record", "EX-1", data=APPROVAL))
        self.assertFalse(self.register.exists())
        self.success("init")
        self.assertEqual(stat.S_IMODE(self.register.parent.stat().st_mode), 0o700)
        self.assertEqual(stat.S_IMODE(self.register.stat().st_mode), 0o600)
        self.assertEqual(self.success("list"), [])
        self.success("record", "EX-1", data=APPROVAL)
        self.success("init")
        for at, expected in (
            ("2026-01-01T13:59:59Z", "scheduled"),
            ("2026-01-01T14:00:00Z", "within-window"),
            ("2026-01-31T23:59:59Z", "within-window"),
            ("2026-02-01T00:00:00Z", "expired"),
        ):
            with self.subTest(at=at):
                item = self.success("show", "EX-1", "--at", at)
                self.assertEqual(item["status"], expected)
                self.assertEqual(item["approval_ref"], APPROVAL["approval_ref"])
                self.assertEqual(self.success("list", "--at", at)[0]["status"], expected)

    def test_revocation_preserves_evidence_and_supports_retry(self):
        self.success("init")
        self.success("record", "EX-1", data=APPROVAL)
        self.success("revoke", "EX-1", data=NOTICE)
        after_revocation = self.register.read_bytes()
        self.success("record", "EX-1", data=APPROVAL)
        self.success("revoke", "EX-1", data=NOTICE)
        self.assertEqual(self.success("show", "EX-1", "--at", "2026-01-14T23:59:59Z")["status"],
                         "within-window")
        revoked = self.success("show", "EX-1", "--at", NOTICE["effective_at"])
        self.assertEqual(revoked["status"], "revoked")
        self.assertEqual(revoked["revocation"]["notice_ref"], NOTICE["notice_ref"])
        self.failure("record", "EX-1", data={**APPROVAL, "scope": "Changed details"})
        self.failure("revoke", "EX-1", data={**NOTICE, "notice_ref": "different-record"})
        self.failure("revoke", "missing", data=NOTICE)
        self.assertEqual(self.register.read_bytes(), after_revocation)

    def test_invalid_input_and_corrupt_store_are_rejected(self):
        self.success("init")
        before = self.register.read_bytes()
        for invalid in (
            {**APPROVAL, "ends_at": APPROVAL["starts_at"]},
            {**APPROVAL, "starts_at": "2026-01-01T09:00:00"},
            {**APPROVAL, "starts_at": "2026-01-01T09:00:00+00:99"},
            {**APPROVAL, "approval_ref": " "},
            {**APPROVAL, "approved": True},
        ):
            with self.subTest(invalid=invalid):
                self.failure("record", "EX-1", data=invalid)
        self.failure("record", "../EX-1", data=APPROVAL)
        self.assertEqual(self.register.read_bytes(), before)
        self.register.write_text('{"EX-1": {}, "EX-1": {}}', encoding="utf-8")
        self.assertIn("duplicate JSON field", self.failure("init"))

    def test_repository_symlink_and_shared_permissions_are_rejected(self):
        self.success("init")
        self.register.chmod(0o644)
        self.assertIn("permissions", self.failure("list"))
        self.register.unlink()
        outside = self.root / "unrelated.json"
        outside.write_text("keep me", encoding="utf-8")
        outside.chmod(0o600)
        self.register.symlink_to(outside)
        self.failure("init")
        self.assertEqual(outside.read_text(encoding="utf-8"), "keep me")

        repository = self.root / "worktree"
        repository.mkdir()
        (repository / ".git").write_text("gitdir: /example", encoding="utf-8")
        original = self.register
        self.register = repository / "private" / "register.json"
        self.assertIn("outside Git worktrees", self.failure("init"))
        self.assertFalse(self.register.parent.exists())
        self.register = original

    def test_concurrent_records_keep_every_decision(self):
        self.success("init")
        keys = ["EX-1", "EX-2", "EX-3", "EX-4"]
        with ThreadPoolExecutor(max_workers=len(keys)) as pool:
            results = list(pool.map(lambda key: self.cli("record", key, data=APPROVAL), keys))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual([entry["id"] for entry in self.success("list")], keys)
