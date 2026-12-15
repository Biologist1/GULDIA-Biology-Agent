import hashlib
import json
import tempfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
PDF_DIR = ROOT / "data/corpus/pdfs"
OUTPUT = ROOT / "data/corpus/processed/pages_v1"

OUTPUT.parent.mkdir(parents=True, exist_ok=True)

if OUTPUT.exists():
    raise FileExistsError(f"Output already exists: {OUTPUT}")

sources = []
seen = set()

totals = {
    "pages": 0,
    "text": 0,
    "low_text": 0,
    "empty": 0,
    "characters": 0
}

files = sorted(PDF_DIR.rglob("*.pdf"))
assert files, "No PDF files found"

with tempfile.TemporaryDirectory(
    dir=OUTPUT.parent
) as tmp:

    stage = Path(tmp) / "pages_v1"
    stage.mkdir()

    with (stage / "pages.jsonl").open(
        "w", encoding="utf-8"
    ) as out:

        for pdf in files:

            with pdf.open("rb") as f:
                sha = hashlib.file_digest(
                    f, "sha256"
                ).hexdigest()

            if sha in seen:
                print("DUPLICATE:", pdf.name)
                continue

            seen.add(sha)

            with pymupdf.open(pdf) as doc:

                assert not doc.needs_pass

                title = (
                    doc.metadata.get("title")
                    or pdf.stem
                )

                sources.append({
                    "source_id": sha,
                    "filename": pdf.name,
                    "title": title,
                    "pages": len(doc),
                    "license_status": "pending_review"
                })

                for page in doc:

                    text = page.get_text(
                        "text", sort=True
                    ).strip()

                    n = len(text)

                    quality = (
                        "empty" if n == 0
                        else "low_text" if n < 100
                        else "text"
                    )

                    record = {
                        "page_id": f"{sha}:{page.number+1}",
                        "source_id": sha,
                        "source": pdf.name,
                        "page": page.number + 1,
                        "quality": quality,
                        "characters": n,
                        "text": text
                    }

                    out.write(json.dumps(
                        record, ensure_ascii=False
                    ) + "\n")

                    totals["pages"] += 1
                    totals["characters"] += n
                    totals[quality] += 1

                print("EXTRACTED:", pdf.name, len(doc))

    with (stage / "sources.json").open(
        "w", encoding="utf-8"
    ) as f:
        json.dump({
            "sources": sources,
            "statistics": totals
        }, f, ensure_ascii=False, indent=2)

    assert totals["pages"] == sum(
        s["pages"] for s in sources
    )

    assert totals["pages"] == (
        totals["text"]
        + totals["low_text"]
        + totals["empty"]
    )

    stage.rename(OUTPUT)

print("\n===== EXTRACTION SUMMARY =====")
print("SOURCES:", len(sources))

for key, value in totals.items():
    print(key.upper(), ":", value)

print("OUTPUT:", OUTPUT)
print("PAGE EXTRACTION: PASS")
