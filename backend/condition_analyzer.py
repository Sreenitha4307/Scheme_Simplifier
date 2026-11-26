import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR.parent / "dataset" / "extracted_conditions.json"

OUTPUT_PATH = BASE_DIR.parent / "dataset" / "analyzed_conditions.json"


PREFERENCE_PATTERNS = [
    r"\bpreference is given\b",
    r"\bpreference will be given\b",
    r"\bpreferably\b",
    r"\bpreferred\b",
    r"\bpriority will be given\b",
    r"\bpriority is given\b",
    r"\bpriority shall be given\b",
    r"\bpreference may be given\b"
]


DOCUMENT_PATTERNS = [
    r"\bcertificate\b",
    r"\bdocuments?\b",
    r"\bproof of\b",
    r"\bsubmit\b",
    r"\bsubmission of\b",
    r"\bidentity card\b",
    r"\baadhaar card\b",
    r"\bapplication form\b",
    r"\bletter of recommendation\b",
    r"\bland records\b",
    r"\bmedical records\b",
    r"\bprovide .*?certificate\b"
]


INSTITUTIONAL_PATTERNS = [
    r"\binstitution\b",
    r"\borganization\b",
    r"\benterprise\b",
    r"\bcompany\b",
    r"\bregistered society\b",
    r"\bcooperative society\b",
    r"\bself[- ]help group\b",
    r"\bshgs?\b",
    r"\bmsmes?\b",
    r"\bregistered with\b",
    r"\bapproved by\b",
    r"\brecognized by\b",
    r"\blicensed by\b",
    r"\bunit should\b",
    r"\bfactory\b",
    r"\bfederation\b"
]


MANDATORY_PATTERNS = [
    r"\bmust\b",
    r"\bshould\b",
    r"\bshall\b",
    r"\bis required to\b",
    r"\bare required to\b",
    r"\bneeds to\b",
    r"\bneed to\b",
    r"\bonly eligible\b",
    r"\beligible only\b",
    r"\bwill be eligible\b",
    r"\bhas to\b",
    r"\bhave to\b",
    r"\bmust not\b",
    r"\bshould not\b",
    r"\bshall not\b",
    r"\bnot eligible\b",
    r"\beligibility criteria\b",
    r"\bapplicant must\b",
    r"\bapplicant should\b",
    r"\bbeneficiary should\b"
]


DESCRIPTIVE_PATTERNS = [
    r"^the scheme provides\b",
    r"^the scheme aims\b",
    r"^the objective of\b",
    r"^the purpose of\b",
    r"^financial assistance is provided\b",
    r"^the scheme offers\b",
    r"^the scheme intends\b",
    r"^this scheme provides\b",
    r"^under this scheme,? beneficiaries receive\b"
]


MANUAL_VERIFICATION_PATTERNS = [
    r"\bphysical survey\b",
    r"\bfield verification\b",
    r"\bverified by\b",
    r"\bverification by\b",
    r"\bsubject to approval\b",
    r"\bsubject to inspection\b",
    r"\bto be certified by\b",
    r"\bidentified by the authorities\b",
    r"\bidentified through\b",
    r"\bcertified by the authorities\b",
    r"\bapproval of the department\b",
    r"\bcommittee approval\b"
]


COMPOUND_PATTERNS = [
    r"\band\b",
    r"\bor\b",
    r"\bas well as\b",
    r"\bprovided that\b",
    r"\bsubject to\b",
    r"\bin addition to\b",
    r"\beither\b",
    r"\bneither\b",
    r"\bboth\b"
]


def normalize_text(text):

    if not text:
        return ""

    text = str(text).lower()

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def contains_pattern(text, patterns):

    for pattern in patterns:

        if re.search(pattern, text, re.IGNORECASE):
            return True

    return False


def classify_condition(sentence):

    text = normalize_text(sentence)

    if not text:
        return {
            "condition_type": "UNKNOWN",
            "verification_required": True,
            "is_compound": False,
            "reason": "Empty condition"
        }

    preference = contains_pattern(
        text,
        PREFERENCE_PATTERNS
    )

    document = contains_pattern(
        text,
        DOCUMENT_PATTERNS
    )

    institutional = contains_pattern(
        text,
        INSTITUTIONAL_PATTERNS
    )

    mandatory = contains_pattern(
        text,
        MANDATORY_PATTERNS
    )

    descriptive = contains_pattern(
        text,
        DESCRIPTIVE_PATTERNS
    )

    manual = contains_pattern(
        text,
        MANUAL_VERIFICATION_PATTERNS
    )

    compound = contains_pattern(
        text,
        COMPOUND_PATTERNS
    )

    # Preference conditions should not be treated as mandatory.
    if preference:

        condition_type = "PREFERENCE"

        reason = "The sentence indicates preference or priority."

    # Descriptive statements are not eligibility requirements.
    elif descriptive and not mandatory:

        condition_type = "DESCRIPTIVE"

        reason = "The sentence describes the scheme."

    # Institutional conditions need organization-level verification.
    elif institutional and mandatory:

        condition_type = "INSTITUTIONAL"

        reason = "The condition requires institutional or organizational verification."

    # Document-related requirements.
    elif document and mandatory:

        condition_type = "DOCUMENTATION"

        reason = "The condition refers to documents or supporting evidence."

    # Explicit mandatory requirements.
    elif mandatory:

        condition_type = "MANDATORY"

        reason = "The sentence contains mandatory eligibility language."

    # Conditions without clear classification.
    else:

        condition_type = "REQUIRES_REVIEW"

        reason = "The sentence requires further analysis."

    verification_required = (
        manual
        or condition_type in [
            "INSTITUTIONAL",
            "DOCUMENTATION",
            "REQUIRES_REVIEW"
        ]
    )

    return {

        "condition_type": condition_type,

        "verification_required": verification_required,

        "is_compound": compound,

        "reason": reason

    }


def analyze_scheme(scheme):

    eligibility = scheme.get(
        "eligibility_conditions",
        {}
    )

    sentences = eligibility.get(
        "condition_sentences",
        []
    )

    analyzed = []

    for index, sentence in enumerate(sentences, start=1):

        classification = classify_condition(sentence)

        analyzed.append({

            "condition_id": index,

            "condition_text": sentence,

            "condition_type": classification["condition_type"],

            "verification_required": classification["verification_required"],

            "is_compound": classification["is_compound"],

            "reason": classification["reason"],

            "matching_status": "NOT EVALUATED"

        })

    return {

        "scheme_name": scheme.get("scheme_name"),

        "beneficiary_type": scheme.get("beneficiary_type"),

        "total_conditions": len(analyzed),

        "conditions": analyzed

    }


def process_all_schemes():

    if not INPUT_PATH.exists():

        raise FileNotFoundError(
            f"Input file not found: {INPUT_PATH}"
        )

    with open(
        INPUT_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        schemes = json.load(file)

    analyzed_schemes = []

    type_counts = {}

    total_conditions = 0

    compound_count = 0

    verification_count = 0

    for scheme in schemes:

        result = analyze_scheme(scheme)

        analyzed_schemes.append(result)

        total_conditions += result["total_conditions"]

        for condition in result["conditions"]:

            category = condition["condition_type"]

            type_counts[category] = (
                type_counts.get(category, 0) + 1
            )

            if condition["is_compound"]:
                compound_count += 1

            if condition["verification_required"]:
                verification_count += 1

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
            analyzed_schemes,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== CONDITION ANALYSIS COMPLETED ==========")

    print("Total schemes analyzed:", len(analyzed_schemes))

    print("Total conditions analyzed:", total_conditions)

    print("Compound conditions:", compound_count)

    print("Conditions requiring verification:", verification_count)

    print("\n========== CONDITION TYPE COUNTS ==========")

    for category, count in sorted(
        type_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        print(f"{category}: {count}")

    print("\nOutput saved successfully!")

    print("Output file:", OUTPUT_PATH.resolve())


if __name__ == "__main__":

    process_all_schemes()