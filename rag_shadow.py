"""Bounded local shadow retrieval; never changes the legacy tool response."""
import json
import os
import threading
import time
import urllib.request

_BUSY = threading.Lock()
_URL = "http://127.0.0.1:7867/retrieve"


def retrieve_shadow(query):
    start = time.perf_counter()
    body = json.dumps({"query": query}, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        _URL, data=body, headers={"Content-Type": "application/json"}
    )
    # Explicitly bypass proxy settings for local research traffic.
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    with opener.open(req, timeout=5) as response:
        data = json.load(response)
    if (data.get("status") != "ok"
            or data.get("scope") != "local_research_pilot"
            or data.get("student_access") is not False
            or data.get("evidence_verified") is not False):
        raise RuntimeError("Unexpected RAG scope or status")
    docs = data["documents"]
    if len(docs) != 5:
        raise RuntimeError("Unexpected retrieval count")
    # Only source metadata is returned to the local audit path.
    return {"status": "ok",
            "http_ms": round((time.perf_counter()-start)*1000, 2),
            "retrieval_ms": data["latency_ms"],
            "candidates": [
                {k: doc[k] for k in ("id", "source", "page", "score")}
                for doc in docs
            ],
            "evidence_verified": False}


def submit_shadow(query, session_id, turn):
    if os.getenv("GULDIA_RAG_SHADOW") != "1":
        return False
    if not isinstance(query, str) or not 0 < len(query.strip()) <= 1000:
        return False
    if not _BUSY.acquire(blocking=False):
        print("[RAG SHADOW SKIP] busy", flush=True)
        return False

    def run():
        try:
            result = retrieve_shadow(query)
            print("[RAG SHADOW]", json.dumps(
                {"session": session_id, "turn": turn, **result},
                ensure_ascii=False), flush=True)
        except Exception as exc:
            print("[RAG SHADOW ERROR]", type(exc).__name__, flush=True)
        finally:
            _BUSY.release()

    try:
        threading.Thread(target=run, daemon=True, name="guldia-rag-shadow").start()
    except Exception:
        _BUSY.release()
        raise
    return True
