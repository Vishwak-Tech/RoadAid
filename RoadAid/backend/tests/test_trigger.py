
from types import SimpleNamespace

from app.engine.trigger import evaluate_trigger


def hospital(hospital_id, **overrides):
    values = {
        "id": hospital_id,
        "name": f"Hospital {hospital_id}",
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def incident(**overrides):
    values = {
        "breathing": True,
        "heavy_bleeding": False,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def test_stale_capable_hospital_takes_precedence_over_diversion():
    result = evaluate_trigger(
        {
            "definitive_candidates": [],
            "stabilization_candidates": [],
            "rejections": [
                {
                    "hospital_id": 1,
                    "candidate_type": "definitive",
                    "reasons": ["REJECT_STALE_DATA"],
                },
                {
                    "hospital_id": 2,
                    "candidate_type": "definitive",
                    "reasons": ["REJECT_DIVERTED"],
                },
            ],
        },
        incident(),
        {},
    )

    assert result["decision"] == "ESCALATE_CALL_TO_VERIFY_STALE"


def test_all_capable_facilities_diverted_or_without_beds():
    result = evaluate_trigger(
        {
            "definitive_candidates": [],
            "stabilization_candidates": [],
            "rejections": [
                {
                    "hospital_id": 1,
                    "candidate_type": "definitive",
                    "reasons": ["REJECT_DIVERTED"],
                },
                {
                    "hospital_id": 2,
                    "candidate_type": "definitive",
                    "reasons": ["REJECT_NO_BEDS"],
                },
            ],
        },
        incident(),
        {},
    )

    assert result["decision"] == "ESCALATE_REGIONAL_REROUTE"


def test_missing_capability_does_not_count_as_stale_capable_facility():
    result = evaluate_trigger(
        {
            "definitive_candidates": [],
            "stabilization_candidates": [],
            "rejections": [
                {
                    "hospital_id": 1,
                    "candidate_type": "definitive",
                    "reasons": [
                        "REJECT_MISSING_CAPABILITY",
                        "REJECT_STALE_DATA",
                    ],
                },
            ],
        },
        incident(),
        {},
    )

    assert result["decision"] == "UNRESOLVED_NO_CAPABLE_FACILITY"


def test_direct_definitive_when_stabilization_is_not_needed():
    definitive = hospital(1)

    result = evaluate_trigger(
        {
            "definitive_candidates": [definitive],
            "stabilization_candidates": [],
            "rejections": [],
        },
        incident(breathing=True, heavy_bleeding=False),
        {1: 40},
    )

    assert result["decision"] == "ROUTE_DIRECT_DEFINITIVE"


def test_stabilize_first_when_stabilizer_is_strictly_closer():
    definitive = hospital(1)
    stabilizer = hospital(2)

    result = evaluate_trigger(
        {
            "definitive_candidates": [definitive],
            "stabilization_candidates": [stabilizer],
            "rejections": [],
        },
        incident(breathing=False),
        {1: 40, 2: 15},
    )

    assert result["decision"] == "ROUTE_STABILIZE_FIRST"
    assert result["stabilization_hospital_id"] == 2


def test_equal_eta_uses_direct_bypass_fallback():
    definitive = hospital(1)
    stabilizer = hospital(2)

    result = evaluate_trigger(
        {
            "definitive_candidates": [definitive],
            "stabilization_candidates": [stabilizer],
            "rejections": [],
        },
        incident(breathing=False),
        {1: 40, 2: 40},
    )

    assert result["decision"] == "ROUTE_DIRECT_BYPASS_FALLBACK"
    assert "WARN_NO_CLOSER_STABILIZER" in result["flags"]


def test_unknown_breathing_adds_flag_without_changing_incident():
    definitive = hospital(1)

    patient = incident(breathing=None)

    result = evaluate_trigger(
        {
            "definitive_candidates": [definitive],
            "stabilization_candidates": [],
            "rejections": [],
        },
        patient,
        {1: 40},
    )

    assert result["decision"] == "ROUTE_DIRECT_BYPASS_FALLBACK"
    assert "FLAG_UNCONFIRMED_BREATHING" in result["flags"]
    assert result["trigger_provenance"] == (
        "TRIGGER_UNCONFIRMED_BREATHING_DEFAULT"
    )
    assert patient.breathing is None
