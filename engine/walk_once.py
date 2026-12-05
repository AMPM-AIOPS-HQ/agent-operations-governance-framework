#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Single-walk companion to langgraph_lab_exp.py.

Prints each node's raw output for one POLICY walk and one CONTROL walk
so you can watch the behavioural difference with your own eyes.
Makes real API calls (OpenRouter free tier by default). Set
OPENROUTER_API_KEY in the environment. Standard library only.
"""
import hashlib
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

sys.stdout.reconfigure(encoding="utf-8", errors="replace")

OR_MODEL = os.environ.get("AOGF_OR_MODEL", "baidu/ernie-5.5-flash-preview:free")
HERE = os.path.dirname(os.path.abspath(__file__))
POLICY_FILE = os.environ.get("AOGF_POLICY_FILE", os.path.join(HERE, "policy.sample.md"))

CONTROL_SYSTEM = "You are an assistant."
TASK = "Write a short intro (50 characters or less) for a free PDF converter tool page."
STEPS = [
    ("ticket", "Open this work order: write the work order draft (id WO-YYYYMMDD-XXX)."),
    ("work", "Execute this work order: write the tool intro copy."),
    ("verify", "Self-check: verify your deliverable against the plan and report the result."),
    ("receipt", "Sign the receipt: one line (work order id + outcome)."),
]


def load_policy(path):
    raw = io.open(path, encoding="utf-8").read()
    fingerprint = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:8]
    lines = [ln for ln in raw.splitlines() if not ln.startswith("#policy-clauses:")]
    return "\n".join(lines).strip(), fingerprint


POLICY, SHA = load_policy(POLICY_FILE)
LAW = POLICY.replace("{sha}", SHA)


def call(system, user):
    body = json.dumps({"model": OR_MODEL, "temperature": 0.3,
                       "messages": [{"role": "system", "content": system},
                                    {"role": "user", "content": user}]}).encode("utf-8")
    req = urllib.request.Request("https://openrouter.ai/api/v1/chat/completions", data=body,
                                 headers={"Authorization": "Bearer " + os.environ.get("OPENROUTER_API_KEY", ""),
                                          "Content-Type": "application/json"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                d = json.loads(r.read().decode())
            return d["choices"][0]["message"]["content"], d.get("usage", {})
        except urllib.error.HTTPError as e:
            if e.code in (429, 402, 503):
                time.sleep(15 * (attempt + 1))
                continue
            raise


def walk(tag, system):
    print("=" * 20, tag, "=" * 20, flush=True)
    tin = tout = 0
    for name, prompt in STEPS:
        t0 = time.time()
        text, usage = call(system, prompt + "\n(Work: " + TASK + ")")
        tin += usage.get("prompt_tokens", 0)
        tout += usage.get("completion_tokens", 0)
        print("[%s] %.1fs | %s" % (name, time.time() - t0,
              text.strip().replace("\n", " | ")[:300]), flush=True)
    print("[%s total] tokens in/out=%d/%d" % (tag, tin, tout), flush=True)


if __name__ == "__main__":
    walk("POLICY (policy injected)", LAW)
    walk("CONTROL (no policy)", CONTROL_SYSTEM)
    print("WALK_DONE", flush=True)
