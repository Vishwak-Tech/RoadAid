
import json
from pathlib import Path


def load_osrm_matrix(file_path, location_ids):
    """
    Load a native OSRM Table API response and normalize it.

    location_ids must match the order of locations supplied
    to OSRM when the matrix was generated.

    Returns:
        {
            "durations_seconds": {
                "1": {"2": 1800.0}
            }
        }
    """
    path = Path(file_path)

    with path.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if data.get("code") != "Ok":
        raise ValueError(
            f"OSRM response is not successful: {data.get('code')}"
        )

    durations = data.get("durations")

    if not isinstance(durations, list):
        raise ValueError("OSRM response must contain a durations array.")

    if not isinstance(location_ids, list) or not location_ids:
        raise ValueError("location_ids must be a non-empty list.")

    if len(location_ids) != len(set(location_ids)):
        raise ValueError("location_ids must be unique.")

    expected_size = len(location_ids)

    if len(durations) != expected_size:
        raise ValueError("OSRM matrix row count does not match location_ids.")

    normalized = {}

    for row_index, row in enumerate(durations):
        if not isinstance(row, list) or len(row) != expected_size:
            raise ValueError(
                f"OSRM matrix row {row_index} has an invalid size."
            )

        source_id = str(location_ids[row_index])
        normalized[source_id] = {}

        for column_index, duration in enumerate(row):
            if duration is not None:
                if (
                    isinstance(duration, bool)
                    or not isinstance(duration, (int, float))
                    or duration < 0
                ):
                    raise ValueError(
                        "OSRM durations must be non-negative numbers or null."
                    )

            destination_id = str(location_ids[column_index])
            normalized[source_id][destination_id] = duration

    return {"durations_seconds": normalized}


def save_normalized_matrix(matrix, output_path):
    """Save a normalized matrix as JSON."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    with path.open("w", encoding="utf-8") as file:
        json.dump(matrix, file, indent=2)

    return path
