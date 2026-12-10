# Rollout plan: score-to-CRM (synthetic Harborview Online)

> **Synthetic plan.** Stages and gates mirror a real FDE rollout. Counts and dates are for the
> demo cohort only.

## Stages

| Stage | Who | What | Exit gate |
|---|---|---|---|
| 0. Contract freeze | CRM admin + model owner | Custom fields + picklists in sandbox | Change set validated |
| 1. Dry run | Integration owner | Push synthetic batch; no advisor visibility | Receipt matches CRM counts; rejection rate 0% |
| 2. Canary | One advising team (fictional: Online BSN) | Medium/High tasks visible | Advisors complete checklist; no PII incidents |
| 3. Expand | Remaining online programs | Same job, wider filter | Queue depth within agreed cap |
| 4. Steady state | Ops | Daily batch + monitoring | On-call owns runbook |

## Canary checklist

- [ ] Sandbox upsert verified for 48 synthetic students
- [ ] Advisor list view shows `Risk_Band__c`, `Churn_Risk_Score__c`, `Top_Driver__c`
- [ ] Task layout includes batch id for support
- [ ] Disable switch documented (stop the scheduled job)
- [ ] Leadership Looker path unchanged (no dependency on CRM for exec reporting)

## Monitoring in week one of canary

| Metric | Expected (synthetic demo) | Action |
|---|---|---|
| Contacts upserted / batch | = scores accepted | Page integration owner if short |
| Tasks created | = Medium + High count | Investigate if zero while High > 0 |
| Rejection rate | 0 on clean generator | Halt expand if > 2% |
| Advisor feedback | Qualitative | Adjust subject lines / priority only after canary |

## Communication

1. Advising director announces canary scope and that Low band will not create tasks.
2. Daily push receipt posted for the canary window.
3. Expand only after canary exit gate, not on a calendar alone.
