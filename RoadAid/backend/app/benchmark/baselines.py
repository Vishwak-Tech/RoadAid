
from app.engine.filters import filter_hospitals


def nearest_hospital(hospitals, eta_from_origin):
    """Select the geographically nearest hospital by estimated ETA."""

    available = [
        hospital
        for hospital in hospitals
        if hospital.id in eta_from_origin
    ]

    if not available:
        return None

    selected = min(
        available,
        key=lambda hospital: (
            eta_from_origin[hospital.id],
            hospital.id,
        ),
    )

    return {
        "hospital_id": selected.id,
        "hospital_name": selected.name,
        "eta_min": eta_from_origin[selected.id],
        "strategy": "NEAREST_HOSPITAL",
    }


def nearest_capable_hospital(
    hospitals,
    incident,
    eta_from_origin,
    now=None,
):
    """Select the nearest definitive-care eligible hospital."""

    filtered = filter_hospitals(
        hospitals=hospitals,
        incident=incident,
        now=now,
    )

    candidates = filtered["definitive_candidates"]

    available = [
        hospital
        for hospital in candidates
        if hospital.id in eta_from_origin
    ]

    if not available:
        return {
            "hospital_id": None,
            "hospital_name": None,
            "eta_min": None,
            "strategy": "NEAREST_CAPABLE_HOSPITAL",
            "rejections": filtered["rejections"],
        }

    selected = min(
        available,
        key=lambda hospital: (
            eta_from_origin[hospital.id],
            hospital.id,
        ),
    )

    return {
        "hospital_id": selected.id,
        "hospital_name": selected.name,
        "eta_min": eta_from_origin[selected.id],
        "strategy": "NEAREST_CAPABLE_HOSPITAL",
        "rejections": filtered["rejections"],
    }
