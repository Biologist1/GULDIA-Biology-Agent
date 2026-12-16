import json
import hashlib
import time
import tempfile
from pathlib import Path
from collections import Counter

import torch
import numpy as np
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/corpus/processed"
OUTPUT = DATA / "embeddings_pilot_v1"

MODEL = "BAAI/bge-m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"

BATCH = 16
BLOCK = 256
DIMENSION = 1024

assert not OUTPUT.exists(), "Output already exists"
assert torch.cuda.is_available()

permissions = json.loads(
    (DATA / "source_permissions_v1.json")
    .read_text(encoding="utf-8")
)["sources"]

records = []

with (DATA / "chunks_v1/chunks.jsonl").open(
    encoding="utf-8"
) as f:

    for line in f:
        c = json.loads(line)

        if (
            permissions[c["source_id"]]["status"]
            == "pilot_candidate"
            and c["tokens"] >= 100
            and c["page"] > 20
        ):
            records.append(c)

ids = [c["chunk_id"] for c in records]

assert records
assert len(ids) == len(set(ids))

print("SELECTED CHUNKS:", len(records))
print("GPU:", torch.cuda.get_device_name(0))

model = SentenceTransformer(
    MODEL,
    revision=REVISION,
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

with tempfile.TemporaryDirectory(
    dir=DATA
) as tmp:

    stage = Path(tmp) / OUTPUT.name
    stage.mkdir()

    vectors = np.lib.format.open_memmap(
        stage / "embeddings.npy",
        mode="w+",
        dtype=np.float32,
        shape=(len(records), DIMENSION)
    )

    for left in range(0, len(records), BLOCK):

        right = min(left + BLOCK, len(records))

        texts = [
            c["text"]
            for c in records[left:right]
        ]

        batch_vectors = model.encode(
            texts,
            batch_size=BATCH,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        ).astype(np.float32)

        assert batch_vectors.shape == (
            right-left, DIMENSION
        )

        assert np.isfinite(batch_vectors).all()

        assert np.allclose(
            np.linalg.norm(batch_vectors, axis=1),
            1.0,
            atol=0.005
        )

        vectors[left:right] = batch_vectors

        print("EMBEDDED:", right, "/", len(records))

    vectors.flush()
    del vectors

    torch.cuda.synchronize()
    elapsed = time.perf_counter() - start

    (stage / "chunk_ids.json").write_text(
        json.dumps(ids),
        encoding="utf-8"
    )

    hashes = {}

    for name in ["embeddings.npy", "chunk_ids.json"]:
        with (stage / name).open("rb") as f:
            hashes[name] = hashlib.file_digest(
                f, "sha256"
            ).hexdigest()

    summary = {
        "model": MODEL,
        "revision": REVISION,
        "batch": BATCH,
        "dimension": DIMENSION,
        "dtype": "float32",
        "normalized": True,
        "scope": "local_research_pilot",
        "selection": {
            "status": "pilot_candidate",
            "min_tokens": 100,
            "min_pdf_page": 21
        },
        "chunks": len(records),
        "sources": dict(Counter(
            c["source"] for c in records
        )),
        "seconds": round(elapsed, 3),
        "chunks_per_second": round(
            len(records)/elapsed, 2
        ),
        "peak_allocated_mib": round(
            torch.cuda.max_memory_allocated()
            / 1024**2, 2
        ),
        "sha256": hashes
    }

    (stage / "summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    stage.rename(OUTPUT)

print("\n===== EMBEDDING SUMMARY =====")
print(json.dumps(summary, indent=2))
print("CORPUS EMBEDDING: PASS")
