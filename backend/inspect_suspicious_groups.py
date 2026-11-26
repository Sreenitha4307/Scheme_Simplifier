import json
import re
from pathlib import Path


DATA_PATH = Path("../dataset/extracted_conditions.json")

MAX_RESULTS = 50

HEADING_PATTERNS = [
    r"^topics for",
    r"^other conditions",
    r"^special case",
    r"^preference",
    r"^note\b",
    r"^disclaimer",
    r"^crops included",
    r"^registered entities",
    r"^advance authorisation shall",
    r"^export obligation",
    r"^implementation",
    r"^eligibility criteria"
]

DATE_FRAGMENT_PATTERNS = [
    r"^\d{1,2}(?:st|nd|rd|th)?\s+[A-Za-z]+$",
    r"^\d{4}\)?$",
    r"^\d{1,2}\s+[A-Za-z]+\s+\d{4}$"
]

FRAGMENT_PATTERNS = [
    r"^(?:and|or|with|of|to|for|in|by)\b",
    r"^[a-z]",
    r"^industry[/.]?$",
    r"^experience[/.]?$",
    r"^admissible[/.]?$"
]


def is_suspicious(parent, children):

    reasons = []

    for child in children:

        child_clean = child.strip()
        child_lower = child_clean.lower()

        if any(
            re.search(pattern, child_lower)
            for pattern in HEADING_PATTERNS
        ):
            reasons.append("Possible heading grouped as subcondition")

        if any(
            re.search(pattern, child_clean, re.IGNORECASE)
            for pattern in DATE_FRAGMENT_PATTERNS
        ):
            reasons.append("Possible date fragmentation")

        if any(
            re.search(pattern, child_clean)
            for pattern in FRAGMENT_PATTERNS
        ):
            reasons.append("Possible sentence fragment")

        if len(child_clean) < 12:
            reasons.append("Very short subcondition")

        if "<" in child_clean or "&amp" in child_clean:
            reasons.append("Possible HTML residue")

    if children and not (
        parent.rstrip().endswith(":")
        or re.search(
            r"\b(?:following|namely|include|includes|consisting of|as follows)\b",
            parent,
            re.IGNORECASE
        )
        or re.search(r"\b(?:and|or)$", parent, re.IGNORECASE)
    ):
        reasons.append("Parent does not clearly introduce a list")

    return list(dict.fromkeys(reasons))


def main():

    with open(
        DATA_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        schemes = json.load(file)

    suspicious_groups = []

    total_groups = 0
    groups_with_children = 0

    for scheme in schemes:

        scheme_name = scheme.get("scheme_name", "")

        for section in scheme.get("sections", []):

            for group in section.get("condition_groups", []):

                total_groups += 1

                parent = group.get("parent_condition", "")
                children = group.get("subconditions", [])

                if not children:
                    continue

                groups_with_children += 1

                reasons = is_suspicious(parent, children)

                if reasons:

                    suspicious_groups.append({
                        "scheme": scheme_name,
                        "section": section.get("section_heading", ""),
                        "parent": parent,
                        "children": children,
                        "reasons": reasons
                    })

    print("\n========== GROUPING INSPECTION ==========")

    print("Total condition groups:", total_groups)

    print("Groups containing subconditions:", groups_with_children)

    print("Potentially suspicious groups:", len(suspicious_groups))

    print("\n========== SUSPICIOUS GROUPS ==========")

    for index, item in enumerate(
        suspicious_groups[:MAX_RESULTS],
        1
    ):

        print("\n" + "=" * 85)

        print("RECORD:", index)

        print("SCHEME:", item["scheme"])

        print("SECTION:", item["section"])

        print("PARENT:", item["parent"])

        print("SUBCONDITIONS:")

        for child_index, child in enumerate(
            item["children"],
            1
        ):
            print(f"  {child_index}. {child}")

        print("POSSIBLE ISSUES:")

        for reason in item["reasons"]:
            print("  -", reason)

    print("\n========== INSPECTION COMPLETED ==========")


if __name__ == "__main__":
    main()