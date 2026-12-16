"""Local research retrieval service; no student access or answer generation."""
import os
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("TORCH_FORCE_WEIGHTS_ONLY_LOAD", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")

import argparse
import hashlib
import json
import time
import threading
import urllib.request
import urllib.error
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler

import chromadb
import numpy as np
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/corpus"
PROCESSED = DATA / "processed"
EMBED = PROCESSED / "embeddings_pilot_v1"
DB = DATA / "indexes/chroma_biology_full_v1"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


class ScientificRAG:
    def __init__(self):
        start = time.perf_counter()
        require(DB.is_dir() and not (DB / "INDEX_INCOMPLETE").exists(),
                "Incomplete index")
        validation = read_json(DB / "validation_summary.json")
        require(validation["status"] == "PASS"
                and validation["records_verified"] == 18891
                and validation["student_access"] is False,
                "Unverified research database")
        report = read_json(DB / "index_summary.json")
        self.manifest = PROCESSED / "source_permissions_v1.json"
        self.manifest_hash = report["source_manifest_sha256"]
        require(sha256(self.manifest) == self.manifest_hash,
                "Manifest changed")
        self.permissions = read_json(self.manifest)["sources"]
        summary = read_json(EMBED / "summary.json")
        for name, expected in summary["sha256"].items():
            require(sha256(EMBED / name) == expected, "Archive hash mismatch")
        self.ids = read_json(EMBED / "chunk_ids.json")
        self.vectors = np.load(EMBED / "embeddings.npy", allow_pickle=False)
        require(self.vectors.shape == (6793, 1024)
                and self.vectors.dtype == np.float32
                and len(set(self.ids)) == len(self.ids) == 6793
                and np.isfinite(self.vectors).all(), "Invalid pilot archive")
        norms = np.linalg.norm(self.vectors, axis=1, keepdims=True)
        require(np.allclose(norms, 1, atol=0.005), "Invalid norms")
        self.vectors /= norms
        self.client = chromadb.PersistentClient(path=str(DB))
        self.collection = self.client.get_collection(
            "biology_full_research_v1", embedding_function=None)
        meta = self.collection.metadata
        require(self.collection.count() == 18891
                and meta["model"] == summary["model"]
                and meta["revision"] == summary["revision"]
                and meta["production_approved"] is False,
                "Collection mismatch")
        require(torch.cuda.is_available(), "CUDA unavailable")
        self.model = SentenceTransformer(
            summary["model"], revision=summary["revision"],
            device="cuda", cache_folder=str(ROOT / "data/models"),
            local_files_only=True, trust_remote_code=False,
            model_kwargs={"dtype": torch.float16, "use_safetensors": False,
                          "weights_only": True})
        self.model.max_seq_length = 512
        self.model.encode(["Biyoloji"], show_progress_bar=False)
        torch.cuda.synchronize()
        print("RAG INITIALIZATION MS:", round((time.perf_counter()-start)*1000, 2),
              flush=True)

    def search(self, query):
        if not isinstance(query, str) or not 0 < len(query.strip()) <= 1000:
            raise ValueError("Invalid query")
        query = query.strip()
        start = time.perf_counter()
        require(sha256(self.manifest) == self.manifest_hash,
                "Manifest changed; restart after review")
        q = self.model.encode([query], normalize_embeddings=True,
                              show_progress_bar=False)[0].astype(np.float32)
        norm = np.linalg.norm(q)
        require(q.shape == (1024,) and np.isfinite(q).all() and norm > 0,
                "Invalid query embedding")
        scores = self.vectors @ (q / norm)
        order = np.argsort(-scores)[:5]
        ids = [self.ids[i] for i in order]
        data = self.collection.get(ids=ids, include=["documents", "metadatas"])
        positions = {cid: i for i, cid in enumerate(data["ids"])}
        require(set(positions) == set(ids), "Missing document")
        docs = []
        for idx, cid in zip(order, ids):
            i = positions[cid]
            m = data["metadatas"][i]
            p = self.permissions[m["source_id"]]
            require(p["status"] == m["source_status"] == "pilot_candidate"
                    and p["license"] == m["license"]
                    and p["production_approved"] is False
                    and m["production_approved"] is False
                    and m["student_access"] is False
                    and m["embedding_archive"] == "embeddings_pilot_v1",
                    "Source scope violation")
            docs.append({"id": cid, "content": data["documents"][i],
                         "source": m["source"], "source_id": m["source_id"],
                         "page": m["page"], "page_id": m["page_id"],
                         "char_start": m["char_start"], "char_end": m["char_end"],
                         "score": round(float(scores[idx]), 6)})
        return {"status": "ok", "scope": "local_research_pilot",
                "student_access": False, "evidence_verified": False,
                "query": query, "found": bool(docs), "documents": docs,
                "latency_ms": round((time.perf_counter()-start)*1000, 2)}


class Handler(BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def reply(self, code, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/health":
            return self.reply(404, {"status": "not_found"})
        self.reply(200, {"status": "ready", "database_records": 18891,
                         "searchable_records": 6793, "student_access": False})

    def do_POST(self):
        if self.path != "/retrieve":
            return self.reply(404, {"status": "not_found"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError("Invalid body")
            body = json.loads(self.rfile.read(size))
            if not isinstance(body, dict) or set(body) != {"query"}:
                raise ValueError("Invalid request")
            result = self.server.engine.search(body["query"])
        except ValueError:
            return self.reply(400, {"status": "invalid_request"})
        except Exception as exc:
            print("RAG ERROR:", type(exc).__name__, flush=True)
            return self.reply(503, {"status": "unavailable"})
        self.reply(200, result)

    def log_message(self, *args):
        pass


def self_test(engine):
    server = HTTPServer(("127.0.0.1", 0), Handler)
    server.engine = engine
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_port}"

    def request(path, payload=None):
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url+path, data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.load(response)

    try:
        health = request("/health")
        assert health["status"] == "ready" and health["searchable_records"] == 6793
        print("HEALTH CHECK: PASS")
        for question in ["Mitokondrinin görevi nedir?",
                         "DNA replikasyonu nedir?", "Fotosentez nasıl gerçekleşir?"]:
            result = request("/retrieve", {"query": question})
            assert result["status"] == "ok" and len(result["documents"]) == 5
            assert result["student_access"] is False
            assert result["evidence_verified"] is False
            assert all(doc["id"] in engine.ids for doc in result["documents"])
            print("QUESTION:", question, "LATENCY MS:", result["latency_ms"])
            for doc in result["documents"]:
                print(doc["source"], "PAGE:", doc["page"], "SCORE:", doc["score"])
        for payload in [{"query": ""}, {"query": "DNA", "scope": "all"},
                        {"query": 123}]:
            try:
                request("/retrieve", payload)
            except urllib.error.HTTPError as exc:
                assert exc.code == 400
            else:
                raise AssertionError("Invalid request accepted")
        print("REQUEST VALIDATION: PASS")
        print("SOURCE SCOPE: PASS")
        print("PERSISTENT MODEL TEST: PASS")
        print("RAG SERVICE SELF-TEST: PASS")
    finally:
        server.shutdown()
        thread.join()
        server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    engine = ScientificRAG()
    if args.self_test:
        self_test(engine)
    else:
        server = HTTPServer(("127.0.0.1", 7867), Handler)
        server.engine = engine
        print("RAG SERVICE READY: 127.0.0.1:7867", flush=True)
        try:
            server.serve_forever()
        finally:
            server.server_close()
