
from datetime import datetime, timezone
from types import SimpleNamespace

from app.benchmark.baselines import (
    nearest_hospital,
    nearest_capable_hospital,
)


NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def make_hospital(hospital_id, **overrides):
    values = {
        "id": hospital_id,
        "name": f"Hospital {hospital_id}",
        "trauma_level": "Prototype Level II",
        "capabilities": {"basic_resuscitation": True},
        "available_trauma_beds": 3,
        "available_er_bays": 2,
        "is_diverted": False,
        "beds_updated_at": NOW,
        "capabilities_updated_at": NOW,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_incident(**overrides):
    values = {
        "breathing": True,
        "breathing_confirmed": None,
        "heavy_bleeding": False,
        "suspected_head_injury": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_nearest_hospital_selects_lowest_eta():
    hospitals = [
        make_hospital(1),
        make_hospital(2),
    ]

    result = nearest_hospital(
        hospitals,
        {1: 25, 2: 10},
    )

    assert result["hospital_id"] == 2
    assert result["eta_min"] == 10


def test_nearest_hospital_ignores_diversion():
    hospitals = [
        make_hospital(1, is_diverted=True),
        make_hospital(2),
    ]

    result = nearest_hospital(
        hospitals,
        {1: 5, 2: 15},
    )

    assert result["hospital_id"] == 1


def test_nearest_hospital_returns_none_without_eta():
    result = nearest_hospital(
        [make_hospital(1)],
        {},
    )

    assert result is None


def test_nearest_capable_hospital_excludes_diverted():
    hospitals = [
        make_hospital(1, is_diverted=True),
        make_hospital(2),
    ]

    result = nearest_capable_hospital(
        hospitals,
        make_incident(),
        {1: 5, 2: 15},
        NOW,
    )

    assert result["hospital_id"] == 2


def test_nearest_capable_hospital_excludes_zero_beds():
    hospitals = [
        make_hospital(1, available_trauma_beds=0),
        make_hospital(2),
    ]

    result = nearest_capable_hospital(
        hospitals,
        make_incident(),
        {1: 5, 2: 15},
        NOW,
    )

    assert result["hospital_id"] == 2


def test_nearest_capable_hospital_returns_none_when_no_candidates():
    hospitals = [
        make_hospital(1, is_diverted=True),
    ]

    result = nearest_capable_hospital(
        hospitals,
        make_incident(),
        {1: 5},
        NOW,
    )

    assert result["hospital_id"] is None
