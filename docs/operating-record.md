# Operating record

> Aggregate numbers from running this framework in production, counted 2026-12-06 (Asia/Taipei). The live system issues new receipts every day, so counts move upward over time. Receipt files and the internal policy stay private; the counts and the counting methods are public.

## What runs under this framework

- A main AI-tools site ([ampm-aiops.com](https://ampm-aiops.com)) plus themed subsites (money, travel, buy, pick, and more), built and operated by AI agents under the work-order / quality-gate / receipt process.
- 423 AI tools tracked in the site database (counted 2026-12-06).
- An open dataset: [awesome-ai-tools-pricing](https://github.com/AMPM-AIOPS-HQ/awesome-ai-tools-pricing) - every row carries an official source URL and a last-verified date.
- A public transparency page ([transparency/live](https://ampm-aiops.com/transparency/live/)) and a public daily cycle ledger ([data/loop-status.json](https://ampm-aiops.com/data/loop-status.json)).

## Work receipts (aggregate)

| Type | Count | Note |
|---|---|---|
| Main work orders (`WO-*`) | 1,136 | by month: 2026-08: 11 / 09: 151 / 10: 355 / 11: 536 / 12 (in progress): 83 |
| Sub-work orders (`SUB-WO-*`) | 298 | orders delegated under a main order |
| Backfilled receipts (`BACKFILL_*`) | 219 | receipts re-signed during an archive repair, each referencing its original work order |
| Void-closure records | 59 | a cancelled order keeps a record (see the lifecycle document) |

Every receipt carries a ticket id, the hash of the rule text in force, open and sign-off timestamps, and verification lines. Receipt files stay private; these counts are the public record of them.

## Measured engine results

With the policy injected, all four indicators scored 100% for the policy group and 0% for the control group, on both free-tier models (2 runs per group per model). Scores are in [`results/`](../results/); limitations in [`closed-loop-engine.md`](closed-loop-engine.md). This is a reproducible demonstration, not a statistical study.

## Honest notes

- The production system is mid-migration to a new control framework. The previous schedule keeps running in parallel as a control group and a rollback path; migration steps are receipted like any other work.
- Sample sizes in `results/` are small and labelled as a demonstration.
- The receipt archive is private; the numbers above are counts, not the receipts themselves.

## Verify it yourself (about 3 minutes)

1. Transparency page: https://ampm-aiops.com/transparency/live/
2. Daily cycle ledger: https://ampm-aiops.com/data/loop-status.json
3. Open dataset: https://github.com/AMPM-AIOPS-HQ/awesome-ai-tools-pricing
4. Engine selftest: `python3 engine/langgraph_lab_exp.py --selftest` - ends with `SELFTEST=1`, zero API calls, zero keys
