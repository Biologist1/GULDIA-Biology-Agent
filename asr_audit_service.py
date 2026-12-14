from faster_whisper import WhisperModel
from http.server import HTTPServer, BaseHTTPRequestHandler
from io import BytesIO
import json
import time
import av
import numpy as np

# GULDIA_ASR_DECODE_V1

def decode_pcm(audio):

    frames = []

    resampler = av.AudioResampler(
        format="fltp",
        layout="mono",
        rate=16000
    )

    with av.open(BytesIO(audio), mode="r") as container:

        for frame in container.decode(audio=0):

            for converted in resampler.resample(frame):
                frames.append(
                    converted.to_ndarray().reshape(-1)
                )

        for converted in resampler.resample(None):
            frames.append(
                converted.to_ndarray().reshape(-1)
            )

    if not frames:
        raise ValueError("Ses kaydi bos")

    return np.concatenate(frames).astype(np.float32)




# DOMAIN_ADAPTIVE_ASR_V1

import os
from pathlib import Path

ASR_MODE = os.getenv(
    "GULDIA_ASR_MODE", "baseline"
)

if ASR_MODE not in (
    "baseline", "trimmed", "prompt"
):
    raise ValueError("Gecersiz ASR_MODE")

ASR_OPTIONS = {}

if ASR_MODE == "prompt":

    config_path = (
        Path(__file__).resolve().parent
        / "results/asr_contextual_biasing.json"
    )

    config = json.loads(
        config_path.read_text(encoding="utf-8")
    )

    ASR_OPTIONS = dict(
        config["conditions"]["B_prompt"]
    )

    assert ASR_OPTIONS.get("initial_prompt")


def preprocess_asr(samples):

    if ASR_MODE == "baseline":
        return samples

    active = []

    for i in range(0, len(samples), 320):

        frame = samples[i:i+320]

        rms = np.sqrt(
            np.mean(frame ** 2)
        )

        if rms >= 328 / 32768:
            active.append(i)

    if not active:
        return samples

    start = max(0, active[0] - 4800)

    end = min(
        len(samples),
        active[-1] + 320 + 4800
    )

    return samples[start:end]


print(
    "[ASR MODE]", ASR_MODE,
    flush=True
)

model = WhisperModel(
    "small",
    device="cuda",
    compute_type="float16",
    cpu_threads=4,
    local_files_only=True
)

HTML = """
<!DOCTYPE html>
<html lang="tr">
<meta charset="utf-8">
<title>Guldia ASR Test</title>
<body style="font:20px Arial;max-width:700px;margin:60px auto">
<h2>Güldia — Türkçe ASR Testi</h2>
<button id="btn" style="padding:20px;font-size:20px">
Kaydı başlat
</button>
<pre id="result" style="white-space:pre-wrap"></pre>
<script>
let recorder, stream, chunks = [];
const btn = document.getElementById("btn");
const result = document.getElementById("result");

btn.onclick = async () => {
    if (recorder && recorder.state === "recording") {
        recorder.stop();
        btn.disabled = true;
        result.textContent = "Analiz ediliyor...";
        return;
    }

    stream = await navigator.mediaDevices.getUserMedia({
        audio: true
    });

    chunks = [];
    recorder = new MediaRecorder(stream);

    recorder.ondataavailable = e => chunks.push(e.data);

    recorder.onstop = async () => {
        stream.getTracks().forEach(t => t.stop());

        try {
            const response = await fetch("/transcribe", {
                method: "POST",
                body: new Blob(chunks, {
                    type: recorder.mimeType
                })
            });

            const data = await response.json();

            result.textContent = JSON.stringify(
                data, null, 2
            );
        } finally {
            btn.disabled = false;
            btn.textContent = "Kaydı başlat";
        }
    };

    recorder.start();
    btn.textContent = "Kaydı bitir";
};
</script>
</body>
</html>
"""

class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        self.send_response(200)
        self.send_header(
            "Content-Type", "text/html; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(HTML.encode("utf-8"))

    def do_POST(self):

        audio = self.rfile.read(
            int(self.headers["Content-Length"])
        )

        start = time.perf_counter()

        raw = decode_pcm(audio)

        samples = preprocess_asr(raw)

        segments, info = model.transcribe(
            samples,
            language="tr",
            beam_size=5,
            condition_on_previous_text=False,
            vad_filter=True,
            **ASR_OPTIONS
        )

        text = " ".join(
            s.text.strip() for s in segments
        )

        elapsed = time.perf_counter() - start

        result = {
            "transcript": text,
            "asr_mode": ASR_MODE,
            "original_seconds": round(
                len(raw) / 16000, 3
            ),
            "processed_seconds": round(
                len(samples) / 16000, 3
            ),
            "audio_seconds": round(info.duration, 3),
            "processing_seconds": round(elapsed, 3),
            "RTF": round(
                elapsed / max(info.duration, 0.001), 3
            )
        }

        output = json.dumps(
            result, ensure_ascii=False
        )

        print(output, flush=True)

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "application/json; charset=utf-8"
        )
        self.end_headers()
        self.wfile.write(output.encode("utf-8"))

print("WHISPER SMALL: GPU FP16 HAZIR", flush=True)
print("http://localhost:7866", flush=True)

HTTPServer(
    ("127.0.0.1", 7866), Handler
).serve_forever()

