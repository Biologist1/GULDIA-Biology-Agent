import re

from dual_asr_fusion import normalize_transcript


QUESTION_ACTIONS = {
    "ask_question",
    "ask_reasoning"
}

ASSESSMENT_ACTIONS = {
    "request_reasoning",
    "complete_question",
    "give_hint_1",
    "give_hint_2",
    "give_hint_3",
    "repeat_question",
    "request_clarification"
}


def inspect_output(
    output_text,
    state,
    active_question,
    tool_results,
    exam_active=True
):

    result = {
        "status": None,
        "reason": None,
        "state": state,
        "output_text": output_text,
        "active_question": active_question,
        "question_count": output_text.count("?"),
        "live_output_modified": False,
        "scientifically_verified": False
    }

    def finish(status, reason):

        result["status"] = status
        result["reason"] = reason

        return result

    if not exam_active:

        return finish(
            "OUTSIDE_EXAM",
            "EXAM_NOT_ACTIVE"
        )

    if not output_text.strip():

        return finish(
            "BLOCK",
            "EMPTY_OUTPUT"
        )

    # Engellenen arac islemleri

    if any(
        r.get("status") != "ok"
        for r in tool_results
    ):

        return finish(
            "BLOCK",
            "REJECTED_TOOL_OPERATION"
        )

    actions = [
        r.get("action")
        for r in tool_results
        if r.get("status") == "ok"
    ]

    # Gerekce sorusu kaydedilmeden konusma

    if state == "REASONING_REQUIRED":

        return finish(
            "BLOCK",
            "REASONING_NOT_REGISTERED"
        )

    if state == "READY_TO_CLOSE":

        return finish(
            "BLOCK",
            "QUESTION_NOT_CLOSED"
        )

    # Birden fazla soru kontrolu

    if result["question_count"] > 1:

        return finish(
            "BLOCK",
            "MULTIPLE_QUESTIONS"
        )

    normalized_output = normalize_transcript(
        output_text
    )

    normalized_question = normalize_transcript(
        active_question
    )

    feedback = re.search(
        r"\b(?:doğru cevap|yanlış cevap|"
        r"çok doğru|tam olarak doğru değil|"
        r"cevabın doğru|cevabın yanlış)\b",
        normalized_output
    )

    if feedback and not any(
        action in ASSESSMENT_ACTIONS
        for action in actions
    ):

        return finish(
            "BLOCK",
            "UNAUTHORIZED_FEEDBACK"
        )

    # Yeni soru kaydi

    registered = any(
        action in QUESTION_ACTIONS
        for action in actions
    )

    if registered:

        if not normalized_question:

            return finish(
                "BLOCK",
                "MISSING_REGISTERED_QUESTION"
            )

        if not re.search(
            r"(?<!\w)"
            + re.escape(normalized_question)
            + r"(?!\w)",
            normalized_output
        ):

            return finish(
                "BLOCK",
                "REGISTERED_QUESTION_MISMATCH"
            )

        return finish(
            "STRUCTURAL_PASS",
            "REGISTERED_QUESTION_PRESENT"
        )

    # Aktif soru yokken yeni soru sorulmasi

    if state == "IDLE" and result["question_count"]:

        return finish(
            "BLOCK",
            "UNREGISTERED_QUESTION"
        )

    # Aktif sorunun birebir tekrari

    if (
        state in {
            "WAITING_ANSWER",
            "WAITING_REASONING"
        }
        and normalized_question
        and normalized_output == normalized_question
    ):

        return finish(
            "STRUCTURAL_PASS",
            "ACTIVE_QUESTION_REPEATED"
        )

    # Ipucu ve serbest metin semantik denetim gerektirir

    return finish(
        "REVIEW_REQUIRED",
        "FREE_TEXT_NOT_VERIFIED"
    )


if __name__ == "__main__":

    q = "Ribozomun görevi nedir?"

    reasoning = (
        "Ribozom protein sentezini nasıl gerçekleştirir?"
    )

    def ok(action):

        return {
            "status": "ok",
            "action": action
        }

    def blocked(action):

        return {
            "status": "blocked",
            "action": action
        }

    tests = [
        (
            q,
            "WAITING_ANSWER",
            q,
            [ok("ask_question")],
            "REGISTERED_QUESTION_PRESENT"
        ),
        (
            "Mitokondrinin görevi nedir?",
            "WAITING_ANSWER",
            q,
            [blocked("active_question_exists")],
            "REJECTED_TOOL_OPERATION"
        ),
        (
            "Mitokondrinin görevi nedir?",
            "IDLE",
            "",
            [],
            "UNREGISTERED_QUESTION"
        ),
        (
            "Mitokondrinin görevi nedir?",
            "WAITING_ANSWER",
            q,
            [ok("ask_question")],
            "REGISTERED_QUESTION_MISMATCH"
        ),
        (
            reasoning,
            "REASONING_REQUIRED",
            q,
            [ok("request_reasoning")],
            "REASONING_NOT_REGISTERED"
        ),
        (
            reasoning,
            "WAITING_REASONING",
            reasoning,
            [
                ok("request_reasoning"),
                ok("ask_reasoning")
            ],
            "REGISTERED_QUESTION_PRESENT"
        ),
        (
            "Doğru cevap.",
            "WAITING_ANSWER",
            q,
            [],
            "UNAUTHORIZED_FEEDBACK"
        ),
        (
            "Ribozomun görevi nedir? ATP nedir?",
            "WAITING_ANSWER",
            q,
            [ok("ask_question")],
            "MULTIPLE_QUESTIONS"
        ),
        (
            q,
            "WAITING_ANSWER",
            q,
            [],
            "ACTIVE_QUESTION_REPEATED"
        ),
        (
            "Proteinlerin yapı taşlarını düşün.",
            "WAITING_ANSWER",
            q,
            [ok("give_hint_1")],
            "FREE_TEXT_NOT_VERIFIED"
        ),
        (
            "Sıradaki soruya geçelim.",
            "READY_TO_CLOSE",
            q,
            [ok("complete_question")],
            "QUESTION_NOT_CLOSED"
        ),
        (
            "",
            "WAITING_ANSWER",
            q,
            [],
            "EMPTY_OUTPUT"
        )
    ]

    passed = 0

    for i, (
        output, state, question,
        tools, expected
    ) in enumerate(tests, 1):

        r = inspect_output(
            output, state, question, tools
        )

        success = r["reason"] == expected

        passed += int(success)

        print(f"\nTEST {i}")
        print("OUTPUT:", output)
        print("STATE:", state)
        print("EXPECTED:", expected)
        print("RESULT:", r["reason"])
        print("STATUS:", r["status"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("PEDAGOGICAL OUTPUT GUARD: HAZIR")
