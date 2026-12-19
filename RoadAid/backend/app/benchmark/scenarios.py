
import random
from datetime import datetime, timezone
from types import SimpleNamespace


DEFAULT_SEED = 42
DEFAULT_SCENARIO_COUNT = 200

# Synthetic coordinate envelope for benchmark generation.
# These are not verified road or crash coordinates.
CORRIDOR_BOUNDS = {
    "min_latitude": 16.0,
    "max_latitude": 17.2,
    "min_longitude": 78.3,
    "max_longitude": 78.9,
}


def generate_scenarios(
    count: int = DEFAULT_SCENARIO_COUNT,
    seed: int = DEFAULT_SEED,
    now: datetime | None = None,
) -> list[SimpleNamespace]:
    """Generate deterministic synthetic single-patient incidents."""

    if isinstance(count, bool) or not isinstance(count, int) or count < 1:
        raise ValueError("count must be a positive integer.")

    if isinstance(seed, bool) or not isinstance(seed, int):
        raise ValueError("seed must be an integer.")

    now = now or datetime.now(timezone.utc)

    if now.tzinfo is None:
        raise ValueError("now must be timezone-aware.")

    rng = random.Random(seed)
    scenarios = []

    for index in range(1, count + 1):
        # More samples in the southern half of the synthetic envelope.
        # This is a benchmark sampling assumption, not crash-frequency data.
        if rng.random() < 0.60:
            latitude = rng.uniform(16.0, 16.65)
        else:
            latitude = rng.uniform(16.65, 17.2)

        longitude = rng.uniform(
            CORRIDOR_BOUNDS["min_longitude"],
            CORRIDOR_BOUNDS["max_longitude"],
        )

        incident = SimpleNamespace(
            id=index,
            incident_code=f"BENCH-{index:04d}",
            latitude=latitude,
            longitude=longitude,
            conscious=rng.choice([True, False, None]),
            breathing=rng.choices(
                [True, False, None],
                weights=[0.55, 0.25, 0.20],
                k=1,
            )[0],
            breathing_confirmed=None,
            breathing_confirmed_at=None,
            heavy_bleeding=rng.choices(
                [True, False, None],
                weights=[0.20, 0.65, 0.15],
                k=1,
            )[0],
            suspected_head_injury=rng.choices(
                [True, False, None],
                weights=[0.20, 0.65, 0.15],
                k=1,
            )[0],
            patient_count=1,
            description="Synthetic benchmark incident.",
            status="reported",
            created_at=now,
        )

        scenarios.append(
            SimpleNamespace(
                scenario_id=f"SCN-{index:04d}",
                incident=incident,
            )
        )

    return scenarios
