# Changelog

## v2.0

Adds the closed-loop engine: the runnable measurement layer. No v0.3 content was removed. This release is numbered v2.0.

- Engine: `engine/langgraph_lab_exp.py` runs a minimal `ticket -> work -> verify -> receipt` loop on LangGraph with two groups - policy-injected (POLICY) and no-policy (CONTROL) - and scores four indicators: report format, policy fingerprint, real-clause citation and evidence. `--selftest` runs on stubs: zero API calls, zero keys, and doubles as the scorer's counter-example check (good stubs score 1, bad stubs score 0).
- Policy-agnostic: point `AOGF_POLICY_FILE` at your own policy file. A `#policy-clauses:` line declares the real clause ids so the scorer can tell real citations from hallucinated ones; `{sha}` in the text is replaced by the file's own fingerprint. The bundled `policy.sample.md` is a placeholder, not the authors' policy.
- Measured results: the authors' 2x2 runs on two free-tier models (OpenRouter `baidu/ernie-5.5-flash-preview:free`, Google `gemini-flash-latest`) are published in `results/` - every indicator scored 100% for the policy group and 0% for the control group on both models. Raw per-node model outputs and the internal policy are withheld.
- Honest limitations recorded with the data: small samples (2 runs per group per model), free-tier rate limits, and a shared observation - both groups invented dates, so a closed loop must inject dates from the system, not the model.
- Docs: `docs/closed-loop-engine.md` (English and Traditional Chinese) explains the loop, the scorers, the quickstart and the results.
- Licensing: `LICENSE-CODE.md` now names the closed-loop engine in `engine/` in its Apache-2.0 scope; `LICENSE-DOCS.md` adds a code-license section and an explicit not-in-this-repository list (the authors' complete rule text, production defenses, internal policies, operational receipts and brand assets); `engine/policy.sample.md` states it is a minimal test policy simplified from parts of the authors' governance principles, not the complete official policy.
- Disclaimers: the docs state that a real (non-`selftest`) run sends policy and task texts to the configured model provider, and that the minimal engine is a demonstration - not a production safety certification and not a guarantee of effect.


## v0.3

Adds a runnable layer. No v0.2 content was removed; the README "not included" rows and the code-license lines were reworded because the repository now contains code.

- Dry-run demo: `scripts/validate_demo.py` runs a work order through four gates (format, scope, status, evidence) and writes a `success`, `failure` or `unknown` receipt; example work order, three example receipts and tests. Standard library only, no network.
- Guard example: `scripts/guard_demo.py` checks before an action (default deny) and before a "done" claim (needs a success receipt for the current work order), and logs every decision.
- Ground rules the demo enforces: do not report what did not happen, keep the evidence, no evidence means `unknown`, a failure keeps its original error, the agent's own word is not evidence.
- README quick start: four lines with the expected result. New documents: `docs/minimal-demo.md` and `docs/guard-demo.md`, in English and Traditional Chinese.
- Independent AI-agent test record: [`docs/test-report-v0.3.md`](docs/test-report-v0.3.md), limited to the public dry-run demo and explicitly not a certification.

## v0.2

Additions drawn from operating the framework. No v0.1 content was removed; three sentences were reworded where they conflicted with the additions (the policy-version clause in the lifecycle, the acceptance step, and the "not included" row in the README).

- Lifecycle: scope triage; automations follow the same lifecycle under pre-approved task lists; no orphan work orders; cancellation leaves a record; policy updates and work in progress.
- Lifecycle: the complete flow at a glance — one track for people and AI agents, one for automations, one for exceptions.
- Quality gates: the three review seats are automated procedures, and both plan review and result verification rely on counter-examples.
- Quality gates: three review seats; gates must be reliable too; using an AI model as a reviewer; format checks versus fact checks.
- Receipts: every run leaves a receipt; the journey record; incident notes and repeat prevention.
- Architecture: the control plane is human-change-only.
- New: usage guide and case study, in English and Traditional Chinese.
- Templates: new blank fields for deadline, current owner, task-list reference, policy annotations and cancellation (work order); journey and incident notes (receipt).

## v0.1

Initial release: governance whitepaper and blank framework.
