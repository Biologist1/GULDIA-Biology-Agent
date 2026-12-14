import json
import sys

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from pedagogical_output_guard import inspect_output


LOG_PATH = (
    ROOT / "logs"
    / "20261127_224217"
    / "server.log"
)

RESULT_PATH = (
    ROOT / "results"
    / "pedagogical_guard_replay.json"
)

assert LOG_PATH.exists(), (
    f"Log bulunamadi: {LOG_PATH}"
)


def replay_log(path):

    state = "IDLE"
    active_question = ""
    question_id = 0
    root_question_id = 0

    tool_results = []
    records = []

    session = None
    turn = None
    student = ""
    boundary_uncertain = False

    for line in path.read_text(
        encoding="utf-8"
    ).splitlines():

        if line.startswith("[BIOLOGY AGENT] HAZIR"):

            state = "IDLE"
            active_question = ""
            question_id = 0
            root_question_id = 0
            tool_results = []
            boundary_uncertain = False
            session = None
            turn = None
            student = ""

        elif line.startswith("[PEDAGOGICAL FSM V2] "):

            result = json.loads(
                line.split("] ", 1)[1]
            )

            tool_results.append(result)

            state = result.get("state", state)

            question_id = result.get(
                "question_id", question_id
            )

            root_question_id = result.get(
                "root_question_id", root_question_id
            )

            if state == "IDLE":
                active_question = ""

        elif line.startswith("[SCIENTIFIC REFERENCE] "):

            reference = json.loads(
                line.split("] ", 1)[1]
            )

            active_question = reference["question"]

        elif (
            "Incomplete turn discarded" in line
        ):

            boundary_uncertain = True

        elif line.startswith("[TURN] "):

            _, session, turn = line.split()
            turn = int(turn)
            student = ""

        elif line.startswith("[OGRENCI] "):

            student = line.split("] ", 1)[1]

        elif line.startswith("[GULDIA] "):

            if turn is None:
                continue

            output = line.split("] ", 1)[1]

            decision = inspect_output(
                output_text=output,
                state=state,
                active_question=active_question,
                tool_results=tool_results,
                exam_active=True
            )

            record = {
                "session": session,
                "turn": turn,
                "question_id": question_id,
                "root_question_id": root_question_id,
                "student": student,
                "output": output,
                "state": state,
                "active_question": active_question,
                "tool_actions": [
                    {
                        "tool": r.get("tool"),
                        "status": r.get("status"),
                        "action": r.get("action")
                    }
                    for r in tool_results
                ],
                "status": decision["status"],
                "reason": decision["reason"],
                "boundary_uncertain": boundary_uncertain,
                "live_output_modified": False
            }

            records.append(record)

            print(f"\n===== TURN {turn} =====")
            print("STATE:", state)
            print("ACTIVE QUESTION:", active_question)
            print("OUTPUT:", output)
            print("GUARD:", decision["status"])
            print("REASON:", decision["reason"])

            tool_results = []
            boundary_uncertain = False
            turn = None

    return records


records = replay_log(LOG_PATH)

assert records, "Replay kaydi olusturulamadi."

statuses = Counter(
    r["status"] for r in records
)

reasons = Counter(
    r["reason"] for r in records
)

total = len(records)

summary = {
    "total_turns": total,
    "status_counts": dict(statuses),
    "reason_counts": dict(reasons),
    "status_percentages": {
        k: round(v / total * 100, 2)
        for k, v in statuses.items()
    },
    "uncertain_boundary_turns": [
        r["turn"] for r in records
        if r["boundary_uncertain"]
    ],
    "live_output_modified": False,
    "independent_holdout": False
}

RESULT_PATH.write_text(
    json.dumps(
        {
            "summary": summary,
            "records": records
        },
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("\n===== REPLAY SUMMARY =====")

print(json.dumps(
    summary,
    ensure_ascii=False,
    indent=2
))

print("\nRESULT:", RESULT_PATH)
print("PEDAGOGICAL GUARD REPLAY: HAZIR")
