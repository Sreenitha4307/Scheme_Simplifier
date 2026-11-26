import json

def create_citizen_profile():

    profile = {
        "name": None,
        "age": None,
        "gender": None,
        "state": None,
        "annual_income": None,
        "caste": None,
        "residence": None,
        "education": None,
        "occupation": None,
        "disability": None,
        "bpl": None,
        "landholding": None,
        "documents_uploaded": [],
        "missing_information": []
    }

    return profile


def display_profile(profile):

    print("\n========== CITIZEN PROFILE ==========\n")

    for key, value in profile.items():
        print(f"{key}: {value}")


if __name__ == "__main__":

    profile = create_citizen_profile()

    profile["name"] = "Sample Citizen"
    profile["age"] = 22
    profile["gender"] = "Female"
    profile["state"] = "Karnataka"
    profile["annual_income"] = 150000
    profile["caste"] = "General"
    profile["residence"] = "Rural"
    profile["education"] = "Undergraduate"
    profile["occupation"] = "Student"
    profile["disability"] = False
    profile["bpl"] = False

    profile["documents_uploaded"] = [
        "aadhaar_sample.pdf",
        "income_certificate_sample.pdf",
        "education_certificate_sample.pdf"
    ]

    profile["missing_information"] = [
        "Landholding"
    ]

    display_profile(profile)

    with open("../dataset/citizen_profile.json", "w") as file:
        json.dump(profile, file, indent=4)

    print("\nCitizen profile saved successfully!")