
from collections import Counter
from statistics import median

from app.engine.config import CONFIG


STRATEGIES = {
    "nearest_hospital": "nearest_hospital_evaluation",
    "nearest_capable": "nearest_capable_evaluation",
    "road_aid": "road_aid_evaluation",
}


def get_time_to_definitive_care(result, strategy):
    """
    Calculate estimated time to definitive care.

    Stabilization-first routes include:
    Leg 1 travel + stabilization dwell + Leg 2 travel.

    Returns None when no definitive destination exists.
    """
    if strategy == "road_aid":
        route = result["road_aid"].get("route")

        if route is None:
            return None

        if route.get("leg_2"):
            leg_1_eta = route["leg_1"]["eta_min"]
            leg_2_eta = route["leg_2"]["eta_min"]

            return (
                leg_1_eta
                + CONFIG.stabilization_dwell_min
                + leg_2_eta
            )

        return route.get("eta_min")

    baseline_keys = {
        "nearest_hospital": "nearest_hospital",
        "nearest_capable": "nearest_capable_hospital",
    }

    if strategy not in baseline_keys:
        raise ValueError(f"Unsupported strategy: {strategy}")

    baseline = result[baseline_keys[strategy]]

    if baseline["hospital_id"] is None:
        return None

    return baseline["eta_min"]


def calculate_strategy_metrics(results, strategy):
    """Calculate performance metrics for one routing strategy."""

    if strategy not in STRATEGIES:
        raise ValueError(f"Unsupported strategy: {strategy}")

    total = len(results)

    if total == 0:
        raise ValueError("Benchmark results cannot be empty.")

    evaluation_key = STRATEGIES[strategy]

    successful = 0
    failed = 0
    times = []

    for result in results:
        evaluation = result[evaluation_key]

        if evaluation["success"]:
            successful += 1
        else:
            failed += 1

        estimated_time = get_time_to_definitive_care(
            result,
            strategy,
        )

        # Only successful definitive destinations contribute to
        # successful time-to-definitive-care statistics.
        if evaluation["success"] and estimated_time is not None:
            times.append(estimated_time)

    return {
        "strategy": strategy,
        "scenario_count": total,
        "successful_destinations": successful,
        "failed_destinations": failed,
        "success_rate": round(successful / total, 4),
        "mismatch_rate": round(failed / total, 4),
        "median_time_to_definitive_care_min": (
            round(median(times), 2)
            if times
            else None
        ),
        "time_metric_sample_count": len(times),
        "potential_secondary_transfer_cases": failed,
        "potential_secondary_transfer_rate": round(
            failed / total,
            4,
        ),
    }


def calculate_route_distribution(results):
    """Count RoadAid routing decisions."""

    if not results:
        raise ValueError("Benchmark results cannot be empty.")

    decisions = Counter(
        result["road_aid"]["trigger"]["decision"]
        for result in results
    )

    total = len(results)

    return {
        decision: {
            "count": count,
            "percentage": round(count / total * 100, 2),
        }
        for decision, count in sorted(decisions.items())
    }


def calculate_benchmark_metrics(results):
    """
    Calculate comparative benchmark metrics.

    All strategies are evaluated against the same per-scenario
    ground-truth outcomes.
    """
    if not results:
        raise ValueError("Benchmark results cannot be empty.")

    strategy_metrics = {
        strategy: calculate_strategy_metrics(
            results,
            strategy,
        )
        for strategy in STRATEGIES
    }

    nearest_failures = strategy_metrics[
        "nearest_hospital"
    ]["failed_destinations"]

    nearest_capable_failures = strategy_metrics[
        "nearest_capable"
    ]["failed_destinations"]

    road_aid_failures = strategy_metrics[
        "road_aid"
    ]["failed_destinations"]

    return {
        "scenario_count": len(results),
        "strategies": strategy_metrics,
        "road_aid_route_distribution": calculate_route_distribution(
            results
        ),
        "comparison": {
            "potential_secondary_transfers_avoided_vs_nearest": (
                nearest_failures - road_aid_failures
            ),
            "potential_secondary_transfers_avoided_vs_nearest_capable": (
                nearest_capable_failures - road_aid_failures
            ),
        },
    }
