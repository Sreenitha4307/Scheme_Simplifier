import json
from pathlib import Path

from pdf_extractor import extract_text_from_pdf
from document_classifier import classify_document
from profile_extractor import extract_citizen_details

PROJECT_DIR = Path(__file__).resolve().parent.parent
DOCUMENT_FOLDER = PROJECT_DIR / "dataset" / "pdfs"
OUTPUT_PATH = PROJECT_DIR / "dataset" / "citizen_profile.json"


def process_documents(pdf_paths=None):

    if pdf_paths is None:
        pdf_paths = list(DOCUMENT_FOLDER.glob("*.pdf"))

    pdf_paths = [Path(path) for path in pdf_paths]

    if not pdf_paths:
        raise ValueError("No PDF documents available for processing.")

    citizen_profile = {
        "name": None,
        "date_of_birth": None,
        "age": None,
        "annual_income": None,
        "state": None,
        "documents_uploaded": [],
        "document_types": [],
        "missing_information": []
    }

    for pdf_file in pdf_paths:

        if not pdf_file.exists():
            print(f"File not found: {pdf_file}")
            continue

        if pdf_file.suffix.lower() != ".pdf":
            continue

        print(f"\nProcessing: {pdf_file.name}")

        text = extract_text_from_pdf(pdf_file)

        if not text or not text.strip():
            print("Warning: No text extracted from document.")
            continue

        document_type = classify_document(text)

        print("Document Type:", document_type)

        citizen_profile["documents_uploaded"].append(
            pdf_file.name
        )

        citizen_profile["document_types"].append(
            document_type
        )

        extracted_details = extract_citizen_details(text)

        for key, value in extracted_details.items():

            if key in citizen_profile and value is not None:
                citizen_profile[key] = value

    if not citizen_profile["documents_uploaded"]:
        raise ValueError("No documents could be processed successfully.")

    required_fields = [
        "name",
        "date_of_birth",
        "age",
        "annual_income",
        "state"
    ]

    for field in required_fields:

        if citizen_profile[field] is None:
            citizen_profile["missing_information"].append(field)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as file:
        json.dump(citizen_profile, file, indent=4)

    print("\n========== FINAL CITIZEN PROFILE ==========")

    print(json.dumps(citizen_profile, indent=4))

    print("\nCitizen profile saved successfully!")

    return citizen_profile


if __name__ == "__main__":
    process_documents()