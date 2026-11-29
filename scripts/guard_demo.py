#!/usr/bin/env python3
"""AOGF generic guard example: decide BEFORE an agent acts, and BEFORE it says "done".

Two checks, one rule each:
  --action "..."   Allow only actions the work order allows. Everything else is blocked
                   (default deny): prohibited actions, unknown actions, expired or
                   incomplete work orders.
  --claim-done     Allow "done" only with a receipt whose status is success and that
                   matches the current work order. unknown, failure or a stale receipt is blocked.

Every decision is appended as one JSON line to demo-output/guard-log.jsonl.
Standard library only. No network, no subprocess. A teaching example, not a security product.

Exit codes: 0 = ALLOW, 1 = BLOCK.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_demo as demo  # reuse the demo's work-order reader and receipt rules

ALLOW, BLOCK = 0, 1
LOG = Path("demo-output") / "guard-log.jsonl"


def load_order(path, now):
    """Return (order, sha256, problem). problem is None when the work order is usable."""
    p = Path(path)
    if not p.is_file():
        return {}, None, "no work order at %s: nothing is allowed without one" % path
    raw = demo.read_normalized(p)
    sha = hashlib.sha256(raw).hexdigest()
    try:
        order = demo.parse_work_order(raw.decode("utf-8"))
        demo.gate_format(order, now)
    except demo.GateError as e:
        return {}, sha, "work order not usable (%s)" % e.message
    return order, sha, None


def check_action(order, action):
    if action in order["prohibited_actions"]:
        return BLOCK, "prohibited by the work order"
    if action not in order["allowed_actions"]:
        return BLOCK, "not in allowed_actions (default deny)"
    return ALLOW, "listed in allowed_actions"


def check_claim(order, sha, receipt_path):
    p = Path(receipt_path)
    try:
        receipt = json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return BLOCK, "no readable receipt at %s: done needs evidence" % receipt_path
    problems = demo.check_receipt(receipt)
    if problems:
        return BLOCK, "receipt is not consistent: " + "; ".join(problems)
    if receipt["status"] != "success":
        return BLOCK, "receipt status is %s, not success" % receipt["status"]
    if receipt["work_order_id"] != order["id"]:
        return BLOCK, "receipt is for %s, not %s" % (receipt["work_order_id"], order["id"])
    if receipt["work_order_sha256"] != sha:
        return BLOCK, "receipt was made for an older version of the work order"
    return ALLOW, "success receipt %s matches the work order" % receipt["receipt_id"]


def main(argv=None):
    ap = argparse.ArgumentParser(description="AOGF generic guard example (local only).")
    ap.add_argument("--work-order", default="examples/work-order.dry-run.yaml")
    group = ap.add_mutually_exclusive_group(required=True)
    group.add_argument("--action", help="the action the agent is about to take")
    group.add_argument("--claim-done", action="store_true", help="the agent wants to report the work as done")
    ap.add_argument("--receipt", default="examples/receipt.success.json", help="receipt used with --claim-done")
    ap.add_argument("--now", help="fixed UTC time, e.g. 2026-11-29T00:00:00Z")
    args = ap.parse_args(argv)
    os.chdir(demo.ROOT)  # paths are relative to the repository root

    now = demo.parse_time(args.now) if args.now else dt.datetime.now(dt.timezone.utc)
    if now is None:
        ap.error("--now must look like 2026-11-29T00:00:00Z")
    order, sha, problem = load_order(args.work_order, now)
    check = "action" if args.action is not None else "claim-done"
    subject = args.action if args.action is not None else args.receipt
    if problem:
        decision, reason = BLOCK, problem
    elif args.action is not None:
        decision, reason = check_action(order, args.action)
    else:
        decision, reason = check_claim(order, sha, args.receipt)

    word = "ALLOW" if decision == ALLOW else "BLOCK"
    entry = {"time": demo.utc(now), "check": check, "subject": subject, "decision": word,
             "reason": reason, "work_order_id": order.get("id"), "work_order_sha256": sha}
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print("%s %s: %s — %s" % (word, check, subject, reason))
    print("logged to %s" % LOG.as_posix())
    return decision


if __name__ == "__main__":
    sys.exit(main())
