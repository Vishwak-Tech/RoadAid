
from datetime import datetime, timezone

import pytest

from app.benchmark.scenarios import generate_scenarios


NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def test_generates_200_scenarios():
    scenarios = generate_scenarios(now=NOW)

    assert len(scenarios) == 200


def test_scenario_generation_is_deterministic():
    first = generate_scenarios(seed=42, now=NOW)
    second = generate_scenarios(seed=42, now=NOW)

    first_values = [
        (
            item.incident.latitude,
            item.incident.longitude,
            item.incident.breathing,
            item.incident.heavy_bleeding,
        )
        for item in first
    ]

    second_values = [
        (
            item.incident.latitude,
            item.incident.longitude,
            item.incident.breathing,
            item.incident.heavy_bleeding,
        )
        for item in second
    ]

    assert first_values == second_values


def test_different_seeds_produce_different_scenarios():
    first = generate_scenarios(seed=42, now=NOW)
    second = generate_scenarios(seed=99, now=NOW)

    assert first[0].incident.latitude != second[0].incident.latitude


def test_scenario_ids_are_unique():
    scenarios = generate_scenarios(now=NOW)

    ids = [item.scenario_id for item in scenarios]

    assert len(ids) == len(set(ids))


def test_all_scenarios_have_one_patient():
    scenarios = generate_scenarios(now=NOW)

    assert all(
        item.incident.patient_count == 1
        for item in scenarios
    )


def test_unknown_observations_are_preserved():
    scenarios = generate_scenarios(now=NOW)

    assert all(
        item.incident.breathing in (True, False, None)
        and item.incident.heavy_bleeding in (True, False, None)
        for item in scenarios
    )


def test_invalid_count_is_rejected():
    with pytest.raises(ValueError, match="positive integer"):
        generate_scenarios(count=0, now=NOW)


def test_naive_datetime_is_rejected():
    with pytest.raises(ValueError, match="timezone-aware"):
        generate_scenarios(now=datetime(2026, 12, 19))


from app.benchmark.runner import (
    load_benchmark_hospitals,
    run_benchmark,
)


def test_loads_five_demo_hospitals():
    hospitals = load_benchmark_hospitals()

    assert len(hospitals) == 5
    assert all(
        hospital.hospital_code.startswith("DEMO-")
        for hospital in hospitals
    )


def test_benchmark_runs_all_three_strategies():
    benchmark = run_benchmark(count=10, seed=42, now=NOW)

    assert benchmark["metadata"]["scenario_count"] == 10
    assert len(benchmark["results"]) == 10

    for result in benchmark["results"]:
        assert "nearest_hospital" in result
        assert "nearest_capable_hospital" in result
        assert "road_aid" in result


def test_benchmark_is_deterministic():
    first = run_benchmark(count=10, seed=42, now=NOW)
    second = run_benchmark(count=10, seed=42, now=NOW)

    first_destinations = [
        result["road_aid_destination_id"]
        for result in first["results"]
    ]

    second_destinations = [
        result["road_aid_destination_id"]
        for result in second["results"]
    ]

    assert first_destinations == second_destinations


def test_benchmark_does_not_change_hospital_records():
    hospitals_before = load_benchmark_hospitals()

    run_benchmark(count=5, seed=42, now=NOW)

    hospitals_after = load_benchmark_hospitals()

    assert [
        hospital.available_trauma_beds for hospital in hospitals_before
    ] == [
        hospital.available_trauma_beds for hospital in hospitals_after
    ]

from datetime import timedelta

from app.benchmark.runner import (
    load_benchmark_hospitals,
    prepare_benchmark_hospitals,
)


def test_benchmark_snapshot_has_controlled_freshness():
    hospitals = prepare_benchmark_hospitals(
        load_benchmark_hospitals(),
        NOW,
    )

    for hospital in hospitals:
        assert hospital.beds_updated_at == NOW - timedelta(hours=1)

        if hospital.hospital_code == "DEMO-HOSP-005":
            assert hospital.capabilities_updated_at < (
                NOW - timedelta(hours=8)
            )
        else:
            assert hospital.capabilities_updated_at == (
                NOW - timedelta(hours=1)
            )

from app.benchmark.ground_truth import (
    generate_ground_truth,
    evaluate_destination,
)


def test_ground_truth_is_deterministic():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident

    first = generate_ground_truth(hospitals, incident, seed=42)
    second = generate_ground_truth(hospitals, incident, seed=42)

    assert first == second


def test_ground_truth_contains_every_hospital():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident

    result = generate_ground_truth(hospitals, incident)

    assert set(result) == {hospital.id for hospital in hospitals}


def test_ground_truth_rejects_invalid_alpha():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident

    with pytest.raises(ValueError, match="alpha"):
        generate_ground_truth(hospitals, incident, alpha=2.0)


def test_ground_truth_age_is_within_eight_hours():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident

    result = generate_ground_truth(hospitals, incident)

    assert all(
        0 <= item["data_age_hours"] <= 8
        for item in result.values()
    )


def test_ground_truth_requires_neurosurgery_for_head_injury():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident
    incident.suspected_head_injury = True

    result = generate_ground_truth(hospitals, incident)

    assert "neurosurgery" in result[1]["required_capabilities"]
    assert "neurosurgery" in result[1]["missing_capabilities"]


def test_evaluate_destination_rejects_missing_destination():
    result = evaluate_destination(None, {})

    assert result["success"] is False
    assert result["reasons"] == ["NO_DEFINITIVE_DESTINATION"]


def test_evaluate_destination_uses_ground_truth():
    ground_truth = {
        1: {
            "available": False,
            "reasons": ["GROUND_TRUTH_NO_BEDS"],
        }
    }

    result = evaluate_destination(1, ground_truth)

    assert result["success"] is False
    assert result["reasons"] == ["GROUND_TRUTH_NO_BEDS"]
def test_ground_truth_has_independent_bed_and_specialist_ages():
    hospitals = load_benchmark_hospitals()
    incident = generate_scenarios(count=1, now=NOW)[0].incident

    result = generate_ground_truth(
        hospitals,
        incident,
        seed=42,
    )

    for outcome in result.values():
        assert 0 <= outcome["bed_data_age_hours"] <= 8
        assert 0 <= outcome["specialist_data_age_hours"] <= 8


def test_ground_truth_probabilities_follow_independent_ages():
    from app.benchmark.ground_truth import _failure_probability

    assert _failure_probability(2.0, 0.30, 1.0) == 0.0
    assert _failure_probability(4.0, 0.30, 1.0) == 0.30
    assert _failure_probability(7.0, 0.30, 1.0) == 0.60

    assert _failure_probability(4.0, 0.12, 0.5) == 0.06
    assert _failure_probability(7.0, 0.12, 1.5) == 0.36