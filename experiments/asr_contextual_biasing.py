import json
import re
import time
import wave
import random

import numpy as np

from pathlib import Path
from faster_whisper import WhisperModel


ROOT = Path.cwd()

lexicon = json.loads(
    (ROOT / "data/knowledge/biology_lexicon.json")
    .read_text(encoding="utf-8")
)

limits = {
    "cell_biology": 7,
    "genetics": 8,
    "biochemistry": 7,
    "physiology": 3,
    "ecology": 3,
    "microbiology": 3
}

terms = [
    term
    for category, words in lexicon.items()
    for term in words[:limits[category]]
]

hotwords = ", ".join(terms)

prompt = (
    "Türkçe biyoloji dersi. "
    "Bilimsel terimler: " + hotwords + "."
)

conditions = {
    "A_control": {},
    "B_prompt": {
        "initial_prompt": prompt
    },
    "C_hotwords": {
        "hotwords": hotwords
    },
    "D_hybrid": {
        "initial_prompt": prompt,
        "hotwords": hotwords
    }
}


def normalize(text):
    text = text.replace("İ", "i")
    text = text.replace("I", "ı").lower()
    return " ".join(re.findall(r"\w+", text))


def distance(a, b):

    previous = list(range(len(b) + 1))

    for i, x in enumerate(a, 1):

        current = [i]

        for j, y in enumerate(b, 1):

            current.append(min(
                current[j-1] + 1,
                previous[j] + 1,
                previous[j-1] + (x != y)
            ))

        previous = current

    return previous[-1]


def metrics(reference, hypothesis):

    r = normalize(reference)
    h = normalize(hypothesis)

    rw, hw = r.split(), h.split()

    rc = r.replace(" ", "")
    hc = h.replace(" ", "")

    return {
        "WER": distance(rw, hw) / len(rw),
        "CER": distance(rc, hc) / len(rc)
    }


def load_trimmed(path):

    with wave.open(str(path), "rb") as f:

        assert f.getframerate() == 16000
        assert f.getsampwidth() == 2
        assert f.getnchannels() == 1

        samples = np.frombuffer(
            f.readframes(f.getnframes()),
            dtype="<i2"
        )

    active = []

    for i in range(0, len(samples), 320):

        frame = samples[i:i+320].astype(np.float64)

        rms = np.sqrt(np.mean(frame ** 2))

        if rms >= 328:
            active.append(i)

    if not active:
        raise ValueError("Aktif ses bulunamadi")

    start = max(0, active[0] - 4800)

    end = min(
        len(samples),
        active[-1] + 320 + 4800
    )

    return (
        samples[start:end].astype(np.float32)
        / 32768.0
    )


references = [
    "Mitokondri ve ATP.",
    "Adenin, timin, guanin ve sitozin.",
    "Fotosentez kloroplastta gerçekleşir."
]

targets = [
    ["mitokondri", "atp"],
    ["adenin", "timin", "guanin", "sitozin"],
    ["fotosentez", "kloroplastta"]
]

model = WhisperModel(
    "small",
    device="cuda",
    compute_type="float16",
    cpu_threads=4,
    local_files_only=True
)

print("WHISPER: HAZIR", flush=True)
print("AKTIF TERIM SAYISI:", len(terms))

audio = {}

for i in range(1, 4):

    path = (
        ROOT / "results/asr_debug"
        / f"8eff071d44ae_{i}.wav"
    )

    audio[i] = load_trimmed(path)

    print(
        "TEST", i,
        "SES SURESI:",
        len(audio[i]) / 16000
    )


def transcribe(samples, options):

    start = time.perf_counter()

    segments, info = model.transcribe(
        samples,
        language="tr",
        beam_size=5,
        condition_on_previous_text=False,
        vad_filter=True,
        **options
    )

    segments = list(segments)

    text = " ".join(
        s.text.strip() for s in segments
    )

    elapsed = time.perf_counter() - start

    return text, elapsed


# Warm-up: ilk GPU cagrisi olcume dahil edilmez.
transcribe(audio[1], {})

jobs = [
    (i, condition)
    for i in range(1, 4)
    for condition in conditions
]

random.Random(42).shuffle(jobs)

results = []

for i, condition in jobs:

    text, elapsed = transcribe(
        audio[i],
        conditions[condition]
    )

    score = metrics(
        references[i-1],
        text
    )

    words = set(normalize(text).split())

    term_recall = sum(
        t in words for t in targets[i-1]
    ) / len(targets[i-1])

    result = {
        "test": i,
        "condition": condition,
        "reference": references[i-1],
        "transcript": text,
        "WER": score["WER"],
        "CER": score["CER"],
        "term_recall": term_recall,
        "processing_seconds": elapsed
    }

    results.append(result)

    print("\n=====", condition, "TEST", i, "=====")
    print("METIN:", text)
    print("WER:", round(score["WER"], 4))
    print("CER:", round(score["CER"], 4))
    print("TERM RECALL:", round(term_recall, 4))
    print("SURE:", round(elapsed, 4))


summary = {}

print("\n===== GENEL SONUCLAR =====")

for condition in conditions:

    subset = [
        r for r in results
        if r["condition"] == condition
    ]

    summary[condition] = {
        metric: round(
            sum(r[metric] for r in subset)
            / len(subset), 4
        )
        for metric in [
            "WER",
            "CER",
            "term_recall",
            "processing_seconds"
        ]
    }

    print(
        condition,
        json.dumps(summary[condition])
    )


output = {
    "seed": 42,
    "terms": terms,
    "conditions": conditions,
    "results": results,
    "summary": summary
}

(ROOT / "results/asr_contextual_biasing.json").write_text(
    json.dumps(
        output,
        ensure_ascii=False,
        indent=2
    ),
    encoding="utf-8"
)

print("\nCONTEXTUAL BIASING: TAMAMLANDI")
