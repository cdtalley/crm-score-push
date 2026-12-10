# Handoff checklist and ops pointers

> **Synthetic data.** Pair this with the generated `HANDOFF_RUNBOOK.md` from a demo run.

## Ownership after handoff

| Area | Owner |
|---|---|
| Scoring job + model version | Model owner |
| CRM fields / layouts / permissions | CRM administrator |
| Scheduled push + receipts | Integration owner |
| Advisor queue process | Advising director |
| Security review of payload | InfoSec |

## Checklist before calling the engagement done

- [ ] Discovery note accepted by sponsor
- [ ] Data contract signed off (version pinned in both repos)
- [ ] Sandbox and production connected apps / credentials documented (real envs; this demo uses a local store)
- [ ] Rollout plan executed through canary exit gate
- [ ] Runbook linked from CRM admin wiki and on-call binder
- [ ] Monitoring alerts wired (rejection rate, freshness, task failures)
- [ ] Rollback drill completed once (cancel tasks by `Batch_ID__c`)
- [ ] PII spot-check: sample payloads contain no email/phone/name
- [ ] Looker leadership path still works without CRM access

## Commands in this repo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m crm_score_push demo --clean --commit-docs
pytest
python3 scripts/build_site.py
```

## What the customer keeps

1. This runbook and checklist
2. The data contract (human + JSON)
3. Push receipt schema (`batch_id`, counts, rejections)
4. The local synthetic CRM pattern as a test double for CI
