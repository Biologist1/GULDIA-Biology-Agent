"""One local, concurrent ASR/VC/RAG smoke test with sampled resource usage."""
import concurrent.futures
import io
import json
import subprocess
import threading
import time
import urllib.request
import uuid
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "http://127.0.0.1:"


def request(port, path, body=None, headers=None):
    req = urllib.request.Request(BASE + str(port) + path,
                                 data=body, headers=headers or {})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=90) as response:
        result = response.read()
        assert response.status == 200
    return result, round((time.perf_counter() - start) * 1000, 2)


def resources():
    memory = {}
    with open("/proc/meminfo") as f:
        for line in f:
            key, val = line.split(":", 1)
            if key in ("MemAvailable", "SwapTotal", "SwapFree"):
                memory[key] = int(val.split()[0])
    gpu = subprocess.check_output(
        ["nvidia-smi", "--query-gpu=memory.used",
         "--format=csv,noheader,nounits"], text=True, timeout=5
    ).splitlines()
    assert len(gpu) == 1, "Expected one GPU"
    return {"gpu_mib": int(gpu[0].strip()),
            "ram_available_mib": round(memory["MemAvailable"]/1024, 2),
            "swap_used_mib": round((memory["SwapTotal"]-memory["SwapFree"])/1024, 2)}


def main():
    with wave.open(str(ROOT / "gemini_live_test.wav"), "rb") as f:
        assert (f.getnchannels(), f.getsampwidth(), f.getframerate(),
                f.getcomptype()) == (1, 2, 24000, "NONE"), "Expected mono PCM16 24kHz WAV"
        pcm = f.readframes(48000)
    assert len(pcm) >= 24000, "Audio clip too short"
    wav = io.BytesIO()
    with wave.open(wav, "wb") as f:
        f.setparams((1, 2, 24000, 0, "NONE", "not compressed"))
        f.writeframes(pcm)
    question = json.dumps({"query": "Fotosentez nasıl gerçekleşir?"},
                          ensure_ascii=False).encode("utf-8")
    health, _ = request(7867, "/health")
    assert json.loads(health)["status"] == "ready"
    health, _ = request(7865, "/health")
    assert health == b"OK"
    request(7866, "/")
    baseline = resources()
    print("BASELINE:", json.dumps(baseline), flush=True)
    assert baseline["ram_available_mib"] >= 1024, "Insufficient available RAM"
    samples = [baseline]
    errors = []
    stop = threading.Event()
    barrier = threading.Barrier(3)

    def monitor():
        while not stop.is_set():
            try:
                samples.append(resources())
            except Exception as exc:
                errors.append(type(exc).__name__)
            stop.wait(0.25)

    def asr():
        barrier.wait(timeout=10)
        raw, ms = request(7866, "/transcribe", wav.getvalue(),
                          {"Content-Type": "audio/wav"})
        data = json.loads(raw)
        assert isinstance(data["transcript"], str)
        return {"service": "ASR", "http_ms": ms,
                "audio_seconds": data["audio_seconds"],
                "processing_seconds": data["processing_seconds"],
                "rtf": data["RTF"], "transcript_chars": len(data["transcript"].strip())}

    def voice():
        barrier.wait(timeout=10)
        raw, ms = request(7865, "/convert", pcm,
                          {"Content-Type": "application/octet-stream",
                           "X-VC-Turn": "concurrency-" + uuid.uuid4().hex,
                           "X-VC-Left": "0", "X-VC-Index": "0"})
        assert len(raw) == len(pcm), "Voice PCM length mismatch"
        return {"service": "VC", "http_ms": ms,
                "input_bytes": len(pcm), "output_bytes": len(raw)}

    def rag():
        barrier.wait(timeout=10)
        raw, ms = request(7867, "/retrieve", question,
                          {"Content-Type": "application/json"})
        data = json.loads(raw)
        assert data["status"] == "ok" and len(data["documents"]) == 5
        assert data["student_access"] is False and data["evidence_verified"] is False
        return {"service": "RAG", "http_ms": ms,
                "retrieval_ms": data["latency_ms"],
                "documents": len(data["documents"])}

    thread = threading.Thread(target=monitor, daemon=True)
    thread.start()
    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            futures = [pool.submit(fn) for fn in (asr, voice, rag)]
            results = [f.result() for f in futures]
    finally:
        stop.set()
        thread.join()
        samples.append(resources())

    for result in results:
        print(json.dumps(result, ensure_ascii=False))
    print("RESOURCE SAMPLES:", len(samples))
    print("MONITOR ERRORS:", errors)
    print("SAMPLED MAX GPU MIB:", max(s["gpu_mib"] for s in samples))
    print("SAMPLED MIN AVAILABLE RAM MIB:", min(s["ram_available_mib"] for s in samples))
    print("SAMPLED MAX SWAP MIB:", max(s["swap_used_mib"] for s in samples))
    assert not errors, "Resource sampling incomplete"
    assert results[0]["transcript_chars"] > 0, "ASR returned empty transcript"
    print("CONCURRENT SERVICE SMOKE TEST: PASS")


if __name__ == "__main__":
    main()
