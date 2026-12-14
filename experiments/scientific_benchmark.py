import sys
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scientific_verification import verify_claim

E = "ENTAILMENT"
C = "CONTRADICTION"
U = "UNKNOWN"

labels = [E, C, U]

cell = "hücresel protein sentezi"
dna = "çift zincirli dna"
energy = "kısa süreli hücresel enerji aktarımı"
respiration = "ökaryotik hücrelerde oksijenli solunum"
glycolysis = "prokaryotik ve ökaryotik hücreler"
photosynthesis = "fotosentez yapan ökaryotik canlılar"
meiosis = "diploit hücrede yarıya inme"

tests = [
    # ENTAILMENT
    ("atp", "aktarır", "enerji",
     energy, "positive", E),

    ("guanin", "eşleşir", "sitozin",
     dna, "positive", E),

    ("sitozin", "eşleşir", "guanin",
     dna, "positive", E),

    ("mayoz", "azaltır", "kromozom takımı sayısı",
     meiosis, "positive", E),

    ("RİBOZOM", "SENTEZLER", "PROTEİN",
     cell, "positive", E),

    ("  mitokondri  ", "üretir", "ATP",
     respiration, "positive", E),

    ("glikoliz", "gerçekleşir", "çekirdek",
     glycolysis, "negative", E),

    ("guanin", "eşleşir", "adenin",
     dna, "negative", E),

    # CONTRADICTION
    ("atp", "aktarır", "enerji",
     energy, "negative", C),

    ("guanin", "eşleşir", "sitozin",
     dna, "negative", C),

    ("sitozin", "eşleşir", "guanin",
     dna, "negative", C),

    ("mayoz", "azaltır", "kromozom takımı sayısı",
     meiosis, "negative", C),

    ("mitokondri", "üretir", "atp",
     respiration, "negative", C),

    ("fotosentez", "gerçekleşir", "kloroplast",
     photosynthesis, "negative", C),

    ("glikoliz", "gerçekleşir", "sitoplazma",
     glycolysis, "negative", C),

    ("guanin", "eşleşir", "adenin",
     dna, "positive", C),

    # UNKNOWN
    ("lizozom", "sindirir", "protein",
     "hücre içi sindirim", "positive", U),

    ("mutualizm", "sağlar", "yarar",
     "ekoloji", "positive", U),

    ("nefron", "üretir", "idrar",
     "böbrek", "positive", U),

    ("ribozom", "sentezler", "protein",
     "hücre dışı ortam", "positive", U),

    ("atp", "aktarır", "enerji",
     None, "positive", U),

    ("mitokondri", "depolar", "glikoz",
     respiration, "positive", U),

    ("adenin", "eşleşir", "urasil",
     "rna", "negative", U),

    ("fotosentez", "gerçekleşir", "sitoplazma",
     "prokaryotik canlılar", "positive", U)
]

matrix = {
    actual: {predicted: 0 for predicted in labels}
    for actual in labels
}

results = []

for i, test in enumerate(tests, 1):

    s, p, o, scope, polarity, expected = test

    start = time.perf_counter()

    result = verify_claim(
        s, p, o, scope, polarity
    )

    elapsed = (
        time.perf_counter() - start
    ) * 1000

    predicted = result["label"]

    matrix[expected][predicted] += 1

    success = expected == predicted

    record = {
        "test_id": f"BENCH{i:03d}",
        "subject": s,
        "predicate": p,
        "object": o,
        "scope": scope,
        "polarity": polarity,
        "expected": expected,
        "predicted": predicted,
        "reason": result["reason"],
        "correct": success,
        "processing_ms": elapsed
    }

    results.append(record)

    print(
        record["test_id"],
        s, p, o,
        "|", polarity,
        "|", expected,
        "->", predicted,
        "|", "PASS" if success else "FAIL"
    )


def divide(a, b):
    return a / b if b else 0.0


metrics = {}

for label in labels:

    tp = matrix[label][label]

    fp = sum(
        matrix[x][label]
        for x in labels if x != label
    )

    fn = sum(
        matrix[label][x]
        for x in labels if x != label
    )

    precision = divide(tp, tp + fp)
    recall = divide(tp, tp + fn)

    f1 = divide(
        2 * precision * recall,
        precision + recall
    )

    metrics[label] = {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4)
    }

correct = sum(r["correct"] for r in results)

summary = {
    "total_tests": len(results),
    "correct": correct,
    "accuracy": correct / len(results),
    "macro_f1": sum(
        m["f1"] for m in metrics.values()
    ) / len(labels),
    "mean_processing_ms": sum(
        r["processing_ms"] for r in results
    ) / len(results)
}

print("\n===== CONFUSION MATRIX =====")

print("Actual / Predicted", *labels)

for label in labels:
    print(label, *matrix[label].values())

print("\n===== CLASS METRICS =====")

print(json.dumps(metrics, indent=2))

print("\n===== SUMMARY =====")

print(json.dumps(summary, indent=2))

print("\n===== FAILED TESTS =====")

for r in results:

    if not r["correct"]:
        print(json.dumps(r, ensure_ascii=False))

output = ROOT / "results/scientific_benchmark.json"

output.write_text(
    json.dumps({
        "summary": summary,
        "metrics": metrics,
        "confusion_matrix": matrix,
        "results": results
    }, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nBENCHMARK: TAMAMLANDI")
