"""Seeded synthetic student cohort and risk scores. Not real students."""

from __future__ import annotations

import hashlib
import math
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from typing import Any

DEFAULT_SEED = 42
DEFAULT_N = 48
MODEL_VERSION = "synthetic-churn-v1.2"


@dataclass(frozen=True)
class StudentScore:
    external_student_id: str
    risk_score: float
    top_driver: str
    days_since_login: int
    incomplete_assignments: int
    advisor_touches_30d: int
    scored_at: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


DRIVERS = (
    "login_decay",
    "assignment_backlog",
    "financial_hold_signal",
    "advisor_silence",
    "course_fail_risk",
)


def _unit(seed: int, key: str) -> float:
    digest = hashlib.sha256(f"{seed}:{key}".encode()).hexdigest()
    return int(digest[:8], 16) / 0xFFFFFFFF


def generate_scores(
    n: int = DEFAULT_N,
    seed: int = DEFAULT_SEED,
    scored_at: datetime | None = None,
) -> list[StudentScore]:
    """Deterministic synthetic risk scores for a fictional online cohort."""
    if n < 1:
        raise ValueError("n must be >= 1")
    when = scored_at or datetime(2026, 3, 12, 14, 0, tzinfo=UTC)
    rows: list[StudentScore] = []
    for i in range(n):
        u1 = _unit(seed, f"score:{i}")
        u2 = _unit(seed, f"driver:{i}")
        # Skew toward mid/high risk so outreach queues are non-empty.
        score = round(min(0.98, max(0.05, 0.15 + 0.75 * (u1**0.85))), 4)
        days_since_login = int(2 + 40 * u1)
        incomplete = int(math.floor(8 * u1 + 3 * _unit(seed, f"hw:{i}")))
        touches = int(math.floor(4 * (1 - u1) + _unit(seed, f"adv:{i}")))
        driver = DRIVERS[int(u2 * len(DRIVERS)) % len(DRIVERS)]
        rows.append(
            StudentScore(
                external_student_id=f"HVU-{10001 + i}",
                risk_score=score,
                top_driver=driver,
                days_since_login=days_since_login,
                incomplete_assignments=incomplete,
                advisor_touches_30d=touches,
                scored_at=(when + timedelta(seconds=i)).isoformat().replace("+00:00", "Z"),
            )
        )
    return rows


def cohort_summary(scores: list[StudentScore], seed: int = DEFAULT_SEED) -> dict[str, Any]:
    bands = {"High": 0, "Medium": 0, "Low": 0}
    for s in scores:
        if s.risk_score >= 0.70:
            bands["High"] += 1
        elif s.risk_score >= 0.40:
            bands["Medium"] += 1
        else:
            bands["Low"] += 1
    return {
        "n_students": len(scores),
        "seed": seed,
        "model_version": MODEL_VERSION,
        "mean_risk": round(sum(s.risk_score for s in scores) / len(scores), 4) if scores else 0.0,
        "bands": bands,
        "synthetic": True,
        "note": "Synthetic Harborview Online cohort. Not Collegis or any real student data.",
    }
