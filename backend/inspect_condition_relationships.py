import json
import re
from pathlib import Path

DATA_PATH = Path("../dataset/extracted_conditions.json")

with open(DATA_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

LIST_ENDINGS = [
    r"\band/or$",
    r"\band$",
    r"\bor$",
    r";$"
]

def is_list_continuation(text):
    text = str(text).strip().lower()
    return any(re.search(pattern, text) for pattern in LIST_ENDINGS)


def get_subconditions(group):
    possible_keys = [
        "subconditions",
        "related_subconditions",
        "children",
        "conditions"
    ]

    for key in possible_keys:
        value = group.get(key)

        if isinstance(value, list):
            return value

    return []


total_groups = 0
groups_with_children = 0
continuation_groups = 0
continuations_with_children = 0

print("\n========== CONDITION RELATIONSHIP INSPECTION ==========\n")

for scheme in schemes:

    scheme_name = scheme.get("scheme_name", "Unknown")

    for section in scheme.get("sections", []):

        heading = section.get("section_heading", "Unknown")

        for group in section.get("condition_groups", []):

            total_groups += 1

            parent = group.get("parent_condition", "")
            children = get_subconditions(group)

            if children:
                groups_with_children += 1

            if is_list_continuation(parent):

                continuation_groups += 1

                if children:
                    continuations_with_children += 1

                print("\nScheme:", scheme_name)
                print("Section:", heading)
                print("Parent condition:", parent)

                print("Subconditions:")

                if children:
                    for index, child in enumerate(children, 1):
                        if isinstance(child, dict):
                            print(
                                f"  {index}.",
                                child.get(
                                    "condition",
                                    child.get("text", str(child))
                                )
                            )
                        else:
                            print(f"  {index}. {child}")
                else:
                    print("  No subconditions found.")

                print("Group fields:", list(group.keys()))
                print("-" * 100)


print("\n========== SUMMARY ==========\n")

print("Total condition groups:", total_groups)
print("Groups containing subconditions:", groups_with_children)
print("Groups ending with and/or:", continuation_groups)
print("Continuation groups with subconditions:", continuations_with_children)

print("\nInspection completed.")