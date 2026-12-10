from pathlib import Path

from crm_score_push.crm import SyntheticCRM
from crm_score_push.generate import generate_scores
from crm_score_push.handoff import render_runbook
from crm_score_push.push import push_batch, score_to_contact_payload


def test_upsert_is_idempotent_on_external_id(tmp_path: Path):
    crm = SyntheticCRM(path=tmp_path / "crm.json")
    scores = generate_scores(n=5, seed=3)
    first = push_batch(crm, scores, batch_id="batch-a")
    second = push_batch(crm, scores, batch_id="batch-b")
    assert first.n_contacts_created == 5
    assert second.n_contacts_created == 0
    assert second.n_contacts_updated == 5
    assert crm.snapshot()["n_contacts"] == 5


def test_tasks_only_for_medium_high():
    crm = SyntheticCRM()
    scores = generate_scores(n=48, seed=42)
    result = push_batch(crm, scores, batch_id="batch-tasks")
    expected = sum(1 for r in result.records if r["risk_band"] in {"Medium", "High"})
    assert result.n_tasks_created == expected
    assert result.n_rejected == 0


def test_persisted_store_roundtrip(tmp_path: Path):
    path = tmp_path / "store.json"
    crm = SyntheticCRM(path=path)
    push_batch(crm, generate_scores(n=3, seed=9), batch_id="batch-persist")
    loaded = SyntheticCRM.load(path)
    assert loaded.snapshot()["n_contacts"] == 3
    assert loaded.snapshot()["n_events"] >= 3


def test_payload_has_no_pii_keys():
    score = generate_scores(n=1, seed=1)[0]
    payload = score_to_contact_payload(score, "batch-x")
    for banned in ("email", "phone", "full_name"):
        assert banned not in payload


def test_runbook_mentions_batch_and_synthetic():
    crm = SyntheticCRM()
    result = push_batch(crm, generate_scores(n=8, seed=2), batch_id="batch-rb")
    text = render_runbook(result, crm.snapshot())
    assert "batch-rb" in text
    assert "Synthetic" in text
    assert "Handoff checklist" in text
