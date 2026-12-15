
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from app.engine.service import calculate_route


NOW = datetime(2026, 12, 14, 12, 0, tzinfo=timezone.utc)


def make_hospital(hospital_id, **overrides):
    values = {
        "id": hospital_id,
        "name": f"Hospital {hospital_id}",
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
    values = {
        "breathing": True,
        "heavy_bleeding": False,
        "suspected_head_injury": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_direct_definitive_route():
    destination = make_hospital(1)

    result = calculate_route(
        hospitals=[destination],
        incident=make_incident(),
        eta_from_origin={1: 25},
        eta_between_origin={},
        now=NOW,
    )

    assert result["route"]["decision"] == "ROUTE_DIRECT_DEFINITIVE"
    assert result["route"]["destination_hospital_id"] == 1
    assert result["ranking"][0]["hospital_id"] == 1


def test_escalation_returns_no_route():
    diverted = make_hospital(1, is_diverted=True)

    result = calculate_route(
        hospitals=[diverted],
        incident=make_incident(),
        eta_from_origin={},
        eta_between_origin={},
        now=NOW,
    )

    assert result["trigger"]["decision"] == "ESCALATE_REGIONAL_REROUTE"
    assert result["route"] is None
    assert result["ranking"] == []


def test_stabilization_route_reranks_from_stabilizer():
    definitive_near = make_hospital(1)
    definitive_far = make_hospital(2)

    stabilizer = make_hospital(
        3,
        available_trauma_beds=0,
        trauma_level="Prototype Level III",
    )

    result = calculate_route(
        hospitals=[definitive_near, definitive_far, stabilizer],
        incident=make_incident(breathing=False),
        eta_from_origin={
            1: 40,
            2: 45,
            3: 10,
        },
        eta_between_origin={
            (1, 2): 12,
            (2, 1): 12,
        },
        eta_from_stabilizer={
            3: {
                1: 35,
                2: 15,
            }
        },
        eta_between_from_stabilizer={
            3: {
                (1, 2): 12,
                (2, 1): 12,
            }
        },
        now=NOW,
    )

    assert result["route"]["decision"] == "ROUTE_STABILIZE_FIRST"
    assert result["route"]["leg_1"]["destination_hospital_id"] == 3

    # Hospital 2 is farther from the incident but closer to the stabilizer.
    assert result["route"]["leg_2"]["destination_hospital_id"] == 2

    # The direct-bypass alternative is ranked from the original incident.
    assert result["direct_bypass_alternative"]["destination_hospital_id"] == 1

def test_stale_capability_data_triggers_escalation():
    stale_hospital = make_hospital(
        1,
        capabilities_updated_at=NOW - timedelta(hours=9),
    )

    incident = make_incident(
        suspected_head_injury=True,
    )

    result = calculate_route(
        hospitals=[stale_hospital],
        incident=incident,
        eta_from_origin={1: 25},
        eta_between_origin={},
        now=NOW,
    )

    assert (
        result["trigger"]["decision"]
        == "ESCALATE_CALL_TO_VERIFY_STALE"
    )
    assert result["route"] is None
    assert result["ranking"] == []

    rejection = next(
        item
        for item in result["rejections"]
        if item["hospital_id"] == 1
        and item["candidate_type"] == "definitive"
    )

    assert "REJECT_STALE_DATA" in rejection["reasons"]