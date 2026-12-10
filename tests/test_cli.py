import json
from pathlib import Path

from crm_score_push.cli import main


def test_demo_writes_artifacts(tmp_path: Path):
    out = tmp_path / "run"
    code = main(["demo", "--n", "12", "--seed", "5", "--out", str(out), "--batch-id", "batch-cli"])
    assert code == 0
    assert (out / "push_result.json").exists()
    assert (out / "crm_store.json").exists()
    assert (out / "HANDOFF_RUNBOOK.md").exists()
    summary = json.loads((out / "demo_summary.json").read_text())
    assert summary["synthetic"] is True
    assert summary["push"]["n_scores"] == 12
    assert summary["crm"]["n_contacts"] == 12
    result = json.loads((out / "push_result.json").read_text())
    assert len(result["records"]) == 12
    assert result["batch_id"] == "batch-cli"
