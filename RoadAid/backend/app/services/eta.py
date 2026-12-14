
from math import asin, cos, radians, sin, sqrt

from app.engine.config import CONFIG


def haversine_distance_km(origin, destination):
    """Calculate straight-line distance between two coordinate pairs."""
    lat1, lon1 = origin
    lat2, lon2 = destination

    for latitude, longitude in (origin, destination):
        if not -90 <= latitude <= 90:
            raise ValueError("Latitude must be between -90 and 90.")
        if not -180 <= longitude <= 180:
            raise ValueError("Longitude must be between -180 and 180.")

    lat1, lon1, lat2, lon2 = map(
        radians, (lat1, lon1, lat2, lon2)
    )

    delta_lat = lat2 - lat1
    delta_lon = lon2 - lon1

    a = (
        sin(delta_lat / 2) ** 2
        + cos(lat1) * cos(lat2) * sin(delta_lon / 2) ** 2
    )

    return 6371.0 * 2 * asin(sqrt(a))


def calculate_eta(
    source_id,
    destination_id,
    coordinates,
    osrm_matrix=None,
):
    """
    Calculate travel time in minutes.

    OSRM matrix format:
    {
        "durations_seconds": {
            "1": {"2": 1800}
        }
    }

    Coordinates format:
    {
        1: (latitude, longitude),
        2: (latitude, longitude)
    }

    Returns:
    {
        "eta_min": float,
        "source": "OSRM" or "HAVERSINE_FALLBACK",
        "distance_km": float
    }
    """
    if source_id not in coordinates:
        raise ValueError(f"Missing coordinates for source {source_id}")

    if destination_id not in coordinates:
        raise ValueError(
            f"Missing coordinates for destination {destination_id}"
        )

    origin = coordinates[source_id]
    destination = coordinates[destination_id]

    distance_km = haversine_distance_km(origin, destination)

    # A route from a location to itself takes zero minutes.
    if source_id == destination_id:
        return {
            "eta_min": 0.0,
            "source": "SAME_LOCATION",
            "distance_km": 0.0,
        }

    # Prefer a valid OSRM duration when available.
    if osrm_matrix:
        durations = osrm_matrix.get("durations_seconds", {})
        source_routes = durations.get(str(source_id), {})
        duration_seconds = source_routes.get(str(destination_id))

        if (
            isinstance(duration_seconds, (int, float))
            and not isinstance(duration_seconds, bool)
            and duration_seconds >= 0
        ):
            return {
                "eta_min": duration_seconds / 60.0,
                "source": "OSRM",
                "distance_km": distance_km,
            }

    # Fallback: approximate road distance and travel time.
    estimated_road_distance = (
        distance_km * CONFIG.haversine_detour_factor
    )

    eta_minutes = (
        estimated_road_distance / CONFIG.fallback_speed_kmh
    ) * 60.0

    return {
        "eta_min": eta_minutes,
        "source": "HAVERSINE_FALLBACK",
        "distance_km": distance_km,
    }
