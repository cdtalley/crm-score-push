"""CLI: generate synthetic scores, push to local CRM, write handoff artifacts."""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

from crm_score_push.contract import contract_document
from crm_score_push.crm import SyntheticCRM
from crm_score_push.generate import DEFAULT_N, DEFAULT_SEED, cohort_summary, generate_scores
from crm_score_push.handoff import write_runbook
from crm_score_push.push import push_batch

ROOT = Path(__file__).resolve().parents[2]


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def cmd_demo(args: argparse.Namespace) -> int:
    out = Path(args.out)
    if out.exists() and args.clean:
        shutil.rmtree(out)
    out.mkdir(parents=True, exist_ok=True)

    scores = generate_scores(n=args.n, seed=args.seed)
    crm = SyntheticCRM(path=out / "crm_store.json")
    result = push_batch(crm, scores, batch_id=args.batch_id)
    snap = crm.snapshot()
    summary = {
        "cohort": cohort_summary(scores, seed=args.seed),
        "push": {
            k: v
            for k, v in result.to_dict().items()
            if k != "records"
        },
        "crm": {
            "n_contacts": snap["n_contacts"],
            "n_tasks": snap["n_tasks"],
            "n_events": snap["n_events"],
        },
        "contract_version": result.contract_version,
        "synthetic": True,
    }

    _write_json(out / "scores.json", [s.to_dict() for s in scores])
    _write_json(out / "push_result.json", result.to_dict())
    _write_json(out / "crm_snapshot.json", snap)
    _write_json(out / "demo_summary.json", summary)
    _write_json(out / "data_contract.json", contract_document())
    write_runbook(out / "HANDOFF_RUNBOOK.md", result, snap)

    # Committed site inputs (optional refresh of docs/).
    if args.commit_docs:
        docs = ROOT / "docs"
        docs.mkdir(exist_ok=True)
        batch_for_ui = {
            "synthetic": True,
            "note": "Synthetic Harborview Online batch for the site replay. Not real students.",
            "batch_id": result.batch_id,
            "contract_version": result.contract_version,
            "records": result.records,
            "summary": summary,
        }
        _write_json(docs / "batch_push.json", batch_for_ui)
        _write_json(docs / "demo_summary.json", summary)
        shutil.copy(out / "HANDOFF_RUNBOOK.md", docs / "HANDOFF_RUNBOOK.md")

    print(f"batch_id={result.batch_id}")
    print(
        f"contacts created={result.n_contacts_created} updated={result.n_contacts_updated} "
        f"tasks={result.n_tasks_created} rejected={result.n_rejected}"
    )
    print(f"wrote {out}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="crm-score-push", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    demo = sub.add_parser("demo", help="End-to-end synthetic score push + handoff artifacts")
    demo.add_argument("--n", type=int, default=DEFAULT_N, help="Cohort size")
    demo.add_argument("--seed", type=int, default=DEFAULT_SEED)
    demo.add_argument("--out", type=Path, default=Path("runs/demo"))
    demo.add_argument("--batch-id", default="batch-demo-001")
    demo.add_argument("--clean", action="store_true", help="Delete --out before running")
    demo.add_argument(
        "--commit-docs",
        action="store_true",
        help="Refresh docs/batch_push.json and docs/demo_summary.json for the static site",
    )
    demo.set_defaults(func=cmd_demo)
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
