from scientific_context import detect_context
from scientific_pedagogy import assess_scientific_answer


def compare_assessment(
    student,
    expected,
    gemini_assessment,
    transcript_finished=None
):

    result = {
        "gemini_assessment": gemini_assessment,
        "scientific_assessment": None,
        "agreement": None,
        "transcript_finished": transcript_finished,
        "transcript_chars": len(student)
    }

    if not student.strip():

        result["status"] = "NO_TRANSCRIPT"
        return result

    context = detect_context(expected)

    result["scope"] = context["scope"]
    result["context_status"] = context["status"]

    if not context["scope"]:

        result["status"] = "NO_REFERENCE_CONTEXT"
        return result

    scientific = assess_scientific_answer(
        student,
        context["statement"],
        context["scope"]
    )

    assessment = scientific["assessment"]

    result["scientific_assessment"] = assessment
    result["reason"] = scientific["reason"]

    result["agreement"] = (
        assessment == gemini_assessment
    )

    result["status"] = (
        "AGREEMENT"
        if result["agreement"]
        else "DISAGREEMENT"
    )

    result["provisional"] = True

    return result
