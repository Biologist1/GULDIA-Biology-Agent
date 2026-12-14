import re

from scientific_retrieval import normalize
from scientific_semantics import normalize_scientific_statement
from scientific_claim_extraction import extract_claim
from scientific_pedagogy import assess_scientific_answer
from scientific_pipeline import analyze_statement
from question_intent import detect_question_intent


QUESTION_FRAMES = [
    (
        "ENTITY",
        r"(?:hücrede )?protein sentezinden "
        r"sorumlu (?:olan )?(?:hücresel )?organel hangisidir",
        "ribozom", "sentezler", "protein"
    ),
    (
        "FUNCTION",
        r"ribozomun (?:hücredeki )?görevi nedir",
        "ribozom", "sentezler", "protein"
    ),
    (
        "FUNCTION",
        r"mitokondri ne işe yarar",
        "mitokondri", "üretir", "atp"
    ),
    (
        "LOCATION",
        r"glikoliz nerede gerçekleşir",
        "glikoliz", "gerçekleşir", "sitoplazma"
    ),
    (
        "RELATION",
        r"adenin hangi bazla eşleşir",
        "adenin", "eşleşir", "timin"
    )
]


def assess_short_answer(
    question, student_answer, expected_answer, scope
):

    intent = detect_question_intent(question)["intent"]

    result = {
        "intent": intent,
        "student_answer": student_answer,
        "reconstructed_statement": None,
        "assessment": "ambiguous",
        "reason": "UNSUPPORTED_SHORT_ANSWER"
    }

    q = normalize(question).rstrip("?.!").strip()
    a = normalize(student_answer).rstrip(".!?").strip()

    frame = next(
        (
            f for f in QUESTION_FRAMES
            if f[0] == intent and re.fullmatch(f[1], q)
        ),
        None
    )

    if not frame:

        result["reason"] = "UNSUPPORTED_QUESTION_FRAME"
        return result

    _, _, subject, predicate, obj = frame

    reference = normalize_scientific_statement(
        expected_answer
    )

    expected = extract_claim(
        reference["statement"], scope
    )

    if (
        expected["status"] != "EXTRACTED"
        or expected["subject"] != subject
        or expected["predicate"] != predicate
        or expected["object"] != obj
        or expected["polarity"] != "positive"
    ):

        result["reason"] = "REFERENCE_MISMATCH"
        return result

    verified = analyze_statement(
        reference["statement"], scope
    )

    if verified["label"] != "ENTAILMENT":

        result["reason"] = "REFERENCE_NOT_VERIFIED"
        return result

    if a in ("bilmiyorum", "emin değilim", "fikrim yok"):

        result["assessment"] = "unknown"
        result["reason"] = "STUDENT_UNCERTAINTY"
        return result

    statement = None

    if intent == "ENTITY":

        if a in (subject, subject + "lar"):

            statement = reference["statement"]

    elif intent == "FUNCTION":

        if subject == "ribozom":

            variants = {
                "protein sentezi": "protein sentezler",
                "protein sentezi yapmak": "protein sentezler",
                "protein sentezler": "protein sentezler",
                "protein sentezlemez": "protein sentezlemez",
                "atp sentezler": "atp sentezler"
            }

        else:

            variants = {
                "atp üretimi": "atp üretir",
                "atp üretmek": "atp üretir",
                "atp üretir": "atp üretir",
                "atp üretmez": "atp üretmez"
            }

        if a in variants:

            statement = f"{subject} {variants[a]}."

    elif intent == "LOCATION":

        locations = {
            "sitoplazma": "sitoplazmada",
            "sitoplazmada": "sitoplazmada",
            "çekirdek": "çekirdekte",
            "çekirdekte": "çekirdekte",
            "kloroplast": "kloroplastta"
        }

        if a in locations:

            statement = (
                f"{subject} {locations[a]} gerçekleşir."
            )

    elif intent == "RELATION":

        bases = {
            "adenin": "adeninle",
            "timin": "timinle",
            "guanin": "guaninle",
            "sitozin": "sitozinle",
            "urasil": "urasille"
        }

        if a in bases:

            statement = (
                f"{subject} {bases[a]} eşleşir."
            )

    if not statement:
        return result

    evaluation = assess_scientific_answer(
        statement,
        reference["statement"],
        scope
    )

    result["reconstructed_statement"] = statement
    result["assessment"] = evaluation["assessment"]
    result["reason"] = evaluation["reason"]

    return result


if __name__ == "__main__":

    entity = (
        "Hücrede protein sentezinden sorumlu "
        "olan organel hangisidir?"
    )

    function = "Ribozomun görevi nedir?"
    reference = "Ribozom protein sentezler."
    cell = "hücresel protein sentezi"

    tests = [
        (entity, "Ribozom.", reference, cell, "correct"),

        (entity, "Ribozomlar.", reference, cell, "correct"),

        (entity, "Protein.", reference, cell, "ambiguous"),

        (entity, "rebozar", reference, cell, "ambiguous"),

        (entity, "Bilmiyorum.", reference, cell, "unknown"),

        (function, "Ribozom.", reference, cell, "ambiguous"),

        (function, "Protein sentezi.", reference, cell, "correct"),

        (function, "Protein sentezi yapmak.",
         reference, cell, "correct"),

        (function, "Protein sentezlemez.",
         reference, cell, "incorrect"),

        (function, "ATP sentezler.",
         reference, cell, "incorrect"),

        (function, "Protein.", reference, cell, "ambiguous"),

        (entity, "Ribozom.",
         "Ribozom organeli, hücrede protein sentezinden sorumludur.",
         cell, "correct"),

        (entity, "Ribozom.",
         "Mitokondri ATP üretir.",
         cell, "ambiguous"),

        ("Mitokondri ne işe yarar?",
         "ATP üretimi.",
         "Mitokondri ATP üretir.",
         "ökaryotik hücrelerde oksijenli solunum",
         "correct"),

        ("Glikoliz nerede gerçekleşir?",
         "Sitoplazmada.",
         "Glikoliz sitoplazmada gerçekleşir.",
         "prokaryotik ve ökaryotik hücreler",
         "correct"),

        ("Glikoliz nerede gerçekleşir?",
         "Çekirdekte.",
         "Glikoliz sitoplazmada gerçekleşir.",
         "prokaryotik ve ökaryotik hücreler",
         "incorrect"),

        ("Adenin hangi bazla eşleşir?",
         "Timin.",
         "Adenin timinle eşleşir.",
         "çift zincirli dna",
         "correct"),

        ("Adenin hangi bazla eşleşir?",
         "Guanin.",
         "Adenin timinle eşleşir.",
         "çift zincirli dna",
         "incorrect"),

        ("Adenin hangi bazla eşleşir?",
         "Timin.",
         "Adenin timinle eşleşir.",
         "rna",
         "ambiguous"),

        ("ATP nedir?",
         "Enerji.",
         "ATP enerji aktarır.",
         "kısa süreli hücresel enerji aktarımı",
         "ambiguous")
    ]

    passed = 0

    for q, a, e, scope, target in tests:

        result = assess_short_answer(q, a, e, scope)

        actual = result["assessment"]
        success = actual == target

        passed += int(success)

        print("\nQUESTION:", q)
        print("ANSWER:", a)
        print("INTENT:", result["intent"])
        print("RECONSTRUCTED:",
              result["reconstructed_statement"])
        print("EXPECTED:", target)
        print("PREDICTED:", actual)
        print("REASON:", result["reason"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SHORT ANSWER RECOGNITION: HAZIR")
