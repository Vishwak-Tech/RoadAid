
from app.engine.config import CONFIG


def _minimum_eta(candidates, eta_by_hospital_id):
    """Return the candidate and ETA with the lowest available travel time."""
    available = [
        (hospital, eta_by_hospital_id[hospital.id])
        for hospital in candidates
        if hospital.id in eta_by_hospital_id
    ]

    if not available:
        return None, None

    return min(available, key=lambda item: (item[1], item[0].id))


def _classify_empty_definitive_candidates(rejections):
    """
    Apply escalation precedence when no definitive candidate survives FILTER.
    """
    definitive_rejections = [
        rejection
        for rejection in rejections
        if rejection["candidate_type"] == "definitive"
        and "REJECT_MISSING_CAPABILITY" not in rejection["reasons"]
    ]

    stale_capable = [
        rejection
        for rejection in definitive_rejections
        if "REJECT_STALE_DATA" in rejection["reasons"]
    ]

    if stale_capable:
        return {
            "decision": "ESCALATE_CALL_TO_VERIFY_STALE",
            "reason": (
                "At least one clinically capable hospital has stale "
                "required data."
            ),
            "affected_hospital_ids": [
                item["hospital_id"] for item in stale_capable
            ],
        }

    diversion_or_bed_failures = [
        rejection
        for rejection in definitive_rejections
        if set(rejection["reasons"]).issubset(
            {"REJECT_DIVERTED", "REJECT_NO_BEDS"}
        )
        and rejection["reasons"]
    ]

    if (
        definitive_rejections
        and len(diversion_or_bed_failures) == len(definitive_rejections)
    ):
        return {
            "decision": "ESCALATE_REGIONAL_REROUTE",
            "reason": (
                "All clinically capable facilities were excluded due to "
                "diversion or unavailable beds."
            ),
            "affected_hospital_ids": [
                item["hospital_id"] for item in definitive_rejections
            ],
        }

    return {
        "decision": "UNRESOLVED_NO_CAPABLE_FACILITY",
        "reason": (
            "No definitive candidate survived, and the exclusions do not "
            "match a defined escalation case."
        ),
        "affected_hospital_ids": [
            item["hospital_id"] for item in definitive_rejections
        ],
    }


def evaluate_trigger(filtered, incident, eta_by_hospital_id):
    """
    Determine the routing action after hospital filtering.

    Dispatcher-confirmed breathing takes precedence over the original
    reporter observation. Unknown breathing is conservatively treated
    as ineffective for trigger evaluation only.
    """
    definitive = filtered["definitive_candidates"]
    stabilizers = filtered["stabilization_candidates"]
    rejections = filtered["rejections"]

    if not definitive:
        return _classify_empty_definitive_candidates(rejections)

    flags = []
    trigger_provenance = "TRIGGER_CONFIRMED_OBSERVATION"

    # Prefer dispatcher-confirmed breathing when available.
    # getattr preserves compatibility with older test objects.
    breathing_confirmed = getattr(
        incident,
        "breathing_confirmed",
        None,
    )

    breathing_effective = (
        breathing_confirmed
        if breathing_confirmed is not None
        else incident.breathing
    )

    # Unknown breathing is conservatively treated as ineffective.
    # The original incident observation remains unchanged.
    if breathing_effective is None:
        breathing_effective = False
        flags.append("FLAG_UNCONFIRMED_BREATHING")
        trigger_provenance = "TRIGGER_UNCONFIRMED_BREATHING_DEFAULT"

    observation_requires_stabilization = (
        breathing_effective is False
        or incident.heavy_bleeding is True
    )

    capable_hospital, eta_capable = _minimum_eta(
        definitive,
        eta_by_hospital_id,
    )

    if capable_hospital is None:
        raise ValueError(
            "Missing ETA data for all definitive hospital candidates."
        )

    need_stabilization = (
        observation_requires_stabilization
        and eta_capable > CONFIG.stabilize_eta_threshold_min
    )

    # Direct definitive route when stabilization is not required.
    if not need_stabilization:
        if observation_requires_stabilization:
            reason = (
                "Definitive care is within the stabilization ETA threshold."
            )
        else:
            reason = "Stabilization trigger is absent."

        return {
            "decision": "ROUTE_DIRECT_DEFINITIVE",
            "reason": reason,
            "need_stabilization": False,
            "observation_requires_stabilization": (
                observation_requires_stabilization
            ),
            "definitive_hospital_id": capable_hospital.id,
            "eta_capable_min": eta_capable,
            "flags": flags,
            "trigger_provenance": trigger_provenance,
        }

    # Stabilization is required: find the nearest valid stabilizer.
    stabilizer, eta_stabilizer = _minimum_eta(
        stabilizers,
        eta_by_hospital_id,
    )

    if stabilizer is not None and eta_stabilizer < eta_capable:
        return {
            "decision": "ROUTE_STABILIZE_FIRST",
            "reason": (
                "A valid stabilization facility is strictly closer "
                "than definitive care."
            ),
            "need_stabilization": True,
            "observation_requires_stabilization": True,
            "stabilization_hospital_id": stabilizer.id,
            "eta_stabilizer_min": eta_stabilizer,
            "definitive_hospital_id": capable_hospital.id,
            "eta_capable_min": eta_capable,
            "flags": flags,
            "trigger_provenance": trigger_provenance,
        }

    flags.append("WARN_NO_CLOSER_STABILIZER")

    return {
        "decision": "ROUTE_DIRECT_BYPASS_FALLBACK",
        "reason": (
            "No valid stabilization facility is strictly closer "
            "than definitive care."
        ),
        "need_stabilization": True,
        "observation_requires_stabilization": True,
        "stabilization_hospital_id": None,
        "eta_stabilizer_min": eta_stabilizer,
        "definitive_hospital_id": capable_hospital.id,
        "eta_capable_min": eta_capable,
        "flags": flags,
        "trigger_provenance": trigger_provenance,
    }
