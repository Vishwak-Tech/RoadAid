
import pytest

from app.benchmark.metrics import (
    calculate_benchmark_metrics,
    calculate_strategy_metrics,
    get_time_to_definitive_care,
)
from app.benchmark.runner import run_benchmark
from app.engine.config import CONFIG


@pytest.fixture
def benchmark_results():
    return run_benchmark(count=20, seed=42)["results"]


def test_metrics_cover_all_strategies(benchmark_results):
    metrics = calculate_benchmark_metrics(benchmark_results)

    assert set(metrics["strategies"]) == {
        "nearest_hospital",
        "nearest_capable",
        "road_aid",
    }


def test_metrics_count_all_scenarios(benchmark_results):
    metrics = calculate_benchmark_metrics(benchmark_results)

    assert metrics["scenario_count"] == 20

    for strategy in metrics["strategies"].values():
        assert strategy["scenario_count"] == 20
        assert (
            strategy["successful_destinations"]
            + strategy["failed_destinations"]
            == 20
        )


def test_success_and_mismatch_rates_sum_to_one(benchmark_results):
    metrics = calculate_benchmark_metrics(benchmark_results)

    for strategy in metrics["strategies"].values():
        assert (
            strategy["success_rate"]
            + strategy["mismatch_rate"]
        ) == pytest.approx(1.0)


def test_stabilization_route_includes_dwell_time():
    result = {
        "road_aid": {
            "route": {
                "decision": "ROUTE_STABILIZE_FIRST",
                "leg_1": {"eta_min": 30.0},
                "leg_2": {"eta_min": 15.0},
            }
        }
    }

    expected = (
        30.0
        + CONFIG.stabilization_dwell_min
        + 15.0
    )

    assert get_time_to_definitive_care(
        result,
        "road_aid",
    ) == expected


def test_direct_route_uses_direct_eta():
    result = {
        "road_aid": {
            "route": {
                "decision": "ROUTE_DIRECT_DEFINITIVE",
                "eta_min": 12.5,
            }
        }
    }

    assert get_time_to_definitive_care(
        result,
        "road_aid",
    ) == 12.5


def test_unresolved_route_has_no_eta():
    result = {
        "road_aid": {
            "route": None,
        }
    }

    assert get_time_to_definitive_care(
        result,
        "road_aid",
    ) is None


def test_empty_results_are_rejected():
    with pytest.raises(ValueError, match="cannot be empty"):
        calculate_benchmark_metrics([])


def test_route_distribution_covers_all_scenarios(benchmark_results):
    metrics = calculate_benchmark_metrics(benchmark_results)

    total = sum(
        item["count"]
        for item in metrics["road_aid_route_distribution"].values()
    )

    assert total == 20
