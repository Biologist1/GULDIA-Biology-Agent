import json
import time
import hashlib
from pathlib import Path

import numpy as np
import chromadb

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/corpus"
PROCESSED = DATA / "processed"
EMBED = PROCESSED / "embeddings_pilot_v1"

DB = DATA / "indexes/chroma_biology_pilot_v1"

assert not DB.exists(), "Index already exists"

summary = json.loads(
    (EMBED / "summary.json").read_text()
)

ids = json.loads(
    (EMBED / "chunk_ids.json").read_text()
)

permissions = json.loads(
    (PROCESSED / "source_permissions_v1.json")
    .read_text()
)["sources"]

for name, expected in summary["sha256"].items():
    with (EMBED / name).open("rb") as f:
        assert hashlib.file_digest(
            f, "sha256"
        ).hexdigest() == expected

vectors = np.load(
    EMBED / "embeddings.npy",
    mmap_mode="r",
    allow_pickle=False
)

assert vectors.shape == (6793, 1024)
assert vectors.dtype == np.float32
assert len(ids) == len(set(ids)) == 6793

records = {}

with (
    PROCESSED / "chunks_v1/chunks.jsonl"
).open(encoding="utf-8") as f:

    for line in f:
        c = json.loads(line)

        if (
            permissions[c["source_id"]]["status"]
            == "pilot_candidate"
            and c["tokens"] >= 100
            and c["page"] > 20
        ):
            assert c["chunk_id"] not in records
            records[c["chunk_id"]] = c

assert list(records) == ids

print("INPUT INTEGRITY: PASS")
print("CHROMADB VERSION:", chromadb.__version__)

client = chromadb.PersistentClient(
    path=str(DB)
)

collection = client.create_collection(
    name="biology_research_v1",
    embedding_function=None,
    metadata={
        "hnsw:space": "cosine",
        "model": summary["model"],
        "revision": summary["revision"],
        "dimension": 1024,
        "scope": "local_research_pilot",
        "production_approved": False
    }
)

BLOCK = 256
start = time.perf_counter()

for left in range(0, len(ids), BLOCK):

    right = min(left + BLOCK, len(ids))

    batch_ids = ids[left:right]
    batch = [records[i] for i in batch_ids]

    metadata = [
        {
            "source": c["source"],
            "source_id": c["source_id"],
            "page_id": c["page_id"],
            "page": c["page"],
            "tokens": c["tokens"],
            "char_start": c["char_start"],
            "char_end": c["char_end"],
            "license": permissions[
                c["source_id"]
            ]["license"]
        }
        for c in batch
    ]

    collection.add(
        ids=batch_ids,
        embeddings=vectors[left:right].tolist(),
        documents=[c["text"] for c in batch],
        metadatas=metadata
    )

    print("INDEXED:", right, "/", len(ids))

elapsed = time.perf_counter() - start

assert collection.count() == len(ids)

size = sum(
    p.stat().st_size
    for p in DB.rglob("*")
    if p.is_file()
)

print("\n===== CHROMADB SUMMARY =====")
print("COLLECTION:", collection.name)
print("RECORDS:", collection.count())
print("DIMENSION:", vectors.shape[1])
print("INDEX TIME:", round(elapsed, 3), "s")
print("RECORDS PER SECOND:",
      round(len(ids)/elapsed, 2))
print("DATABASE SIZE:",
      round(size/1024**2, 2), "MiB")
print("DATABASE WRITE: PASS")
