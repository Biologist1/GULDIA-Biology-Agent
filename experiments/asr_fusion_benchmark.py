import sys
import json
import time

from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from asr_fusion_engine import fuse_transcripts
from asr_terminology import load_lexicon


TESTS = [
    # Birebir uyum

    ("Mitokondri ATP üretir.",
     "mitokondri atp üretir",
     "EXACT_AGREEMENT"),

    ("Glikoliz sitoplazmada gerçekleşir.",
     "glikoliz sitoplazmada gerçekleşir",
     "EXACT_AGREEMENT"),

    ("Emin değilim.", "emin değilim",
     "EXACT_AGREEMENT"),

    # Terminolojik alternatif adaylar

    ("mitokondira", "Mitokondri.",
     "LEXICAL_CANDIDATE"),

    ("Kloroplast.", "kloropast",
     "LEXICAL_CANDIDATE"),

    ("adenim", "Adenin.",
     "LEXICAL_CANDIDATE"),

    # Semantik uyum

    ("Mitokondri ATP üretir.",
     "ATP üretimini mitokondri gerçekleştirir.",
     "SEMANTIC_AGREEMENT"),

    ("Ribozomlar protein sentezler.",
     "Protein sentezini ribozom gerçekleştirir.",
     "SEMANTIC_AGREEMENT"),

    ("Guanin sitozinle eşleşir.",
     "Sitozin guaninle eşleşir.",
     "SEMANTIC_AGREEMENT"),

    # Semantik farkliliklar

    ("ATP enerji aktarır.",
     "ATP enerji aktarmaz.",
     "SEMANTIC_CONFLICT"),

    ("Fotosentez kloroplastta gerçekleşir.",
     "Fotosentez kloroplastta gerçekleşmez.",
     "SEMANTIC_CONFLICT"),

    ("Adenin timinle eşleşir.",
     "Adenin guaninle eşleşir.",
     "SEMANTIC_CONFLICT"),

    # Baglam belirsizligi

    ("Çift zincirli DNA'da guanin sitozinle eşleşir.",
     "Guanin sitozinle eşleşir.",
     "CONTEXT_UNCERTAINTY"),

    ("Ökaryotik hücrelerde fotosentez kloroplastta gerçekleşir.",
     "Fotosentez kloroplastta gerçekleşir.",
     "CONTEXT_UNCERTAINTY"),

    ("Diploit hücrelerde mayoz kromozom takımı sayısını azaltır.",
     "Mayoz kromozom takımı sayısını azaltır.",
     "CONTEXT_UNCERTAINTY"),

    # Ortak belirsizlik

    ("Fikrim yok.", "Bilmiyorum.",
     "SHARED_UNCERTAINTY"),

    ("Emin değilim.", "Fikrim yok.",
     "SHARED_UNCERTAINTY"),

    ("Bilmiyorum.", "Fikrim yok.",
     "SHARED_UNCERTAINTY"),

    # Tek ASR ciktisi

    ("Kloroplast.", "",
     "SINGLE_ASR_UNVERIFIED"),

    ("", "Mitokondri.",
     "SINGLE_ASR_UNVERIFIED"),

    ("", "Emin değilim.",
     "SINGLE_ASR_UNVERIFIED"),

    # Cozumlenemeyen farklilik

    ("Fotosentez", "Mitokondri",
     "UNRESOLVED_DISAGREEMENT"),

    ("Protein üretimi", "Enerji üretimi",
     "UNRESOLVED_DISAGREEMENT"),

    ("Hücre bölünmesi", "Hücre büyümesi",
     "UNRESOLVED_DISAGREEMENT"),

    # Bos veya kullanilamayan transkripsiyon

    (" ", "",
     "NO_TRANSCRIPT"),

    ("...", "...",
     "NO_TRANSCRIPT"),

    ("?", "!",
     "NO_TRANSCRIPT")
]


lexicon = load_lexicon()
results = []

for i, (g, w, expected) in enumerate(TESTS, 1):

    started = time.perf_counter()

    result = fuse_transcripts(g, w, lexicon)

    elapsed = (
        time.perf_counter() - started
    ) * 1000

    predicted = result["decision"]

    row = {
        "test_id": f"FUSION{i:03}",
        "gemini": g,
        "whisper": w,
        "expected": expected,
        "predicted": predicted,
        "correct": predicted == expected,
        "selected_transcript":
            result["selected_transcript"],
        "candidate_transcript":
            result["candidate_transcript"],
        "requires_clarification":
            result["requires_clarification"],
        "ground_truth_verified":
            result["ground_truth_verified"],
        "processing_ms": elapsed
    }

    results.append(row)

    print(
        row["test_id"],
        expected, "->", predicted,
        "PASS" if row["correct"] else "FAIL"
    )


labels = sorted(
    {r["expected"] for r in results}
    | {r["predicted"] for r in results}
)

matrix = Counter(
    (r["expected"], r["predicted"])
    for r in results
)

metrics = {}

for label in labels:

    tp = matrix[label, label]

    fp = sum(
        matrix[x, label]
        for x in labels if x != label
    )

    fn = sum(
        matrix[label, x]
        for x in labels if x != label
    )

    precision = tp / (tp + fp) if tp + fp else 0

    recall = tp / (tp + fn) if tp + fn else 0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    metrics[label] = {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4)
    }


n = len(results)
correct = sum(r["correct"] for r in results)

unsupported_selections = sum(
    r["selected_transcript"] is not None
    and r["expected"] != "EXACT_AGREEMENT"
    for r in results
)

summary = {
    "total_tests": n,
    "correct": correct,
    "accuracy": correct / n,
    "macro_f1": sum(
        m["f1"] for m in metrics.values()
    ) / len(metrics),
    "clarification_rate": sum(
        r["requires_clarification"]
        for r in results
    ) / n,
    "automatic_selection_rate": sum(
        r["selected_transcript"] is not None
        for r in results
    ) / n,
    "unsupported_selections": unsupported_selections,
    "mean_processing_ms": sum(
        r["processing_ms"] for r in results
    ) / n
}

print("\n===== CLASS METRICS =====")
print(json.dumps(metrics, indent=2))

print("\n===== SUMMARY =====")
print(json.dumps(summary, indent=2))

print("\n===== FAILED TESTS =====")

for r in results:

    if not r["correct"]:
        print(json.dumps(r, ensure_ascii=False))

output = {
    "summary": summary,
    "metrics": metrics,
    "confusion_matrix": {
        a: {
            b: matrix[a, b]
            for b in labels
        }
        for a in labels
    },
    "results": results
}

target = ROOT / "results/asr_fusion_benchmark.json"

target.parent.mkdir(
    parents=True,
    exist_ok=True
)

target.write_text(
    json.dumps(
        output,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print("\nRESULTS:", target)
print("DUAL ASR BENCHMARK: TAMAMLANDI")
