import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

PROFILE_PATH = BASE_DIR.parent / "dataset" / "citizen_profile.json"
CONDITIONS_PATH = BASE_DIR.parent / "dataset" / "extracted_conditions.json"
OUTPUT_PATH = BASE_DIR.parent / "dataset" / "profile_condition_matches.json"


def load_json(path):

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize(value):

    if value is None:
        return ""

    return re.sub(r"\s+", " ", str(value).strip().lower())


def evaluate_age(sentence, profile):

    age = profile.get("age")

    if age is None:
        return None

    try:
        age = float(age)
    except (ValueError, TypeError):
        return None

    text = normalize(sentence)

    if not re.search(r"\b(age|aged|years? old)\b", text):
        return None

    patterns = [
        (r"\b(?:at least|minimum of|minimum age of)\s*(\d+)\s*years?\b", "min"),
        (r"\b(?:above|over|more than)\s*(\d+)\s*years?\b", "greater"),
        (r"\b(?:below|under|less than)\s*(\d+)\s*years?\b", "less"),
        (r"\b(?:maximum age of|not more than|up to)\s*(\d+)\s*years?\b", "max"),
        (r"\bbetween\s*(\d+)\s*and\s*(\d+)\s*years?\b", "between"),
        (r"\b(\d+)\s*years?\s*or more\b", "min")
    ]

    for pattern, condition_type in patterns:

        match = re.search(pattern, text)

        if not match:
            continue

        if condition_type == "min":
            return age >= float(match.group(1))

        if condition_type == "greater":
            return age > float(match.group(1))

        if condition_type == "less":
            return age < float(match.group(1))

        if condition_type == "max":
            return age <= float(match.group(1))

        if condition_type == "between":
            minimum = float(match.group(1))
            maximum = float(match.group(2))
            return minimum <= age <= maximum

    return None


def parse_money(value):

    text = normalize(value)

    if not text:
        return None

    text = text.replace(",", "").replace("₹", "").replace("rs.", "")
    text = text.replace("rupees", "").replace("rupee", "").strip()

    match = re.search(
        r"(\d+(?:\.\d+)?)\s*(crore|crores|lakh|lakhs|lac|lacs|thousand)?",
        text
    )

    if not match:
        return None

    amount = float(match.group(1))
    unit = match.group(2)

    if unit in ("lakh", "lakhs", "lac", "lacs"):
        amount *= 100000
    elif unit in ("crore", "crores"):
        amount *= 10000000
    elif unit == "thousand":
        amount *= 1000

    return amount


def evaluate_income(sentence, profile):

    income = profile.get("annual_income")

    if income is None:
        return None

    try:
        income = float(income)
    except (ValueError, TypeError):
        return None

    text = normalize(sentence)

    if not re.search(
        r"\b(income|earnings|annual family income|family income)\b",
        text
    ):
        return None

    patterns = [
        (r"(?:not exceed|does not exceed|not more than|up to|maximum of)\s*(?:rs\.?|₹)?\s*([\d,.]+\s*(?:crores?|lakhs?|lacs?|thousand)?)", "max"),
        (r"(?:less than|below)\s*(?:rs\.?|₹)?\s*([\d,.]+\s*(?:crores?|lakhs?|lacs?|thousand)?)", "less"),
        (r"(?:at least|minimum of|more than|above)\s*(?:rs\.?|₹)?\s*([\d,.]+\s*(?:crores?|lakhs?|lacs?|thousand)?)", "min")
    ]

    for pattern, condition_type in patterns:

        match = re.search(pattern, text)

        if not match:
            continue

        limit = parse_money(match.group(1))

        if limit is None:
            continue

        if condition_type == "max":
            return income <= limit

        if condition_type == "less":
            return income < limit

        if condition_type == "min":
            return income >= limit

    return None


def evaluate_state(sentence, profile):

    state = normalize(profile.get("state"))

    if not state:
        return None

    text = normalize(sentence)

    if state not in text:
        return None

    if re.search(
        r"\b(state|states|reside|residing|resident|residence|domicile)\b",
        text
    ):
        return True

    return None


def evaluate_condition(sentence, profile):

    evaluators = [
        ("age", evaluate_age),
        ("income", evaluate_income),
        ("state", evaluate_state)
    ]

    for category, evaluator in evaluators:

        result = evaluator(sentence, profile)

        if result is not None:

            return {
                "condition": sentence,
                "category": category,
                "status": "MATCHED" if result else "NOT MATCHED"
            }

    return {
        "condition": sentence,
        "category": "unclassified",
        "status": "UNKNOWN"
    }


def process_schemes():

    profile = load_json(PROFILE_PATH)

    schemes = load_json(CONDITIONS_PATH)

    results = []

    for scheme in schemes:

        conditions = scheme.get(
            "eligibility_conditions", {}
        )

        sentences = conditions.get(
            "condition_sentences", []
        )

        condition_results = []

        for sentence in sentences:

            result = evaluate_condition(
                sentence,
                profile
            )

            condition_results.append(result)

        matched = sum(
            1 for item in condition_results
            if item["status"] == "MATCHED"
        )

        not_matched = sum(
            1 for item in condition_results
            if item["status"] == "NOT MATCHED"
        )

        unknown = sum(
            1 for item in condition_results
            if item["status"] == "UNKNOWN"
        )

        if not_matched > 0:
            scheme_status = "NOT MATCHING"

        elif unknown > 0:
            scheme_status = "MORE INFORMATION REQUIRED"

        else:
            scheme_status = "POTENTIALLY ELIGIBLE"

        results.append({

            "scheme_name": scheme.get("scheme_name"),

            "beneficiary_type": scheme.get("beneficiary_type"),

            "scheme_status": scheme_status,

            "total_conditions": len(condition_results),

            "matched_conditions": matched,

            "not_matched_conditions": not_matched,

            "unknown_conditions": unknown,

            "condition_results": condition_results

        })

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== PROFILE CONDITION MATCHING COMPLETED ==========")

    print("Total schemes examined:", len(results))

    print(
        "Potentially Eligible:",
        sum(1 for x in results if x["scheme_status"] == "POTENTIALLY ELIGIBLE")
    )

    print(
        "More Information Required:",
        sum(1 for x in results if x["scheme_status"] == "MORE INFORMATION REQUIRED")
    )

    print(
        "Not Matching:",
        sum(1 for x in results if x["scheme_status"] == "NOT MATCHING")
    )

    print("\nOutput saved successfully!")

    print("Output file:", OUTPUT_PATH)


if __name__ == "__main__":
    process_schemes()
    