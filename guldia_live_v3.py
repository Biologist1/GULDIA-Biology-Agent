import asyncio
import wave
from io import BytesIO
from live_pedagogy import (
    LivePedagogy,
    LIVE_TOOLS,
    LIVE_RULES
)
import base64
import json
from pathlib import Path

import websockets
from fastapi import FastAPI, WebSocket
from fastapi.responses import HTMLResponse, Response

app = FastAPI()

KEY = (
    Path.home() / ".config/guldia/gemini.key"
).read_text().strip()

URL = (
    "wss://generativelanguage.googleapis.com"
    "/ws/google.ai.generativelanguage.v1beta"
    ".GenerativeService.BidiGenerateContent"
    "?key=" + KEY
)

@app.get("/")
async def home():
    return HTMLResponse(
        Path("guldia_live_v1.html").read_text(encoding="utf-8")
    )

@app.get("/recorder.js")
async def recorder():
    return Response("""
class Recorder extends AudioWorkletProcessor {
    constructor() {
        super();
        this.buffer = new Int16Array(512);
        this.index = 0;
    }

    process(inputs) {
        const data = inputs[0]?.[0];

        if (data) {
            for (const value of data) {
                const v = Math.max(-1, Math.min(1, value));

                this.buffer[this.index++] =
                    v < 0 ? v * 32768 : v * 32767;

                if (this.index === 512) {
                    const chunk = this.buffer.slice();
                    this.port.postMessage(
                        chunk.buffer, [chunk.buffer]
                    );
                    this.index = 0;
                }
            }
        }

        return true;
    }
}

registerProcessor("recorder", Recorder);
""", media_type="application/javascript")


@app.websocket("/live")
async def live(browser: WebSocket):

    if browser.headers.get("origin") not in (
        "http://localhost:7863",
        "http://127.0.0.1:7863"
    ):
        await browser.close(code=1008)
        return

    await browser.accept()

    pedagogy = LivePedagogy()

    pcm_buffer = bytearray()
    audit_tasks = set()

    async def audit_asr(pcm, event):

        try:
            from live_pedagogy import checked_d6

            wav = BytesIO()

            with wave.open(wav, "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(16000)
                f.writeframes(pcm)

            async with httpx.AsyncClient(
                timeout=30
            ) as client:

                response = await client.post(
                    "http://127.0.0.1:7866/transcribe",
                    content=wav.getvalue()
                )

                response.raise_for_status()
                result = response.json()

            text = result["transcript"]

            code = checked_d6(text)

            comparison = {
                "turn": event["turn"],
                "gemini": event["student"],
                "whisper": text,
                "gemini_D6": event["D6"],
                "whisper_D6": (
                    code["codes"]["D6"]["status"]
                    if code else "not_coded"
                ),
                "processing_seconds":
                    result["processing_seconds"],
                "human_review_required": True
            }

            # ASR_EVIDENCE_V1

            g = comparison["gemini_D6"]
            w = comparison["whisper_D6"]

            if g == w == "not_coded":
                agreement = "not_assessed"

            elif g == w:
                agreement = "agreement"

            else:
                agreement = "disagreement"

            event["asr_evidence"] = {
                **comparison,
                "agreement": agreement,
                "validated_diagnosis": False
            }

            comparison["agreement"] = agreement

            print(
                "[ASR EVIDENCE]",
                json.dumps(
                    event["asr_evidence"],
                    ensure_ascii=False
                ),
                flush=True
            )

            print(
                "[ASR COMPARISON]",
                json.dumps(
                    comparison,
                    ensure_ascii=False
                ),
                flush=True
            )

        except Exception as e:

            print(
                "[ASR ERROR]",
                type(e).__name__,
                flush=True
            )

    try:
        async with websockets.connect(URL) as gemini:

            await gemini.send(json.dumps({
                "setup": {
                    "model": "models/gemini-3.8-live",
                    "generationConfig": {
                        "responseModalities": ["AUDIO"]
                    },
                    "realtimeInputConfig": {
                        "automaticActivityDetection": {
                            "disabled": False,
                            "startOfSpeechSensitivity":
                                "START_SENSITIVITY_HIGH",
                            "endOfSpeechSensitivity":
                                "END_SENSITIVITY_HIGH",
                            "prefixPaddingMs": 150,
                            "silenceDurationMs": 400
                        }
                    },
                    "tools": LIVE_TOOLS,
                    "inputAudioTranscription": {},
                    "outputAudioTranscription": {},
                    "systemInstruction": {
                        "parts": [{
                            "text": (
                                "Sen Güldia, Türkçe konuşan "
                                "bir mikroskopi eğitimi asistanısın. "
                                "Doğal, bilimsel ve akıcı konuş. "
                                "Görmediğin görüntüleri gördüğünü "
                                "iddia etme. Öğrencinin hatalarını "
                                "pedagojik ipuçlarıyla düzelt." + LIVE_RULES
                            )
                        }]
                    }
                }
            }))

            setup = json.loads(
                await asyncio.wait_for(gemini.recv(), 20)
            )

            if "setupComplete" not in setup:
                raise RuntimeError("Setup failed")

            await browser.send_json({"ready": True})

            # LIVE_VISION
            image = Path("data/images/live_microscope.jpg")

            encoded = base64.b64encode(
                image.read_bytes()
            ).decode("ascii")

            await gemini.send(json.dumps({
                "clientContent": {
                    "turns": [{
                        "role": "user",
                        "parts": [
                            {
                                "inlineData": {
                                    "mimeType": "image/jpeg",
                                    "data": encoded
                                }
                            },
                            {
                                "text": (
                                    "Bu mikroskop goruntusu "
                                    "ogrencinin ekraninda acik. "
                                    "Goruntuyu incele. "
                                    "Sen once konusmaya basla. "
                                    "Kendini kisaca tanit ve "
                                    "etkin D6 gorevindeki tek "
                                    "kavramsal soruyu sor. "
                                    "Cevabi hemen soyleme. "
                                    "Ogrencinin cevabini bekle. "
                                    "Ogrenciye sen diye hitap et. "
                                    "Her zaman Turkce konus. "
                                    "Goruntude olmayan ayrintilari "
                                    "uydurma. Sabit bir goruntuden "
                                    "hareket bilgisi cikarma."
                                )
                            }
                        ]
                    }],
                    "turnComplete": True
                }
            }))

            print("[VISION] Goruntu Gemini'ye gonderildi.",
                  flush=True)

            async def send_audio():

                while True:
                    audio = await browser.receive_bytes()

                    pcm_buffer.extend(audio)

                    # En fazla 45 saniye RAM'de tut.
                    limit = 16000 * 2 * 45

                    if len(pcm_buffer) > limit:
                        del pcm_buffer[:-limit]

                    await gemini.send(json.dumps({
                        "realtimeInput": {
                            "audio": {
                                "mimeType":
                                    "audio/pcm;rate=16000",
                                "data": base64.b64encode(
                                    audio
                                ).decode("ascii")
                            }
                        }
                    }))

            async def receive_audio():

                async for message in gemini:

                    data = json.loads(message)

                    before = len(pedagogy.student.events)

                    pedagogy.observe(data)

                    content = data.get(
                        "serverContent", {}
                    )

                    if content.get("turnComplete"):

                        pcm = bytes(pcm_buffer)
                        pcm_buffer.clear()

                        if (
                            len(pedagogy.student.events) > before
                            and pcm
                        ):

                            event = (
                                pedagogy.student.events[-1]
                            )

                            if not audit_tasks:

                                task = asyncio.create_task(
                                    audit_asr(pcm, event)
                                )

                                audit_tasks.add(task)

                                task.add_done_callback(
                                    audit_tasks.discard
                                )

                            else:
                                print(
                                    "[ASR BUSY] Audit skipped",
                                    flush=True
                                )

                    calls = data.get(
                        "toolCall", {}
                    ).get("functionCalls", [])

                    if calls:

                        responses = []

                        for call in calls:

                            try:
                                result = pedagogy.execute(call)

                            except Exception as e:
                                result = {
                                    "status": "error",
                                    "retryable": False,
                                    "error": type(e).__name__
                                }

                            print(
                                "[TOOL]", call["name"],
                                result.get("status"),
                                flush=True
                            )

                            responses.append({
                                "id": call["id"],
                                "name": call["name"],
                                "response": result
                            })

                        await gemini.send(json.dumps({
                            "toolResponse": {
                                "functionResponses": responses
                            }
                        }, ensure_ascii=False))

                    else:
                        await browser.send_json(data)

            tasks = [
                asyncio.create_task(send_audio()),
                asyncio.create_task(receive_audio())
            ]

            try:
                await asyncio.wait(
                    tasks,
                    return_when=asyncio.FIRST_COMPLETED
                )
            finally:
                for task in tasks:
                    task.cancel()

                await asyncio.gather(
                    *tasks,
                    return_exceptions=True
                )

                for task in list(audit_tasks):
                    task.cancel()

                await asyncio.gather(
                    *list(audit_tasks),
                    return_exceptions=True
                )

    except Exception as e:

        print("[LIVE ERROR]", type(e).__name__, flush=True)

        try:
            await browser.send_json({
                "error": type(e).__name__
            })
        except Exception:
            pass

    finally:
        try:
            await browser.close()
        except Exception:
            pass


@app.get("/microscope-image")
async def microscope_image():
    from fastapi.responses import FileResponse

    return FileResponse(
        "data/images/EMDS5-g08-01.png"
    )


import httpx
from fastapi import Request

@app.post("/convert-voice")
async def convert_voice(request: Request):

    pcm = await request.body()

    if not pcm or len(pcm) > 240000 or len(pcm) % 2:
        return Response(status_code=400)

    try:
        async with httpx.AsyncClient(timeout=20) as client:

            result = await client.post(
                "http://127.0.0.1:7865/convert",
                content=pcm,
                headers={
                    k: request.headers[k]
                    for k in (
                        "X-VC-Turn",
                        "X-VC-Left",
                        "X-VC-Index"
                    )
                }
            )

            result.raise_for_status()

            return Response(
                result.content,
                media_type="application/octet-stream"
            )

    except Exception:
        return Response(status_code=502)


