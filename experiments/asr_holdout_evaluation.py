import json
import re
import time
import random
import av
import numpy as np

from pathlib import Path
from faster_whisper import WhisperModel

ROOT = Path.cwd()
FOLDER = ROOT / "results/asr_holdout"

previous = json.loads(
    (ROOT / "results/asr_contextual_biasing.json")
    .read_text(encoding="utf-8")
)

conditions = previous["conditions"]

references = json.loads(
    (FOLDER / "references.json")
    .read_text(encoding="utf-8")
)

targets = [
    ["ribozom", "protein"],
    ["mayoz", "kromozom"],
    ["nefron", "böbreğin"],
    ["mutualizm"],
    ["bakteriler", "prokaryot"],
    ["glikoliz", "sitoplazmada"],
    [],
    []
]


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

    if not r:
        return {"WER": None, "CER": None}

    rw, hw = r.split(), h.split()
    rc = r.replace(" ", "")
    hc = h.replace(" ", "")

    return {
        "WER": distance(rw, hw) / len(rw),
        "CER": distance(rc, hc) / len(rc)
    }


def decode(path):

    frames = []

    resampler = av.AudioResampler(
        format="fltp",
        layout="mono",
        rate=16000
    )

    with av.open(str(path)) as container:

        for frame in container.decode(audio=0):

            for converted in resampler.resample(frame):

                frames.append(
                    converted.to_ndarray().reshape(-1)
                )

        for converted in resampler.resample(None):

            frames.append(
                converted.to_ndarray().reshape(-1)
            )

    if not frames:
        raise ValueError(f"Bos kayit: {path}")

    return np.concatenate(frames).astype(np.float32)


def trim(samples):

    active = []

    for i in range(0, len(samples), 320):

        frame = samples[i:i+320]

        rms = np.sqrt(np.mean(frame ** 2))

        if rms >= 328 / 32768:

            active.append(i)

    if not active:
        return samples, False

    start = max(0, active[0] - 4800)

    end = min(
        len(samples),
        active[-1] + 320 + 4800
    )

    return samples[start:end], True


audio = {}

for i in range(1, 9):

    raw = decode(FOLDER / f"test_{i:02d}.webm")

    samples, active = trim(raw)

    audio[i] = samples

    print(
        "TEST", i,
        "ORIGINAL:", round(len(raw)/16000, 3),
        "TRIMMED:", round(len(samples)/16000, 3),
        "ACTIVE:", active,
        flush=True
    )


model = WhisperModel(
    "small",
    device="cuda",
    compute_type="float16",
    cpu_threads=4,
    local_files_only=True
)

print("WHISPER: HAZIR", flush=True)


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


# GPU warm-up
transcribe(audio[1], {})

jobs = [
    (i, condition)
    for i in range(1, 9)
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

    target = targets[i-1]

    recall = (
        sum(t in words for t in target) / len(target)
        if target else None
    )

    result = {
        "test": i,
        "condition": condition,
        "reference": references[i-1],
        "transcript": text,
        "WER": score["WER"],
        "CER": score["CER"],
        "term_recall": recall,
        "processing_seconds": elapsed
    }

    results.append(result)

    print("\n=====", condition, "TEST", i, "=====")

    print(
        json.dumps(result, ensure_ascii=False),
        flush=True
    )


def mean(rows, metric):

    values = [
        r[metric] for r in rows
        if r[metric] is not None
    ]

    return (
        round(sum(values) / len(values), 4)
        if values else None
    )


summary = {}

print("\n===== HOLDOUT GENEL SONUCLAR =====")

for condition in conditions:

    subset = [
        r for r in results
        if r["condition"] == condition
    ]

    biology = [
        r for r in subset if r["test"] <= 6
    ]

    non_domain = next(
        r for r in subset if r["test"] == 7
    )

    silence = next(
        r for r in subset if r["test"] == 8
    )

    summary[condition] = {
        "biology_WER": mean(biology, "WER"),
        "biology_CER": mean(biology, "CER"),
        "term_recall": mean(biology, "term_recall"),
        "processing_seconds": mean(
            biology, "processing_seconds"
        ),
        "non_domain_WER": non_domain["WER"],
        "non_domain_transcript": non_domain["transcript"],
        "silence_transcript": silence["transcript"],
        "silence_false_positive": bool(
            normalize(silence["transcript"])
        )
    }

    print(
        condition,
        json.dumps(
            summary[condition],
            ensure_ascii=False
        )
    )


(ROOT / "results/asr_holdout_evaluation.json").write_text(
    json.dumps({
        "seed": 42,
        "conditions": conditions,
        "results": results,
        "summary": summary
    }, ensure_ascii=False, indent=2),
    encoding="utf-8"
)

print("\nHOLDOUT EVALUATION: TAMAMLANDI")
