import json
import hashlib
import tempfile
import time
from pathlib import Path
from collections import Counter

from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parent

INPUT = ROOT / "data/corpus/processed/pages_v1"
OUTPUT = ROOT / "data/corpus/processed/chunks_v1"

MODEL = "BAAI/bge-m3"
REVISION = "5617a9f61b028005a4858fdac845db406aefb181"

WINDOW = 384
OVERLAP = 64
STRIDE = WINDOW - OVERLAP

assert not OUTPUT.exists(), "Output already exists"

start = time.perf_counter()

tokenizer = AutoTokenizer.from_pretrained(
    MODEL,
    revision=REVISION,
    cache_dir=str(ROOT / "data/models"),
    local_files_only=True,
    trust_remote_code=False,
    use_fast=True
)

assert tokenizer.is_fast

stats = Counter()
seen = set()
maximum = 0

manifest = json.loads(
    (INPUT / "sources.json").read_text(
        encoding="utf-8"
    )
)

sources = {
    s["source_id"]: s
    for s in manifest["sources"]
}

with tempfile.TemporaryDirectory(
    dir=OUTPUT.parent
) as tmp:

    stage = Path(tmp) / "chunks_v1"
    stage.mkdir()

    with (INPUT / "pages.jsonl").open(
        encoding="utf-8"
    ) as src, (stage / "chunks.jsonl").open(
        "w", encoding="utf-8"
    ) as out:

        for line in src:

            page = json.loads(line)
            text = page["text"]
            sid = page["source_id"]

            stats["pages"] += 1

            if not text:
                stats["empty_pages"] += 1
                continue

            encoded = tokenizer(
                text,
                add_special_tokens=False,
                return_offsets_mapping=True,
                truncation=False,
                verbose=False
            )

            offsets = encoded["offset_mapping"]
            count = len(offsets)

            if not count:
                stats["tokenless_pages"] += 1
                continue

            stats["source_tokens"] += count
            stats["processed_pages"] += 1

            for left in range(0, count, STRIDE):

                right = min(left + WINDOW, count)

                a = 0 if left == 0 else offsets[left][0]

                b = (
                    len(text) if right == count
                    else max(x[1] for x in offsets[left:right])
                )

                chunk = text[a:b]

                assert chunk.strip()

                actual_tokens = len(tokenizer(
                    chunk,
                    add_special_tokens=True,
                    truncation=False
                )["input_ids"])

                assert actual_tokens <= 512

                chunk_id = hashlib.sha256(
                    f"v1:{page['page_id']}:{left}:{right}"
                    .encode("utf-8")
                ).hexdigest()

                assert chunk_id not in seen
                seen.add(chunk_id)

                record = {
                    "chunk_id": chunk_id,
                    "page_id": page["page_id"],
                    "source_id": sid,
                    "source": page["source"],
                    "page": page["page"],
                    "quality": page["quality"],
                    "license_status":
                        sources[sid]["license_status"],
                    "token_start": left,
                    "token_end": right,
                    "char_start": a,
                    "char_end": b,
                    "tokens": actual_tokens,
                    "text": chunk
                }

                out.write(
                    json.dumps(record, ensure_ascii=False)
                    + "\n"
                )

                stats["chunks"] += 1
                stats["chunk_tokens"] += actual_tokens

                maximum = max(maximum, actual_tokens)

                if right == count:
                    break

            if stats["pages"] % 1000 == 0:
                print(
                    "PAGES:", stats["pages"],
                    "CHUNKS:", stats["chunks"]
                )

    assert stats["pages"] == manifest["statistics"]["pages"]

    assert stats["pages"] == (
        stats["processed_pages"]
        + stats["empty_pages"]
        + stats["tokenless_pages"]
    )

    assert stats["chunks"] == len(seen)

    summary = {
        "model": MODEL,
        "revision": REVISION,
        "window": WINDOW,
        "overlap": OVERLAP,
        "stride": STRIDE,
        "max_chunk_tokens": maximum,
        "statistics": dict(stats),
        "seconds": round(time.perf_counter()-start, 2)
    }

    (stage / "summary.json").write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    stage.rename(OUTPUT)

print("\n===== CHUNKING SUMMARY =====")
print(json.dumps(summary, indent=2))
print("CHUNKING: PASS")
