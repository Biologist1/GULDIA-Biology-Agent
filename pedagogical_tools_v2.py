import json
from copy import deepcopy

from pedagogical_tools import PEDAGOGICAL_TOOLS
from pedagogical_lifecycle import (
    PedagogicalLifecycle,
    ASSESSMENTS
)


PEDAGOGICAL_TOOLS_V2 = deepcopy(
    PEDAGOGICAL_TOOLS
)

PEDAGOGICAL_TOOLS_V2.append({
    "name": "start_reasoning",
    "description": (
        "Dogru cevaplanan ana sorunun ardindan "
        "gerekce sorusunu kaydeder ve yeni "
        "question_id olusturur."
    ),
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "question_id": {
                "type": "INTEGER"
            },
            "question": {
                "type": "STRING"
            },
            "expected_answer": {
                "type": "STRING"
            }
        },
        "required": [
            "question_id",
            "question",
            "expected_answer"
        ]
    }
})


for tool in PEDAGOGICAL_TOOLS_V2:

    if tool["name"] == "end_question":

        tool["parameters"]["properties"][
            "reason"
        ] = {
            "type": "STRING",
            "enum": [
                "completed",
                "abandoned"
            ]
        }

        tool["parameters"]["required"].append(
            "reason"
        )


SUCCESS_ACTIONS = {
    "ask_question",
    "ask_reasoning",
    "request_reasoning",
    "complete_question",
    "question_closed",
    "repeat_question",
    "request_clarification",
    "give_hint_1",
    "give_hint_2",
    "give_hint_3"
}


class TeachingToolsV2:

    NAMES = {
        "start_question",
        "start_reasoning",
        "assess_answer",
        "end_question"
    }

    def __init__(self):

        self.policy = PedagogicalLifecycle()
        self.completed_calls = {}

    def execute(self, call):

        name = call.get("name")
        args = call.get("args", {})
        call_id = call.get("id")

        if not isinstance(args, dict):
            return {"status": "invalid_args"}

        if name not in self.NAMES:
            return {"status": "unknown_tool"}

        if call_id is not None and not isinstance(
            call_id, str
        ):
            return {"status": "invalid_call_id"}

        if call_id and call_id in self.completed_calls:

            return deepcopy(
                self.completed_calls[call_id]
            )

        if name != "start_question":

            if type(args.get("question_id")) is not int:

                return {
                    "status": "invalid_question_id"
                }

        if name == "start_question":

            result = self.policy.start(
                args.get("question"),
                args.get("expected_answer")
            )

        elif name == "start_reasoning":

            result = self.policy.start_reasoning(
                args["question_id"],
                args.get("question"),
                args.get("expected_answer")
            )

        elif name == "assess_answer":

            assessment = args.get("assessment")

            if (
                not isinstance(assessment, str)
                or assessment not in ASSESSMENTS
            ):

                return {
                    "status": "invalid_assessment"
                }

            result = self.policy.decide(
                args["question_id"],
                assessment
            )

        elif name == "end_question":

            result = self.policy.end(
                args["question_id"],
                args.get("reason")
            )

        result = {
            "status": (
                "ok"
                if result["action"] in SUCCESS_ACTIONS
                else "blocked"
            ),
            **result
        }

        if call_id:

            self.completed_calls[call_id] = deepcopy(
                result
            )

            if len(self.completed_calls) > 256:

                oldest = next(
                    iter(self.completed_calls)
                )

                self.completed_calls.pop(oldest)

        print(
            "[PEDAGOGICAL FSM V2]",
            json.dumps({
                "tool": name,
                **result
            }, ensure_ascii=False),
            flush=True
        )

        return result


if __name__ == "__main__":

    t = TeachingToolsV2()
    passed = 0

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    def invoke(name, call_id=None, **args):

        return t.execute({
            "name": name,
            "id": call_id,
            "args": args
        })

    r = invoke(
        "start_question",
        "call1",
        question="Ribozomun görevi nedir?",
        expected_answer="Ribozom protein sentezler."
    )

    check(
        "START QUESTION",
        r["status"] == "ok"
        and r["question_id"] == 1
    )

    r = invoke(
        "start_question",
        "call1",
        question="Ribozomun görevi nedir?",
        expected_answer="Ribozom protein sentezler."
    )

    check(
        "DUPLICATE CALL PROTECTION",
        t.policy.question_id == 1
    )

    r = invoke(
        "start_question",
        "call2",
        question="ATP nedir?",
        expected_answer="ATP enerji aktarır."
    )

    check(
        "ACTIVE QUESTION PROTECTION",
        r["status"] == "blocked"
    )

    r = invoke(
        "assess_answer",
        question_id=1,
        assessment="correct"
    )

    check(
        "REASONING REQUIRED",
        r["state"] == "REASONING_REQUIRED"
    )

    r = invoke(
        "assess_answer",
        question_id=1,
        assessment="correct"
    )

    check(
        "REPEATED ASSESSMENT BLOCKED",
        r["status"] == "blocked"
    )

    r = invoke(
        "start_reasoning",
        question_id=1,
        question="Ribozom nasıl protein sentezler?",
        expected_answer=(
            "Ribozom mRNA bilgisine göre "
            "protein sentezler."
        )
    )

    check(
        "REASONING REGISTRATION",
        r["state"] == "WAITING_REASONING"
    )

    check(
        "REASONING ID LINK",
        r["question_id"] == 2
        and r["root_question_id"] == 1
    )

    r = invoke(
        "assess_answer",
        question_id=1,
        assessment="correct"
    )

    check(
        "STALE QUESTION BLOCKED",
        r["action"] == "stale_assessment"
    )

    r = invoke(
        "end_question",
        question_id=2,
        reason="completed"
    )

    check(
        "PREMATURE CLOSURE BLOCKED",
        r["status"] == "blocked"
    )

    r = invoke(
        "assess_answer",
        question_id=2,
        assessment="correct"
    )

    check(
        "REASONING COMPLETED",
        r["state"] == "READY_TO_CLOSE"
    )

    r = invoke(
        "end_question",
        question_id=2,
        reason="completed"
    )

    check(
        "QUESTION CLOSED",
        r["state"] == "IDLE"
        and r["closure_reason"] == "completed"
    )

    r = invoke(
        "start_question",
        question="Mitokondrinin görevi nedir?",
        expected_answer="Mitokondri ATP üretir."
    )

    check(
        "NEXT QUESTION",
        r["question_id"] == 3
        and r["root_question_id"] == 3
    )

    r = invoke(
        "end_question",
        question_id=3,
        reason="abandoned"
    )

    check(
        "QUESTION ABANDONED",
        r["closure_reason"] == "abandoned"
    )

    r = invoke(
        "assess_answer",
        question_id="3",
        assessment="correct"
    )

    check(
        "INVALID ID PROTECTION",
        r["status"] == "invalid_question_id"
    )

    print(f"\nPASSED: {passed}/14")

    assert passed == 14

    print("PEDAGOGICAL TOOLS V2: HAZIR")
