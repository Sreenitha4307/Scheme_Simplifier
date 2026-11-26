import re

DOCUMENT_KEYWORDS = {
    "aadhaar": [
        "aadhaar", "uidai", "unique identification",
        "government of india", "date of birth"
    ],

    "pan": [
        "permanent account number", "income tax department",
        "pan card", "father's name"
    ],

    "income_certificate": [
        "income certificate", "annual income",
        "family income", "revenue department"
    ],

    "caste_certificate": [
        "caste certificate", "scheduled caste",
        "scheduled tribe", "other backward classes"
    ],

    "ration_card": [
        "ration card", "public distribution system",
        "fair price shop", "family members"
    ],

    "education_certificate": [
        "marks card", "marksheet", "degree certificate",
        "university", "educational qualification"
    ],

    "disability_certificate": [
        "disability certificate", "person with disability",
        "benchmark disability", "disability percentage"
    ],

    "land_records": [
        "land records", "survey number",
        "rtc", "record of rights", "land ownership"
    ]
}


def classify_document(text):

    text = text.lower()
    scores = {}

    for document_type, keywords in DOCUMENT_KEYWORDS.items():

        score = 0

        for keyword in keywords:

            if keyword in text:
                score += 1

        scores[document_type] = score

    best_match = max(scores, key=scores.get)

    if scores[best_match] == 0:
        return "unknown"

    return best_match


if __name__ == "__main__":

    sample_text = """
    GOVERNMENT OF KARNATAKA
    INCOME CERTIFICATE

    This is to certify that the annual family income
    of the applicant is Rs. 150000.

    Issued by Revenue Department.
    """

    result = classify_document(sample_text)

    print("DOCUMENT CLASSIFICATION RESULT")
    print("Predicted Document:", result)