from app.services.evaluation_fingerprint import (
    generate_evaluation_fingerprint,
)

def test_fingerprint_changes_when_incident_observation_changes():
    result = {
        "trigger": {"decision": "ROUTE_DIRECT_DEFINITIVE"},
        "route": {"destination_hospital_id": 1},
    }

    incident_one = {
        "id": 1,
        "breathing": True,
        "breathing_confirmed": True,
    }

    incident_two = {
        "id": 1,
        "breathing": True,
        "breathing_confirmed": False,
    }

    first = generate_evaluation_fingerprint(
        result, incident_one, []
    )
    second = generate_evaluation_fingerprint(
        result, incident_two, []
    )

    assert first != second


def test_fingerprint_changes_when_hospital_diversion_changes():
    result = {
        "trigger": {"decision": "ROUTE_DIRECT_DEFINITIVE"},
        "route": {"destination_hospital_id": 1},
    }

    hospital_one = {
        "id": 1,
        "is_diverted": False,
        "available_trauma_beds": 5,
    }

    hospital_two = {
        "id": 1,
        "is_diverted": True,
        "available_trauma_beds": 5,
    }

    first = generate_evaluation_fingerprint(
        result, {}, [hospital_one]
    )
    second = generate_evaluation_fingerprint(
        result, {}, [hospital_two]
    )

    assert first != second
