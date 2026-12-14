import json
import sys

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT))

from turn_boundary_validator import TurnBoundaryValidator


LOG_PATH = (
    ROOT / "logs"
    / "20261127_224217"
    / "server.log"
)

RESULT_PATH = (
    ROOT / "results"
    / "turn_boundary_replay.json"
)

assert LOG_PATH.exists(), f"Log bulunamadi: {LOG_PATH}"


def reconstruct_event(trace):

    data = {}
    sc = {}

    for key in (
        "inputTranscription",
        "outputTranscription",
        "generationComplete",
        "turnComplete",
        "interrupted",
        "waitingForInput",
        "turnCompleteReason"
    ):

        if key in trace:
            sc[key] = trace[key]

    # Ham ses logda bulunmuyor.
    # Yalnizca modelTurn olayinin varligini kur.

    if "modelTurn" in trace.get("content_keys", []):

        sc["modelTurn"] = {
            "observed_in_trace": True
        }

    if sc:
        data["serverContent"] = sc

    if trace.get("calls"):

        data["toolCall"] = {
            "functionCalls": trace["calls"]
        }

    if trace.get("tool_cancelled"):

        data["toolCallCancellation"] = {}

    return data


validator = TurnBoundaryValidator()

records = []
early_events = 0
trace_events = 0
assessment_calls = 0
unconfirmed_assessment_calls = 0

pending_record = None
segment = 0
session_number = 0

segment_events = 0
segment_assessments = 0
segment_unconfirmed = 0

for line in LOG_PATH.read_text(
    encoding="utf-8"
).splitlines():

    if line.startswith("[BIOLOGY AGENT] HAZIR"):

        validator.reset()
        session_number += 1
        pending_record = None
        segment_events = 0
        segment_assessments = 0
        segment_unconfirmed = 0

    elif line.startswith("[LIVE TRACE] "):

        trace = json.loads(
            line.split("] ", 1)[1]
        )

        data = reconstruct_event(trace)

        if not data:
            continue

        pending_record = None
        trace_events += 1
        segment_events += 1

        result = validator.observe(data)

        calls = data.get(
            "toolCall", {}
        ).get("functionCalls", [])

        for call in calls:

            if call.get("name") == "assess_answer":

                assessment_calls += 1
                segment_assessments += 1

                if validator.input_finished is not True:

                    unconfirmed_assessment_calls += 1
                    segment_unconfirmed += 1

        if result["status"] == "DEFER":

            early_events += 1

        elif result["status"] in {
            "BOUNDARY_CONFIRMED",
            "REJECT"
        }:

            segment += 1

            record = {
                "segment": segment,
                "session_number": session_number,
                "logged_turn": None,
                "session_id": None,
                "event_count": segment_events,
                "assessment_calls":
                    segment_assessments,
                "unconfirmed_assessment_calls":
                    segment_unconfirmed,
                **result
            }

            records.append(record)
            pending_record = record

            validator.reset()

            segment_events = 0
            segment_assessments = 0
            segment_unconfirmed = 0

    elif line.startswith("[TURN] "):

        if pending_record is not None:

            _, session, turn = line.split()

            pending_record["session_id"] = session
            pending_record["logged_turn"] = int(turn)

            pending_record = None


assert records, "Replay kaydi olusturulamadi."


for r in records:

    print(f'\n===== SEGMENT {r["segment"]} =====')

    print("LOGGED TURN:", r["logged_turn"])
    print("BOUNDARY:", r["status"])
    print("REASON:", r["reason"])
    print("EARLY BOUNDARIES:", r["early_boundaries"])
    print("INPUT FINISHED:", r["input_finished"])
    print("ASSESSMENTS:", r["assessment_calls"])
    print(
        "UNCONFIRMED ASSESSMENTS:",
        r["unconfirmed_assessment_calls"]
    )


statuses = Counter(
    r["status"] for r in records
)

reasons = Counter(
    r["reason"] for r in records
)

logged_records = [
    r for r in records
    if r["logged_turn"] is not None
]

logged_statuses = Counter(
    r["status"] for r in logged_records
)

summary = {
    "trace_events": trace_events,
    "total_completed_segments": len(records),
    "matched_logged_turns": len(logged_records),
    "unmatched_segments": (
        len(records) - len(logged_records)
    ),
    "boundary_status_counts": dict(statuses),
    "logged_turn_status_counts":
        dict(logged_statuses),
    "boundary_reason_counts": dict(reasons),
    "early_boundaries_deferred": early_events,
    "assessment_calls": assessment_calls,
    "unconfirmed_assessment_calls":
        unconfirmed_assessment_calls,
    "unconfirmed_assessment_percentage": (
        round(
            unconfirmed_assessment_calls
            / assessment_calls * 100,
            2
        )
        if assessment_calls else None
    ),
    "rejected_logged_turns": [
        r["logged_turn"]
        for r in logged_records
        if r["status"] == "REJECT"
    ],
    "unfinished_segment_events": segment_events,
    "independent_holdout": False,
    "raw_audio_verified": False,
    "live_output_modified": False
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

print("\n===== BOUNDARY REPLAY SUMMARY =====")

print(json.dumps(
    summary,
    ensure_ascii=False,
    indent=2
))

print("\nRESULT:", RESULT_PATH)
print("TURN BOUNDARY REPLAY: HAZIR")
