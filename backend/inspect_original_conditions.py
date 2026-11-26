import json
from pathlib import Path

INPUT_PATH = Path("../dataset/extracted_conditions.json")

TARGETS = [
    "Deendayal Antyodaya Yojana - National Rural Livelihoods Mission",
    "Samarth-Respite Care Scheme",
    "Pradhan Mantri Ujjwala Yojana 2.0"
]


def main():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        schemes = json.load(file)

    for target in TARGETS:

        matches = [
            scheme for scheme in schemes
            if scheme["scheme_name"].strip().lower()
            == target.strip().lower()
        ]

        for scheme in matches:

            print("\n" + "=" * 100)
            print("SCHEME:", scheme["scheme_name"])

            print("\n========== ORIGINAL ELIGIBILITY TEXT ==========")

            print(
                scheme.get(
                    "original_eligibility_text",
                    "Not available"
                )
            )

            print("\n========== EXTRACTED GROUPS ==========")

            for index, group in enumerate(
                scheme["condition_groups"], 1
            ):

                print(f"\nGROUP {index}")
                print("PARENT:", group["parent_condition"])

                for item in group["subconditions"]:
                    print("  -", item)

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    main()