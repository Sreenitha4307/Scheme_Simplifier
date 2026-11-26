import sqlite3
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "schemes.db"
RESULT_PATH = BASE_DIR.parent / "dataset" / "scheme_recommendations.json"


def inspect_schemes():

    with open(RESULT_PATH, "r", encoding="utf-8") as file:
        recommendations = json.load(file)

    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row

    potential_schemes = [
        item for item in recommendations
        if item.get("status") == "Potentially Eligible"
    ]

    print("\n========== POTENTIALLY ELIGIBLE SCHEMES ==========")
    print("Total:", len(potential_schemes))

    for index, item in enumerate(potential_schemes, start=1):

        print("\n" + "=" * 65)
        print(f"SCHEME {index}: {item.get('scheme_name')}")

        cursor = conn.execute(
            "SELECT * FROM schemes WHERE name = ?",
            (item.get("scheme_name"),)
        )

        scheme = cursor.fetchone()

        if scheme is None:
            print("Scheme details not found in database.")
            continue

        print("\nBeneficiary Type:")
        print(scheme["beneficiary_type"])

        print("\nEligibility Conditions:")
        print(scheme["eligibility_text"])

        print("\nStructured Eligibility:")

        fields = [
            "eligibility_age_min",
            "eligibility_age_max",
            "eligibility_gender",
            "eligibility_caste",
            "eligibility_income_max",
            "eligibility_residence",
            "eligibility_state",
            "eligibility_disability",
            "eligibility_bpl"
        ]

        for field in fields:
            print(f"{field}: {scheme[field]}")

        print("\nReasons:")
        for reason in item.get("reasons", []):
            print("-", reason)

        print("\nMissing Information:")
        print(item.get("missing_information", []))

        print("\nAdditional Requirements:")
        print(item.get("additional_requirements", []))

        print("\nOfficial URL:")
        print(scheme["official_url"])

        print("\nApplication URL:")
        print(scheme["apply_url"])

    conn.close()


if __name__ == "__main__":
    inspect_schemes()