
import json

import pytest

from app.services.eta_matrix import (
    load_osrm_matrix,
    save_normalized_matrix,
)


def write_osrm_response(tmp_path, data):
    path = tmp_path / "osrm_response.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def test_load_osrm_matrix_converts_native_response(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {
            "code": "Ok",
            "durations": [
                [0, 1800],
                [2100, 0],
            ],
        },
    )

    result = load_osrm_matrix(path, [101, 202])

    assert result["durations_seconds"]["101"]["202"] == 1800
    assert result["durations_seconds"]["202"]["101"] == 2100


def test_null_duration_is_preserved(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {
            "code": "Ok",
            "durations": [
                [0, None],
                [2100, 0],
            ],
        },
    )

    result = load_osrm_matrix(path, [101, 202])

    assert result["durations_seconds"]["101"]["202"] is None


def test_invalid_osrm_response_code_is_rejected(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {"code": "NoTable", "durations": []},
    )

    with pytest.raises(ValueError, match="not successful"):
        load_osrm_matrix(path, [101])


def test_matrix_row_count_must_match_location_ids(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {"code": "Ok", "durations": [[0]]},
    )

    with pytest.raises(ValueError, match="row count"):
        load_osrm_matrix(path, [101, 202])


def test_matrix_must_be_square(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {
            "code": "Ok",
            "durations": [
                [0, 1800],
                [2100],
            ],
        },
    )

    with pytest.raises(ValueError, match="invalid size"):
        load_osrm_matrix(path, [101, 202])


def test_negative_duration_is_rejected(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {
            "code": "Ok",
            "durations": [
                [0, -10],
                [2100, 0],
            ],
        },
    )

    with pytest.raises(ValueError, match="non-negative"):
        load_osrm_matrix(path, [101, 202])


def test_duplicate_location_ids_are_rejected(tmp_path):
    path = write_osrm_response(
        tmp_path,
        {
            "code": "Ok",
            "durations": [[0, 10], [10, 0]],
        },
    )

    with pytest.raises(ValueError, match="unique"):
        load_osrm_matrix(path, [101, 101])


def test_save_normalized_matrix(tmp_path):
    matrix = {
        "durations_seconds": {
            "101": {"101": 0, "202": 1800},
            "202": {"101": 2100, "202": 0},
        }
    }

    output_path = tmp_path / "data" / "eta_matrix.json"
    saved_path = save_normalized_matrix(matrix, output_path)

    assert saved_path.exists()

    saved_data = json.loads(saved_path.read_text(encoding="utf-8"))

    assert saved_data == matrix
