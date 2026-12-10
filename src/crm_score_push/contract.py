"""Data contract for score-to-CRM payloads (synthetic Salesforce-style objects)."""

from __future__ import annotations

from typing import Any

# Versioned field map: model output -> CRM Contact custom fields + Task.
CONTRACT_VERSION = "1.2.0"

CONTACT_FIELDS = {
    "External_Student_ID__c": {"type": "string", "required": True, "pii": False},
    "Churn_Risk_Score__c": {"type": "number", "required": True, "min": 0.0, "max": 1.0},
    "Risk_Band__c": {"type": "picklist", "required": True, "values": ["Low", "Medium", "High"]},
    "Outreach_Priority__c": {"type": "integer", "required": True, "min": 1, "max": 5},
    "Model_Version__c": {"type": "string", "required": True},
    "Scored_At__c": {"type": "datetime", "required": True},
    "Top_Driver__c": {"type": "string", "required": True, "pii": False},
    "Batch_ID__c": {"type": "string", "required": True},
}

TASK_FIELDS = {
    "Subject": {"type": "string", "required": True},
    "Status": {"type": "picklist", "required": True, "values": ["Not Started", "In Progress", "Completed"]},
    "Priority": {"type": "picklist", "required": True, "values": ["Low", "Normal", "High"]},
    "ActivityDate": {"type": "date", "required": True},
    "WhoId": {"type": "reference", "required": True, "ref": "Contact"},
    "Description": {"type": "string", "required": False},
}

# Fields that must never leave the scoring service.
FORBIDDEN_TO_CRM = (
    "email",
    "phone",
    "full_name",
    "ssn",
    "date_of_birth",
    "raw_sis_row",
)


def risk_band(score: float) -> str:
    if score >= 0.70:
        return "High"
    if score >= 0.40:
        return "Medium"
    return "Low"


def outreach_priority(score: float) -> int:
    """Map score to a 1-5 priority (1 = contact first)."""
    if score >= 0.85:
        return 1
    if score >= 0.70:
        return 2
    if score >= 0.55:
        return 3
    if score >= 0.40:
        return 4
    return 5


def task_priority(band: str) -> str:
    return {"High": "High", "Medium": "Normal", "Low": "Low"}[band]


def validate_contact_payload(payload: dict[str, Any]) -> list[str]:
    """Return a list of validation errors (empty if valid)."""
    errors: list[str] = []
    for field, spec in CONTACT_FIELDS.items():
        if spec.get("required") and field not in payload:
            errors.append(f"missing required field: {field}")
            continue
        if field not in payload:
            continue
        value = payload[field]
        if spec["type"] == "number":
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append(f"{field} must be a number")
            else:
                if "min" in spec and value < spec["min"]:
                    errors.append(f"{field} below min {spec['min']}")
                if "max" in spec and value > spec["max"]:
                    errors.append(f"{field} above max {spec['max']}")
        elif spec["type"] == "integer":
            if not isinstance(value, int) or isinstance(value, bool):
                errors.append(f"{field} must be an integer")
            else:
                if "min" in spec and value < spec["min"]:
                    errors.append(f"{field} below min {spec['min']}")
                if "max" in spec and value > spec["max"]:
                    errors.append(f"{field} above max {spec['max']}")
        elif spec["type"] == "picklist":
            if value not in spec["values"]:
                errors.append(f"{field} must be one of {spec['values']}")
        elif spec["type"] in {"string", "datetime", "date"}:
            if not isinstance(value, str) or not value:
                errors.append(f"{field} must be a non-empty string")
    for banned in FORBIDDEN_TO_CRM:
        if banned in payload:
            errors.append(f"forbidden PII field present: {banned}")
    return errors


def contract_document() -> dict[str, Any]:
    return {
        "contract_version": CONTRACT_VERSION,
        "object": "Contact",
        "upsert_key": "External_Student_ID__c",
        "contact_fields": CONTACT_FIELDS,
        "task_fields": TASK_FIELDS,
        "forbidden_to_crm": list(FORBIDDEN_TO_CRM),
        "notes": (
            "Scores only. Identity joins happen inside the CRM on External_Student_ID__c. "
            "No email, phone, or name leaves the scoring service."
        ),
    }
