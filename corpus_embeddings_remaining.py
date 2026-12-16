import json
import time
import hashlib
import tempfile
from pathlib import Path
from collections import Counter

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/corpus/processed"
PREVIOUS = DATA / "embeddings_pilot_v1"
OUTPUT = DATA / "embeddings_remaining_v1"

assert not OUTPUT.exists(), "Output already exists"
assert torch.cuda.is_available()

def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

previous = read_json(PREVIOUS / "summary.json")
old_ids = read_json(PREVIOUS / "chunk_ids.json")

for name, expected in previous["sha256"].items():
    assert sha256(PREVIOUS / name) == expected

old_set = set(old_ids)
assert len(old_ids) == len(old_set) == 6793

manifest = DATA / "source_permissions_v1.json"
chunk_file = DATA / "chunks_v1/chunks.jsonl"

permissions = read_json(manifest)["sources"]

with chunk_file.open(encoding="utf-8") as f:
    all_records = [json.loads(line) for line in f]

all_ids = {c["chunk_id"] for c in all_records}

assert len(all_records) == len(all_ids) == 18891
assert old_set <= all_ids

records = [
    c for c in all_records
    if c["chunk_id"] not in old_set
]

ids = [c["chunk_id"] for c in records]

assert len(ids) == 12098
assert not old_set.intersection(ids)

sources = Counter(c["source"] for c in records)

statuses = Counter(
    permissions[c["source_id"]]["status"]
    for c in records
)

print("PREVIOUS EMBEDDINGS:", len(old_ids))
print("REMAINING CHUNKS:", len(records))
print("DUPLICATE EMBEDDINGS: 0")
print("INPUT VALIDATION: PASS")

for source, count in sorted(sources.items()):
    print(source, count)

model = SentenceTransformer(
    previous["model"],
    revision=previous["revision"],
    device="cuda",
    cache_folder=str(ROOT / "data/models"),
    local_files_only=True,
    trust_remote_code=False,
    model_kwargs={
        "dtype": torch.float16,
        "use_safetensors": False,
        "weights_only": True
    }
)

model.max_seq_length = 512

torch.cuda.reset_peak_memory_stats()
torch.cuda.synchronize()
start = time.perf_counter()

with tempfile.TemporaryDirectory(dir=DATA) as tmp:

    stage = Path(tmp) / OUTPUT.name
    stage.mkdir()

    vectors = np.lib.format.open_memmap(
        stage / "embeddings.npy",
        mode="w+",
        dtype=np.float32,
        shape=(len(records), 1024)
    )

    for left in range(0, len(records), 256):

        right = min(left + 256, len(records))

        encoded = model.encode(
            [c["text"] for c in records[left:right]],
            batch_size=16,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        ).astype(np.float32)

        assert encoded.shape == (right-left, 1024)
        assert np.isfinite(encoded).all()

        assert np.allclose(
            np.linalg.norm(encoded, axis=1),
            1.0,
            atol=0.005
        )

        vectors[left:right] = encoded

        print("EMBEDDED:", right, "/", len(records))

    vectors.flush()
    del vectors

    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    (stage / "chunk_ids.json").write_text(
        json.dumps(ids),
        encoding="utf-8"
    )

    summary = {
        "model": previous["model"],
        "revision": previous["revision"],
        "dimension": 1024,
        "dtype": "float32",
        "normalized": True,
        "max_seq_length": 512,
        "batch": 16,
        "scope": "local_archive_preprocessing",
        "production_approved": False,
        "chunks": len(ids),
        "previous_chunks": len(old_ids),
        "total_chunks": len(old_ids) + len(ids),
        "sources": dict(sources),
        "source_statuses": dict(statuses),
        "seconds": round(elapsed, 3),
        "chunks_per_second": round(len(ids)/elapsed, 2),
        "peak_allocated_mib": round(
            torch.cuda.max_memory_allocated()/1024**2, 2
        ),
        "source_manifest_sha256": sha256(manifest),
        "chunks_sha256": sha256(chunk_file),
        "previous_ids_sha256": sha256(
            PREVIOUS / "chunk_ids.json"
        ),
        "sha256": {
            name: sha256(stage / name)
            for name in [
                "embeddings.npy",
                "chunk_ids.json"
            ]
        }
    }

    (stage / "summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    assert not OUTPUT.exists()
    stage.rename(OUTPUT)

print("\n===== EMBEDDING SUMMARY =====")
print(json.dumps(summary, indent=2))
print("TOTAL EMBEDDINGS:", len(old_ids) + len(ids))
print("REMAINING EMBEDDINGS: PASS")
