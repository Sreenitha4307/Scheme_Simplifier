import json
import re
from pathlib import Path


INPUT_PATH = Path("../dataset/extracted_conditions.json")


def load_data():

    with open(INPUT_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def validate():

    schemes = load_data()

    large_groups = []
    missing_alternatives = []
    short_groups = []
    suspicious_groups = []

    for scheme in schemes:

        scheme_name = scheme["scheme_name"]

        groups = scheme.get("condition_groups", [])

        for index, group in enumerate(groups, start=1):

            parent = group.get("parent_condition", "").strip()

            children = group.get("subconditions", [])

            parent_lower = parent.lower()

            if len(children) >= 8:

                large_groups.append({
                    "scheme": scheme_name,
                    "group": index,
                    "parent": parent,
                    "children": children
                })

            alternative_patterns = [
                r"\bany one of\b",
                r"\bone of the following\b",
                r"\bany of the following\b",
                r"\bany one\b",
                r"\bwhich are\b",
                r"\bnamely\b",
                r"\bfollowing categories\b"
            ]

            if (
                any(re.search(p, parent_lower) for p in alternative_patterns)
                and not children
            ):

                missing_alternatives.append({
                    "scheme": scheme_name,
                    "group": index,
                    "parent": parent
                })

            if len(parent) < 25:

                short_groups.append({
                    "scheme": scheme_name,
                    "group": index,
                    "parent": parent
                })

            suspicious_patterns = [
                r"\bof the\b$",
                r"\band\b$",
                r"\bor\b$",
                r"\bwhich\b$",
                r"\bwith\b$",
                r"\bto\b$",
                r"\bthe\b$"
            ]

            if any(
                re.search(pattern, parent_lower)
                for pattern in suspicious_patterns
            ):

                suspicious_groups.append({
                    "scheme": scheme_name,
                    "group": index,
                    "parent": parent
                })

    print("\n========== CONDITION GROUP VALIDATION ==========")

    print("Total schemes:", len(schemes))

    print("\n1. Groups with 8 or more subconditions:", len(large_groups))

    for item in large_groups[:10]:

        print("\nScheme:", item["scheme"])
        print("Parent:", item["parent"])
        print("Subconditions:", item["children"])

    print("\n2. Possible missing alternatives:", len(missing_alternatives))

    for item in missing_alternatives[:15]:

        print("\nScheme:", item["scheme"])
        print("Parent:", item["parent"])

    print("\n3. Very short parent conditions:", len(short_groups))

    for item in short_groups[:15]:

        print("\nScheme:", item["scheme"])
        print("Parent:", item["parent"])

    print("\n4. Possibly incomplete parent conditions:", len(suspicious_groups))

    for item in suspicious_groups[:15]:

        print("\nScheme:", item["scheme"])
        print("Parent:", item["parent"])

    print("\n========== VALIDATION COMPLETED ==========")


if __name__ == "__main__":
    validate()