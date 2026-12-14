from dataclasses import dataclass


@dataclass
class PedagogicalPolicy:

    question_id: int = 0
    question: str = ""
    expected_answer: str = ""
    hint_level: int = 0

    def start(self, question, expected_answer):

        self.question_id += 1
        self.question = question
        self.expected_answer = expected_answer
        self.hint_level = 0

        return {
            "question_id": self.question_id,
            "state": "waiting_answer",
            "question": self.question
        }

    def decide(self, question_id, assessment):

        if not self.question:
            return {"action": "no_active_question"}

        if question_id != self.question_id:
            return {"action": "stale_assessment"}

        if assessment == "unrelated":
            action = "repeat_question"

        elif assessment == "ambiguous":
            action = "request_clarification"

        elif assessment in (
            "incorrect",
            "partial",
            "unknown"
        ):
            self.hint_level = min(
                self.hint_level + 1, 3
            )
            action = f"give_hint_{self.hint_level}"

        elif assessment == "correct":
            action = "request_reasoning"

        else:
            action = "request_clarification"

        return {
            "question_id": self.question_id,
            "assessment": assessment,
            "action": action,
            "hint_level": self.hint_level
        }
