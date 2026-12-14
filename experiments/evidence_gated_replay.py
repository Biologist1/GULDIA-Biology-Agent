import json

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]

BOUNDARY_PATH = (
    ROOT / "results" / "turn_boundary_replay.json"
)

LOG_PATH = (
    ROOT / "logs" / "20261127_224217" / "server.log"
)

RESULT_PATH = (
    ROOT / "results" / "evidence_gated_replay.json"
)

boundary = json.loads(
    BOUNDARY_PATH.read_text(encoding="utf-8")
)

fusion_records = {}
duplicate_keys = set()
unmatched_fusion = 0

# Onceki Dual-ASR kayitlarini oku.

for line in LOG_PATH.read_text(
    encoding="utf-8"
).splitlines():

    if not line.startswith("[ASR FUSION] "):
        continue

    try:
        r = json.loads(line.split("] ", 1)[1])
    except json.JSONDecodeError:
        continue

    session = r.get("session_id") or r.get("session")
    turn = r.get("turn")

    if turn is None:
        turn = r.get("turn_id")

    if session is None or turn is None:
        unmatched_fusion += 1
        continue

    key = (str(session), str(turn))

    if key in fusion_records:
        duplicate_keys.add(key)

    fusion_records[key] = r


records = []

for segment in boundary["records"]:

    calls = segment["assessment_calls"]

    if not calls:
        continue

    key = (
        str(segment.get("session_id")),
        str(segment.get("logged_turn"))
    )

    fusion = (
        None if key in duplicate_keys
        else fusion_records.get(key)
    )

    fusion_decision = (
        fusion.get("decision")
        if fusion else None
    )

    if fusion is not None and fusion_decision is None:
        fusion_decision = fusion.get("fusion_decision")

    unconfirmed = segment[
        "unconfirmed_assessment_calls"
    ]

    record = {
        "logged_turn": segment["logged_turn"],
        "assessment_calls": calls,
        "unconfirmed_input_calls": unconfirmed,
        "output_boundary": segment["status"],
        "fusion_record_available": fusion is not None,
        "fusion_decision": fusion_decision,

        # Eski deneyde bu kanitlar olusturulmadi.
        "local_endpoint_verified": False,
        "utterance_binding_verified": False,
        "audio_digest_binding_verified": False,

        # Gercek zamanli erisilebilirlik dogrulanmadi.
        "fusion_available_before_assessment": None,

        "counterfactual_decision": "BLOCK",

        "reason": (
            "UNCONFIRMED_INPUT_BOUNDARY"
            if unconfirmed == calls
            else "MISSING_UTTERANCE_PROVENANCE"
        ),

        "ground_truth_verified": False
    }

    records.append(record)

    print(
        f"\nTURN {record['logged_turn']}"
    )

    print("ASSESSMENT CALLS:", calls)
    print("OUTPUT BOUNDARY:", segment["status"])
    print("FUSION:", fusion_decision)
    print("DECISION:", record["counterfactual_decision"])
    print("REASON:", record["reason"])


assessment_total = sum(
    r["assessment_calls"] for r in records
)

unconfirmed_total = sum(
    r["unconfirmed_input_calls"] for r in records
)

matched_total = sum(
    r["assessment_calls"]
    for r in records
    if r["fusion_record_available"]
)

fusion_counts = Counter()

for r in records:

    fusion_counts[
        r["fusion_decision"] or "NO_MATCHED_FUSION"
    ] += r["assessment_calls"]


summary = {
    "assessment_calls": assessment_total,
    "unconfirmed_input_calls": unconfirmed_total,
    "retrospectively_matched_fusion_calls": matched_total,
    "fusion_decision_counts": dict(fusion_counts),
    "fusion_records_without_key": unmatched_fusion,
    "duplicate_fusion_keys": len(duplicate_keys),
    "calls_with_verified_audio_binding": 0,
    "counterfactual_blocked_calls": assessment_total,
    "counterfactual_authorized_calls": 0,
    "historical_log_only": True,
    "actual_engine_execution": False,
    "independent_holdout": False,
    "live_output_modified": False
}

assert assessment_total == boundary[
    "summary"
]["assessment_calls"]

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

print("\n===== EVIDENCE GATED REPLAY SUMMARY =====")

print(json.dumps(
    summary,
    ensure_ascii=False,
    indent=2
))

print("\nRESULT:", RESULT_PATH)

print("EVIDENCE GATED REPLAY: HAZIR")
