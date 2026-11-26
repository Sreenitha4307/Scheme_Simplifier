import re
from datetime import datetime

def extract_citizen_details(text):

    profile = {
        "name": None,
        "date_of_birth": None,
        "age": None,
        "annual_income": None,
        "state": None
    }

    name = re.search(
        r"Applicant Name\s*:\s*([A-Za-z ]+)",
        text,
        re.IGNORECASE
    )

    dob = re.search(
        r"Date of Birth\s*:\s*(\d{2}-\d{2}-\d{4})",
        text,
        re.IGNORECASE
    )

    income = re.search(
        r"Annual Family Income\s*:\s*Rs\.?\s*([\d,]+)",
        text,
        re.IGNORECASE
    )

    state = re.search(
        r"State\s*:\s*([A-Za-z ]+)",
        text,
        re.IGNORECASE
    )

    if name:
        profile["name"] = name.group(1).strip()

    if dob:
        profile["date_of_birth"] = dob.group(1)

        birth_date = datetime.strptime(
            dob.group(1), "%d-%m-%Y"
        )

        today = datetime.today()

        profile["age"] = (
            today.year - birth_date.year
            - ((today.month, today.day) <
               (birth_date.month, birth_date.day))
        )

    if income:
        profile["annual_income"] = int(
            income.group(1).replace(",", "")
        )

    if state:
        profile["state"] = state.group(1).strip()

    return profile


if __name__ == "__main__":

    from pdf_extractor import extract_text_from_pdf

    pdf_path = "../dataset/pdfs/sample.pdf"

    text = extract_text_from_pdf(pdf_path)

    profile = extract_citizen_details(text)

    print("\n========== EXTRACTED CITIZEN PROFILE ==========")

    for key, value in profile.items():
        print(f"{key}: {value}")

    print("================================================")