
import pytest

from app.services.eta import calculate_eta, haversine_distance_km


COORDINATES = {
    1: (17.3850, 78.4867),
    2: (17.4500, 78.5000),
}


def test_haversine_distance_is_positive():
    distance = haversine_distance_km(
        COORDINATES[1],
        COORDINATES[2],
    )

    assert distance > 0


def test_osrm_duration_is_preferred():
    matrix = {
        "durations_seconds": {
            "1": {
                "2": 1800,
            }
        }
    }

    result = calculate_eta(1, 2, COORDINATES, matrix)

    assert result["eta_min"] == 30
    assert result["source"] == "OSRM"


def test_missing_osrm_route_uses_fallback():
    result = calculate_eta(1, 2, COORDINATES, {})

    assert result["source"] == "HAVERSINE_FALLBACK"
    assert result["eta_min"] > 0


def test_null_osrm_duration_uses_fallback():
    matrix = {
        "durations_seconds": {
            "1": {
                "2": None,
            }
        }
    }

    result = calculate_eta(1, 2, COORDINATES, matrix)

    assert result["source"] == "HAVERSINE_FALLBACK"


def test_same_location_returns_zero():
    result = calculate_eta(1, 1, COORDINATES)

    assert result["eta_min"] == 0
    assert result["source"] == "SAME_LOCATION"


def test_missing_coordinates_raise_error():
    with pytest.raises(ValueError, match="Missing coordinates"):
        calculate_eta(1, 3, COORDINATES)


def test_invalid_coordinates_are_rejected():
    with pytest.raises(ValueError, match="Latitude"):
        haversine_distance_km(
            (95, 78.4867),
            (17.4500, 78.5000),
        )
