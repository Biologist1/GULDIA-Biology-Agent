"""Offline AS1 pilot: paired retrieval stability under observed Whisper errors.

Uses the existing eight-record holdout; only the six biology recordings enter
the paired comparison. Reference rankings are a technical baseline, not gold
relevance labels. No live service, API, learner data or model settings change.
"""
import argparse
import hashlib
import json
import math
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONDITIONS = ("A_control", "B_prompt", "C_hotwords", "D_hybrid")


def read_holdout(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    records = data["results"]
    expected = {(i, c) for i in range(1, 9) for c in CONDITIONS}
    seen = {}
    for row in records:
        key = (row["test"], row["condition"])
        if key not in expected or key in seen:
            raise ValueError(f"Unexpected or duplicate record: {key}")
        seen[key] = row
    if set(seen) != expected:
        raise ValueError("Expected all 32 holdout records.")
    for i in range(1, 9):
        refs = {seen[i, c]["reference"].strip() for c in CONDITIONS}
        if len(refs) != 1 or (i <= 6 and not next(iter(refs))):
            raise ValueError(f"Reference mismatch or empty biology reference: {i}")
    biology = [seen[i, c] for i in range(1, 7) for c in CONDITIONS]
    for row in biology:
        for field in ("WER", "CER", "term_recall", "processing_seconds"):
            val = row[field]
            if not isinstance(val, (float, int)) or not math.isfinite(val) or val < 0:
                raise ValueError(f"Invalid {field} in biology record")
        if row["term_recall"] > 1:
            raise ValueError("Invalid term recall")
        for field in ("reference", "transcript"):
            if not isinstance(row[field], str) or len(row[field]) > 1000:
                raise ValueError(f"Invalid query field {field}")
    return biology


def agreement(reference, observed):
    if len(reference) != 10 or len(set(reference)) != 10 or len(observed) not in (0, 10) or len(set(observed)) != len(observed):
        raise ValueError("Expected 10 unique ranked IDs, or an empty ASR result.")
    return {
        "overlap1": float(bool(observed) and reference[0] == observed[0]),
        "overlap5": len(set(reference[:5]) & set(observed[:5])) / 5,
        "overlap10": len(set(reference) & set(observed)) / 10,
    }


def summarize(rows):
    result = {}
    for condition in CONDITIONS:
        group = [r for r in rows if r["condition"] == condition]
        if len(group) != 6:
            raise ValueError("Every condition must have six paired recordings.")
        result[condition] = {
            "n_recordings": len(group),
            **{k: round(statistics.mean(r[k] for r in group), 6)
               for k in ("WER", "CER", "term_recall", "overlap1", "overlap5", "overlap10")},
            "empty_asr_queries": sum(not r["asr_rank"] for r in group),
            "top1_matches": sum(r["overlap1"] == 1 for r in group),
        }
    return result


def self_test():
    base = list(range(10))
    assert agreement(base, base) == {"overlap1": 1.0, "overlap5": 1.0, "overlap10": 1.0}
    assert agreement(base, list(reversed(base))) == {"overlap1": 0.0, "overlap5": 0.0, "overlap10": 1.0}
    assert agreement(base, []) == {"overlap1": 0.0, "overlap5": 0.0, "overlap10": 0.0}
    rows = [{"condition": c, "WER": 0.2, "CER": 0.1, "term_recall": 0.5,
             "overlap1": 1.0, "overlap5": 0.6, "overlap10": 0.8, "asr_rank": base}
            for c in CONDITIONS for _ in range(6)]
    assert all(x["n_recordings"] == 6 and x["top1_matches"] == 6 and x["overlap10"] == 0.8
               for x in summarize(rows).values())
    print("AS1 RETRIEVAL STABILITY SELF-TEST: PASS")


def run(source, output):
    if output.exists():
        raise FileExistsError(f"Existing output preserved: {output}")
    rows = read_holdout(source)
    sys.path.insert(0, str(ROOT))
    import numpy as np
    from rag_service import ScientificRAG

    engine = ScientificRAG()
    texts = list(dict.fromkeys(row[k].strip() for row in rows
                               for k in ("reference", "transcript") if row[k].strip()))
    # Encode in the same fixed Turkish BGE-M3 setting as the pilot.
    vectors = np.asarray(engine.model.encode(texts, normalize_embeddings=True,
                                             show_progress_bar=False, batch_size=16), dtype=np.float32)
    if vectors.shape != (len(texts), 1024) or not np.isfinite(vectors).all():
        raise ValueError("Invalid query embeddings")
    ranks = {"": []}
    for query, v in zip(texts, vectors):
        norm = np.linalg.norm(v)
        if norm <= 0:
            raise ValueError("Zero query vector")
        scores = engine.vectors @ (v / norm)
        order = np.argsort(-scores, kind="stable")[:10]
        ranks[query] = [engine.ids[idx] for idx in order]
    details = []
    for r in rows:
        baseline = ranks[r["reference"].strip()]
        actual = ranks[r["transcript"].strip()]
        details.append({
            **{k: r[k] for k in ("test", "condition", "WER", "CER", "term_recall")},
            "reference_rank": baseline, "asr_rank": actual,
            **agreement(baseline, actual),
        })
    summary = summarize(details)
    result = {
        "kind": "as1_observed_whisper_retrieval_stability_not_gold",
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "corpus_manifest_sha256": engine.manifest_hash,
        "pilot_ids_sha256": hashlib.sha256((ROOT / "data/corpus/processed/embeddings_pilot_v1/chunk_ids.json").read_bytes()).hexdigest(),
        "pilot_vector_sha256": hashlib.sha256((ROOT / "data/corpus/processed/embeddings_pilot_v1/embeddings.npy").read_bytes()).hexdigest(),
        "n_biology_recordings": 6,
        "n_paired_comparisons": len(details),
        "retrieval": "Turkish exact cosine, BAAI/bge-m3, 6793 pilot chunks",
        "reference_rank_is_gold": False,
        "scope_note": "Six biology recordings, four Whisper configurations. Clean vs observed ASR transcript top-k stability only; no Gemini/fusion relevance scoring or gold Recall.",
        "summary": summary,
        "details": details,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print("SAVED", output)
    print("TECHNICAL RANK STABILITY ONLY — NO GOLD RELEVANCE METRICS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "results/asr_holdout_evaluation.json")
    parser.add_argument("--output", type=Path, default=ROOT / "results/paper_validation/as1_asr_retrieval_stability_v1.json")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    else:
        run(args.source, args.output)


if __name__ == "__main__":
    main()
