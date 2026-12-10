from crm_score_push.generate import cohort_summary, generate_scores


def test_generate_deterministic():
    a = generate_scores(n=20, seed=7)
    b = generate_scores(n=20, seed=7)
    assert [s.to_dict() for s in a] == [s.to_dict() for s in b]


def test_generate_ids_unique():
    scores = generate_scores(n=30, seed=1)
    ids = [s.external_student_id for s in scores]
    assert len(ids) == len(set(ids))


def test_scores_in_unit_interval():
    for s in generate_scores(n=48, seed=42):
        assert 0.0 <= s.risk_score <= 1.0


def test_cohort_summary_bands():
    scores = generate_scores(n=48, seed=42)
    summary = cohort_summary(scores, seed=42)
    assert summary["n_students"] == 48
    assert summary["synthetic"] is True
    assert sum(summary["bands"].values()) == 48
