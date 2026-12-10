# Week-one discovery note: score-to-CRM outreach

> **Synthetic engagement.** Harborview Online is fictional. This note shows how an FDE writes up
> the first week. Real experience referenced below is limited to what appears in Drake Talley's CV
> (Collegis Education churn / outreach work). No Collegis metrics beyond the CV are invented here.

## 1. The ask, in the customer's words

"We already have a churn model and a leadership dashboard. Advisors still work from static lists
and gut feel. Put the risk score where they already work — in the CRM — and open a task when
someone crosses the medium or high band."

## 2. Real pattern this demo follows

At **Collegis Education**, Drake Talley rebuilt a stalled student outreach and churn prediction
pipeline on CRM, Google Analytics, and SIS data: target leakage removed, prediction-time features
with PII redaction, **0.81 test AUC**, and Looker Studio outputs for leadership. Model output fed
CRM outreach workflows. This repo recreates that **integration pattern** against a synthetic
Salesforce-style CRM with synthetic students only.

## 3. Stakeholders (Harborview Online — fictional)

| Who | Role | What they care about |
|---|---|---|
| VP Student Success | Sponsor | Advisors act earlier; leadership still sees Looker |
| Advising director | Primary user | Queue is trustworthy; no surprise volume spikes |
| CRM administrator | Integration owner | Clean upserts, field governance, no PII leaks |
| SIS / data eng | Source systems | Stable student ID join; no dual writes into SIS |
| Model owner | Scoring service | Contract versioning; score freshness |
| InfoSec | Review | PII stays out of the score payload |

## 4. Current workflow (as described)

1. Nightly model scores land in a warehouse table.
2. Leadership reviews Looker Studio aggregates weekly.
3. Advisors export ad-hoc CSV lists or work from memory.
4. Tasks, if any, are created by hand in the CRM.
5. No closed loop from score -> task -> outcome is measured.

Pain: the model is "done" for leadership but not wired into the daily advising process.

## 5. Data sources and quality issues (synthetic demo)

| Source | Role | Issues called out in discovery | Handling in this demo |
|---|---|---|---|
| SIS export | Student ID spine | Duplicate external IDs, inactive rows | Upsert key + reject on validation failure |
| CRM Contacts | Advisor system of record | Missing External_Student_ID__c on some records | Pre-flight coverage report (checklist item) |
| Scoring service | Risk score + top driver | Score/schema drift across model versions | `Model_Version__c` + contract version |
| GA / LMS proxies | Features only | Never pushed raw into CRM | Features stay upstream; CRM gets score + driver |

## 6. Success KPIs (definitions; Harborview baselines to measure later)

| KPI | Definition |
|---|---|
| Score freshness | Share of Contacts with `Scored_At__c` within 36 hours |
| Queue coverage | Share of Medium/High scores that received a Task |
| Rejection rate | Rows failing the data contract / batch |
| Advisor action rate | Tasks moved from Not Started within 5 business days (*to measure*) |
| Outcome lift | Retention / re-enrollment vs matched control (*to measure*; not claimed here) |

## 7. Risks

- **PII boundary.** Email, phone, and name must not travel with the score payload. Join on
  `External_Student_ID__c` inside the CRM.
- **Automation bias.** A High band is not a mandate to call; advisors keep judgment. Tasks are
  work items, not auto-messages.
- **Volume shock.** A model refresh can flood the queue. Roll out with a canary school/program.
- **Contract drift.** Custom fields change under the CRM admin without notifying the scorer.
- **Synthetic-to-real gap.** This demo's band thresholds are illustrative, not Collegis thresholds.

## 8. Scope

**In scope (pilot):** score batch validation, Contact upsert, Task create for Medium/High, push
receipt, runbook, sandbox replay.

**Out of scope:** replacing Looker, sending student email/SMS from the model, writing back into
SIS, changing the model itself, claiming retention lift without an experiment.

## 9. Open questions for week 2

1. Who owns `External_Student_ID__c` coverage and backfill?
2. Should Low-band scores still upsert (for history) without creating Tasks?
3. What is the max High-band tasks per advisor per day before routing rules kick in?
4. Where does the push receipt live (CRM chatter, Slack, ticket system)?
