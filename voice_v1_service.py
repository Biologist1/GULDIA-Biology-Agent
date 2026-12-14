import time
import wave
import tempfile
import torch
import numpy as np

from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from chatterbox.vc import ChatterboxVC

SR = 24000

torch.backends.cuda.matmul.allow_tf32 = True
torch.backends.cudnn.allow_tf32 = True

model = ChatterboxVC.from_pretrained("cuda")

model.set_target_voice(
    "data/audio/ogretmen_referans_v2.wav"
)

assert model.sr == SR

original_inference = model.s3gen.inference

def optimized_inference(*args, **kwargs):
    kwargs["n_cfm_timesteps"] = 6
    return original_inference(*args, **kwargs)

model.s3gen.inference = optimized_inference



import librosa

prev_cache = None

@torch.inference_mode()
def convert(pcm, turn_id="warmup", left=0, index=0):

    global prev_cache

    torch.manual_seed(42 + index)

    signal = np.frombuffer(
        pcm, dtype="<i2"
    ).astype(np.float32) / 32768

    samples = len(signal)

    audio16 = librosa.resample(
        signal,
        orig_sr=24000,
        target_sr=16000
    )

    audio16 = torch.from_numpy(
        audio16
    ).float().to(model.device)[None, :]

    tokens, lengths = model.s3gen.tokenizer(
        audio16
    )

    mels = model.s3gen.flow_inference(
        speech_tokens=tokens,
        ref_dict=model.ref_dict,
        n_cfm_timesteps=6,
        finalize=True,
        speech_token_lens=lengths
    ).to(dtype=model.s3gen.dtype)

    frames = mels.shape[-1]
    cache = None

    if prev_cache is not None:

        old_turn, old_left, old_frames, old_source = prev_cache

        if old_turn == turn_id and left > old_left:

            ratio, rem = divmod(
                old_source.shape[-1], old_frames
            )

            offset, rem2 = divmod(
                left - old_left, 480
            )

            if rem == 0 and rem2 == 0 and ratio > 0:

                offset *= ratio

                cache = old_source[
                    ..., offset:offset + frames * ratio
                ].contiguous()

    wav, excitation = model.s3gen.hift_inference(
        mels,
        cache_source=cache
    )

    prev_cache = (
        turn_id,
        left,
        frames,
        excitation.detach().clone()
    )

    fade = model.s3gen.trim_fade
    n = min(wav.shape[-1], len(fade))

    wav[:, :n] *= fade[:n]

    wav = wav.squeeze(0).detach().cpu().numpy()

    wav = model.watermarker.apply_watermark(
        wav,
        sample_rate=model.sr
    )

    wav = np.asarray(wav).flatten()

    if len(wav) == 0:
        raise RuntimeError("Empty audio")

    wav = np.interp(
        np.linspace(0, len(wav)-1, samples),
        np.arange(len(wav)),
        wav
    )

    torch.cuda.synchronize()

    print(
        "[CACHE]",
        0 if cache is None else cache.shape[-1],
        flush=True
    )

    return (
        np.clip(wav, -1, 1) * 32767
    ).astype("<i2").tobytes()


print("[VC] WARMUP...", flush=True)

with wave.open("gemini_live_test.wav", "rb") as f:
    convert(f.readframes(SR * 2))

torch.manual_seed(42)

print("[VC] 6 CFM STEPS HAZIR.", flush=True)


class Handler(BaseHTTPRequestHandler):

    def do_GET(self):
        if self.path != "/health":
            self.send_error(404)
            return

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    def do_POST(self):

        if self.path != "/convert":
            self.send_error(404)
            return

        try:
            n = int(self.headers["Content-Length"])

            if n <= 0 or n > 240000 or n % 2:
                self.send_error(400)
                return

            pcm = self.rfile.read(n)

            start = time.perf_counter()

            result = convert(
                pcm,
                turn_id=self.headers["X-VC-Turn"],
                left=int(self.headers["X-VC-Left"]),
                index=int(self.headers["X-VC-Index"])
            )

            print(
                "[VC]",
                "INPUT:", round(n / 48000, 3),
                "COMPUTE:",
                round(time.perf_counter()-start, 3),
                "sn",
                flush=True
            )

            self.send_response(200)
            self.send_header(
                "Content-Type",
                "application/octet-stream"
            )
            self.send_header(
                "Content-Length", str(len(result))
            )
            self.end_headers()
            self.wfile.write(result)

        except Exception as e:
            print("[VC ERROR]", repr(e), flush=True)
            try:
                self.send_error(500)
            except Exception:
                pass


HTTPServer(
    ("127.0.0.1", 7865), Handler
).serve_forever()
