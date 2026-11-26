import json
from pathlib import Path

INPUT_PATH = Path("../dataset/extracted_conditions.json")

TARGET_SCHEMES = [
    "Coffee Development Programme",
    "Deendayal Antyodaya Yojana",
    "PM Street Vendor",
    "Pradhan Mantri Ujjwala Yojana",
    "Samarth-Respite Care"
]


def inspect_schemes():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        schemes = json.load(file)

    print("\n========== CONDITION GROUP INSPECTION ==========")

    for target in TARGET_SCHEMES:

        matches = [
            scheme for scheme in schemes
            if target.lower() in scheme["scheme_name"].lower()
        ]

        for scheme in matches[:2]:

            print("\n" + "=" * 90)
            print("SCHEME:", scheme["scheme_name"])
            print("BENEFICIARY:", scheme["beneficiary_type"])
            print("TOTAL GROUPS:", len(scheme["condition_groups"]))

            for index, group in enumerate(
                scheme["condition_groups"], 1
            ):

                print(f"\nGROUP {index}")
                print("PARENT:", group["parent_condition"])

                if group["subconditions"]:

                    print("RELATED SUBCONDITIONS:")

                    for subcondition in group["subconditions"]:
                        print("  -", subcondition)

                else:
                    print("RELATED SUBCONDITIONS: None")

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    inspect_schemes()