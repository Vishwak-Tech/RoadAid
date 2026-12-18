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


def test_fingerprint_ignores_volatile_nested_stabilization_ranking_values():
    incident = {"id": 1, "breathing": False}
    hospitals = []

    result_one = {
        "trigger": {"decision": "ROUTE_STABILIZE_FIRST"},
        "route": {
            "decision": "ROUTE_STABILIZE_FIRST",
            "leg_1": {
                "destination_hospital_id": 2,
                "eta_min": 10.0,
            },
            "leg_2": {
                "destination_hospital_id": 1,
                "eta_min": 35.0,
                "ranking": [
                    {
                        "hospital_id": 1,
                        "hospital_name": "Definitive Hospital",
                        "base_eta_min": 35.0,
                        "effective_confidence": 0.91,
                        "redirect_penalty_min": 48.0,
                        "expected_time_min": 39.32,
                        "rank": 1,
                    }
                ],
            },
        },
        "ranking": [],
    }

    result_two = {
        "trigger": {"decision": "ROUTE_STABILIZE_FIRST"},
        "route": {
            "decision": "ROUTE_STABILIZE_FIRST",
            "leg_1": {
                "destination_hospital_id": 2,
                "eta_min": 10.0,
            },
            "leg_2": {
                "destination_hospital_id": 1,
                "eta_min": 35.0,
                "ranking": [
                    {
                        "hospital_id": 1,
                        "hospital_name": "Definitive Hospital",
                        "base_eta_min": 35.0,
                        "effective_confidence": 0.85,
                        "redirect_penalty_min": 48.0,
                        "expected_time_min": 42.2,
                        "rank": 1,
                    }
                ],
            },
        },
        "ranking": [],
    }

    first = generate_evaluation_fingerprint(
        result_one, incident, hospitals
    )
    second = generate_evaluation_fingerprint(
        result_two, incident, hospitals
    )

    assert first == second


def test_fingerprint_changes_when_stabilization_destination_changes():
    incident = {"id": 1, "breathing": False}

    result_one = {
        "trigger": {"decision": "ROUTE_STABILIZE_FIRST"},
        "route": {
            "decision": "ROUTE_STABILIZE_FIRST",
            "leg_1": {"destination_hospital_id": 2, "eta_min": 10.0},
            "leg_2": {"destination_hospital_id": 1, "eta_min": 35.0},
        },
    }

    result_two = {
        "trigger": {"decision": "ROUTE_STABILIZE_FIRST"},
        "route": {
            "decision": "ROUTE_STABILIZE_FIRST",
            "leg_1": {"destination_hospital_id": 3, "eta_min": 10.0},
            "leg_2": {"destination_hospital_id": 1, "eta_min": 35.0},
        },
    }

    first = generate_evaluation_fingerprint(result_one, incident, [])
    second = generate_evaluation_fingerprint(result_two, incident, [])

    assert first != second
