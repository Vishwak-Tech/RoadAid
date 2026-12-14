
import json
from pathlib import Path

file_path = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "hospital_candidates.json"
)

with file_path.open("r", encoding="utf-8") as file:
    candidates = json.load(file)

candidate_ids = [item["candidate_id"] for item in candidates]

print(f"Valid JSON: {len(candidates)} candidates")
print(f"IDs unique: {len(candidate_ids) == len(set(candidate_ids))}")
