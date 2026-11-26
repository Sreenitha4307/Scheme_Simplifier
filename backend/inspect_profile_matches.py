import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR.parent / "dataset" / "profile_condition_matches.json"


with open(INPUT_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)


print("\n========== MATCHING RESULT INSPECTION ==========")

potentially_eligible = [
    s for s in schemes
    if s["scheme_status"] == "POTENTIALLY ELIGIBLE"
]

more_information = [
    s for s in schemes
    if s["scheme_status"] == "MORE INFORMATION REQUIRED"
]

not_matching = [
    s for s in schemes
    if s["scheme_status"] == "NOT MATCHING"
]


print("\nPOTENTIALLY ELIGIBLE SCHEMES")

for scheme in potentially_eligible:
    print("\nScheme:", scheme["scheme_name"])

    for condition in scheme["condition_results"]:
        print(
            condition["status"],
            "|",
            condition["category"],
            "|",
            condition["condition"]
        )


print("\n\nFIRST 10 SCHEMES REQUIRING MORE INFORMATION")

for scheme in more_information[:10]:

    print("\n" + "=" * 75)

    print("Scheme:", scheme["scheme_name"])

    print("Matched:", scheme["matched_conditions"])
    print("Not Matched:", scheme["not_matched_conditions"])
    print("Unknown:", scheme["unknown_conditions"])

    print("\nUnknown conditions:")

    for condition in scheme["condition_results"]:

        if condition["status"] == "UNKNOWN":

            print(
                "-",
                condition["condition"]
            )


print("\n\nFIRST 10 NOT MATCHING SCHEMES")

for scheme in not_matching[:10]:

    print("\nScheme:", scheme["scheme_name"])

    for condition in scheme["condition_results"]:

        if condition["status"] == "NOT MATCHED":

            print(
                "Failed condition:",
                condition["condition"]
            )


print("\n========== INSPECTION COMPLETED ==========")