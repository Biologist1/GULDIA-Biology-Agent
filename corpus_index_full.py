import json
import time
import hashlib
from pathlib import Path
from collections import Counter

import numpy as np
import chromadb

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/corpus"
PROCESSED = DATA / "processed"

DB = DATA / "indexes/chroma_biology_full_v1"

assert not DB.exists(), "Index already exists"

def read_json(path):
    return json.loads(
        path.read_text(encoding="utf-8")
    )

def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(
            f, "sha256"
        ).hexdigest()

manifest = PROCESSED / "source_permissions_v1.json"
chunk_file = PROCESSED / "chunks_v1/chunks.jsonl"

permissions = read_json(manifest)["sources"]

records = {}

with chunk_file.open(encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        assert c["chunk_id"] not in records
        records[c["chunk_id"]] = c

assert len(records) == 18891

archives = []
seen = set()

for folder, count in [
    ("embeddings_pilot_v1", 6793),
    ("embeddings_remaining_v1", 12098)
]:

    path = PROCESSED / folder
    summary = read_json(path / "summary.json")

    for name, expected in summary["sha256"].items():
        assert sha256(path / name) == expected

    ids = read_json(path / "chunk_ids.json")

    vectors = np.load(
        path / "embeddings.npy",
        mmap_mode="r",
        allow_pickle=False
    )

    assert vectors.shape == (count, 1024)
    assert vectors.dtype == np.float32
    assert len(ids) == len(set(ids)) == count
    assert not seen.intersection(ids)

    seen.update(ids)

    archives.append(
        (folder, summary, ids, vectors)
    )

assert seen == set(records)

base = archives[0][1]
remaining = archives[1][1]

assert base["model"] == remaining["model"]
assert base["revision"] == remaining["revision"]
assert sha256(manifest) == remaining["source_manifest_sha256"]
assert sha256(chunk_file) == remaining["chunks_sha256"]

print("INPUT INTEGRITY: PASS")
print("TOTAL UNIQUE RECORDS:", len(seen))

DB.mkdir(parents=True, exist_ok=False)

marker = DB / "INDEX_INCOMPLETE"
marker.write_text("Index validation pending\n")

client = chromadb.PersistentClient(
    path=str(DB)
)

collection = client.create_collection(
    name="biology_full_research_v1",
    embedding_function=None,
    metadata={
        "hnsw:space": "cosine",
        "model": base["model"],
        "revision": base["revision"],
        "dimension": 1024,
        "scope": "local_research_archive",
        "production_approved": False
    }
)

start = time.perf_counter()
indexed = 0
statuses = Counter()
sources = Counter()

for folder, summary, ids, vectors in archives:

    for left in range(0, len(ids), 256):

        right = min(left + 256, len(ids))

        batch_ids = ids[left:right]
        batch = [records[cid] for cid in batch_ids]

        metadata = []

        for c in batch:

            permission = permissions[c["source_id"]]

            statuses[permission["status"]] += 1
            sources[c["source"]] += 1

            metadata.append({
                "source": c["source"],
                "source_id": c["source_id"],
                "page_id": c["page_id"],
                "page": c["page"],
                "tokens": c["tokens"],
                "quality": c["quality"],
                "char_start": c["char_start"],
                "char_end": c["char_end"],
                "token_start": c["token_start"],
                "token_end": c["token_end"],
                "license": permission["license"],
                "source_status": permission["status"],
                "production_approved": bool(
                    permission["production_approved"]
                ),
                "student_access": False,
                "embedding_archive": folder
            })

        collection.add(
            ids=batch_ids,
            embeddings=vectors[left:right].tolist(),
            documents=[c["text"] for c in batch],
            metadatas=metadata
        )

        indexed += len(batch_ids)

        print("INDEXED:", indexed, "/", len(seen))

assert indexed == collection.count() == 18891

assert sum(statuses.values()) == 18891
assert len(sources) == 10

elapsed = time.perf_counter() - start

size = sum(
    p.stat().st_size
    for p in DB.rglob("*")
    if p.is_file()
)

report = {
    "collection": collection.name,
    "records": collection.count(),
    "dimension": 1024,
    "model": base["model"],
    "revision": base["revision"],
    "sources": dict(sources),
    "source_statuses": dict(statuses),
    "index_seconds": round(elapsed, 3),
    "records_per_second": round(
        indexed / elapsed, 2
    ),
    "database_size_mib": round(
        size / 1024**2, 2
    ),
    "source_manifest_sha256": sha256(manifest),
    "chunks_sha256": sha256(chunk_file),
    "independent_validation": "pending",
    "production_approved": False
}

(DB / "index_summary.json").write_text(
    json.dumps(report, indent=2),
    encoding="utf-8"
)

print("\n===== FULL CHROMADB SUMMARY =====")
print(json.dumps(report, indent=2))
print("FULL DATABASE WRITE: PASS")
print("INDEPENDENT VALIDATION: PENDING")
