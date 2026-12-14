
from datetime import datetime, timezone
from math import exp

from app.engine.config import CONFIG


def _utc(value: datetime) -> datetime:
    """Normalize timestamps to UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _age_hours(timestamp: datetime, now: datetime) -> float:
    """Return non-negative age in hours."""
    age = (_utc(now) - _utc(timestamp)).total_seconds() / 3600
    return max(0.0, age)


def _effective_confidence(hospital, incident, now):
    """
    Calculate conservative confidence using the least confident
    required operational field.
    """
    confidence_values = []

    bed_age = _age_hours(hospital.beds_updated_at, now)
    bed_confidence = exp(
        -CONFIG.bed_decay_rate_per_hour * bed_age
    )
    confidence_values.append(bed_confidence)

    if incident.suspected_head_injury is True:
        capability_age = _age_hours(
            hospital.capabilities_updated_at, now
        )
        capability_confidence = exp(
            -CONFIG.capability_decay_rate_per_hour * capability_age
        )
        confidence_values.append(capability_confidence)

    return min(confidence_values)


def _redirect_penalty(
    hospital,
    candidates,
    eta_from_origin,
    eta_between_hospitals,
):
    """
    Estimate wasted dwell plus travel to the next-best candidate.

    A single capable facility uses the configured fallback penalty.
    """
    if len(candidates) == 1:
        return (
            CONFIG.wasted_er_dwell_min
            + CONFIG.single_facility_fallback_min
        )

    alternatives = [
        candidate
        for candidate in candidates
        if candidate.id != hospital.id
    ]

    next_candidate = min(
        alternatives,
        key=lambda candidate: (
            eta_from_origin[candidate.id],
            candidate.id,
        ),
    )

    route_key = (hospital.id, next_candidate.id)

    if route_key not in eta_between_hospitals:
        raise ValueError(
            f"Missing inter-hospital ETA for route {route_key}"
        )

    return (
        CONFIG.wasted_er_dwell_min
        + eta_between_hospitals[route_key]
    )


def rank_hospitals(
    candidates,
    eta_from_origin,
    eta_between_hospitals,
    incident,
    now=None,
):
    """
    Rank definitive hospitals using expected time to definitive care.

    Returns a list of ranking records, best candidate first.
    """
    now = now or datetime.now(timezone.utc)

    if not candidates:
        return []

    candidate_ids = [hospital.id for hospital in candidates]

    if len(candidate_ids) != len(set(candidate_ids)):
        raise ValueError("Duplicate hospital IDs are not allowed.")

    missing_origin_etas = [
        hospital_id
        for hospital_id in candidate_ids
        if hospital_id not in eta_from_origin
    ]

    if missing_origin_etas:
        raise ValueError(
            f"Missing incident-origin ETAs for hospitals: "
            f"{missing_origin_etas}"
        )

    if any(eta_from_origin[hospital_id] < 0 for hospital_id in candidate_ids):
        raise ValueError("ETA values cannot be negative.")

    ranking = []

    for hospital in candidates:
        confidence = _effective_confidence(hospital, incident, now)

        redirect_penalty = _redirect_penalty(
            hospital,
            candidates,
            eta_from_origin,
            eta_between_hospitals,
        )

        base_eta = eta_from_origin[hospital.id]

        expected_time = (
            base_eta
            + (1.0 - confidence) * redirect_penalty
        )

        ranking.append({
            "hospital_id": hospital.id,
            "hospital_name": hospital.name,
            "base_eta_min": base_eta,
            "effective_confidence": confidence,
            "redirect_penalty_min": redirect_penalty,
            "expected_time_min": expected_time,
        })

    ranking.sort(
        key=lambda item: (
            item["expected_time_min"],
            item["base_eta_min"],
            -item["effective_confidence"],
            item["hospital_id"],
        )
    )

    for index, item in enumerate(ranking, start=1):
        item["rank"] = index

    return ranking
