# crm-score-push

**FDE case study: discovery → CRM integration → rollout / handoff for student risk scores.**

**[Live demo: https://crm-score-push.vercel.app](https://crm-score-push.vercel.app)** (synthetic data, generated from this repo's committed outputs)

[![Live demo page: top of the page, desktop](docs/demo-screenshot.png)](https://crm-score-push.vercel.app)

![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![CI](https://github.com/cdtalley/crm-score-push/actions/workflows/ci.yml/badge.svg)](https://github.com/cdtalley/crm-score-push/actions/workflows/ci.yml)

> **Synthetic data.** Harborview Online is fictional. Every cohort count, CRM write, and task
> total in this repo comes from the seeded generator. They are not Collegis Education results.

![Demo batch results on synthetic students: 48 scored, 48 CRM contacts upserted, 33 outreach tasks opened, 0 contract rejections (synthetic data)](docs/demo_results.png)

## In plain language

A university can have a model that says which students might drop out, but advisors keep working from static lists unless those scores reach the system they use every day. This project shows the full hand-off: agree on what is needed, check each score before it is accepted, write it into a stand-in for the CRM, and open follow-up tasks for medium- and high-risk students. In the synthetic demo, 48 students were scored, 48 contact records were written, 33 follow-up tasks were opened and no rows were rejected. A model only pays off when someone acts on its output, and this is the part that makes that happen.

## What this shows

An end-to-end forward-deployed engagement pattern:

1. **Problem**: leadership has a churn dashboard; advisors still work from static lists.
2. **Discovery**: stakeholders, PII boundary, KPIs, scope (`docs/DISCOVERY.md`).
3. **Integration**: validate a score data contract, upsert Contacts in a synthetic
   Salesforce-style CRM, open Tasks for Medium / High bands.
4. **Rollout / handoff**: canary plan, monitoring, runbook, checklist.

**Real experience (CV):** for **Collegis Education**, Drake Talley built student-outreach
and churn pipelines on CRM, Google Analytics, and SIS data after an inherited "not enough
data" verdict. He removed target leakage, rebuilt prediction-time features with PII
redaction, reached **0.81 test AUC**, shipped Looker Studio outputs for leadership, and
the model output went into Salesforce. This repository is not that engagement. It is the
same handoff pattern on synthetic students and a local CRM stand-in.

## Design decisions

- Every score is checked against the data contract in `contract.py` before `upsert_contact`. Rows that fail validation are counted in `n_rejected` and are not written (`push.py`).
- The CRM is a local stand-in (`crm.py`), not a Salesforce org. Tasks are opened only for the Medium and High bands.

## Architecture

```mermaid
flowchart LR
    A[Seeded student cohort<br/>synthetic] --> B[Score batch]
    B --> C[Data contract check<br/>field map, forbidden PII, version 1.2.0]
    C -->|valid rows| D[Upsert contacts<br/>local CRM stand-in]
    C -->|invalid rows| X[Rejected and counted]
    D --> T[Open tasks<br/>Medium and High bands]
    D --> S[Run summary<br/>docs/demo_summary.json]
    T --> S
```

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

## Limits

- Every student, count and CRM write here is synthetic. Harborview Online is fictional.
- The CRM is a local JSON-backed stand-in. This repo does not call Salesforce or any live CRM API.
- Zero contract rejections means the seeded generator follows the contract. It says nothing about how messy real score files are.
- The score model itself is out of scope: this repo covers discovery, the data contract, the push and the handoff.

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
