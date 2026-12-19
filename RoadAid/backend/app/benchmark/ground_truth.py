
import random


DEFAULT_ALPHA = 1.0
SUPPORTED_ALPHA_VALUES = (0.5, 1.0, 1.5)

BED_FULL_PROBABILITY = 0.30
SPECIALIST_ABSENT_PROBABILITY = 0.12

FAILURE_ONSET_HOURS = 3.0
DOUBLED_FAILURE_THRESHOLD_HOURS = 6.0
MAX_GROUND_TRUTH_AGE_HOURS = 8.0


def _failure_probability(data_age_hours, base_probability, alpha):
    """Calculate hidden failure probability from independent data age."""
    if data_age_hours <= FAILURE_ONSET_HOURS:
        return 0.0

    multiplier = (
        2.0
        if data_age_hours > DOUBLED_FAILURE_THRESHOLD_HOURS
        else 1.0
    )

    return min(1.0, base_probability * multiplier * alpha)


def generate_ground_truth(
    hospitals,
    incident,
    seed=42,
    alpha=DEFAULT_ALPHA,
):
    """
    Generate independent synthetic operational ground truth.

    Bed and specialist data ages are generated independently.
    Hidden failures do not depend on RoadAid confidence scores
    or hospital capability tier.

    This is benchmark simulation data, not live hospital telemetry.
    """
    if alpha not in SUPPORTED_ALPHA_VALUES:
        raise ValueError(
            f"alpha must be one of {SUPPORTED_ALPHA_VALUES}"
        )

    rng = random.Random(seed)
    outcomes = {}

    required_capabilities = (
        {"neurosurgery", "ct_scan"}
        if incident.suspected_head_injury is True
        else set()
    )

    for hospital in hospitals:
        # Independent operational data ages.
        bed_data_age_hours = rng.uniform(
            0.0,
            MAX_GROUND_TRUTH_AGE_HOURS,
        )

        specialist_data_age_hours = rng.uniform(
            0.0,
            MAX_GROUND_TRUTH_AGE_HOURS,
        )

        bed_probability = _failure_probability(
            bed_data_age_hours,
            BED_FULL_PROBABILITY,
            alpha,
        )

        specialist_probability = _failure_probability(
            specialist_data_age_hours,
            SPECIALIST_ABSENT_PROBABILITY,
            alpha,
        )

        # Independent hidden operational failures.
        bed_full = rng.random() < bed_probability
        specialist_absent = (
            rng.random() < specialist_probability
        )

        missing_capabilities = sorted(
            capability
            for capability in required_capabilities
            if not hospital.capabilities.get(capability, False)
        )

        reasons = []

        if hospital.is_diverted:
            reasons.append("GROUND_TRUTH_DIVERTED")

        if hospital.available_trauma_beds < 1 or bed_full:
            reasons.append("GROUND_TRUTH_NO_BEDS")

        if missing_capabilities:
            reasons.append("GROUND_TRUTH_MISSING_CAPABILITY")

        if required_capabilities and specialist_absent:
            reasons.append("GROUND_TRUTH_SPECIALIST_ABSENT")

        outcomes[hospital.id] = {
            "hospital_id": hospital.id,
            "alpha": alpha,

            # Kept for compatibility and convenient reporting.
            "data_age_hours": round(
                max(
                    bed_data_age_hours,
                    specialist_data_age_hours,
                ),
                3,
            ),

            "bed_data_age_hours": round(
                bed_data_age_hours,
                3,
            ),
            "specialist_data_age_hours": round(
                specialist_data_age_hours,
                3,
            ),

            "bed_full_probability": bed_probability,
            "specialist_absent_probability": specialist_probability,

            "bed_full": bed_full,
            "specialist_absent": specialist_absent,

            "required_capabilities": sorted(required_capabilities),
            "missing_capabilities": missing_capabilities,

            "available": len(reasons) == 0,
            "reasons": reasons,
        }

    return outcomes


def evaluate_destination(destination_hospital_id, ground_truth):
    """
    Evaluate a selected definitive destination against ground truth.
    """
    if destination_hospital_id is None:
        return {
            "destination_hospital_id": None,
            "success": False,
            "reasons": ["NO_DEFINITIVE_DESTINATION"],
        }

    outcome = ground_truth.get(destination_hospital_id)

    if outcome is None:
        return {
            "destination_hospital_id": destination_hospital_id,
            "success": False,
            "reasons": ["UNKNOWN_DESTINATION"],
        }

    return {
        "destination_hospital_id": destination_hospital_id,
        "success": outcome["available"],
        "reasons": list(outcome["reasons"]),
    }
