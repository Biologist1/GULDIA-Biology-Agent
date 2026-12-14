from pedagogical_policy import PedagogicalPolicy
from scientific_pedagogy import assess_scientific_answer
from scientific_pipeline import analyze_statement


class ScientificPedagogicalController:

    def __init__(self):

        self.policy = PedagogicalPolicy()
        self.scope = None

    def start_question(
        self, question, expected_answer, scope
    ):

        if not all(
            isinstance(x, str) and x.strip()
            for x in (question, expected_answer, scope)
        ):
            return {
                "status": "rejected",
                "reason": "INVALID_QUESTION_DATA"
            }

        verification = analyze_statement(
            expected_answer, scope
        )

        if verification["label"] != "ENTAILMENT":

            return {
                "status": "rejected",
                "reason": "EXPECTED_ANSWER_NOT_VERIFIED",
                "verification": verification
            }

        self.scope = scope

        result = self.policy.start(
            question, expected_answer
        )

        return {
            "status": "accepted",
            "verification": verification,
            **result
        }

    def assess_answer(
        self, question_id, student_answer
    ):

        if not self.policy.question:

            return {
                "status": "rejected",
                "action": "no_active_question"
            }

        if question_id != self.policy.question_id:

            return {
                "status": "rejected",
                "action": "stale_assessment"
            }

        if not isinstance(student_answer, str) or \
                not student_answer.strip():

            return {
                "status": "rejected",
                "reason": "INVALID_STUDENT_ANSWER"
            }

        assessment = assess_scientific_answer(
            student_answer,
            self.policy.expected_answer,
            self.scope
        )

        decision = self.policy.decide(
            question_id,
            assessment["assessment"]
        )

        return {
            "status": "ok",
            "scientific_assessment": assessment,
            **decision
        }

    def end_question(self, question_id):

        if question_id != self.policy.question_id:

            return {
                "status": "rejected",
                "action": "stale_question"
            }

        self.policy.question = ""
        self.policy.expected_answer = ""
        self.policy.hint_level = 0
        self.scope = None

        return {
            "status": "ok",
            "action": "question_closed"
        }


if __name__ == "__main__":

    controller = ScientificPedagogicalController()

    scope = "hücresel protein sentezi"

    passed = 0
    total = 0

    def check(name, actual, expected):

        global passed, total

        total += 1

        success = actual == expected
        passed += int(success)

        print("\nTEST:", name)
        print("EXPECTED:", expected)
        print("ACTUAL:", actual)
        print("RESULT:", "PASS" if success else "FAIL")

    result = controller.start_question(
        "Ribozomun görevi nedir?",
        "Ribozom ATP sentezler.",
        scope
    )

    check(
        "Reject invalid reference answer",
        result["status"],
        "rejected"
    )

    result = controller.start_question(
        "Ribozomun görevi nedir?",
        "Ribozom protein sentezler.",
        scope
    )

    check(
        "Accept verified reference answer",
        result["status"],
        "accepted"
    )

    qid = result["question_id"]

    tests = [
        (
            "Mitokondri ATP üretir.",
            "repeat_question"
        ),
        (
            "Protein.",
            "request_clarification"
        ),
        (
            "Ribozom ATP sentezler.",
            "give_hint_1"
        ),
        (
            "Bilmiyorum.",
            "give_hint_2"
        ),
        (
            "Ribozom protein sentezlemez.",
            "give_hint_3"
        ),
        (
            "Bilmiyorum.",
            "give_hint_3"
        ),
        (
            "Ribozom protein sentezler.",
            "request_reasoning"
        )
    ]

    for answer, expected in tests:

        result = controller.assess_answer(
            qid, answer
        )

        check(
            answer,
            result["action"],
            expected
        )

    result = controller.assess_answer(
        qid + 1,
        "Ribozom protein sentezler."
    )

    check(
        "Stale assessment",
        result["action"],
        "stale_assessment"
    )

    result = controller.end_question(qid)

    check(
        "Close active question",
        result["action"],
        "question_closed"
    )

    result = controller.assess_answer(
        qid,
        "Ribozom protein sentezler."
    )

    check(
        "Assessment without active question",
        result["action"],
        "no_active_question"
    )

    print(f"\nPASSED: {passed}/{total}")

    assert passed == total

    print("SCIENTIFIC PEDAGOGICAL CONTROLLER: HAZIR")
