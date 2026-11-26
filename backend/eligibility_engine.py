import sqlite3
import json
import re
import html
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = BASE_DIR / "schemes.db"
PROFILE_PATH = BASE_DIR.parent / "dataset" / "citizen_profile.json"
OUTPUT_PATH = BASE_DIR.parent / "dataset" / "scheme_recommendations.json"


# --------------------------------------------------
# NORMALIZATION
# --------------------------------------------------

def parse_list(value):

    if value is None:
        return []

    if isinstance(value, list):
        return [
            str(x).strip()
            for x in value
            if str(x).strip()
        ]

    value = str(value).strip()

    if not value or value.lower() in ["none", "nan", "null"]:
        return []

    try:
        result = json.loads(value)

        if isinstance(result, list):
            return [
                str(x).strip()
                for x in result
                if str(x).strip()
            ]

        if isinstance(result, str):
            return [result.strip()] if result.strip() else []

    except (json.JSONDecodeError, TypeError):
        pass

    return [
        x.strip().strip("'\"[]")
        for x in re.split(r"[,;]", value)
        if x.strip().strip("'\"[]")
    ]


def normalize_value(value):

    if value is None:
        return ""

    return re.sub(
        r"\s+",
        " ",
        str(value).strip().lower()
    )


def normalize_boolean(value):

    if isinstance(value, bool):
        return value

    if value is None:
        return None

    value = normalize_value(value)

    if value in ["true", "1", "yes", "y"]:
        return True

    if value in ["false", "0", "no", "n"]:
        return False

    return None


def is_empty(value):

    return value is None or normalize_value(value) in [
        "",
        "none",
        "nan",
        "null"
    ]


def clean_eligibility_text(text):

    if text is None:
        return ""

    text = str(text)

    for _ in range(3):
        text = html.unescape(text)

    text = re.sub(r"<[^>]+>", " ", text)

    text = text.replace("\xa0", " ")

    text = re.sub(r"\s+", " ", text)

    return text.lower().strip()


# --------------------------------------------------
# ADDITIONAL REQUIREMENT DETECTION
# --------------------------------------------------

def detect_additional_requirements(text):

    text = clean_eligibility_text(text)

    if not text:
        return []

    patterns = {

        "Citizenship or nationality": [
            r"\bindian nationals?\b",
            r"\bcitizens? of india\b",
            r"\bindian citizen\b",
            r"\bcitizenship\b",
            r"\bnationality\b",
            r"\bindian origin\b"
        ],

        "Educational qualification": [
            r"\bclass\s*10(?:th)?\b",
            r"\bclass\s*x\b",
            r"\bclass\s*12(?:th)?\b",
            r"\bpassed\s+(?:class\s*)?10(?:th)?\b",
            r"\bbachelor.?s degree\b",
            r"\bbachelor.?s and master.?s\b",
            r"\bmaster.?s degree\b",
            r"\bpost.?graduate degree\b",
            r"\bpostgraduate degree\b",
            r"\bdoctoral degree\b",
            r"\bph\.?d\b",
            r"\bscience or engineering\b",
            r"\bengineering degree\b",
            r"\badequate general education\b",
            r"\beducational qualification\b",
            r"\bfirst.?class\b",
            r"\bgraduate\b",
            r"\bgraduates\b",
            r"\bgraduation\b",
            r"\bdiploma holders?\b",
            r"\bpost.?graduate diploma\b",
            r"\bpostgraduate diploma\b",
            r"\bbiological science graduates\b",
            r"\bagriculture and allied subjects\b",
            r"\bagriculture graduates?\b",
            r"\bagricultural graduates?\b",
            r"\bdegree courses?\b",
            r"\bdiploma courses?\b",
            r"\brecognized colleges and universities\b",
            r"\bminimum.{0,30}marks\b",
            r"\bat least\s+\d+\s*%",
            r"\bmore than\s+\d+\s*%",
            r"\bminimum of\s+\d+\s*%",
            r"\b\d+\s*%",
            r"\bmarks obtained\b",
            r"\bmarks secured\b",
            r"\bacademic qualification\b",
            r"\beducational background\b",
            r"\bqualification in\b",
            r"\bdegree in\b",
            r"\bpassed in\b",
            r"\bpass in\b",
            r"\bcourse content\b",
            r"\brecognized university\b",
            r"\bnios norms\b",
            r"\bnsqf norms\b"
        ],

        "Training and experience": [
            r"\bminimum of \d+ years\b",
            r"\bminimum \d+ years\b",
            r"\b\d+ years of training\b",
            r"\byears of training\b",
            r"\btraining with their guru\b",
            r"\btraining with.*institute\b",
            r"\bcertificate.*guru\b",
            r"\bcertificate.*institute\b",
            r"\bdegree of proficiency\b",
            r"\badvanced training\b",
            r"\btraining experience\b",
            r"\bwork experience\b",
            r"\bfull.?time experience\b",
            r"\bprofessional experience\b",
            r"\byears of experience\b",
            r"\bteaching experience\b",
            r"\bresearch experience\b",
            r"\bservice experience\b",
            r"\bregular employee\b",
            r"\bcompleted.*years.*service\b"
        ],

        "Artistic or professional proficiency": [
            r"\byoung artists?\b",
            r"\bcultural fields?\b",
            r"\bconnected arts\b",
            r"\bconnected disciplines\b",
            r"\bproficiency in the chosen field\b",
            r"\badequate knowledge\b",
            r"\bartistic proficiency\b",
            r"\boutstanding contribution\b",
            r"\boutstanding performance\b",
            r"\bprofessional proficiency\b",
            r"\bmeritorious performance\b"
        ],

        "Student or academic status": [
            r"\bstudent\b",
            r"\bcurrently studying\b",
            r"\bpursuing\b",
            r"\bfull.?time course\b",
            r"\bfull.?time student\b",
            r"\badmission to\b",
            r"\benrolled in\b",
            r"\bcurrently enrolled\b",
            r"\bph\.?d student\b",
            r"\bresearch scholar\b",
            r"\bacademic institution\b",
            r"\buniversity student\b"
        ],

        "Occupation or professional background": [
            r"\blpg user\b",
            r"\blpg consumer\b",
            r"\bconsumer of lpg\b",
            r"\bcoconut tree climber\b",
            r"\bcoconut harvester\b",
            r"\btraditional artisan\b",
            r"\bcoir worker\b",
            r"\bcoir industry\b",
            r"\bconstruction worker\b",
            r"\bbuilding worker\b",
            r"\bsafai karamchari\b",
            r"\bmanual scavenger\b",
            r"\bblacksmith\b",
            r"\bwoodwork\b",
            r"\bhandicrafts\b",
            r"\bfarmer\b",
            r"\bweaver\b",
            r"\bfisherman\b",
            r"\bartisan\b",
            r"\bagricultural worker\b",
            r"\bhealth professional\b",
            r"\bmedical professional\b",
            r"\bfaculty member\b",
            r"\bscientist\b",
            r"\bresearcher\b",
            r"\bteacher\b",
            r"\bself.?employed\b",
            r"\bworking professional\b",
            r"\bunemployed\b"
        ],

        "Aptitude and leadership": [
            r"\baptitude\b",
            r"\bleadership qualities\b",
            r"\bleadership skills\b",
            r"\bentrepreneurial skills\b",
            r"\bselection criteria\b",
            r"\bentrepreneurship development\b"
        ],

        "Gender and reservation conditions": [
            r"\bseats.*women\b",
            r"\bwomen leadership\b",
            r"\breserved for women\b",
            r"\bpercentage.*women\b",
            r"\bfemale candidates\b",
            r"\bmale candidates\b",
            r"\bonly women\b",
            r"\bonly female\b",
            r"\btransgender persons?\b",
            r"\btransgender certificate\b"
        ],

        "Caste, religion or community": [
            r"\bscheduled caste\b",
            r"\bscheduled tribe\b",
            r"\bother backward class\b",
            r"\bobc\b",
            r"\breligious minority\b",
            r"\bminority community\b",
            r"\bhindu category\b",
            r"\binter.?caste marriage\b",
            r"\btarget group\b",
            r"\bcommunity certificate\b",
            r"\bcaste certificate\b",
            r"\btribal community\b"
        ],

        "Marriage and family conditions": [
            r"\bbride and groom\b",
            r"\bmarried couple\b",
            r"\bmarriage certificate\b",
            r"\bfamily members\b",
            r"\bfamily income\b",
            r"\bdependent\b",
            r"\bdependents\b",
            r"\blegal heir\b",
            r"\bnominee\b",
            r"\bdeceased\b",
            r"\bspouse\b",
            r"\bapplicant and their spouse\b",
            r"\bwidow\b",
            r"\bwidower\b",
            r"\borphan\b"
        ],

        "Income and financial conditions": [
            r"\bcombined taxable income\b",
            r"\btaxable income\b",
            r"\bprevious financial year\b",
            r"\bincome tax act\b",
            r"\bannual family income\b",
            r"\bfamily income\b",
            r"\bbank account\b",
            r"\baccount holder\b",
            r"\bloan repayment\b",
            r"\bfinancial assistance\b",
            r"\bincome certificate\b",
            r"\bbelow poverty line\b",
            r"\bbpl\b",
            r"\bpoverty line\b",
            r"\bannual income\b",
            r"\bincome limit\b"
        ],

        "Previous loan or scheme benefits": [
            r"\bprevious years\b",
            r"\bpreviously received\b",
            r"\bprevious loan\b",
            r"\bavailed of any loan\b",
            r"\bnot availed\b",
            r"\bnot receiving similar benefits\b",
            r"\bbenefits under any other scheme\b",
            r"\bonce in a lifetime\b",
            r"\bprevious award\b",
            r"\bnot benefited earlier\b",
            r"\bbenefit already received\b"
        ],

        "Registration and membership": [
            r"\bregistered member\b",
            r"\bmembership\b",
            r"\bregistered with\b",
            r"\bregistration certificate\b",
            r"\bregistered construction worker\b",
            r"\bregistered co-operative\b",
            r"\bvalid certification\b",
            r"\bregistered organization\b",
            r"\bregistered institution\b",
            r"\bregistered society\b",
            r"\bregistered farmer\b"
        ],

        "Disability or health conditions": [
            r"\bperson with disability\b",
            r"\bdisability certificate\b",
            r"\bmedical fitness\b",
            r"\bhospitalized\b",
            r"\bhospitalization\b",
            r"\b48 continuous hours\b",
            r"\bbenchmark disability\b",
            r"\bdisability percentage\b",
            r"\bpersons with disabilities\b"
        ],

        "Overseas employment": [
            r"\boverseas indian\b",
            r"\bemigration clearance\b",
            r"\bemployment abroad\b",
            r"\bworking abroad\b",
            r"\bemigrant\b",
            r"\breturned to india\b",
            r"\boverseas employment\b"
        ],

        "Business or institutional requirements": [
            r"\bregistered enterprise\b",
            r"\bsmall enterprise\b",
            r"\bmicro enterprise\b",
            r"\bregistered institution\b",
            r"\bapproved institution\b",
            r"\bnon.?profit organization\b",
            r"\bself help group\b",
            r"\bcooperative society\b",
            r"\bcompany registration\b",
            r"\brecognized institution\b",
            r"\bgovernment institution\b",
            r"\borganization must\b"
        ],

        "Course and duration requirements": [
            r"\bcourse duration\b",
            r"\bminimum 6 months\b",
            r"\bup to 2 years\b",
            r"\brecognized course\b",
            r"\bapproved course\b",
            r"\btraining period\b",
            r"\bcourse must be\b"
        ],

        "Banking and identity requirements": [
            r"\baadhaar\b",
            r"\be.?kyc\b",
            r"\bkyc\b",
            r"\bpan card\b",
            r"\bpermanent account number\b",
            r"\bsavings bank account\b",
            r"\bpost office account\b",
            r"\bjan dhan account\b"
        ],

        "Research and institutional conditions": [
            r"\bresearch proposal\b",
            r"\bresearch plan\b",
            r"\bresearch publications\b",
            r"\bprincipal investigator\b",
            r"\bco.?investigator\b",
            r"\binstitutional affiliation\b",
            r"\bno objection certificate\b",
            r"\bnoc\b",
            r"\bsponsored research projects?\b",
            r"\bsupervised.*ph\.?d\b",
            r"\bpostdoctoral\b",
            r"\bfellowship\b",
            r"\bresearch grant\b"
        ]
    }

    detected = []

    for requirement, keywords in patterns.items():

        if any(
            re.search(pattern, text)
            for pattern in keywords
        ):
            detected.append(requirement)

    return detected


# --------------------------------------------------
# BENEFICIARY TYPE
# --------------------------------------------------

def check_beneficiary_type(value):

    types = [
        x.lower()
        for x in parse_list(value)
    ]

    if not types:
        return "manual"

    if any(
        x in ["all", "all citizens"]
        for x in types
    ):
        return "manual"

    individual_keywords = [
        "individual",
        "person",
        "citizen",
        "student",
        "farmer",
        "worker",
        "women",
        "woman",
        "men",
        "youth",
        "artist",
        "self help group",
        "shgs"
    ]

    non_individual_keywords = [
        "business entity",
        "company",
        "university",
        "institution",
        "ngo",
        "organization",
        "organisation",
        "enterprise",
        "government department"
    ]

    has_individual = any(
        any(keyword in item for keyword in individual_keywords)
        for item in types
    )

    has_non_individual = any(
        any(keyword in item for keyword in non_individual_keywords)
        for item in types
    )

    if has_individual and has_non_individual:
        return "manual"

    if has_non_individual:
        return "mismatch"

    if has_individual:
        return "individual"

    return "manual"


# --------------------------------------------------
# ELIGIBILITY ENGINE
# --------------------------------------------------

def check_eligibility(profile, scheme):

    reasons = []
    missing = []
    additional_requirements = []

    mismatch = False
    manual_review = False
    evaluated_conditions = 0

    beneficiary_status = check_beneficiary_type(
        scheme["beneficiary_type"]
    )

    if beneficiary_status == "mismatch":

        return {
            "status": "Not Matching",
            "reasons": [
                "Scheme is intended for a non-individual beneficiary"
            ],
            "missing_information": [],
            "additional_requirements": []
        }

    if beneficiary_status == "manual":

        manual_review = True

        reasons.append(
            "Beneficiary type needs verification"
        )

    eligibility_text = scheme["eligibility_text"] or ""

    additional_requirements = detect_additional_requirements(
        eligibility_text
    )

    if additional_requirements:

        manual_review = True

        reasons.append(
            "Additional eligibility conditions require verification"
        )

    # AGE

    age = profile.get("age")

    min_age = scheme["eligibility_age_min"]
    max_age = scheme["eligibility_age_max"]

    if min_age is not None or max_age is not None:

        if is_empty(age):

            missing.append("Age")

        else:

            try:

                age = float(age)

                if min_age is not None:

                    evaluated_conditions += 1

                    if age < float(min_age):

                        mismatch = True

                        reasons.append(
                            "Minimum age condition not satisfied"
                        )

                    else:

                        reasons.append(
                            "Minimum age condition satisfied"
                        )

                if max_age is not None:

                    evaluated_conditions += 1

                    if age > float(max_age):

                        mismatch = True

                        reasons.append(
                            "Maximum age condition not satisfied"
                        )

                    else:

                        reasons.append(
                            "Maximum age condition satisfied"
                        )

            except (ValueError, TypeError):

                missing.append("Age")

    # INCOME

    income_limit = scheme["eligibility_income_max"]

    income = profile.get("annual_income")

    if income_limit is not None:

        if is_empty(income):

            missing.append("Annual income")

        else:

            try:

                evaluated_conditions += 1

                if float(income) > float(income_limit):

                    mismatch = True

                    reasons.append(
                        "Income condition not satisfied"
                    )

                else:

                    reasons.append(
                        "Income condition satisfied"
                    )

            except (ValueError, TypeError):

                missing.append("Annual income")

    # STATE

    eligible_states = parse_list(
        scheme["eligibility_state"]
    )

    profile_state = normalize_value(
        profile.get("state")
    )

    if eligible_states:

        normalized_states = [
            normalize_value(x)
            for x in eligible_states
        ]

        if "all" not in normalized_states:

            if not profile_state:

                missing.append("State")

            elif profile_state not in normalized_states:

                mismatch = True

                reasons.append(
                    "State condition not satisfied"
                )

            else:

                evaluated_conditions += 1

                reasons.append(
                    "State condition satisfied"
                )

    # GENDER

    gender_required = normalize_value(
        scheme["eligibility_gender"]
    )

    gender = normalize_value(
        profile.get("gender")
    )

    if gender_required and gender_required not in [
        "all",
        "any",
        "both",
        "nan",
        "none"
    ]:

        if not gender:

            missing.append("Gender")

        elif gender != gender_required:

            mismatch = True

            reasons.append(
                "Gender condition not satisfied"
            )

        else:

            evaluated_conditions += 1

            reasons.append(
                "Gender condition satisfied"
            )

    # CASTE

    eligible_castes = parse_list(
        scheme["eligibility_caste"]
    )

    if eligible_castes:

        normalized_castes = [
            normalize_value(x)
            for x in eligible_castes
        ]

        if "all" not in normalized_castes:

            caste = normalize_value(
                profile.get("caste")
            )

            if not caste:

                missing.append("Caste")

            elif caste not in normalized_castes:

                mismatch = True

                reasons.append(
                    "Caste condition not satisfied"
                )

            else:

                evaluated_conditions += 1

                reasons.append(
                    "Caste condition satisfied"
                )

    # RESIDENCE

    residence_required = normalize_value(
        scheme["eligibility_residence"]
    )

    residence = normalize_value(
        profile.get("residence")
    )

    if residence_required and residence_required not in [
        "both",
        "all",
        "any",
        "nan",
        "none"
    ]:

        if not residence:

            missing.append("Residence")

        elif residence != residence_required:

            mismatch = True

            reasons.append(
                "Residence condition not satisfied"
            )

        else:

            evaluated_conditions += 1

            reasons.append(
                "Residence condition satisfied"
            )

    # DISABILITY

    disability_required = normalize_boolean(
        scheme["eligibility_disability"]
    )

    if disability_required is True:

        disability = normalize_boolean(
            profile.get("disability")
        )

        if disability is None:

            missing.append("Disability status")

        elif disability is False:

            mismatch = True

            reasons.append(
                "Disability condition not satisfied"
            )

        else:

            evaluated_conditions += 1

            reasons.append(
                "Disability condition satisfied"
            )

    # BPL

    bpl_required = normalize_boolean(
        scheme["eligibility_bpl"]
    )

    if bpl_required is True:

        bpl = normalize_boolean(
            profile.get("bpl")
        )

        if bpl is None:

            missing.append("BPL status")

        elif bpl is False:

            mismatch = True

            reasons.append(
                "BPL condition not satisfied"
            )

        else:

            evaluated_conditions += 1

            reasons.append(
                "BPL condition satisfied"
            )

    # FINAL STATUS

    if mismatch:

        status = "Not Matching"

    elif manual_review:

        status = "Needs Manual Review"

    elif missing:

        status = "More Information Required"

    elif evaluated_conditions == 0:

        status = "Needs Manual Review"

    else:

        status = "Potentially Eligible"

    return {
        "status": status,
        "reasons": reasons,
        "missing_information": list(dict.fromkeys(missing)),
        "additional_requirements": additional_requirements
    }


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    if not DATABASE_PATH.exists():

        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}"
        )

    if not PROFILE_PATH.exists():

        raise FileNotFoundError(
            f"Citizen profile not found: {PROFILE_PATH}"
        )

    with open(
        PROFILE_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        profile = json.load(file)

    conn = sqlite3.connect(DATABASE_PATH)

    conn.row_factory = sqlite3.Row

    try:

        schemes = conn.execute(
            "SELECT * FROM schemes"
        ).fetchall()

        recommendations = []

        counts = {
            "Potentially Eligible": 0,
            "More Information Required": 0,
            "Needs Manual Review": 0,
            "Not Matching": 0
        }

        for scheme in schemes:

            assessment = check_eligibility(
                profile,
                scheme
            )

            status = assessment["status"]

            counts[status] += 1

            if status == "Not Matching":
                continue

            recommendations.append({

                "scheme_name": scheme["name"],

                "status": status,

                "category": scheme["category"],

                "benefits": scheme["benefits"],

                "eligibility_text": scheme["eligibility_text"],

                "reasons": assessment["reasons"],

                "missing_information": assessment[
                    "missing_information"
                ],

                "additional_requirements": assessment[
                    "additional_requirements"
                ],

                "official_url": scheme["official_url"],

                "apply_url": scheme["apply_url"]
            })

    finally:

        conn.close()

    priority = {
        "Potentially Eligible": 1,
        "More Information Required": 2,
        "Needs Manual Review": 3
    }

    recommendations.sort(
        key=lambda x: priority.get(
            x["status"],
            4
        )
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            recommendations,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== SCHEME RECOMMENDATIONS ==========")

    print(
        "Total schemes examined:",
        len(schemes)
    )

    for status, count in counts.items():

        print(f"{status}: {count}")

    print(
        "Total recommended schemes:",
        len(recommendations)
    )

    print("\nRecommendations saved successfully!")

    print(
        "Output file:",
        OUTPUT_PATH
    )


if __name__ == "__main__":
    main()