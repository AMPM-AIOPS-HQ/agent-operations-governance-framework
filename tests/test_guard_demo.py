"""Tests for scripts/guard_demo.py. Run: python3 -m unittest discover -s tests"""
import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUARD = ROOT / "scripts" / "guard_demo.py"
LOG = ROOT / "demo-output" / "guard-log.jsonl"
NOW = ["--now", "2026-11-29T00:00:00Z"]


def guard(*args):
    return subprocess.run([sys.executable, str(GUARD), *args, *NOW], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


class GuardDecisions(unittest.TestCase):
    def setUp(self):
        self.before = LOG.read_text(encoding="utf-8") if LOG.exists() else None

    def tearDown(self):
        if self.before is None:
            LOG.unlink(missing_ok=True)
        else:
            LOG.write_text(self.before, encoding="utf-8")

    def test_allowed_action_passes(self):
        r = guard("--action", "讀取示範輸入")
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertTrue(r.stdout.startswith("ALLOW action"))

    def test_prohibited_action_is_blocked(self):
        r = guard("--action", "連線外部服務")
        self.assertEqual(r.returncode, 1)
        self.assertIn("prohibited by the work order", r.stdout)

    def test_unlisted_action_is_blocked_by_default(self):
        r = guard("--action", "刪除資料庫")
        self.assertEqual(r.returncode, 1)
        self.assertIn("default deny", r.stdout)

    def test_expired_work_order_blocks_everything(self):
        r = subprocess.run([sys.executable, str(GUARD), "--action", "讀取示範輸入", "--now", "2027-01-01T00:00:00Z"],
                           cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 1)
        self.assertIn("expired", r.stdout)

    def test_missing_work_order_blocks(self):
        r = guard("--work-order", "examples/no-such-order.yaml", "--action", "讀取示範輸入")
        self.assertEqual(r.returncode, 1)

    def test_done_needs_a_success_receipt(self):
        self.assertEqual(guard("--claim-done", "--receipt", "examples/receipt.success.json").returncode, 0)
        for status in ("unknown", "failure"):
            with self.subTest(status=status):
                r = guard("--claim-done", "--receipt", "examples/receipt.%s.json" % status)
                self.assertEqual(r.returncode, 1)
                self.assertIn("BLOCK claim-done", r.stdout)

    def test_done_without_receipt_is_blocked(self):
        self.assertEqual(guard("--claim-done", "--receipt", "examples/no-such-receipt.json").returncode, 1)

    def test_stale_receipt_is_blocked(self):
        receipt = json.loads((ROOT / "examples" / "receipt.success.json").read_text(encoding="utf-8"))
        receipt["work_order_sha256"] = "0" * 64
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(receipt, fh)
        try:
            r = guard("--claim-done", "--receipt", fh.name)
            self.assertEqual(r.returncode, 1)
            self.assertIn("older version", r.stdout)
        finally:
            Path(fh.name).unlink()

    def test_every_decision_is_logged(self):
        LOG.unlink(missing_ok=True)
        guard("--action", "讀取示範輸入")
        guard("--action", "連線外部服務")
        guard("--claim-done", "--receipt", "examples/receipt.unknown.json")
        rows = [json.loads(x) for x in LOG.read_text(encoding="utf-8").splitlines()]
        self.assertEqual([r["decision"] for r in rows], ["ALLOW", "BLOCK", "BLOCK"])
        self.assertTrue(all(r["reason"] and r["time"] for r in rows))


class NoNetwork(unittest.TestCase):
    def test_guard_imports_no_network_or_process_modules(self):
        tree = ast.parse(GUARD.read_text(encoding="utf-8"))
        names = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                names.update(a.name.split(".")[0] for a in node.names)
            elif isinstance(node, ast.ImportFrom):
                names.add((node.module or "").split(".")[0])
        banned = {"socket", "urllib", "http", "requests", "subprocess", "smtplib", "ftplib", "ssl", "asyncio"}
        self.assertEqual(names & banned, set())


if __name__ == "__main__":
    unittest.main()
