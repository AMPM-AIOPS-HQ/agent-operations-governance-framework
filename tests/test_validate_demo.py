"""Tests for scripts/validate_demo.py. Run: python3 -m unittest discover -s tests"""
import ast
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "validate_demo.py"
NOW = "2026-11-29T00:00:00Z"
CASES = {
    "success": (["--work-order", "examples/work-order.dry-run.yaml"], 0),
    "failure": (["--work-order", "tests/fixtures/work-order.scope-conflict.yaml"], 1),
    "unknown": (["--work-order", "examples/work-order.dry-run.yaml", "--input", "examples/no-such-input.txt"], 3),
}


def run(*args):
    return subprocess.run([sys.executable, str(SCRIPT), *args], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8")


class DemoCases(unittest.TestCase):
    def test_three_cases_reproduce_committed_receipts(self):
        for status, (args, code) in CASES.items():
            with self.subTest(status=status):
                out = ROOT / "demo-output" / ("test-%s.json" % status)
                r = run(*args, "--now", NOW, "--out", "demo-output/test-%s.json" % status)
                try:
                    self.assertEqual(r.returncode, code, r.stdout + r.stderr)
                    receipt = json.loads(out.read_text(encoding="utf-8"))
                    self.assertEqual(receipt["status"], status)
                    committed = json.loads((ROOT / "examples" / ("receipt.%s.json" % status)).read_text(encoding="utf-8"))
                    receipt.pop("verification_command"); committed.pop("verification_command")
                    self.assertEqual(receipt, committed, "re-run differs from examples/receipt.%s.json" % status)
                finally:
                    out.unlink(missing_ok=True)

    def test_unknown_is_never_success(self):
        r = run(*CASES["unknown"][0])
        self.assertEqual(r.returncode, 3)
        self.assertIn("RESULT status=unknown", r.stdout)
        self.assertNotIn("RESULT status=success", r.stdout)
        self.assertNotIn('"status": "success"', r.stdout)

    def test_failure_keeps_raw_error(self):
        r = run(*CASES["failure"][0])
        self.assertEqual(r.returncode, 1)
        self.assertIn('"raw_error": "scope: actions both allowed and prohibited', r.stdout)

    def test_missing_fields_exit_2(self):
        r = run("--work-order", "tests/fixtures/work-order.missing-field.yaml")
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("missing required fields: owner, stop_conditions", r.stdout)

    def test_expired_work_order_fails(self):
        r = run("--work-order", "examples/work-order.dry-run.yaml", "--now", "2027-01-01T00:00:00Z")
        self.assertEqual(r.returncode, 1)
        self.assertIn("work order expired", r.stdout)

    def test_out_outside_demo_dirs_is_blocked_and_not_written(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "receipt.json"
            r = run("--work-order", "examples/work-order.dry-run.yaml", "--out", str(target))
            self.assertEqual(r.returncode, 1)
            self.assertFalse(target.exists())

    def test_committed_receipts_pass_check(self):
        for status in CASES:
            with self.subTest(status=status):
                r = run("--check-receipt", "examples/receipt.%s.json" % status)
                self.assertEqual(r.returncode, 0, r.stdout)

    def test_check_rejects_success_without_zero_exit(self):
        bad = json.loads((ROOT / "examples" / "receipt.success.json").read_text(encoding="utf-8"))
        bad["exit_code"] = 1
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(bad, fh)
        try:
            r = run("--check-receipt", fh.name)
            self.assertEqual(r.returncode, 1)
            self.assertIn("success needs exit_code 0", r.stdout)
        finally:
            Path(fh.name).unlink()

    def test_check_missing_receipt_field_exit_2(self):
        bad = json.loads((ROOT / "examples" / "receipt.failure.json").read_text(encoding="utf-8"))
        del bad["raw_error"]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as fh:
            json.dump(bad, fh)
        try:
            self.assertEqual(run("--check-receipt", fh.name).returncode, 2)
        finally:
            Path(fh.name).unlink()


class NoNetwork(unittest.TestCase):
    def test_script_imports_no_network_or_process_modules(self):
        tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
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
