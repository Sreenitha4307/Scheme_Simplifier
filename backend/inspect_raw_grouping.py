import csv
import json
from pathlib import Path


CSV_PATH = Path("../dataset/schemes/cleaned_schemes.csv")
JSON_PATH = Path("../dataset/extracted_conditions.json")

TARGET_SCHEMES = [
    "The West Bengal Incentive Scheme: Additional Incentive for Adventure Tour Operators",
    "Aaloo Ke Kufri Chipsona-1 Prabhed Ke Kshetra Vistaar Yojana",
    "Access to Knowledge for Technology Development and Dissemination (A2K+)",
    "Advance Authorisation(AA)",
    "AICTE - Scheme For Promoting Interests, Creativity And Ethics Among Students",
    "AICTE-Margdarshan scheme",
    "Annapurna Scheme: Seed Multiplication Programme",
    "Atal Shresth Shahar Yojna"
]


def load_original_schemes():

    schemes = {}

    with open(
        CSV_PATH,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            name = row.get("name", "").strip()

            if name in TARGET_SCHEMES:

                schemes[name] = row.get(
                    "eligibility_text",
                    ""
                )

    return schemes


def load_extracted_schemes():

    with open(
        JSON_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        data = json.load(file)

    return {
        scheme.get("scheme_name", ""): scheme
        for scheme in data
    }


def main():

    original = load_original_schemes()
    extracted = load_extracted_schemes()

    print("\n========== ORIGINAL SOURCE COMPARISON ==========")

    for scheme_name in TARGET_SCHEMES:

        print("\n" + "=" * 100)

        print("SCHEME:", scheme_name)

        print("\n---------- ORIGINAL ELIGIBILITY TEXT ----------")

        raw_text = original.get(scheme_name)

        if raw_text:
            print(raw_text[:5000])
        else:
            print("Original eligibility text not found.")

        print("\n---------- EXTRACTED CONDITION GROUPS ----------")

        scheme = extracted.get(scheme_name)

        if not scheme:
            print("Extracted scheme not found.")
            continue

        for section in scheme.get("sections", []):

            print("\nSECTION:", section.get("section_heading", ""))

            for group in section.get("condition_groups", []):

                parent = group.get("parent_condition", "")
                children = group.get("subconditions", [])

                print("\nPARENT:", parent)

                for index, child in enumerate(children, 1):
                    print(f"  CHILD {index}: {child}")

    print("\n========== COMPARISON COMPLETED ==========")


if __name__ == "__main__":
    main()