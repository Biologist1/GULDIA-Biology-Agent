from scientific_semantics import normalize_scientific_statement
from scientific_context import detect_context
from scientific_pedagogy import assess_scientific_answer
from short_answer_recognition import assess_short_answer
from question_intent import detect_question_intent


def compare_assessment(
    student,
    expected,
    gemini_assessment,
    transcript_finished=None,
    question=""
):

    result = {
        "version": "V2",
        "gemini_assessment": gemini_assessment,
        "scientific_assessment": None,
        "agreement": None,
        "transcript_finished": transcript_finished,
        "transcript_chars": len(student),
        "question_intent": detect_question_intent(
            question
        )["intent"],
        "provisional": True
    }

    if not student.strip():

        result["status"] = "NO_TRANSCRIPT"
        return result

    # Referans cevabi standartlastir.

    context = detect_context(expected)

    if not context["scope"]:

        reference = normalize_scientific_statement(
            expected
        )

        if reference["status"] == "NORMALIZED":

            context = detect_context(
                reference["statement"]
            )

    result["scope"] = context["scope"]
    result["context_status"] = context["status"]

    if not context["scope"]:

        result["status"] = "NO_REFERENCE_CONTEXT"
        return result

    canonical = context["statement"]

    result["normalized_reference"] = canonical

    # Kisa cevabi soru baglaminda degerlendir.

    short = assess_short_answer(
        question,
        student,
        canonical,
        context["scope"]
    )

    blocked = {
        "UNSUPPORTED_QUESTION_FRAME",
        "REFERENCE_MISMATCH",
        "REFERENCE_NOT_VERIFIED"
    }

    if short["reason"] in blocked:

        result["status"] = short["reason"]
        return result

    if (
        short["reconstructed_statement"]
        or short["assessment"] == "unknown"
    ):

        evaluation = short
        method = "CONTEXTUAL_SHORT_ANSWER"

    else:

        # Tam bilimsel cumleleri degerlendir.

        normalized = normalize_scientific_statement(
            student
        )

        evaluation = assess_scientific_answer(
            normalized["statement"],
            canonical,
            context["scope"]
        )

        method = "FULL_STATEMENT"

    assessment = evaluation["assessment"]

    result["method"] = method
    result["scientific_assessment"] = assessment
    result["reason"] = evaluation["reason"]

    result["agreement"] = (
        assessment == gemini_assessment
    )

    result["status"] = (
        "AGREEMENT"
        if result["agreement"]
        else "DISAGREEMENT"
    )

    return result


if __name__ == "__main__":

    entity = (
        "Hücrede protein sentezinden sorumlu "
        "olan organel hangisidir?"
    )

    function = "Ribozomun görevi nedir?"

    reference = (
        "Ribozom organeli, hücrede "
        "protein sentezinden sorumludur."
    )

    tests = [
        (entity, "Ribozom.",
         reference, "correct", "correct"),

        (entity, "rebozar",
         reference, "correct", "ambiguous"),

        (entity, "Bilmiyorum.",
         reference, "unknown", "unknown"),

        (function, "Protein sentezi.",
         reference, "correct", "correct"),

        (function, "Ribozom protein sentezler.",
         reference, "incorrect", "correct"),

        (function, "Ribozom ATP sentezler.",
         reference, "incorrect", "incorrect"),

        (function, "Mitokondri ATP üretir.",
         reference, "unrelated", "unrelated"),

        (function, "Protein.",
         reference, "partial", "ambiguous"),

        (entity, "Ribozom.",
         "Mitokondri ATP üretir.",
         "correct", None),

        ("ATP nedir?", "Enerji.",
         "ATP enerji aktarır.",
         "correct", None),

        (entity, "",
         reference, "correct", None),

        (entity, "Ribozom.",
         "Protein sentezi yapmak.",
         "correct", None)
    ]

    passed = 0

    for question, student, expected, gemini, target in tests:

        result = compare_assessment(
            student,
            expected,
            gemini,
            question=question
        )

        actual = result["scientific_assessment"]
        success = actual == target

        passed += int(success)

        print("\nQUESTION:", question)
        print("STUDENT:", student)
        print("GEMINI:", gemini)
        print("SCIENTIFIC:", actual)
        print("EXPECTED:", target)
        print("STATUS:", result["status"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC SHADOW V2: HAZIR")
