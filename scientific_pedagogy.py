from scientific_claim_extraction import extract_claim
from scientific_pipeline import analyze_statement
from scientific_context import detect_context
from scientific_retrieval import normalize


def canonical_relation(claim):

    subject = claim["subject"]
    predicate = claim["predicate"]
    obj = claim["object"]

    if predicate == "eşleşir":
        subject, obj = sorted([subject, obj])

    return subject, predicate, obj


def assess_scientific_answer(
    student_answer,
    expected_answer,
    scope
):

    result = {
        "student_answer": student_answer,
        "expected_answer": expected_answer,
        "assessment": "ambiguous",
        "reason": "",
        "verification": None
    }

    text = normalize(student_answer).rstrip(".!?")

    if text in ("bilmiyorum", "emin değilim", "fikrim yok"):

        result["assessment"] = "unknown"
        result["reason"] = "STUDENT_UNCERTAINTY"

        return result

    expected = extract_claim(expected_answer, scope)

    if expected["status"] != "EXTRACTED":

        result["reason"] = "EXPECTED_CLAIM_NOT_EXTRACTED"

        return result

    expected_check = analyze_statement(
        expected_answer, scope
    )

    if expected_check["label"] != "ENTAILMENT":

        result["reason"] = "EXPECTED_ANSWER_NOT_VERIFIED"

        return result

    context = detect_context(student_answer)

    if (
        context["status"] == "DETECTED"
        and context["scope"] != scope
    ):

        result["reason"] = "CONTEXT_MISMATCH"

        return result

    statement = context["statement"]

    student = extract_claim(statement, scope)

    if student["status"] != "EXTRACTED":

        result["reason"] = "STUDENT_CLAIM_NOT_EXTRACTED"

        return result

    same_subject = (
        student["subject"] == expected["subject"]
    )

    same_relation = (
        student["predicate"] == expected["predicate"]
    )

    same_claim = (
        canonical_relation(student)
        == canonical_relation(expected)
    )

    if not same_claim and not same_subject:

        result["assessment"] = "unrelated"
        result["reason"] = "DIFFERENT_SUBJECT"

        return result

    if not same_relation:

        result["reason"] = "DIFFERENT_RELATION"

        return result

    verification = analyze_statement(
        statement, scope
    )

    result["verification"] = verification

    label = verification["label"]

    if (
        same_claim
        and student["polarity"] == expected["polarity"]
        and label == "ENTAILMENT"
    ):

        result["assessment"] = "correct"
        result["reason"] = "VERIFIED_EXPECTED_ANSWER"

    elif label == "CONTRADICTION":

        result["assessment"] = "incorrect"
        result["reason"] = "SCIENTIFIC_CONTRADICTION"

    else:

        result["reason"] = "INSUFFICIENT_ANSWER_EVIDENCE"

    return result


if __name__ == "__main__":

    cell = "hücresel protein sentezi"
    dna = "çift zincirli dna"

    expected = "Ribozom protein sentezler."

    tests = [
        ("Ribozom protein sentezler.",
         expected, cell, "correct"),

        ("Ribozomlar protein sentezler.",
         expected, cell, "correct"),

        ("Ribozom ATP sentezler.",
         expected, cell, "incorrect"),

        ("Ribozom protein sentezlemez.",
         expected, cell, "incorrect"),

        ("Mitokondri ATP üretir.",
         expected, cell, "unrelated"),

        ("Glikoliz sitoplazmada gerçekleşir.",
         expected, cell, "unrelated"),

        ("Bilmiyorum.",
         expected, cell, "unknown"),

        ("Emin değilim.",
         expected, cell, "unknown"),

        ("Protein.",
         expected, cell, "ambiguous"),

        ("Ribozom glikoz sentezler.",
         expected, cell, "ambiguous"),

        ("Timin adeninle eşleşir.",
         "Adenin timinle eşleşir.",
         dna, "correct"),

        ("Adenin guaninle eşleşir.",
         "Adenin timinle eşleşir.",
         dna, "incorrect"),

        ("RNA'da adenin urasille eşleşir.",
         "Adenin timinle eşleşir.",
         dna, "ambiguous"),

        ("Ribozom ATP sentezler.",
         "Ribozom ATP sentezler.",
         cell, "ambiguous")
    ]

    passed = 0

    for answer, expected, scope, target in tests:

        result = assess_scientific_answer(
            answer, expected, scope
        )

        actual = result["assessment"]

        success = actual == target
        passed += int(success)

        print("\nSTUDENT:", answer)
        print("EXPECTED ANSWER:", expected)
        print("EXPECTED LABEL:", target)
        print("PREDICTED:", actual)
        print("REASON:", result["reason"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC PEDAGOGY: HAZIR")
