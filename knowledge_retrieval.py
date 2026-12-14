import re
import json
from pathlib import Path

KB_PATH = (
    Path(__file__).resolve().parent
    / "data/knowledge/biology.json"
)

def normalize(text):
    return text.replace("İ", "i").replace(
        "I", "ı"
    ).lower()

def retrieve_knowledge(query, top_k=3):

    records = json.loads(
        KB_PATH.read_text(encoding="utf-8")
    )

    query_tokens = re.findall(
        r"\w+", normalize(query)
    )

    results = []

    for record in records:

        score = sum(
            1 for keyword in record["keywords"]
            if any(
                token.startswith(normalize(keyword))
                for token in query_tokens
            )
        )

        if score > 0:
            results.append({
                "id": record["id"],
                "content": record["content"],
                "source": record["source"],
                "score": score
            })

    results.sort(
        key=lambda x: x["score"],
        reverse=True
    )

    return {
        "query": query,
        "found": bool(results),
        "documents": results[:top_k]
    }
