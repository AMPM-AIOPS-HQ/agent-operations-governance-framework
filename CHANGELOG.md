# Changelog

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
