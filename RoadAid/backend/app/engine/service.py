
from datetime import datetime, timezone

from app.engine.filters import filter_hospitals
from app.engine.trigger import evaluate_trigger
from app.engine.ranking import rank_hospitals


def calculate_route(
    hospitals,
    incident,
    eta_from_origin,
    eta_between_origin,
    eta_from_stabilizer=None,
    eta_between_from_stabilizer=None,
    now=None,
):
    """
    Run FILTER -> TRIGGER -> RANK and return an explainable route.

    ETA inputs are in minutes.

    eta_from_origin:
        {hospital_id: eta_minutes}

    eta_between_origin:
        {(source_hospital_id, destination_hospital_id): eta_minutes}

    eta_from_stabilizer:
        {
            stabilizer_hospital_id: {
                definitive_hospital_id: eta_minutes
            }
        }

    eta_between_from_stabilizer:
        {
            stabilizer_hospital_id: {
                (source_hospital_id, destination_hospital_id): eta_minutes
            }
        }
    """
    now = now or datetime.now(timezone.utc)

    # Stage 1: FILTER
    filtered = filter_hospitals(
        hospitals=hospitals,
        incident=incident,
        now=now,
    )

    # Stage 2: TRIGGER
    trigger = evaluate_trigger(
        filtered=filtered,
        incident=incident,
        eta_by_hospital_id=eta_from_origin,
    )

    base_result = {
        "trigger": trigger,
        "rejections": filtered["rejections"],
        "eligible_definitive_hospital_ids": [
            hospital.id
            for hospital in filtered["definitive_candidates"]
        ],
        "eligible_stabilization_hospital_ids": [
            hospital.id
            for hospital in filtered["stabilization_candidates"]
        ],
    }

    # Escalation or unresolved case: no hospital ranking.
    if trigger["decision"] in {
        "ESCALATE_CALL_TO_VERIFY_STALE",
        "ESCALATE_REGIONAL_REROUTE",
        "UNRESOLVED_NO_CAPABLE_FACILITY",
    }:
        return {
            **base_result,
            "route": None,
            "ranking": [],
            "direct_bypass_alternative": None,
        }

    definitive_candidates = filtered["definitive_candidates"]

    # Stage 3: RANK
    if trigger["decision"] == "ROUTE_STABILIZE_FIRST":
        stabilizer_id = trigger["stabilization_hospital_id"]

        if (
            eta_from_stabilizer is None
            or stabilizer_id not in eta_from_stabilizer
        ):
            raise ValueError(
                f"Missing definitive ETAs from stabilizer {stabilizer_id}"
            )

        stabilizer_origin_etas = eta_from_stabilizer[stabilizer_id]

        if (
            eta_between_from_stabilizer is None
            or stabilizer_id not in eta_between_from_stabilizer
        ):
            raise ValueError(
                f"Missing inter-hospital ETAs from stabilizer {stabilizer_id}"
            )

        # Rank definitive destinations from the stabilization facility.
        second_leg_ranking = rank_hospitals(
            candidates=definitive_candidates,
            eta_from_origin=stabilizer_origin_etas,
            eta_between_hospitals=eta_between_from_stabilizer[stabilizer_id],
            incident=incident,
            now=now,
        )

        # Also calculate the direct-bypass alternative from the incident.
        direct_ranking = rank_hospitals(
            candidates=definitive_candidates,
            eta_from_origin=eta_from_origin,
            eta_between_hospitals=eta_between_origin,
            incident=incident,
            now=now,
        )

        return {
            **base_result,
            "route": {
                "decision": "ROUTE_STABILIZE_FIRST",
                "leg_1": {
                    "destination_hospital_id": stabilizer_id,
                    "eta_min": trigger["eta_stabilizer_min"],
                },
                "leg_2": {
                    "destination_hospital_id": second_leg_ranking[0]["hospital_id"],
                    "eta_min": second_leg_ranking[0]["base_eta_min"],
                    "ranking": second_leg_ranking,
                },
            },
            "ranking": second_leg_ranking,
            "direct_bypass_alternative": {
                "destination_hospital_id": direct_ranking[0]["hospital_id"],
                "eta_min": direct_ranking[0]["base_eta_min"],
                "ranking": direct_ranking,
            },
        }

    # Direct definitive or direct-bypass fallback.
    ranking = rank_hospitals(
        candidates=definitive_candidates,
        eta_from_origin=eta_from_origin,
        eta_between_hospitals=eta_between_origin,
        incident=incident,
        now=now,
    )

    return {
        **base_result,
        "route": {
            "decision": trigger["decision"],
            "destination_hospital_id": ranking[0]["hospital_id"],
            "eta_min": ranking[0]["base_eta_min"],
        },
        "ranking": ranking,
        "direct_bypass_alternative": None,
    }
