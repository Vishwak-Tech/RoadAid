
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.engine.filters import filter_hospitals


NOW = datetime.now(timezone.utc)


def make_hospital(**overrides):
    values = {
        "id": 1,
        "name": "Test Hospital",
        "is_diverted": False,
        "available_trauma_beds": 5,
        "available_er_bays": 2,
        "trauma_level": "Prototype Level I",
        "capabilities": {
            "neurosurgery": True,
            "ct_scan": True,
            "basic_resuscitation": True,
        },
        "beds_updated_at": NOW,
        "capabilities_updated_at": NOW,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def make_incident(**overrides):
    values = {"suspected_head_injury": False}
    values.update(overrides)
    return SimpleNamespace(**values)


def test_eligible_hospital_is_definitive_candidate():
    hospital = make_hospital()

    result = filter_hospitals([hospital], make_incident(), NOW)

    assert hospital in result["definitive_candidates"]

    stabilization_rejection = next(
        rejection
        for rejection in result["rejections"]
        if rejection["candidate_type"] == "stabilization"
    )

    assert "STAB_REJECT_NO_RESUS" in stabilization_rejection["reasons"]


def test_diverted_hospital_is_rejected():
    hospital = make_hospital(is_diverted=True)

    result = filter_hospitals([hospital], make_incident(), NOW)

    assert not result["definitive_candidates"]
    assert "REJECT_DIVERTED" in result["rejections"][0]["reasons"]


def test_hospital_without_beds_is_rejected():
    hospital = make_hospital(available_trauma_beds=0)

    result = filter_hospitals([hospital], make_incident(), NOW)

    assert not result["definitive_candidates"]
    assert "REJECT_NO_BEDS" in result["rejections"][0]["reasons"]


def test_missing_required_capability_is_rejected():
    hospital = make_hospital(
        capabilities={"basic_resuscitation": True}
    )

    incident = make_incident(suspected_head_injury=True)

    result = filter_hospitals([hospital], incident, NOW)

    assert not result["definitive_candidates"]
    assert "REJECT_MISSING_CAPABILITY" in result["rejections"][0]["reasons"]


def test_stale_bed_data_is_rejected():
    hospital = make_hospital(
        beds_updated_at=NOW - timedelta(hours=9)
    )

    result = filter_hospitals([hospital], make_incident(), NOW)

    assert not result["definitive_candidates"]
    assert "REJECT_STALE_DATA" in result["rejections"][0]["reasons"]


def test_valid_stabilization_facility_is_eligible():
    hospital = make_hospital(
        trauma_level="Prototype Level III"
    )

    result = filter_hospitals([hospital], make_incident(), NOW)

    assert hospital in result["stabilization_candidates"]
