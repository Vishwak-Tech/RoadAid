
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from app.engine.ranking import rank_hospitals


NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def make_hospital(hospital_id, **overrides):
    values = {
        "id": hospital_id,
        "name": f"Hospital {hospital_id}",
        "beds_updated_at": NOW,
        "capabilities_updated_at": NOW,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_incident(**overrides):
    values = {"suspected_head_injury": False}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_single_hospital_uses_90_minute_redirect_penalty():
    candidate = make_hospital(1)

    result = rank_hospitals(
        [candidate],
        {1: 20},
        {},
        make_incident(),
        NOW,
    )

    assert len(result) == 1
    assert result[0]["redirect_penalty_min"] == 90
    assert result[0]["base_eta_min"] == 20
    assert result[0]["effective_confidence"] == 1.0
    assert result[0]["expected_time_min"] == 20
    assert result[0]["rank"] == 1


def test_confidence_decays_with_stale_bed_data():
    candidate = make_hospital(
        1,
        beds_updated_at=NOW - timedelta(hours=3),
    )

    result = rank_hospitals(
        [candidate],
        {1: 20},
        {},
        make_incident(),
        NOW,
    )

    expected_confidence = 2.718281828459045 ** (-0.30 * 3)

    assert result[0]["effective_confidence"] == pytest.approx(
        expected_confidence
    )
    assert result[0]["expected_time_min"] > 20


def test_required_capability_freshness_affects_confidence():
    candidate = make_hospital(
        1,
        beds_updated_at=NOW,
        capabilities_updated_at=NOW - timedelta(hours=3),
    )

    result = rank_hospitals(
        [candidate],
        {1: 20},
        {},
        make_incident(suspected_head_injury=True),
        NOW,
    )

    expected_confidence = 2.718281828459045 ** (-0.05 * 3)

    assert result[0]["effective_confidence"] == pytest.approx(
        expected_confidence
    )


def test_missing_inter_hospital_eta_raises_error():
    candidates = [
        make_hospital(1),
        make_hospital(2),
    ]

    with pytest.raises(ValueError, match="Missing inter-hospital ETA"):
        rank_hospitals(
            candidates,
            {1: 15, 2: 30},
            {},
            make_incident(),
            NOW,
        )


def test_ranking_is_deterministic():
    candidates = [
        make_hospital(2),
        make_hospital(1),
    ]

    result = rank_hospitals(
        candidates,
        {1: 20, 2: 20},
        {
            (1, 2): 10,
            (2, 1): 10,
        },
        make_incident(),
        NOW,
    )

    assert [item["hospital_id"] for item in result] == [1, 2]
    assert [item["rank"] for item in result] == [1, 2]


def test_negative_eta_is_rejected():
    with pytest.raises(ValueError, match="ETA values cannot be negative"):
        rank_hospitals(
            [make_hospital(1)],
            {1: -5},
            {},
            make_incident(),
            NOW,
        )
