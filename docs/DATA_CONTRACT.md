# Data contract: score payload -> CRM

> **Synthetic data.** Field names mimic a Salesforce Contact + Task shape. They are not a
> production Collegis org schema.

**Contract version:** `1.2.0`  
**Upsert key:** `External_Student_ID__c`  
**Objects:** `Contact` (upsert), `Task` (create for Medium/High)

## Contact fields written by the scorer

| Field | Type | Required | Notes |
|---|---|---|---|
| `External_Student_ID__c` | string | yes | Join key; no PII |
| `Churn_Risk_Score__c` | number 0–1 | yes | Model score |
| `Risk_Band__c` | Low / Medium / High | yes | Thresholds: High ≥ 0.70, Medium ≥ 0.40 |
| `Outreach_Priority__c` | int 1–5 | yes | 1 = contact first |
| `Model_Version__c` | string | yes | e.g. `synthetic-churn-v1.2` |
| `Scored_At__c` | datetime (ISO-8601 Z) | yes | Score freshness |
| `Top_Driver__c` | string | yes | Single short driver code |
| `Batch_ID__c` | string | yes | Idempotency / rollback handle |

## Task fields (Medium and High only)

| Field | Type | Notes |
|---|---|---|
| `Subject` | string | Includes band + external ID |
| `Status` | picklist | Starts as `Not Started` |
| `Priority` | Low / Normal / High | Mapped from band |
| `ActivityDate` | date | Push day |
| `WhoId` | reference | Contact Id from upsert |
| `Description` | string | Score, driver, sparse non-PII context |
| `Batch_ID__c` | string | Same as Contact batch |

## Forbidden in the score payload

`email`, `phone`, `full_name`, `ssn`, `date_of_birth`, `raw_sis_row`

Identity resolution happens inside the CRM after upsert on the external ID.

## Compatibility rules

1. Additive fields require a contract minor bump and a CRM admin change set first.
2. Renames / removals are major bumps; dual-write for one release.
3. Reject the row (do not partial-write) if required fields fail validation.
4. Re-pushing the same `External_Student_ID__c` updates Contact fields; Tasks are only created
   when the band is Medium or High for that batch (demo default).

Machine-readable copy: `docs/data_contract.json` (written by `python -m crm_score_push demo --commit-docs`).
