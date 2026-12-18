
from datetime import datetime, timezone

from app.engine.config import CONFIG


def _utc(value: datetime) -> datetime:
    """Normalize timestamps for consistent UTC comparisons."""
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)

    return value.astimezone(timezone.utc)


def _age_hours(timestamp: datetime, now: datetime) -> float:
    """Calculate timestamp age in hours."""
    return (_utc(now) - _utc(timestamp)).total_seconds() / 3600


def _is_stale(timestamp: datetime, now: datetime) -> bool:
    """Check whether operational data exceeds the hard staleness cutoff."""
    return (
        _age_hours(timestamp, now)
        > CONFIG.hard_staleness_cutoff_hours
    )


def get_required_capabilities(incident) -> set[str]:
    """Return capabilities required by the reported observations."""
    required = set()

    if incident.suspected_head_injury is True:
        required.update({"neurosurgery", "ct_scan"})

    return required


def filter_hospitals(hospitals, incident, now=None):
    """
    Partition hospitals into definitive-care and stabilization candidates.

    Returns:
        {
            "definitive_candidates": [...],
            "stabilization_candidates": [...],
            "rejections": [...]
        }
    """
    now = now or datetime.now(timezone.utc)

    definitive_candidates = []
    stabilization_candidates = []
    rejections = []

    required_capabilities = get_required_capabilities(incident)

    for hospital in hospitals:
        # ------------------------------------
        # Definitive-care filtering
        # ------------------------------------
        definitive_reasons = []

        if hospital.is_diverted:
            definitive_reasons.append("REJECT_DIVERTED")

        if hospital.available_trauma_beds < 1:
            definitive_reasons.append("REJECT_NO_BEDS")

        missing_capabilities = [
            capability
            for capability in required_capabilities
            if not hospital.capabilities.get(capability, False)
        ]

        if missing_capabilities:
            definitive_reasons.append("REJECT_MISSING_CAPABILITY")

        # Capability data must be fresh for every definitive candidate.
        if _is_stale(hospital.capabilities_updated_at, now):
            definitive_reasons.append("REJECT_STALE_DATA")

        if _is_stale(hospital.beds_updated_at, now):
            definitive_reasons.append("REJECT_STALE_DATA")

        if definitive_reasons:
            rejections.append({
                "hospital_id": hospital.id,
                "hospital_name": hospital.name,
                "candidate_type": "definitive",
                "reasons": sorted(set(definitive_reasons)),
                "missing_capabilities": missing_capabilities,
            })
        else:
            definitive_candidates.append(hospital)

        # ------------------------------------
        # Stabilization filtering
        # ------------------------------------
        stabilization_reasons = []

        eligible_level = hospital.trauma_level in {
            "Prototype Level III",
            "Undesignated Facility",
        }

        if not eligible_level:
            stabilization_reasons.append("STAB_REJECT_NO_RESUS")

        if hospital.is_diverted:
            stabilization_reasons.append("STAB_REJECT_DIVERTED")

        if hospital.available_er_bays < 1:
            stabilization_reasons.append("STAB_REJECT_NO_BAYS")

        if not hospital.capabilities.get("basic_resuscitation", False):
            stabilization_reasons.append("STAB_REJECT_NO_RESUS")

        if _is_stale(hospital.capabilities_updated_at, now):
            stabilization_reasons.append("STAB_REJECT_STALE")

        if stabilization_reasons:
            rejections.append({
                "hospital_id": hospital.id,
                "hospital_name": hospital.name,
                "candidate_type": "stabilization",
                "reasons": sorted(set(stabilization_reasons)),
            })
        else:
            stabilization_candidates.append(hospital)

    return {
        "definitive_candidates": definitive_candidates,
        "stabilization_candidates": stabilization_candidates,
        "rejections": rejections,
    }
