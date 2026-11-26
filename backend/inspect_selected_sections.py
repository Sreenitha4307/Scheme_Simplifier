import json
from pathlib import Path

DATA_PATH = Path("../dataset/extracted_conditions.json")

TARGETS = [
    "GEN-NEXT Support for Innovative Startups",
    "ICAR Junior Research Fellowship",
    "Startup India Seed Fund Scheme",
    "Unemployed Youth Employment Generation Programme",
    "Ishan Uday"
]

with open(DATA_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

print("\n========== SELECTED SECTION INSPECTION ==========\n")

for scheme in schemes:

    scheme_name = scheme.get("scheme_name", "")

    if not any(target.lower() in scheme_name.lower() for target in TARGETS):
        continue

    print("\n" + "=" * 100)
    print("SCHEME:", scheme_name)
    print("=" * 100)

    for section in scheme.get("sections", []):

        groups = section.get("condition_groups", [])

        if not groups:
            continue

        print("\nSECTION:", section.get("section_heading", "Unknown"))
        print("-" * 100)

        for index, group in enumerate(groups, 1):

            print(f"\nCondition Group {index}")
            print("Parent:", group.get("parent_condition", ""))

            children = group.get("subconditions", [])

            if children:
                print("Subconditions:")

                for child_index, child in enumerate(children, 1):
                    print(f"  {child_index}. {child}")

            else:
                print("Subconditions: None")

            print(
                "Manual Review:",
                group.get("requires_manual_review", False)
            )

print("\n========== INSPECTION COMPLETED ==========")