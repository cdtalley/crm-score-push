# crm-score-push

**FDE case study: discovery → CRM integration → rollout / handoff for student risk scores.**

**[Live demo: https://crm-score-push.vercel.app](https://crm-score-push.vercel.app)** (synthetic data, generated from this repo's committed outputs)

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

> **Synthetic data.** Harborview Online is fictional. Every cohort count, CRM write, and task
> total in this repo comes from the seeded generator. They are not Collegis Education results.

![Demo batch results on synthetic students: 48 scored, 48 CRM contacts upserted, 33 outreach tasks opened, 0 contract rejections (synthetic data)](docs/demo_results.png)

## What this shows

An end-to-end forward-deployed engagement pattern:

1. **Problem** — leadership has a churn dashboard; advisors still work from static lists.
2. **Discovery** — stakeholders, PII boundary, KPIs, scope (`docs/DISCOVERY.md`).
3. **Integration** — validate a score data contract, upsert Contacts in a synthetic
   Salesforce-style CRM, open Tasks for Medium / High bands.
4. **Rollout / handoff** — canary plan, monitoring, runbook, checklist.

**Real experience (CV only):** at Collegis Education, Drake Talley rebuilt student outreach and
churn pipelines on CRM, Google Analytics, and SIS data after a stalled “not enough data”
verdict: target leakage removed, PII redaction in the feature path, **0.81 test AUC**, Looker
Studio for leadership. Model output fed CRM outreach workflows. This repo demonstrates that
**integration pattern** with synthetic students and a local CRM stand-in.

## Quickstart

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

python -m crm_score_push demo --clean --commit-docs
pytest
python3 scripts/build_site.py
```

Open `site/index.html`. The **Interactive CRM replay** section steps through
`docs/batch_push.json` and writes rows into the on-page CRM table.

No API keys. The CRM persists to JSON under `runs/`.

## Demo batch (seed 42, 48 students)

| | |
|---|---|
| Contacts upserted | 48 |
| Risk bands | High 15, Medium 18, Low 15 |
| Tasks created (Medium + High) | 33 |
| Contract rejections | 0 |
| Contract version | `1.2.0` |

Figures come from `docs/demo_summary.json` after `python -m crm_score_push demo --commit-docs`.

## Repo map

```text
docs/DISCOVERY.md          week-one discovery note
docs/DATA_CONTRACT.md      field map + forbidden PII
docs/ROLLOUT.md            canary stages
docs/HANDOFF.md            ownership + done checklist
docs/batch_push.json       committed batch for the site replay
docs/demo_summary.json     committed summary for the site
src/crm_score_push/        generate → validate → CRM push → runbook
scripts/build_site.py      static site for Vercel
site/                      generated dark-theme demo page
tests/                     pytest
```

## Vercel

`vercel.json` builds with `python3 scripts/build_site.py` and publishes `site/`.

## License

MIT © 2026 Drake Talley.
