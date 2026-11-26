import json
from pathlib import Path
from collections import defaultdict

BASE_DIR = Path(__file__).resolve().parent

INPUT_PATH = BASE_DIR.parent / "dataset" / "analyzed_conditions.json"

with open(INPUT_PATH, "r", encoding="utf-8") as file:
    schemes = json.load(file)

groups = defaultdict(list)

for scheme in schemes:

    for condition in scheme.get("conditions", []):

        groups[condition["condition_type"]].append({
            "scheme": scheme["scheme_name"],
            "text": condition["condition_text"],
            "compound": condition["is_compound"],
            "verification": condition["verification_required"]
        })


print("\n========== CONDITION CLASSIFICATION INSPECTION ==========")

for category in [
    "MANDATORY",
    "PREFERENCE",
    "INSTITUTIONAL",
    "DOCUMENTATION",
    "REQUIRES_REVIEW",
    "DESCRIPTIVE"
]:

    print("\n" + "=" * 85)
    print("CATEGORY:", category)
    print("TOTAL:", len(groups[category]))

    print("\nSAMPLE CONDITIONS:")

    for item in groups[category][:8]:

        print("\nScheme:", item["scheme"])
        print("Condition:", item["text"])
        print("Compound:", item["compound"])
        print("Verification:", item["verification"])


print("\n\n========== IMPORTANT SCHEME INSPECTION ==========")

target_schemes = [
    "Coffee Development Programme in North Eastern Region: Consolidation of Coffee",
    "Deendayal Antyodaya Yojana - National Rural Livelihoods Mission",
    "PM Janjati Adivasi Nyaya Maha Abhiyan (PMJANMAN)",
    "PM Street Vendor’s AtmaNirbhar Nidhi (PM SVANidhi)",
    "Pradhan Mantri Ujjwala Yojana 2.0",
    "Samarth-Respite Care Scheme"
]

for target in target_schemes:

    matches = [
        scheme for scheme in schemes
        if target.lower() in scheme["scheme_name"].lower()
    ]

    for scheme in matches[:1]:

        print("\n" + "=" * 85)
        print("SCHEME:", scheme["scheme_name"])

        for condition in scheme["conditions"]:

            print(
                "\nType:", condition["condition_type"],
                "\nText:", condition["condition_text"],
                "\nCompound:", condition["is_compound"]
            )


print("\n========== INSPECTION COMPLETED ==========")