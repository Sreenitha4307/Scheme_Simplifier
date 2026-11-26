import json
import re
from pathlib import Path
from collections import Counter

DATA_PATH = Path("../dataset/extracted_conditions.json")

with open(DATA_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

categories = {
    "LIST_CONTINUATION": [],
    "LIKELY_INCOMPLETE": [],
    "LONG_CONDITION": [],
    "OTHER_REVIEW": []
}

LIST_ENDINGS = [
    r"\band/or$",
    r"\band$",
    r"\bor$",
    r";$",
    r",\s*(and|or)$"
]

INCOMPLETE_ENDINGS = [
    r"\bof$",
    r"\bto$",
    r"\bwith$",
    r"\bfor$",
    r"\bfrom$",
    r"\bunder$",
    r"\bwithin$",
    r"\bbetween$",
    r"\bthrough$",
    r"\bincluding$",
    r"\bsuch as$",
    r"\bconsisting of$",
    r"\bin the form of$"
]


def normalize(text):
    text = str(text).strip().lower()
    text = re.sub(r"\s+", " ", text)
    return text


def classify_condition(condition):
    text = normalize(condition)

    if any(re.search(pattern, text) for pattern in LIST_ENDINGS):
        return "LIST_CONTINUATION"

    if any(re.search(pattern, text) for pattern in INCOMPLETE_ENDINGS):
        return "LIKELY_INCOMPLETE"

    if len(text.split()) > 45:
        return "LONG_CONDITION"

    return "OTHER_REVIEW"


for scheme in schemes:

    scheme_name = scheme.get("scheme_name", "Unknown Scheme")

    for section in scheme.get("sections", []):

        section_heading = section.get("section_heading", "Unknown Section")

        for group in section.get("condition_groups", []):

            if not group.get("requires_manual_review"):
                continue

            condition = group.get("parent_condition", "")
            reason = group.get("review_reason", "")

            category = classify_condition(condition)

            categories[category].append({
                "scheme": scheme_name,
                "section": section_heading,
                "condition": condition,
                "reason": reason
            })


print("\n========== FLAGGED CONDITION ANALYSIS ==========\n")

total = 0

for category, records in categories.items():

    print(f"\n{category}: {len(records)}")
    print("-" * 90)

    total += len(records)

    for index, record in enumerate(records, 1):

        print(f"{index}. Scheme: {record['scheme']}")
        print(f"   Section: {record['section']}")
        print(f"   Condition: {record['condition']}")
        print(f"   Reason: {record['reason']}")
        print()

print("=" * 90)
print("TOTAL FLAGGED CONDITIONS:", total)

print("\n========== CATEGORY SUMMARY ==========\n")

for category, records in categories.items():
    percentage = (len(records) / total * 100) if total else 0
    print(f"{category}: {len(records)} ({percentage:.2f}%)")


output = {
    category: records
    for category, records in categories.items()
}

OUTPUT_PATH = Path("../dataset/flagged_condition_analysis.json")

with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
    json.dump(output, file, indent=4, ensure_ascii=False)

print("\nAnalysis saved to:", OUTPUT_PATH.resolve())