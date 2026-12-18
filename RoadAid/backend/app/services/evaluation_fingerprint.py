
import hashlib
import json


def _value(obj, field):
    if isinstance(obj, dict):
        return obj.get(field)

    return getattr(obj, field, None)


def _serialize_datetime(value):
    if value is None:
        return None

    if hasattr(value, "isoformat"):
        return value.isoformat()

    return str(value)


def _incident_snapshot(incident):
    fields = (
        "id",
        "latitude",
        "longitude",
        "conscious",
        "breathing",
        "breathing_confirmed",
        "heavy_bleeding",
        "suspected_head_injury",
        "patient_count",
    )

    return {
        field: _value(incident, field)
        for field in fields
    }


def _hospital_snapshot(hospital):
    fields = (
        "id",
        "latitude",
        "longitude",
        "trauma_level",
        "available_trauma_beds",
        "available_er_bays",
        "is_diverted",
    )

    snapshot = {
        field: _value(hospital, field)
        for field in fields
    }

    snapshot["capabilities"] = _value(hospital, "capabilities")

    for field in (
        "beds_updated_at",
        "capabilities_updated_at",
        "diversion_updated_at",
    ):
        snapshot[field] = _serialize_datetime(
            _value(hospital, field)
        )

    return snapshot


def _ranking_snapshot(ranking):
    """Keep stable ranking identity and order, excluding volatile estimates."""
    return [
        {
            "hospital_id": item.get("hospital_id"),
            "hospital_name": item.get("hospital_name"),
            "rank": item.get("rank"),
            "base_eta_min": item.get("base_eta_min"),
        }
        for item in (ranking or [])
    ]


def _route_snapshot(route):
    """
    Preserve route decisions and ETA legs while normalizing nested rankings.

    Stabilization-first routes contain a separate ranking inside leg_2.
    That ranking must receive the same normalization as the top-level one.
    """
    if route is None:
        return None

    snapshot = dict(route)

    leg_2 = snapshot.get("leg_2")

    if isinstance(leg_2, dict):
        stable_leg_2 = dict(leg_2)

        stable_leg_2["ranking"] = _ranking_snapshot(
            leg_2.get("ranking", [])
        )

        snapshot["leg_2"] = stable_leg_2

    return snapshot


def generate_evaluation_fingerprint(
    result: dict,
    incident=None,
    hospitals=None,
) -> str:
    direct_bypass = result.get("direct_bypass_alternative")

    stable_bypass = None

    if direct_bypass:
        stable_bypass = {
            "destination_hospital_id": direct_bypass.get(
                "destination_hospital_id"
            ),
            "eta_min": direct_bypass.get("eta_min"),
            "ranking": _ranking_snapshot(
                direct_bypass.get("ranking", [])
            ),
        }

    fingerprint_payload = {
        "trigger": result.get("trigger"),
        "route": _route_snapshot(result.get("route")),
        "ranking": _ranking_snapshot(result.get("ranking", [])),
        "rejections": result.get("rejections", []),
        "eligible_definitive_hospital_ids": result.get(
            "eligible_definitive_hospital_ids", []
        ),
        "eligible_stabilization_hospital_ids": result.get(
            "eligible_stabilization_hospital_ids", []
        ),
        "direct_bypass_alternative": stable_bypass,
        "incident": (
            _incident_snapshot(incident)
            if incident is not None
            else None
        ),
        "hospitals": (
            sorted(
                [_hospital_snapshot(h) for h in hospitals],
                key=lambda item: item["id"],
            )
            if hospitals is not None
            else None
        ),
    }

    canonical_json = json.dumps(
        fingerprint_payload,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    )

    return hashlib.sha256(
        canonical_json.encode("utf-8")
    ).hexdigest()
