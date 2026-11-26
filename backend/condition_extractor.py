import re
import html
import sqlite3
import json
from pathlib import Path


DATABASE_PATH = Path("schemes.db")
OUTPUT_PATH = Path("../dataset/extracted_conditions.json")


CONDITION_PATTERNS = {

    "age": [
        r"\b(?:at least|minimum of|minimum age of)\s+\d+\s+years?\b",
        r"\b(?:below|under|less than|maximum age of|not more than)\s+\d+\s+years?\b",
        r"\baged?\s+\d+\s*(?:to|-)\s*\d+\s+years?\b",
        r"\bbetween\s+\d+\s+and\s+\d+\s+years?\b",
        r"\b\d+\s+years?\s+or more\b"
    ],

    "caste_community": [
        r"\bsc/st\b",
        r"\bscheduled caste\b",
        r"\bscheduled tribe\b",
        r"\bother backward classes\b",
        r"\bobc\b",
        r"\btribal\b",
        r"\bpvtg\b",
        r"\bparticularly vulnerable tribal group\b",
        r"\bmost backward classes\b",
        r"\bminority community\b",
        r"\bforest dwellers\b",
        r"\btea and ex-tea garden tribes\b"
    ],

    "gender": [
        r"\bwoman\b",
        r"\bwomen\b",
        r"\bgirl child\b",
        r"\bgirl children\b",
        r"\bfemale\b",
        r"\bmale\b",
        r"\btransgender\b"
    ],

    "pregnancy_maternity": [
        r"\bpregnant woman\b",
        r"\bpregnant women\b",
        r"\bexpectant mother\b",
        r"\blactating mother\b",
        r"\bpost[- ]delivery\b",
        r"\bnewborn\b",
        r"\bnew born\b",
        r"\bmother\b",
        r"\bdelivery\b"
    ],

    "education": [
        r"\beducational qualification\b",
        r"\bgraduate\b",
        r"\bgraduation\b",
        r"\bdegree\b",
        r"\bdiploma\b",
        r"\bpostgraduate\b",
        r"\bpost graduate\b",
        r"\bph\.?d\b",
        r"\bmasters?\b",
        r"\bmarks\b",
        r"\bpercentage\b",
        r"\brecognized university\b",
        r"\bstudent\b",
        r"\bqualification\b"
    ],

    "occupation": [
        r"\bfarmers?\b",
        r"\bgrowers?\b",
        r"\bstreet vendors?\b",
        r"\bartisans?\b",
        r"\bworkers?\b",
        r"\bunemployed\b",
        r"\bself[- ]employed\b",
        r"\bteacher\b",
        r"\bfaculty\b",
        r"\bresearcher\b",
        r"\bscientist\b",
        r"\bentrepreneur\b",
        r"\bvendor\b",
        r"\boccupation\b",
        r"\bworking in\b"
    ],

    "land_ownership": [
        r"\bland records\b",
        r"\bland ownership\b",
        r"\bland in (?:the )?applicant'?s name\b",
        r"\bowning up to\b",
        r"\bowner of land\b",
        r"\blandowner\b",
        r"\bpossession certificate\b",
        r"\bsurvey number\b",
        r"\bhectares?\b",
        r"\bcontiguous area\b",
        r"\bland holdings?\b"
    ],

    "residence_location": [
        r"\bresiding in\b",
        r"\bresident of\b",
        r"\brural area\b",
        r"\brural household\b",
        r"\bnorth eastern region\b",
        r"\bnorth[- ]eastern states\b",
        r"\beligible regions\b",
        r"\bstate and union territories\b",
        r"\bgeographical limits\b",
        r"\bvillage\b",
        r"\bperi[- ]urban\b",
        r"\bnotified\b",
        r"\bresidence\b"
    ],

    "disability": [
        r"\bperson with disabilit(?:y|ies)\b",
        r"\bdisability certificate\b",
        r"\bdisabilities\b",
        r"\bautism\b",
        r"\bcerebral palsy\b",
        r"\bmental retardation\b",
        r"\bmultiple disabilities\b",
        r"\bbenchmark disability\b"
    ],

    "income_poverty": [
        r"\bannual income\b",
        r"\bfamily income\b",
        r"\bpoor household\b",
        r"\bpoverty\b",
        r"\bbpl\b",
        r"\bbelow poverty line\b",
        r"\bunderprivileged\b",
        r"\bmarginalized\b",
        r"\bsmall or marginal grower\b",
        r"\bsmall and marginal farmers?\b",
        r"\beconomically weaker sections?\b"
    ],

    "bank_identity": [
        r"\bbank account\b",
        r"\bsavings account\b",
        r"\baadhaar\b",
        r"\be-kyc\b",
        r"\bidentity card\b",
        r"\bcertificate of identity\b"
    ],

    "organization_membership": [
        r"\bself[- ]help groups?\b",
        r"\bshgs?\b",
        r"\bcollectives?\b",
        r"\borganization\b",
        r"\bregistered society\b",
        r"\bcooperative society\b",
        r"\bfederation\b",
        r"\binstitution\b",
        r"\bmembership\b",
        r"\bbooks of account\b",
        r"\bnabard\b",
        r"\bgrading norms\b",
        r"\bpanchasutras\b"
    ],

    "previous_benefits": [
        r"\bprevious(?:ly)? received\b",
        r"\bhas received\b",
        r"\bnot received\b",
        r"\bprevious subsidy\b",
        r"\bsubsidy during\b",
        r"\bsecond[- ]time assistance\b",
        r"\bnot eligible for subsidy if\b",
        r"\bprior benefits\b",
        r"\bother scheme benefits\b",
        r"\bnot simultaneously enrolled\b",
        r"\bnot have any existing\b",
        r"\bnot having\b",
        r"\breceived .*?subsidy\b"
    ],

    "household_conditions": [
        r"\bhousehold\b",
        r"\bfamily members\b",
        r"\bno existing lpg connection\b",
        r"\bwithout an lpg connection\b",
        r"\bkaccha house\b",
        r"\btoilet\b",
        r"\bunelectrified household\b",
        r"\bpoor household\b",
        r"\bexisting lpg connection\b"
    ],

    "documents": [
        r"\bcertificate\b",
        r"\bdocuments?\b",
        r"\bland records\b",
        r"\bproof of\b",
        r"\bidentity card\b",
        r"\bletter of recommendation\b",
        r"\bapplication form\b",
        r"\bcertified possession\b",
        r"\bmedical records\b",
        r"\bsupporting document\b"
    ],

    "experience": [
        r"\byears? of experience\b",
        r"\bwork experience\b",
        r"\bprofessional experience\b",
        r"\bteaching experience\b",
        r"\bresearch experience\b",
        r"\bregular employee\b",
        r"\byears of service\b",
        r"\bactive for at least\b",
        r"\bminimum period of\b"
    ],

    "agriculture_specific": [
        r"\bcoffee cultivation\b",
        r"\bcoffee board\b",
        r"\bseed material\b",
        r"\bplantation\b",
        r"\borganic certification\b",
        r"\beco[- ]certification\b",
        r"\birrigation equipment\b",
        r"\bwater augmentation\b",
        r"\bplant population\b",
        r"\breplanting\b",
        r"\bnew planting\b",
        r"\bcultivating\b",
        r"\bagricultural\b",
        r"\bsmall or marginal grower\b",
        r"\bspices\b",
        r"\bcardamom\b"
    ],

    "special_conditions": [
        r"\bminimum contiguous area\b",
        r"\bmaximum of\b",
        r"\bonly one unit\b",
        r"\bmust allow inspection\b",
        r"\bapproval\b",
        r"\b14[- ]point declaration\b",
        r"\bphysical survey\b",
        r"\bidentified beneficiary\b",
        r"\bnot covered under\b",
        r"\bexclusively from\b",
        r"\bonly from\b",
        r"\bminimum of\b",
        r"\bmaximum eligibility\b",
        r"\bfinancial year\b",
        r"\bsecond[- ]time\b",
        r"\bminimum period\b",
        r"\bnot simultaneously enrolled\b"
    ]
}


LIST_INTRO_PATTERNS = [
    r"\bfollowing\s*[:\-]?\s*$",
    r"\bone of the following\s*[:\-]?\s*$",
    r"\bany one of the following\s*[:\-]?\s*$",
    r"\bany of the following\s*[:\-]?\s*$",
    r"\bthe following categories\s*[:\-]?\s*$",
    r"\bthe following conditions\s*[:\-]?\s*$",
    r"\bare as follows\s*[:\-]?\s*$",
    r"\bshould be as follows\s*[:\-]?\s*$",
    r"\beligible categories\s*[:\-]?\s*$",
    r"\bconsisting of\s*[:\-]?\s*$"
]


INLINE_LIST_PATTERNS = [
    r"\bwhich are\b",
    r"\bnamely\b",
    r"\bas follows\b",
    r"\bconsisting of\b"
]


IMPLEMENTATION_PATTERNS = [
    r"\bwill be implemented\b",
    r"\bshall be implemented\b",
    r"\bimplemented and monitored\b",
    r"\bwill be monitored\b",
    r"\bshall be monitored\b",
    r"\bmonitoring of the scheme\b"
]


INCOMPLETE_PATTERNS = [
    r"\bof$",
    r"\bto$",
    r"\band$",
    r"\bor$",
    r"\bwith$",
    r"\bfor$",
    r"\bthe$",
    r"\bin$",
    r"\bunder$",
    r"\bfrom$",
    r"\bsuch as$",
    r"\beither$",
    r"\bincluding$",
    r"\bsuch$",
    r"\bwhich$",
    r"\bwho$",
    r"\bthat$",
    r"\bany$",
    r"\bfirst year of$",
    r"\bdegree course of$"
]


CATEGORY_DEPENDENCY_PATTERNS = [
    r"\bfor the general category\b",
    r"\bfor special category\b",
    r"\bfor the special category\b",
    r"\bfor sc/st\b",
    r"\bfor obc\b",
    r"\bdepending on the category\b",
    r"\bcategory-wise\b"
]


HEADING_KEYWORDS = [
    "eligibility",
    "renewal",
    "note",
    "disclaimer",
    "implementation",
    "monitoring",
    "application",
    "post selection",
    "after selection",
    "special provision",
    "special condition",
    "terms and conditions",
    "topics for the proposal",
    "export obligation",
    "crops included",
    "operational area",
    "indicator for assessment",
    "for agencies",
    "for beneficiaries",
    "registered entities",
    "preference",
    "priority",
    "reservation",
    "relaxation",
    "other conditions",
    "special case",
    "criteria specific to"
]


DANGLING_WORDS = {
    "a", "an", "the",
    "of", "to", "for",
    "with", "in", "on",
    "at", "by", "from",
    "and", "or",
    "their", "its",
    "be", "over",
    "including", "such",
    "either", "between",
    "minimum", "maximum",
    "atleast", "upto"
}


def normalize_html(text):

    if not text:
        return ""

    text = str(text)

    for _ in range(3):

        decoded = html.unescape(text)

        if decoded == text:
            break

        text = decoded

    text = text.replace("\xa0", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    text = re.sub(
        r"<br\s*/?>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"<li\b[^>]*>",
        "\nBULLETITEM ",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"</(?:p|div|li|h[1-6]|tr|ul|ol)\s*>",
        "\n",
        text,
        flags=re.IGNORECASE
    )

    text = re.sub(
        r"<[^>]+>",
        " ",
        text
    )

    text = re.sub(
        r"\[([^\]]+)\]\([^)]+\)",
        r"\1",
        text
    )

    text = re.sub(
        r"[ \t]+",
        " ",
        text
    )

    return text.strip()


def clean_text(text):

    text = normalize_html(text)

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def is_list_intro(text):

    text = text.strip()

    if not text:
        return False

    if text.endswith(":"):
        return True

    text_lower = text.lower()

    return any(
        re.search(pattern, text_lower)
        for pattern in LIST_INTRO_PATTERNS
    )


def split_line_into_sentences(line):

    line = line.strip()

    if not line:
        return []

    line = re.sub(
        r"\b(e\.g|i\.e|mr|mrs|dr|prof|no)\.",
        lambda match: match.group(0).replace(".", "<DOT>"),
        line,
        flags=re.IGNORECASE
    )

    parts = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])",
        line
    )

    result = []

    for part in parts:

        part = part.replace("<DOT>", ".")

        part = re.sub(
            r"\s+",
            " ",
            part
        ).strip()

        if len(part) > 5:
            result.append(part)

    return result


def split_inline_alternatives(text):

    text = text.strip()

    for pattern in INLINE_LIST_PATTERNS:

        match = re.search(
            pattern,
            text,
            flags=re.IGNORECASE
        )

        if not match:
            continue

        parent = text[:match.start()].strip()
        remainder = text[match.end():].strip()

        remainder = remainder.lstrip(" :,;-")

        if not parent or not remainder:
            continue

        items = re.split(
            r";|,(?!\s*(?:and|or)\b)",
            remainder,
            flags=re.IGNORECASE
        )

        alternatives = []

        for item in items:

            item = item.strip(" \t\n:;,.")

            item = re.sub(
                r"^(?:and|or)\s+",
                "",
                item,
                flags=re.IGNORECASE
            ).strip()

            if item:
                alternatives.append(item)

        if len(alternatives) == 1:

            alternatives = re.split(
                r"\s+(?:and|or)\s+",
                alternatives[0],
                flags=re.IGNORECASE
            )

        elif len(alternatives) > 1:

            final_parts = re.split(
                r"\s+(?:and|or)\s+",
                alternatives[-1],
                flags=re.IGNORECASE
            )

            if len(final_parts) > 1:
                alternatives = alternatives[:-1] + final_parts

        alternatives = [
            item.strip(" .,:;")
            for item in alternatives
            if item.strip(" .,:;")
        ]

        if len(alternatives) >= 2:
            return parent, alternatives

    return text, []


def detect_explicit_relationship(text):

    text = text.strip().lower()

    if re.search(r"\bor\s*$", text):
        return "OR"

    if re.search(r"\band\s*$", text):
        return "AND"

    return "NONE"


def detect_subcondition_relationship(parent, children):

    if not children:
        return "NONE", "none"

    parent_lower = parent.lower()

    combined_children = " ".join(children).lower()

    if any(
        re.search(pattern, combined_children)
        for pattern in CATEGORY_DEPENDENCY_PATTERNS
    ):

        return "CONDITIONAL", "heuristic"

    if re.search(
        r"\bany\s+one\s+of\b|\bone\s+of\s+the\s+following\b|\bany\s+of\s+the\s+following\b",
        parent_lower
    ):

        return "OR", "explicit"

    if re.search(
        r"\b(?:one|any)\s+of\s+the\s+following\b",
        parent_lower
    ):

        return "OR", "explicit"

    relation = detect_explicit_relationship(parent)

    if relation != "NONE":
        return relation, "explicit"

    return "UNKNOWN", "unknown"


def create_group(
    text,
    section_type="eligibility",
    section_heading=""
):

    parent, alternatives = split_inline_alternatives(text)

    sub_relation, sub_confidence = (
        detect_subcondition_relationship(
            parent,
            alternatives
        )
    )

    return {
        "parent_condition": parent,
        "subconditions": alternatives,
        "section_type": section_type,
        "section_heading": section_heading,
        "relation_to_subconditions": sub_relation,
        "subcondition_relation_confidence": sub_confidence,
        "relation_to_next": "NONE",
        "next_relation_confidence": "none",
        "requires_manual_review": False,
        "review_reason": ""
    }


def annotate_logical_relationships(sections):

    for section in sections:

        groups = section["condition_groups"]

        for index, group in enumerate(groups):

            parent = group["parent_condition"]

            children = group["subconditions"]

            sub_relation, sub_confidence = (
                detect_subcondition_relationship(
                    parent,
                    children
                )
            )

            group["relation_to_subconditions"] = sub_relation

            group["subcondition_relation_confidence"] = (
                sub_confidence
            )

            if index < len(groups) - 1:

                next_relation = detect_explicit_relationship(
                    parent
                )

                group["relation_to_next"] = next_relation

                group["next_relation_confidence"] = (
                    "explicit"
                    if next_relation != "NONE"
                    else "unknown"
                )

            else:

                group["relation_to_next"] = "NONE"

                group["next_relation_confidence"] = "none"


def clean_heading_text(text):

    text = text.strip()

    text = re.sub(
        r"^>\s*",
        "",
        text
    )

    text = re.sub(
        r"^#{1,6}\s*",
        "",
        text
    )

    return text.strip()


def detect_heading(line):

    line = clean_heading_text(line)

    if not line:
        return None

    markdown_match = re.match(
        r"^(\*{1,3})(.+?)\1\s*(.*)$",
        line
    )

    if markdown_match:

        title = markdown_match.group(2).strip()
        remainder = markdown_match.group(3).strip()

        title = title.strip("*").strip()

        normalized_title = re.sub(
            r"[-_]+",
            " ",
            title.lower()
        )

        looks_like_heading = (
            any(
                word in normalized_title
                for word in HEADING_KEYWORDS
            )
            or len(title.split()) <= 8
        )

        if (
            looks_like_heading
            and title
            and len(title) < 180
        ):

            return title, remainder

    if (
        line.endswith(":")
        and len(line) < 160
        and not line.startswith(("-", "•"))
    ):

        candidate = line.rstrip(":")

        if len(candidate.split()) <= 15:
            return candidate, ""

    return None


def classify_section_heading(heading):

    heading = heading.lower().strip()

    heading = re.sub(
        r"[^a-z0-9\s-]",
        " ",
        heading
    )

    heading = re.sub(
        r"\s+",
        " ",
        heading
    ).strip()

    if re.search(
        r"\brenewals?\b|\brenewal conditions\b",
        heading
    ):
        return "renewal"

    if re.search(
        r"\bpost[\s-]*selection\b|\bafter selection\b|\bon selection\b",
        heading
    ):
        return "special_conditions"

    if re.search(
        r"\bnotes?\b|\bimportant note\b|\bdisclaimer\b",
        heading
    ):
        return "note"

    if re.search(
        r"\bimplementation\b|\bmonitoring\b",
        heading
    ):
        return "implementation"

    if re.search(
        r"\bapplication process\b|\bhow to apply\b",
        heading
    ):
        return "application"

    if re.search(
        r"\beligibility\b|\bqualification criteria\b",
        heading
    ):
        return "eligibility"

    if re.search(
        r"\bspecial cases\b|\bspecial provisions\b|\bspecial conditions\b",
        heading
    ):
        return "special_conditions"

    return "other"


def create_section(heading="", section_type="eligibility"):

    return {
        "section_heading": heading,
        "section_type": section_type,
        "condition_groups": []
    }


def is_implementation_condition(text):

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in IMPLEMENTATION_PATTERNS
    )


def add_implementation_condition(sections, sentence):

    implementation_section = next(
        (
            section
            for section in sections
            if (
                section["section_type"] == "implementation"
                and section["section_heading"] == "Implementation"
            )
        ),
        None
    )

    if implementation_section is None:

        implementation_section = create_section(
            "Implementation",
            "implementation"
        )

        sections.append(implementation_section)

    implementation_section["condition_groups"].append(
        create_group(
            sentence,
            "implementation",
            "Implementation"
        )
    )


def mark_incomplete_conditions(sections):

    for section in sections:

        for group in section["condition_groups"]:

            parent = group["parent_condition"].strip()

            normalized = re.sub(
                r"\s+",
                " ",
                parent.lower()
            )

            parent_incomplete = any(
                re.search(pattern, normalized)
                for pattern in INCOMPLETE_PATTERNS
            )

            child_incomplete = False

            for child in group["subconditions"]:

                child_normalized = re.sub(
                    r"\s+",
                    " ",
                    child.strip().lower()
                )

                if any(
                    re.search(pattern, child_normalized)
                    for pattern in INCOMPLETE_PATTERNS
                ):

                    child_incomplete = True
                    break

            if parent_incomplete or child_incomplete:

                group["requires_manual_review"] = True

                if child_incomplete:

                    group["review_reason"] = (
                        "One or more subconditions may be incomplete or truncated."
                    )

                else:

                    group["review_reason"] = (
                        "Condition may be incomplete or truncated in source data."
                    )


def has_unclosed_parenthesis(text):

    return text.count("(") > text.count(")")


def should_join_bullet_continuation(previous, current):

    previous = previous.rstrip()
    current = current.strip()

    if not previous or not current:
        return False

    if has_unclosed_parenthesis(previous):
        return True

    if previous.endswith(("/", "-")):
        return True

    previous_lower = previous.lower()

    last_word_match = re.search(
        r"([a-z]+)$",
        previous_lower
    )

    if last_word_match:

        if last_word_match.group(1) in DANGLING_WORDS:
            return True

    if current.startswith((
        ".",
        ",",
        ";",
        ":",
        ")",
        "/"
    )):
        return True

    if current.lower().startswith((
        "and ",
        "or ",
        "but ",
        "as well as "
    )):
        return True

    if (
        current[0].islower()
        and not re.search(r"[.!?]$", previous)
    ):
        return True

    return False


def should_join_continuation(previous, current):

    previous = previous.rstrip()
    current = current.strip()

    if not previous or not current:
        return False

    if previous.endswith((
        "(",
        "/",
        ",",
        "-",
        ":"
    )):
        return True

    previous_lower = previous.lower()

    last_word_match = re.search(
        r"([a-z]+)$",
        previous_lower
    )

    if last_word_match:

        last_word = last_word_match.group(1)

        if last_word in DANGLING_WORDS:
            return True

    if current.startswith((
        ".",
        ",",
        ";",
        ":",
        ")",
        "/"
    )):
        return True

    if current.lower().startswith((
        "and ",
        "or ",
        "but ",
        "as well as "
    )):
        return True

    if (
        current[0].islower()
        and not re.search(r"[.!?]$", previous)
    ):
        return True

    return False


def append_to_parent(group, continuation):

    parent = group["parent_condition"].rstrip()

    continuation = continuation.strip()

    if not continuation:
        return

    if continuation.startswith((
        ".",
        ",",
        ";",
        ":",
        ")",
        "/"
    )):

        group["parent_condition"] = (
            parent + continuation
        )

    elif parent.endswith((
        "(",
        "/",
        "-"
    )):

        group["parent_condition"] = (
            parent + continuation
        )

    else:

        group["parent_condition"] = (
            parent + " " + continuation
        )


def parse_document_lines(text):

    normalized = normalize_html(text)

    if not normalized:
        return []

    lines = normalized.splitlines()

    sections = []

    current_section = create_section(
        "General Eligibility",
        "eligibility"
    )

    sections.append(current_section)

    for original_line in lines:

        line = original_line.strip()

        if not line:
            continue

        line = re.sub(
            r"^>\s*",
            "",
            line
        ).strip()

        if not line:
            continue

        heading_result = detect_heading(line)

        if heading_result:

            heading, remainder = heading_result

            section_type = classify_section_heading(
                heading
            )

            current_section = create_section(
                heading,
                section_type
            )

            sections.append(current_section)

            if remainder:

                for sentence in split_line_into_sentences(
                    remainder
                ):

                    current_section["condition_groups"].append(
                        create_group(
                            sentence,
                            section_type,
                            heading
                        )
                    )

            continue

        note_match = re.match(
            r"^\*{1,3}\s*NOTE\s*\d*\s*:?\s*\*{1,3}\s*(.*)$",
            line,
            flags=re.IGNORECASE
        )

        if note_match:

            heading = "Note"

            current_section = create_section(
                heading,
                "note"
            )

            sections.append(current_section)

            remainder = note_match.group(1).strip()

            if remainder:

                for sentence in split_line_into_sentences(
                    remainder
                ):

                    current_section["condition_groups"].append(
                        create_group(
                            sentence,
                            "note",
                            heading
                        )
                    )

            continue

        numbered_match = re.match(
            r"^\d+\s*[.)]\s*(.*)$",
            line
        )

        if numbered_match:

            line = numbered_match.group(1).strip()

            if not line:
                continue

            for sentence in split_line_into_sentences(line):

                current_section["condition_groups"].append(
                    create_group(
                        sentence,
                        current_section["section_type"],
                        current_section["section_heading"]
                    )
                )

            continue

        bullet_match = re.match(
            r"^(?:BULLETITEM\s+|[-*•]\s+)(.*)$",
            line
        )

        if bullet_match:

            line = bullet_match.group(1).strip()

            if not line:
                continue

            sentences = split_line_into_sentences(line)

            for sentence in sentences:

                if (
                    current_section["section_type"] == "renewal"
                    and is_implementation_condition(sentence)
                ):

                    add_implementation_condition(
                        sections,
                        sentence
                    )

                    continue

                groups = current_section["condition_groups"]

                if not groups:

                    groups.append(
                        create_group(
                            sentence,
                            current_section["section_type"],
                            current_section["section_heading"]
                        )
                    )

                    continue

                previous_group = groups[-1]

                previous_parent = previous_group[
                    "parent_condition"
                ]

                if is_list_intro(previous_parent):

                    previous_group["subconditions"].append(
                        sentence
                    )

                elif should_join_bullet_continuation(
                    previous_parent,
                    sentence
                ):

                    append_to_parent(
                        previous_group,
                        sentence
                    )

                else:

                    groups.append(
                        create_group(
                            sentence,
                            current_section["section_type"],
                            current_section["section_heading"]
                        )
                    )

            continue

        sentences = split_line_into_sentences(line)

        for sentence in sentences:

            if (
                current_section["section_type"] == "renewal"
                and is_implementation_condition(sentence)
            ):

                add_implementation_condition(
                    sections,
                    sentence
                )

                continue

            groups = current_section["condition_groups"]

            if not groups:

                groups.append(
                    create_group(
                        sentence,
                        current_section["section_type"],
                        current_section["section_heading"]
                    )
                )

                continue

            previous_group = groups[-1]

            previous_parent = previous_group[
                "parent_condition"
            ]

            if should_join_continuation(
                previous_parent,
                sentence
            ):

                append_to_parent(
                    previous_group,
                    sentence
                )

            else:

                groups.append(
                    create_group(
                        sentence,
                        current_section["section_type"],
                        current_section["section_heading"]
                    )
                )

    sections = [
        section
        for section in sections
        if section["condition_groups"]
    ]

    mark_incomplete_conditions(sections)

    annotate_logical_relationships(sections)

    return sections


def split_sentences(text):

    sections = parse_document_lines(text)

    groups = []

    for section in sections:

        groups.extend(
            section["condition_groups"]
        )

    return groups


def flatten_condition_groups(groups):

    sentences = []

    for group in groups:

        parent = group["parent_condition"]

        children = group["subconditions"]

        if children:

            combined = parent.rstrip(" :")

            combined += ": " + "; ".join(children)

            if not re.search(r"[.!?]$", combined):
                combined += "."

            sentences.append(combined)

        else:

            sentences.append(parent)

    return sentences


def detect_categories(text):

    text = text.lower()

    extracted = {}

    for category, patterns in CONDITION_PATTERNS.items():

        matches = []

        for pattern in patterns:

            found = re.findall(
                pattern,
                text,
                flags=re.IGNORECASE
            )

            for item in found:

                if isinstance(item, tuple):
                    item = " ".join(item)

                item = str(item).strip()

                if item and item not in matches:
                    matches.append(item)

        if matches:
            extracted[category] = matches

    return extracted


def extract_conditions(eligibility_text):

    original_text = clean_text(eligibility_text)

    sections = parse_document_lines(
        eligibility_text
    )

    condition_groups = []

    eligibility_groups = []

    all_sentences = []

    eligibility_sentences = []

    for section in sections:

        for group in section["condition_groups"]:

            condition_groups.append(group)

            group_sentences = flatten_condition_groups(
                [group]
            )

            all_sentences.extend(group_sentences)

            if section["section_type"] == "eligibility":

                eligibility_groups.append(group)

                eligibility_sentences.extend(
                    group_sentences
                )

    extracted = detect_categories(
        original_text
    )

    extracted["condition_sentences"] = all_sentences

    extracted["eligibility_condition_sentences"] = (
        eligibility_sentences
    )

    return {
        "original_eligibility_text": original_text,
        "sections": sections,
        "condition_groups": condition_groups,
        "eligibility_condition_groups": eligibility_groups,
        "eligibility_conditions": extracted
    }


def process_all_schemes():

    if not DATABASE_PATH.exists():

        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH.resolve()}"
        )

    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    try:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                name,
                eligibility_text,
                beneficiary_type
            FROM schemes
        """)

        schemes = cursor.fetchall()

    finally:

        connection.close()

    results = []

    category_counts = {}

    section_type_counts = {}

    relationship_counts = {}

    total_sentences = 0

    total_groups = 0

    total_subconditions = 0

    total_eligibility_groups = 0

    total_manual_review = 0

    for scheme in schemes:

        extracted_data = extract_conditions(
            scheme["eligibility_text"]
        )

        conditions = extracted_data["eligibility_conditions"]

        condition_groups = extracted_data["condition_groups"]

        sections = extracted_data["sections"]

        category_names = [
            category
            for category in conditions
            if category not in [
                "condition_sentences",
                "eligibility_condition_sentences"
            ]
        ]

        sentence_count = len(
            conditions.get("condition_sentences", [])
        )

        subcondition_count = sum(
            len(group["subconditions"])
            for group in condition_groups
        )

        eligibility_group_count = len(
            extracted_data["eligibility_condition_groups"]
        )

        manual_review_count = sum(
            1
            for group in condition_groups
            if group["requires_manual_review"]
        )

        for group in condition_groups:

            relation = group["relation_to_subconditions"]

            relationship_counts[relation] = (
                relationship_counts.get(relation, 0) + 1
            )

            next_relation = group["relation_to_next"]

            if next_relation != "NONE":

                relationship_counts[next_relation] = (
                    relationship_counts.get(next_relation, 0) + 1
                )

        results.append({

            "scheme_name": scheme["name"],

            "beneficiary_type": scheme["beneficiary_type"],

            "original_eligibility_text": extracted_data[
                "original_eligibility_text"
            ],

            "sections": sections,

            "condition_groups": condition_groups,

            "eligibility_condition_groups": extracted_data[
                "eligibility_condition_groups"
            ],

            "eligibility_conditions": conditions,

            "condition_categories_detected": category_names,

            "total_condition_categories": len(category_names),

            "total_condition_sentences": sentence_count,

            "total_eligibility_groups": eligibility_group_count,

            "total_subconditions": subcondition_count,

            "total_conditions_requiring_review": manual_review_count

        })

        for category in category_names:

            category_counts[category] = (
                category_counts.get(category, 0) + 1
            )

        for section in sections:

            section_type = section["section_type"]

            section_type_counts[section_type] = (
                section_type_counts.get(section_type, 0) + 1
            )

        total_sentences += sentence_count

        total_groups += len(condition_groups)

        total_subconditions += subcondition_count

        total_eligibility_groups += eligibility_group_count

        total_manual_review += manual_review_count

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
            results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== CONDITION EXTRACTION COMPLETED ==========")

    print("Total schemes processed:", len(results))

    print("Total condition groups:", total_groups)

    print("Total eligibility groups:", total_eligibility_groups)

    print("Total condition sentences:", total_sentences)

    print("Total related subconditions:", total_subconditions)

    print("Conditions flagged for manual review:", total_manual_review)

    print("\n========== SECTION TYPE COUNTS ==========")

    for section_type, count in sorted(
        section_type_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        print(f"{section_type}: {count}")

    print("\n========== CONDITION CATEGORY COUNTS ==========")

    for category, count in sorted(
        category_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        print(f"{category}: {count}")

    print("\n========== LOGICAL RELATIONSHIP COUNTS ==========")

    for relation, count in sorted(
        relationship_counts.items(),
        key=lambda item: item[1],
        reverse=True
    ):

        print(f"{relation}: {count}")

    print("\nOutput saved successfully!")

    print("File:", OUTPUT_PATH.resolve())


if __name__ == "__main__":

    process_all_schemes()