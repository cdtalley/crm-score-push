"""Produce the handoff runbook / checklist from a completed push."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from crm_score_push.contract import CONTRACT_VERSION
from crm_score_push.push import PushResult


def render_runbook(result: PushResult, crm_snapshot: dict[str, Any]) -> str:
    bands = {"High": 0, "Medium": 0, "Low": 0}
    for r in result.records:
        bands[r["risk_band"]] = bands.get(r["risk_band"], 0) + 1

    lines = [
        "# Handoff runbook: score-to-CRM push (synthetic demo)",
        "",
        "> **Synthetic data.** Harborview Online is fictional. Counts below come from running",
        "> this repo. They are not Collegis Education results.",
        "",
        "## What was delivered",
        "",
        f"- Contract version: `{CONTRACT_VERSION}`",
        f"- Batch ID: `{result.batch_id}`",
        f"- Scores considered: **{result.n_scores}**",
        f"- Contacts created / updated: **{result.n_contacts_created}** / **{result.n_contacts_updated}**",
        f"- Outreach tasks created: **{result.n_tasks_created}**",
        f"- Rejected rows: **{result.n_rejected}**",
        f"- Risk bands in batch: High {bands.get('High', 0)}, Medium {bands.get('Medium', 0)}, Low {bands.get('Low', 0)}",
        f"- CRM contacts stored: **{crm_snapshot.get('n_contacts', 0)}**",
        "",
        "## How ops runs a daily batch",
        "",
        "```bash",
        "python -m crm_score_push demo --out runs/daily",
        "```",
        "",
        "1. Confirm the scoring job finished and wrote a score file with `model_version` and `scored_at`.",
        "2. Validate every row against the data contract (`External_Student_ID__c` required; no PII fields).",
        "3. Upsert Contacts on `External_Student_ID__c`.",
        "4. Create Tasks only for Medium and High bands (configurable).",
        "5. Publish a push receipt (batch_id, counts, rejections) to the ops channel.",
        "",
        "## Monitoring",
        "",
        "| Signal | Alert when | Owner |",
        "|---|---|---|",
        "| Rejection rate | > 2% of batch | Data eng |",
        "| Task create failures | any | Integration owner |",
        "| Score freshness | `Scored_At__c` older than 36h | Advising ops |",
        "| High-band volume swing | day-over-day change > 40% | Model owner |",
        "",
        "## Rollback",
        "",
        "1. Disable the scheduled push job.",
        "2. Leave existing Contact score fields as-is; do not mass-clear without advising lead sign-off.",
        "3. Cancel open Tasks with `Batch_ID__c` equal to the bad batch.",
        "4. Re-run the prior known-good batch if advisors need a stable queue.",
        "",
        "## Handoff checklist",
        "",
        "- [ ] Data contract reviewed with CRM admin",
        "- [ ] Sandbox push verified (counts match receipt)",
        "- [ ] Advisor queue layout shows Risk_Band__c and Top_Driver__c",
        "- [ ] Looker / leadership view still available for non-CRM users",
        "- [ ] On-call knows how to disable the job and cancel a bad batch",
        "- [ ] PII boundary confirmed: no email/phone/name in the score payload",
        "- [ ] Runbook stored with the integration repo and linked from the CRM admin wiki",
        "",
    ]
    return "\n".join(lines) + "\n"


def write_runbook(path: Path, result: PushResult, crm_snapshot: dict[str, Any]) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(render_runbook(result, crm_snapshot), encoding="utf-8")
    return path
