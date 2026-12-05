"""Smoke test: the closed-loop engine's selftest must pass.

The selftest runs on stubs (zero API calls, zero keys) and doubles as
the scorer's counter-example check: good stubs score 1, bad stubs
score 0, the POLICY stub group must aggregate to 1.0 on every
indicator and the CONTROL stub group to 0.0.
"""
import subprocess
import sys
from pathlib import Path

ENGINE = Path(__file__).resolve().parent.parent / "engine" / "langgraph_lab_exp.py"


def test_selftest_passes():
    result = subprocess.run(
        [sys.executable, str(ENGINE), "--selftest"],
        capture_output=True,
        text=True,
        timeout=300,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "SELFTEST=1" in result.stdout, result.stdout
    assert "SELFTEST_FMT_VARIANTS=1" in result.stdout, result.stdout
