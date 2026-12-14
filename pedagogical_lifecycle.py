from dataclasses import dataclass


ASSESSMENTS = {
    "correct",
    "incorrect",
    "partial",
    "unknown",
    "unrelated",
    "ambiguous"
}


@dataclass
class PedagogicalLifecycle:

    question_id: int = 0
    root_question_id: int = 0
    question: str = ""
    expected_answer: str = ""
    hint_level: int = 0
    state: str = "IDLE"

    def snapshot(self, action):

        return {
            "question_id": self.question_id,
            "root_question_id": self.root_question_id,
            "state": self.state,
            "action": action,
            "hint_level": self.hint_level
        }

    def valid_question(self, question, expected_answer):

        return all(
            isinstance(x, str) and x.strip()
            for x in (question, expected_answer)
        )

    def start(self, question, expected_answer):

        if self.state != "IDLE":
            return self.snapshot(
                "active_question_exists"
            )

        if not self.valid_question(
            question, expected_answer
        ):
            return self.snapshot("invalid_question")

        self.question_id += 1
        self.root_question_id = self.question_id

        self.question = question
        self.expected_answer = expected_answer
        self.hint_level = 0
        self.state = "WAITING_ANSWER"

        return self.snapshot("ask_question")

    def start_reasoning(
        self, question_id, question, expected_answer
    ):

        if question_id != self.question_id:
            return self.snapshot("stale_question")

        if self.state != "REASONING_REQUIRED":
            return self.snapshot(
                "reasoning_not_required"
            )

        if not self.valid_question(
            question, expected_answer
        ):
            return self.snapshot("invalid_question")

        self.question_id += 1
        self.question = question
        self.expected_answer = expected_answer
        self.hint_level = 0

        self.state = "WAITING_REASONING"

        return self.snapshot("ask_reasoning")

    def decide(self, question_id, assessment):

        if self.state == "IDLE":
            return self.snapshot("no_active_question")

        if question_id != self.question_id:
            return self.snapshot("stale_assessment")

        if self.state == "REASONING_REQUIRED":
            return self.snapshot(
                "register_reasoning_first"
            )

        if self.state == "READY_TO_CLOSE":
            return self.snapshot("close_question_first")

        if assessment not in ASSESSMENTS:
            return self.snapshot("invalid_assessment")

        if assessment == "unrelated":

            action = "repeat_question"

        elif assessment == "ambiguous":

            action = "request_clarification"

        elif assessment in {
            "incorrect", "partial", "unknown"
        }:

            self.hint_level = min(
                self.hint_level + 1, 3
            )

            action = f"give_hint_{self.hint_level}"

        elif assessment == "correct":

            if self.state == "WAITING_ANSWER":

                self.state = "REASONING_REQUIRED"
                action = "request_reasoning"

            elif self.state == "WAITING_REASONING":

                self.state = "READY_TO_CLOSE"
                action = "complete_question"

        return {
            **self.snapshot(action),
            "assessment": assessment
        }

    def end(self, question_id, reason="completed"):

        if self.state == "IDLE":
            return self.snapshot("no_active_question")

        if question_id != self.question_id:
            return self.snapshot("stale_question")

        if reason not in {"completed", "abandoned"}:
            return self.snapshot("invalid_end_reason")

        if (
            reason == "completed"
            and self.state != "READY_TO_CLOSE"
        ):
            return self.snapshot(
                "question_not_completed"
            )

        self.question = ""
        self.expected_answer = ""
        self.hint_level = 0
        self.state = "IDLE"

        return {
            **self.snapshot("question_closed"),
            "closure_reason": reason
        }


if __name__ == "__main__":

    p = PedagogicalLifecycle()

    passed = 0

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    r = p.decide(1, "correct")
    check("NO ACTIVE QUESTION",
          r["action"] == "no_active_question")

    r = p.start(
        "Ribozomun görevi nedir?",
        "Ribozom protein sentezler."
    )

    check("START QUESTION",
          r["state"] == "WAITING_ANSWER")

    check("QUESTION ID",
          p.question_id == 1)

    r = p.start(
        "Mitokondrinin görevi nedir?",
        "Mitokondri ATP üretir."
    )

    check("ACTIVE QUESTION PROTECTION",
          r["action"] == "active_question_exists"
          and p.question_id == 1)

    r = p.decide(1, "incorrect")

    check("FIRST HINT",
          r["action"] == "give_hint_1")

    r = p.decide(1, "partial")

    check("SECOND HINT",
          r["action"] == "give_hint_2")

    r = p.decide(1, "unknown")

    check("THIRD HINT",
          r["action"] == "give_hint_3")

    r = p.decide(1, "incorrect")

    check("HINT LIMIT",
          r["hint_level"] == 3)

    r = p.decide(99, "correct")

    check("STALE ASSESSMENT",
          r["action"] == "stale_assessment")

    r = p.end(1)

    check("PREMATURE CLOSURE PROTECTION",
          r["action"] == "question_not_completed")

    r = p.decide(1, "correct")

    check("REASONING REQUIRED",
          r["state"] == "REASONING_REQUIRED")

    r = p.decide(1, "correct")

    check("REPEATED ASSESSMENT PROTECTION",
          r["action"] == "register_reasoning_first")

    r = p.start_reasoning(
        1,
        "Ribozomun protein sentezindeki rolü nedir?",
        "Ribozom mRNA bilgisine göre protein sentezler."
    )

    check("REASONING REGISTRATION",
          r["state"] == "WAITING_REASONING")

    check("NEW REASONING ID",
          p.question_id == 2)

    check("PARENT QUESTION LINK",
          p.root_question_id == 1)

    r = p.decide(1, "correct")

    check("OLD QUESTION PROTECTION",
          r["action"] == "stale_assessment")

    r = p.decide(2, "correct")

    check("REASONING COMPLETED",
          r["state"] == "READY_TO_CLOSE")

    r = p.end(2)

    check("QUESTION CLOSED",
          r["state"] == "IDLE"
          and r["closure_reason"] == "completed")

    r = p.start(
        "Mitokondrinin görevi nedir?",
        "Mitokondri ATP üretir."
    )

    check("NEXT QUESTION",
          p.question_id == 3
          and r["state"] == "WAITING_ANSWER")

    r = p.end(3, reason="abandoned")

    check("ABANDONED QUESTION",
          r["state"] == "IDLE"
          and r["closure_reason"] == "abandoned")

    print(f"\nPASSED: {passed}/20")

    assert passed == 20

    print("PEDAGOGICAL LIFECYCLE: HAZIR")
