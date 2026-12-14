
from dataclasses import dataclass


@dataclass(frozen=True)
class RoutingConfig:
    # Stabilization rules
    stabilize_eta_threshold_min: float = 25.0
    stabilization_dwell_min: float = 20.0

    # Redirect penalties
    wasted_er_dwell_min: float = 30.0
    single_facility_fallback_min: float = 60.0

    # Routing assumptions
    off_highway_threshold_m: float = 500.0
    off_highway_access_offset_min: float = 4.0
    haversine_detour_factor: float = 1.25
    fallback_speed_kmh: float = 45.0

    # Operational data confidence
    bed_decay_rate_per_hour: float = 0.30
    capability_decay_rate_per_hour: float = 0.05
    hard_staleness_cutoff_hours: float = 8.0

    # Simulation
    hidden_failure_onset_hours: float = 3.0

    # Duplicate report detection
    duplicate_merge_radius_m: float = 250.0
    duplicate_merge_window_min: float = 10.0

    # Primary prototype contract
    supported_patient_count: int = 1


CONFIG = RoutingConfig()
