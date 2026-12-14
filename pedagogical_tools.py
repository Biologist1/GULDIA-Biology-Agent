from pedagogical_policy import PedagogicalPolicy
import json


PEDAGOGICAL_TOOLS = [
    {
        "name": "start_question",
        "description": (
            "Yeni bir biyoloji sorusu sormadan once "
            "soruyu ve bilimsel referans cevabi kaydeder."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "question": {"type": "STRING"},
                "expected_answer": {"type": "STRING"}
            },
            "required": [
                "question", "expected_answer"
            ]
        }
    },
    {
        "name": "assess_answer",
        "description": (
            "Ogrenci yanitini aktif soruya gore "
            "degerlendirir ve pedagojik eylemi belirler."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "question_id": {"type": "INTEGER"},
                "assessment": {
                    "type": "STRING",
                    "enum": [
                        "correct",
                        "incorrect",
                        "partial",
                        "unknown",
                        "unrelated",
                        "ambiguous"
                    ]
                }
            },
            "required": [
                "question_id", "assessment"
            ]
        }
    },
    {
        "name": "end_question",
        "description": (
            "Tamamlanan veya terk edilen "
            "aktif soruyu kapatir."
        ),
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "question_id": {"type": "INTEGER"}
            },
            "required": ["question_id"]
        }
    }
]


class TeachingTools:

    NAMES = {
        "start_question",
        "assess_answer",
        "end_question"
    }

    def __init__(self):
        self.policy = PedagogicalPolicy()
        self.completed_calls = {}

    def execute(self, call):

        name = call.get("name")
        args = call.get("args") or {}
        call_id = call.get("id")

        if not isinstance(args, dict):
            return {"status": "invalid_args"}

        if call_id and call_id in self.completed_calls:
            return self.completed_calls[call_id]

        if name == "start_question":

            question = args.get("question")
            expected = args.get("expected_answer")

            if not all(
                isinstance(x, str) and x.strip()
                for x in (question, expected)
            ):
                return {"status": "invalid_args"}

            result = self.policy.start(
                question, expected
            )

        elif name == "assess_answer":

            assessment = args.get("assessment")
            qid = args.get("question_id")

            if assessment not in (
                "correct", "incorrect", "partial",
                "unknown", "unrelated", "ambiguous"
            ):
                return {"status": "invalid_assessment"}

            result = self.policy.decide(
                qid, assessment
            )

        elif name == "end_question":

            if args.get("question_id") != \
                    self.policy.question_id:
                return {"status": "stale_question"}

            self.policy.question = ""
            self.policy.expected_answer = ""
            self.policy.hint_level = 0

            result = {"action": "question_closed"}

        else:
            return {"status": "unknown_tool"}

        result = {"status": "ok", **result}

        if call_id:
            self.completed_calls[call_id] = result

            if len(self.completed_calls) > 256:
                oldest = next(iter(self.completed_calls))
                self.completed_calls.pop(oldest)

        print(
            "[PEDAGOGICAL FSM]",
            json.dumps({
                "tool": name,
                "question_id": self.policy.question_id,
                "action": result.get("action"),
                "assessment": result.get("assessment"),
                "hint_level": self.policy.hint_level
            }, ensure_ascii=False),
            flush=True
        )

        return result
