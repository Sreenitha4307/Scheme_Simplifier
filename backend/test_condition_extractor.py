import json
from pathlib import Path

OUTPUT_PATH = Path("../dataset/extracted_conditions.json")

with open(
    OUTPUT_PATH,
    "r",
    encoding="utf-8"
) as file:

    schemes = json.load(file)


test_names = [
    "Coffee Development Programme in North Eastern Region: Consolidation of Coffee",
    "Deendayal Antyodaya Yojana - National Rural Livelihoods Mission",
    "PM Janjati Adivasi Nyaya Maha Abhiyan (PM JANMAN)",
    "PM Street Vendor’s AtmaNirbhar Nidhi (PM SVANidhi)",
    "Pradhan Mantri Ujjwala Yojana 2.0",
    "Samarth-Respite Care Scheme",
    "Vikaas-Day Care Scheme For Person with Disability Children"
]


print("\n========== CONDITION EXTRACTION TEST ==========")

for name in test_names:

    matching = [
        scheme for scheme in schemes
        if scheme["scheme_name"].lower() == name.lower()
    ]

    if not matching:

        print("\nScheme not found:", name)

        continue

    scheme = matching[0]

    print("\n" + "=" * 80)

    print("SCHEME:", scheme["scheme_name"])

    print("=" * 80)

    print("\nDETECTED CATEGORIES:")

    print(
        json.dumps(
            scheme["eligibility_conditions"],
            indent=4,
            ensure_ascii=False
        )
    )

    print("\nTOTAL CATEGORIES:",
          scheme["total_condition_categories"])

    print("TOTAL CONDITION SENTENCES:",
          scheme["total_condition_sentences"])