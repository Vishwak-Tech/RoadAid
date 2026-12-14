
from app.engine.config import CONFIG


def main():
    print("RoadAid routing configuration loaded successfully.")
    print(f"Stabilization threshold: {CONFIG.stabilize_eta_threshold_min} min")
    print(f"Hard staleness cutoff: {CONFIG.hard_staleness_cutoff_hours} hours")
    print(f"Duplicate merge radius: {CONFIG.duplicate_merge_radius_m} metres")
    print(f"Supported patient count: {CONFIG.supported_patient_count}")


if __name__ == "__main__":
    main()
