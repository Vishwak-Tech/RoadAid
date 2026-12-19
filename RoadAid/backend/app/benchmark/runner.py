
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

from app.benchmark.baselines import (
    nearest_hospital,
    nearest_capable_hospital,
)
from app.benchmark.ground_truth import (
    generate_ground_truth,
    evaluate_destination,
)
from app.benchmark.scenarios import generate_scenarios
from app.engine.service import calculate_route
from app.services.eta import calculate_eta


DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "demo_hospitals.json"
)

DEFAULT_NOW = datetime(
    2026, 12, 19, 12, 0, tzinfo=timezone.utc
)


def load_benchmark_hospitals():
    """Load isolated hospital objects from synthetic demo JSON."""

    with DATA_FILE.open("r", encoding="utf-8") as file:
        records = json.load(file)

    if not isinstance(records, list) or not records:
        raise ValueError("Demo hospital dataset must be a non-empty list.")

    hospitals = []

    for hospital_id, record in enumerate(records, start=1):
        hospitals.append(
            SimpleNamespace(
                id=hospital_id,
                hospital_code=record["hospital_code"],
                name=record["name"],
                address=record["address"],
                latitude=record["latitude"],
                longitude=record["longitude"],
                trauma_level=record["trauma_level"],
                capabilities=record["capabilities"],
                available_trauma_beds=record["available_trauma_beds"],
                available_er_bays=record["available_er_bays"],
                is_diverted=record["is_diverted"],
                beds_updated_at=datetime.fromisoformat(
                    record["beds_updated_at"]
                ),
                capabilities_updated_at=datetime.fromisoformat(
                    record["capabilities_updated_at"]
                ),
                diversion_updated_at=datetime.fromisoformat(
                    record["diversion_updated_at"]
                ),
            )
        )

    return hospitals


def prepare_benchmark_hospitals(hospitals, now):
    """
    Prepare an isolated synthetic telemetry snapshot.

    Freshness is benchmark-generated, not live hospital telemetry.
    Preserve the intentionally stale capability record for DEMO-HOSP-005.
    """
    prepared = []

    for hospital in hospitals:
        snapshot = SimpleNamespace(**vars(hospital))

        snapshot.beds_updated_at = now - timedelta(hours=1)

        if snapshot.hospital_code != "DEMO-HOSP-005":
            snapshot.capabilities_updated_at = (
                now - timedelta(hours=1)
            )

        prepared.append(snapshot)

    return prepared


def build_benchmark_eta_maps(incident, hospitals):
    """Build ETA maps using the existing ETA calculation service."""

    coordinates = {
        "incident": (incident.latitude, incident.longitude),
    }

    coordinates.update({
        hospital.id: (hospital.latitude, hospital.longitude)
        for hospital in hospitals
    })

    def get_eta(source_id, destination_id):
        return calculate_eta(
            source_id=source_id,
            destination_id=destination_id,
            coordinates=coordinates,
        )["eta_min"]

    eta_from_origin = {
        hospital.id: get_eta("incident", hospital.id)
        for hospital in hospitals
    }

    eta_between_origin = {
        (source.id, destination.id): get_eta(
            source.id,
            destination.id,
        )
        for source in hospitals
        for destination in hospitals
        if source.id != destination.id
    }

    eta_from_stabilizer = {
        stabilizer.id: {
            hospital.id: get_eta(stabilizer.id, hospital.id)
            for hospital in hospitals
            if hospital.id != stabilizer.id
        }
        for stabilizer in hospitals
    }

    eta_between_from_stabilizer = {
        stabilizer.id: {
            (source.id, destination.id): get_eta(
                source.id,
                destination.id,
            )
            for source in hospitals
            for destination in hospitals
            if source.id != destination.id
        }
        for stabilizer in hospitals
    }

    return (
        eta_from_origin,
        eta_between_origin,
        eta_from_stabilizer,
        eta_between_from_stabilizer,
    )


def extract_road_aid_destination(route):
    """Extract the definitive-care destination from an engine result."""

    if route is None:
        return None

    if route.get("leg_2"):
        return route["leg_2"]["destination_hospital_id"]

    return route.get("destination_hospital_id")


def run_benchmark(
    count=200,
    seed=42,
    now=None,
):
    """Run both baselines and RoadAid against identical scenarios."""

    now = now or DEFAULT_NOW

    hospitals = prepare_benchmark_hospitals(
        load_benchmark_hospitals(),
        now,
    )

    scenarios = generate_scenarios(
        count=count,
        seed=seed,
        now=now,
    )

    results = []

    for scenario in scenarios:
        incident = scenario.incident

        (
            eta_from_origin,
            eta_between_origin,
            eta_from_stabilizer,
            eta_between_from_stabilizer,
        ) = build_benchmark_eta_maps(incident, hospitals)

        nearest = nearest_hospital(
            hospitals,
            eta_from_origin,
        )

        nearest_capable = nearest_capable_hospital(
            hospitals,
            incident,
            eta_from_origin,
            now,
        )

        road_aid = calculate_route(
            hospitals=hospitals,
            incident=incident,
            eta_from_origin=eta_from_origin,
            eta_between_origin=eta_between_origin,
            eta_from_stabilizer=eta_from_stabilizer,
            eta_between_from_stabilizer=eta_between_from_stabilizer,
            now=now,
        )

        scenario_number = int(
            scenario.scenario_id.split("-")[1]
        )

        ground_truth = generate_ground_truth(
            hospitals=hospitals,
            incident=incident,
            seed=seed + scenario_number,
            alpha=1.0,
        )

        nearest_evaluation = evaluate_destination(
            nearest["hospital_id"],
            ground_truth,
        )

        nearest_capable_evaluation = evaluate_destination(
            nearest_capable["hospital_id"],
            ground_truth,
        )

        road_aid_destination_id = extract_road_aid_destination(
            road_aid.get("route")
        )

        road_aid_evaluation = evaluate_destination(
            road_aid_destination_id,
            ground_truth,
        )

        results.append({
            "scenario_id": scenario.scenario_id,
            "incident": incident,

            "nearest_hospital": nearest,
            "nearest_hospital_evaluation": nearest_evaluation,

            "nearest_capable_hospital": nearest_capable,
            "nearest_capable_evaluation": nearest_capable_evaluation,

            "road_aid": road_aid,
            "road_aid_destination_id": road_aid_destination_id,
            "road_aid_evaluation": road_aid_evaluation,

            "ground_truth": ground_truth,
            "eta_source": "HAVERSINE_FALLBACK",
        })

    return {
        "metadata": {
            "scenario_count": len(scenarios),
            "hospital_count": len(hospitals),
            "seed": seed,
            "eta_source": "HAVERSINE_FALLBACK",
            "data_type": "SYNTHETIC",
            "now": now.isoformat(),
        },
        "results": results,
    }
