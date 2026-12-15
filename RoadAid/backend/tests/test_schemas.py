
import pytest
from pydantic import ValidationError

from app.schemas import IncidentCreate


def test_valid_incident_is_accepted():
    incident = IncidentCreate(
        latitude=17.385,
        longitude=78.4867,
        breathing=True,
        heavy_bleeding=False,
    )

    assert incident.latitude == 17.385
    assert incident.breathing is True
    assert incident.heavy_bleeding is False


def test_unknown_observations_remain_none():
    incident = IncidentCreate(
        latitude=17.385,
        longitude=78.4867,
    )

    assert incident.breathing is None
    assert incident.conscious is None
    assert incident.heavy_bleeding is None


def test_invalid_latitude_is_rejected():
    with pytest.raises(ValidationError):
        IncidentCreate(
            latitude=95,
            longitude=78.4867,
        )


def test_invalid_longitude_is_rejected():
    with pytest.raises(ValidationError):
        IncidentCreate(
            latitude=17.385,
            longitude=190,
        )


def test_multiple_patients_are_rejected():
    with pytest.raises(ValidationError):
        IncidentCreate(
            latitude=17.385,
            longitude=78.4867,
            patient_count=2,
        )


def test_description_length_is_limited():
    with pytest.raises(ValidationError):
        IncidentCreate(
            latitude=17.385,
            longitude=78.4867,
            description="x" * 2001,
        )
