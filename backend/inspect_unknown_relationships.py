import json
from pathlib import Path
from collections import Counter

DATA_PATH = Path("../dataset/extracted_conditions.json")

MAX_RESULTS = 40

with open(DATA_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

unknown_groups = []
review_reasons = Counter()
relationship_counts = Counter()

for scheme in schemes:

    scheme_name = scheme.get("scheme_name", "")

    for section in scheme.get("sections", []):

        for group in section.get("condition_groups", []):

            relation = group.get(
                "relation_to_subconditions",
                "NONE"
            )

            relationship_counts[relation] += 1

            if group.get("requires_manual_review"):

                reason = group.get(
                    "review_reason",
                    "No reason provided"
                )

                review_reasons[reason] += 1

            if relation == "UNKNOWN":

                unknown_groups.append({
                    "scheme": scheme_name,
                    "section": section.get("section_heading", ""),
                    "parent": group.get("parent_condition", ""),
                    "children": group.get("subconditions", []),
                    "review": group.get("requires_manual_review"),
                    "reason": group.get("review_reason", "")
                })


print("\n========== RELATIONSHIP COUNTS ==========\n")

for relation, count in relationship_counts.most_common():
    print(f"{relation}: {count}")


print("\n========== MANUAL REVIEW REASONS ==========\n")

for reason, count in review_reasons.most_common():
    print(f"{reason}: {count}")


print("\n========== UNKNOWN RELATIONSHIP ANALYSIS ==========\n")

print("Total unknown relationships:", len(unknown_groups))

print("\nShowing first", min(MAX_RESULTS, len(unknown_groups)), "records")

for index, item in enumerate(
    unknown_groups[:MAX_RESULTS],
    1
):

    print("\n" + "=" * 90)

    print("RECORD:", index)
    print("SCHEME:", item["scheme"])
    print("SECTION:", item["section"])
    print("PARENT:", item["parent"])

    print("SUBCONDITIONS:")

    if item["children"]:

        for child_index, child in enumerate(
            item["children"],
            1
        ):
            print(f"  {child_index}. {child}")

    else:
        print("  None")

    print("MANUAL REVIEW:", item["review"])
    print("REASON:", item["reason"])


print("\n========== INSPECTION COMPLETED ==========")