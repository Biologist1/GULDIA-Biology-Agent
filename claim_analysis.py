import re

CILIA = r"(?:siller\w*|sili\w*|kirpik\w*)"
C = rf"\b{CILIA}\b"

# Hareket bildiren fiiller
POS = r"(?:eder(?:ler)?|ediyor(?:lar)?|etti|etmektedir)"
NEG = r"(?:etmez|etmiyor(?:lar)?|etmedi|edemez|etmeyecek)"

# Aynı ilişkinin farklı Türkçe anlatımları
LINK = r"(?:\s+(?:ile|sayesinde|kullanarak))?"

MOVE_POS = rf"{C}{LINK}\s+hareket\s+{POS}\b"
MOVE_NEG = rf"{C}{LINK}\s+hareket\s+{NEG}\b"

# "Sillerle değil, kamçıyla hareket eder" biçimi
MOVE_ALT_NEG = (
    rf"{C}\s+değil\s*,?\s*\w+\s+hareket\s+{POS}\b"
)

STRUCT_POS = (
    rf"{C}\s+"
    r"(?:var|vardır|bulunur|bulunuyor|bulunmaktadır)\b"
)

STRUCT_NEG = (
    rf"{C}\s+"
    r"(?:yok|yoktur|bulunmaz|bulunmuyor|bulunmamaktadır)\b"
)

DOUBLE_NEG = rf"{C}\s+yok\s+değil\b"


def merge_claims(claims):
    values = set(claims)

    if "affirmed" in values and "negated" in values:
        return "conflicting"

    if "uncertain" in values:
        return "uncertain"

    if values:
        return next(iter(values))

    return "not_assessed"


def analyze_cilia_claim(text):

    text = " ".join(text.lower().split())

    if not re.search(C, text):
        return {
            "structure": "not_mentioned",
            "movement": "not_mentioned"
        }

    structure_claims = []
    movement_claims = []

    # Noktalama işaretleriyle ifadeleri ayır
    clauses = re.findall(
        r"[^.!?;]+[.!?;]?", text
    )

    for clause in clauses:

        if not re.search(C, clause):
            continue

        # Soru ve belirsizlik kontrolü
        question = (
            clause.strip().endswith("?")
            or bool(re.search(
                r"\b(?:mi|mı|mu|mü)\b", clause
            ))
        )

        uncertain = bool(re.search(
            r"\b(?:bilmiyorum|emin değilim|kararsızım)\b",
            clause
        ))

        # Yapı iddiaları
        structure_positive = bool(
            re.search(STRUCT_POS, clause)
        )

        structure_negative = bool(
            re.search(STRUCT_NEG, clause)
        )

        double_negative = bool(
            re.search(DOUBLE_NEG, clause)
        )

        if (
            structure_positive
            or structure_negative
            or double_negative
        ):
            if question or uncertain or double_negative:
                structure_claims.append("uncertain")
            else:
                if structure_positive:
                    structure_claims.append("affirmed")

                if structure_negative:
                    structure_claims.append("negated")

        # Hareket iddiaları
        movement_positive = bool(
            re.search(MOVE_POS, clause)
        )

        movement_negative = bool(
            re.search(MOVE_NEG, clause)
            or re.search(MOVE_ALT_NEG, clause)
        )

        if movement_positive or movement_negative:

            if question or uncertain:
                movement_claims.append("uncertain")

            else:
                if movement_positive:
                    movement_claims.append("affirmed")

                if movement_negative:
                    movement_claims.append("negated")

    return {
        "structure": merge_claims(structure_claims),
        "movement": merge_claims(movement_claims)
    }
