import json
from pathlib import Path

DATA_PATH = Path("../dataset/extracted_conditions.json")

with open(DATA_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

total_flagged = 0

print("\n========== INCOMPLETE CONDITIONS REPORT ==========\n")

for scheme in schemes:

    for section in scheme.get("sections", []):

        for group in section.get("condition_groups", []):

            if group.get("requires_manual_review"):

                total_flagged += 1

                print("Scheme:", scheme["scheme_name"])
                print("Section:", section["section_heading"])
                print("Condition:", group["parent_condition"])
                print("Reason:", group["review_reason"])
                print("-" * 100)

print("\nTotal conditions flagged:", total_flagged)