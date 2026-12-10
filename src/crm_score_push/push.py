"""Map synthetic scores to CRM payloads and push a batch."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Any
from uuid import uuid4

from crm_score_push.contract import (
    CONTRACT_VERSION,
    outreach_priority,
    risk_band,
    task_priority,
    validate_contact_payload,
)
from crm_score_push.crm import SyntheticCRM
from crm_score_push.generate import MODEL_VERSION, StudentScore, generate_scores


@dataclass
class PushResult:
    batch_id: str
    contract_version: str
    n_scores: int
    n_contacts_created: int = 0
    n_contacts_updated: int = 0
    n_tasks_created: int = 0
    n_rejected: int = 0
    rejections: list[dict[str, Any]] = field(default_factory=list)
    records: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "batch_id": self.batch_id,
            "contract_version": self.contract_version,
            "n_scores": self.n_scores,
            "n_contacts_created": self.n_contacts_created,
            "n_contacts_updated": self.n_contacts_updated,
            "n_tasks_created": self.n_tasks_created,
            "n_rejected": self.n_rejected,
            "rejections": self.rejections,
            "records": self.records,
            "synthetic": True,
        }


def score_to_contact_payload(score: StudentScore, batch_id: str) -> dict[str, Any]:
    band = risk_band(score.risk_score)
    return {
        "External_Student_ID__c": score.external_student_id,
        "Churn_Risk_Score__c": score.risk_score,
        "Risk_Band__c": band,
        "Outreach_Priority__c": outreach_priority(score.risk_score),
        "Model_Version__c": MODEL_VERSION,
        "Scored_At__c": score.scored_at,
        "Top_Driver__c": score.top_driver,
        "Batch_ID__c": batch_id,
    }


def score_to_task_payload(score: StudentScore, contact_id: str, batch_id: str) -> dict[str, Any]:
    band = risk_band(score.risk_score)
    return {
        "Subject": f"Outreach: {band} churn risk ({score.external_student_id})",
        "Status": "Not Started",
        "Priority": task_priority(band),
        "ActivityDate": date.today().isoformat(),
        "WhoId": contact_id,
        "Description": (
            f"Synthetic score {score.risk_score:.3f}. Top driver: {score.top_driver}. "
            f"Days since login: {score.days_since_login}. "
            f"Incomplete assignments: {score.incomplete_assignments}."
        ),
        "Batch_ID__c": batch_id,
    }


def push_batch(
    crm: SyntheticCRM,
    scores: list[StudentScore] | None = None,
    *,
    batch_id: str | None = None,
    create_tasks_for_bands: tuple[str, ...] = ("High", "Medium"),
) -> PushResult:
    """Validate and upsert contacts; create outreach tasks for selected bands."""
    scores = scores if scores is not None else generate_scores()
    bid = batch_id or f"batch-{uuid4().hex[:10]}"
    result = PushResult(batch_id=bid, contract_version=CONTRACT_VERSION, n_scores=len(scores))

    for score in scores:
        payload = score_to_contact_payload(score, bid)
        errors = validate_contact_payload(payload)
        if errors:
            result.n_rejected += 1
            result.rejections.append(
                {"external_student_id": score.external_student_id, "errors": errors}
            )
            continue
        upsert = crm.upsert_contact(payload)
        if upsert["created"]:
            result.n_contacts_created += 1
        else:
            result.n_contacts_updated += 1

        band = payload["Risk_Band__c"]
        task_id = None
        if band in create_tasks_for_bands:
            task = crm.create_task(score_to_task_payload(score, upsert["id"], bid))
            result.n_tasks_created += 1
            task_id = task["id"]

        result.records.append(
            {
                "external_student_id": score.external_student_id,
                "contact_id": upsert["id"],
                "created": upsert["created"],
                "risk_score": score.risk_score,
                "risk_band": band,
                "outreach_priority": payload["Outreach_Priority__c"],
                "top_driver": score.top_driver,
                "task_id": task_id,
                "scored_at": score.scored_at,
            }
        )
    return result
