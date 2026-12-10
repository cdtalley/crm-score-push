from crm_score_push.contract import (
    FORBIDDEN_TO_CRM,
    contract_document,
    outreach_priority,
    risk_band,
    validate_contact_payload,
)


def test_risk_band_thresholds():
    assert risk_band(0.70) == "High"
    assert risk_band(0.69) == "Medium"
    assert risk_band(0.40) == "Medium"
    assert risk_band(0.39) == "Low"


def test_outreach_priority_ordering():
    assert outreach_priority(0.90) < outreach_priority(0.50) < outreach_priority(0.10)


def test_validate_rejects_pii():
    payload = {
        "External_Student_ID__c": "HVU-1",
        "Churn_Risk_Score__c": 0.8,
        "Risk_Band__c": "High",
        "Outreach_Priority__c": 1,
        "Model_Version__c": "v",
        "Scored_At__c": "2026-03-12T00:00:00Z",
        "Top_Driver__c": "login_decay",
        "Batch_ID__c": "b1",
        "email": "hidden@example.com",
    }
    errors = validate_contact_payload(payload)
    assert any("email" in e for e in errors)


def test_validate_happy_path():
    payload = {
        "External_Student_ID__c": "HVU-1",
        "Churn_Risk_Score__c": 0.8,
        "Risk_Band__c": "High",
        "Outreach_Priority__c": 1,
        "Model_Version__c": "v",
        "Scored_At__c": "2026-03-12T00:00:00Z",
        "Top_Driver__c": "login_decay",
        "Batch_ID__c": "b1",
    }
    assert validate_contact_payload(payload) == []


def test_contract_document_lists_forbidden():
    doc = contract_document()
    for field in FORBIDDEN_TO_CRM:
        assert field in doc["forbidden_to_crm"]
