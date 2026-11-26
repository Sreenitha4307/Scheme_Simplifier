import json
from pathlib import Path

INPUT_PATH = Path("../dataset/extracted_conditions.json")

SCHEME_NAMES = [
    "Ishan Uday",
    "Assistance to Training Institutions Scheme",
    "Award Winning Tiatr Festival",
    "Certification Program for Goan IT Professionals"
]


def inspect():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        schemes = json.load(file)

    for search_name in SCHEME_NAMES:

        matches = [
            scheme for scheme in schemes
            if search_name.lower() in scheme["scheme_name"].lower()
        ]

        for scheme in matches:

            print("\n" + "=" * 110)
            print("SCHEME:", scheme["scheme_name"])
            print("=" * 110)

            for section in scheme.get("sections", []):

                print("\nSECTION TYPE:", section["section_type"])
                print("SECTION HEADING:", section["section_heading"])
                print("-" * 90)

                for index, group in enumerate(
                    section["condition_groups"], 1
                ):

                    print(f"\nGroup {index}:")
                    print("Parent:", group["parent_condition"])

                    for child_index, child in enumerate(
                        group["subconditions"], 1
                    ):

                        print(f"  {child_index}. {child}")


if __name__ == "__main__":
    inspect()