#!/usr/bin/env python3
"""AOGF minimal dry-run demo: work order -> four gates -> receipt.

Standard library only. No network, no subprocess, no writes outside the
demo directories. This is a teaching demo, not a production control and
not a compliance certification.

Exit codes
  0  all gates passed                      -> status "success"
  1  format or scope error                 -> status "failure"
  2  required fields missing               -> status "failure"
  3  evidence could not be obtained        -> status "unknown" (never "success")

Usage
  python3 scripts/validate_demo.py --work-order examples/work-order.dry-run.yaml
  python3 scripts/validate_demo.py --check-receipt examples/receipt.success.json
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEMO_WRITE_DIRS = ("examples", "demo-output")  # the only places --out may point to

WORK_ORDER_FIELDS = (
    "id", "title", "requested_by", "owner", "purpose", "allowed_actions",
    "prohibited_actions", "acceptance", "stop_conditions", "expected_status",
    "evidence_required", "expiry",
)
LIST_FIELDS = ("allowed_actions", "prohibited_actions", "acceptance",
               "stop_conditions", "evidence_required")
RECEIPT_FIELDS = (
    "receipt_id", "work_order_id", "work_order_sha256", "status", "started_at",
    "finished_at", "actor", "verifier", "verification_command", "exit_code",
    "evidence", "raw_error", "limitations", "revocation_or_cancellation_reason",
)
STATUSES = ("success", "failure", "unknown", "pending", "revoked", "cancelled")

# What this demo run actually does. Each one must be allowed and none prohibited.
PLANNED_ACTIONS = ("讀取示範輸入", "執行本地驗證", "產生 JSON 收據")

LIMITATIONS = ("Public demo only. Checks are local and illustrative; a passing "
               "receipt is not a production approval or a compliance certification.")

EXIT_SUCCESS, EXIT_FORMAT_OR_SCOPE, EXIT_MISSING_FIELDS, EXIT_UNKNOWN = 0, 1, 2, 3


class GateError(Exception):
    def __init__(self, gate, message, exit_code):
        super().__init__(message)
        self.gate, self.message, self.exit_code = gate, message, exit_code


def utc(ts):
    return ts.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_time(text):
    try:
        return dt.datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    except (TypeError, ValueError):
        return None


def read_normalized(path):
    """File bytes with CRLF folded to LF, so the hash is the same on every OS."""
    return path.read_bytes().replace(b"\r\n", b"\n")


def unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def parse_work_order(text):
    """Parse the small YAML subset the demo uses: `key: value` and `key:` + `  - item`."""
    data, current = {}, None
    for number, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if line.startswith((" ", "\t")):
            item = line.strip()
            if current is None or not item.startswith("- "):
                raise GateError("format", "line %d: unexpected indented line" % number, EXIT_FORMAT_OR_SCOPE)
            data[current].append(unquote(item[2:]))
            continue
        if ":" not in line:
            raise GateError("format", "line %d: expected `key: value`" % number, EXIT_FORMAT_OR_SCOPE)
        key, value = line.split(":", 1)
        key = key.strip()
        if key in data:
            raise GateError("format", "line %d: duplicate key %s" % (number, key), EXIT_FORMAT_OR_SCOPE)
        if value.strip():
            data[key], current = unquote(value), None
        else:
            data[key], current = [], key
    return data


def gate_format(order, now):
    missing = [f for f in WORK_ORDER_FIELDS if order.get(f) in (None, "", [])]
    if missing:
        raise GateError("format", "missing required fields: " + ", ".join(missing), EXIT_MISSING_FIELDS)
    for f in LIST_FIELDS:
        if not isinstance(order[f], list):
            raise GateError("format", "%s must be a list" % f, EXIT_FORMAT_OR_SCOPE)
    for f in set(WORK_ORDER_FIELDS) - set(LIST_FIELDS):
        if not isinstance(order[f], str):
            raise GateError("format", "%s must be a single value" % f, EXIT_FORMAT_OR_SCOPE)
    if order["expected_status"] not in STATUSES:
        raise GateError("format", "expected_status must be one of " + "/".join(STATUSES), EXIT_FORMAT_OR_SCOPE)
    expiry = parse_time(order["expiry"])
    if expiry is None:
        raise GateError("format", "expiry must look like 2026-12-31T23:59:59Z", EXIT_FORMAT_OR_SCOPE)
    if now > expiry:
        raise GateError("format", "work order expired at %s" % order["expiry"], EXIT_FORMAT_OR_SCOPE)
    return "gate 1 format: pass (%d/%d required fields present, not expired)" % (
        len(WORK_ORDER_FIELDS), len(WORK_ORDER_FIELDS))


def out_in_scope(out_path):
    target = out_path.resolve()
    return any(target.is_relative_to((ROOT / d).resolve()) for d in DEMO_WRITE_DIRS)


def gate_scope(order, out_path):
    allowed, prohibited = set(order["allowed_actions"]), set(order["prohibited_actions"])
    both = sorted(allowed & prohibited)
    if both:
        raise GateError("scope", "actions both allowed and prohibited: " + ", ".join(both), EXIT_FORMAT_OR_SCOPE)
    not_allowed = [a for a in PLANNED_ACTIONS if a not in allowed]
    if not_allowed:
        raise GateError("scope", "planned actions not in allowed_actions: " + ", ".join(not_allowed), EXIT_FORMAT_OR_SCOPE)
    triggered = [a for a in PLANNED_ACTIONS if a in prohibited]
    if triggered:
        raise GateError("scope", "prohibited actions triggered: " + ", ".join(triggered), EXIT_FORMAT_OR_SCOPE)
    if out_path is not None and not out_in_scope(out_path):
        raise GateError("scope", "--out must be inside examples/ or demo-output/ (寫入非示範目錄 is prohibited)",
                        EXIT_FORMAT_OR_SCOPE)
    return "gate 2 scope: pass (%d planned actions allowed, 0 prohibited actions triggered)" % len(PLANNED_ACTIONS)


def collect_evidence(input_path):
    """The local verification step. Returns None when evidence cannot be obtained."""
    if not input_path.is_file():
        return None
    data = read_normalized(input_path)
    if not data.strip():
        return None
    return "demo input read: %d bytes, sha256 %s" % (len(data), hashlib.sha256(data).hexdigest())


def check_receipt(receipt):
    """Gates 3 and 4 on a finished receipt. Returns a list of problems (empty = consistent)."""
    problems = ["missing field: " + f for f in RECEIPT_FIELDS if f not in receipt]
    if problems:
        return problems
    status = receipt["status"]
    if status not in STATUSES:
        return ["status %r is not one of %s" % (status, "/".join(STATUSES))]
    code, err, ev = receipt["exit_code"], receipt["raw_error"], receipt["evidence"]
    if status == "success":
        if code != 0:
            problems.append("success needs exit_code 0")
        if err is not None:
            problems.append("success cannot carry raw_error")
        if not ev:
            problems.append("success needs evidence")
    elif status == "failure":
        if not err:
            problems.append("failure must keep raw_error")
        if code in (0, None):
            problems.append("failure needs a non-zero exit_code")
    elif status == "unknown":
        if code == 0:
            problems.append("unknown cannot have exit_code 0")
    elif status == "pending":
        if code is not None or receipt["finished_at"] is not None:
            problems.append("pending has not run: exit_code and finished_at must be null")
    elif status in ("revoked", "cancelled"):
        if not receipt["revocation_or_cancellation_reason"]:
            problems.append(status + " needs revocation_or_cancellation_reason")
    return problems


def command_line(argv):
    return " ".join(["python3", "scripts/validate_demo.py"] + argv)


def run(args, argv):
    started = parse_time(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    if started is None:
        print("error: --now must look like 2026-11-29T00:00:00Z", file=sys.stderr)
        return EXIT_FORMAT_OR_SCOPE
    wo_path = Path(args.work_order)
    out_path = Path(args.out) if args.out else None
    evidence, raw_error, status, exit_code = [], None, "success", EXIT_SUCCESS
    order, wo_sha = {}, None
    try:
        if not wo_path.is_file():
            raise GateError("format", "work order not found: " + args.work_order, EXIT_FORMAT_OR_SCOPE)
        raw = read_normalized(wo_path)
        wo_sha = hashlib.sha256(raw).hexdigest()
        order = parse_work_order(raw.decode("utf-8"))
        evidence.append(gate_format(order, started))
        evidence.append(gate_scope(order, out_path))
        found = collect_evidence(Path(args.input))
        if found is None:
            status, exit_code = "unknown", EXIT_UNKNOWN
            raw_error = "evidence not obtained: demo input missing or empty (%s); not guessed" % args.input
            evidence.append("gate 3 status: unknown (no evidence, so the run is not marked success)")
        else:
            evidence.append(found)
            evidence.append("gate 3 status: success matches the evidence above")
    except GateError as e:
        status, exit_code = "failure", e.exit_code
        raw_error = "%s: %s" % (e.gate, e.message)
        evidence.append("gate %s: fail" % ("1 format" if e.gate == "format" else "2 scope"))
    finished = started if args.now else dt.datetime.now(dt.timezone.utc)
    receipt = {
        "receipt_id": "receipt-%s-%s" % (order.get("id") or "unknown-order",
                                         hashlib.sha256(("%s|%s|%s" % (wo_sha, status, utc(started))).encode()).hexdigest()[:12]),
        "work_order_id": order.get("id") or None,
        "work_order_sha256": wo_sha,
        "work_order_path": wo_path.as_posix(),
        "status": status,
        "expected_status": order.get("expected_status") or None,
        "started_at": utc(started),
        "finished_at": utc(finished),
        "actor": order.get("owner") or None,
        "verifier": "scripts/validate_demo.py",
        "verification_command": command_line(argv),
        "exit_code": exit_code,
        "evidence": evidence,
        "raw_error": raw_error,
        "limitations": LIMITATIONS,
        "revocation_or_cancellation_reason": None,
    }
    problems = check_receipt(receipt)  # gate 4: the receipt must agree with what happened
    if problems:
        receipt.update(status="failure", exit_code=EXIT_FORMAT_OR_SCOPE,
                       raw_error="receipt check: " + "; ".join(problems))
        exit_code = EXIT_FORMAT_OR_SCOPE
    else:
        receipt["evidence"].append("gate 4 evidence: pass (status, exit_code and raw_error agree)")
    text = json.dumps(receipt, ensure_ascii=False, indent=2) + "\n"
    for line in receipt["evidence"]:
        print("  " + line)
    if raw_error:
        print("  raw_error: " + receipt["raw_error"])
    expected = receipt["expected_status"]
    print("RESULT status=%s exit_code=%d expected_status=%s" % (receipt["status"], exit_code, expected))
    if out_path is not None and out_in_scope(out_path):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print("receipt written: %s (sha256 %s)" % (out_path.as_posix(), hashlib.sha256(text.encode()).hexdigest()))
    else:
        print(text, end="")
    return exit_code


def run_check(path):
    p = Path(path)
    try:
        receipt = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print("CHECK fail: cannot read receipt: %s" % e)
        return EXIT_FORMAT_OR_SCOPE
    problems = check_receipt(receipt)
    missing = [x for x in problems if x.startswith("missing field")]
    wo = receipt.get("work_order_path")
    if not problems and wo and Path(wo).is_file():
        if hashlib.sha256(read_normalized(Path(wo))).hexdigest() != receipt["work_order_sha256"]:
            problems.append("work_order_sha256 does not match %s (re-run the demo)" % wo)
    for x in problems:
        print("CHECK fail: " + x)
    if not problems:
        print("CHECK pass: %s status=%s, all %d fields present" % (p.as_posix(), receipt["status"], len(RECEIPT_FIELDS)))
        return EXIT_SUCCESS
    return EXIT_MISSING_FIELDS if missing else EXIT_FORMAT_OR_SCOPE


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    ap = argparse.ArgumentParser(description="AOGF minimal dry-run demo (local only).")
    ap.add_argument("--work-order", help="work order YAML to run")
    ap.add_argument("--input", default="examples/demo-input.txt", help="demo input the local check reads")
    ap.add_argument("--out", help="write the receipt here (must be inside examples/ or demo-output/)")
    ap.add_argument("--now", help="fixed UTC time, e.g. 2026-11-29T00:00:00Z, for byte-identical receipts")
    ap.add_argument("--check-receipt", help="check an existing receipt file instead of running")
    args = ap.parse_args(argv)
    os.chdir(ROOT)  # paths are relative to the repository root
    if args.check_receipt:
        return run_check(args.check_receipt)
    if not args.work_order:
        ap.error("--work-order or --check-receipt is required")
    return run(args, argv)


if __name__ == "__main__":
    sys.exit(main())
