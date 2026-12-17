import asyncio
import wave
from io import BytesIO
from biology_agent import (
    BiologyAgent, LIVE_TOOLS, LIVE_RULES, RAG_RESEARCH_CONTEXT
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

    pedagogy = BiologyAgent()

    pcm_buffer = bytearray()
    audit_tasks = set()

    async def audit_asr(pcm, event):
        try:
            import re

            wav = BytesIO()

            with wave.open(wav, "wb") as f:
                f.setnchannels(1)
                f.setsampwidth(2)
                f.setframerate(16000)
                f.writeframes(pcm)

            # PCM_DIAGNOSTICS_V1
            import os
            import math
            from array import array

            samples = array("h")
            samples.frombytes(pcm)

            if samples:

                rms = math.sqrt(
                    sum(x*x for x in samples)
                    / len(samples)
                )

                peak = max(abs(x) for x in samples)

                frames = [
                    samples[i:i+320]
                    for i in range(0, len(samples), 320)
                ]

                active = sum(
                    math.sqrt(
                        sum(x*x for x in frame)
                        / len(frame)
                    ) > 328
                    for frame in frames
                    if frame
                )

                diagnostics = {
                    "turn": event["turn"],
                    "duration_seconds": round(
                        len(samples) / 16000, 3
                    ),
                    "rms": round(rms, 2),
                    "peak": peak,
                    "active_audio_percent": round(
                        100 * active / len(frames), 2
                    )
                }

                if os.getenv("GULDIA_DEBUG_AUDIO") == "1":

                    folder = Path("results/asr_debug")
                    folder.mkdir(
                        parents=True,
                        exist_ok=True,
                        mode=0o700
                    )

                    target = folder / (
                        f'{event["session"]}_'
                        f'{event["turn"]}.wav'
                    )

                    target.write_bytes(wav.getvalue())
                    target.chmod(0o600)

                    diagnostics["file"] = str(target)

                print(
                    "[ASR AUDIO]",
                    json.dumps(
                        diagnostics,
                        ensure_ascii=False
                    ),
                    flush=True
                )


            async with httpx.AsyncClient(
                timeout=30
            ) as client:

                response = await client.post(
                    "http://127.0.0.1:7866/transcribe",
                    content=wav.getvalue()
                )

            response.raise_for_status()
            result = response.json()

            def normalize(text):
                text = text.replace("İ", "i")
                text = text.replace("I", "ı").lower()
                return " ".join(re.findall(r"\w+", text))

            g = normalize(event["student"])
            w = normalize(result["transcript"])

            evidence = {
                "session": event["session"],
                "turn": event["turn"],
                "agreement": (
                    "not_assessed" if not g or not w
                    else "exact_match" if g == w
                    else "different"
                ),
                "processing_seconds":
                    result["processing_seconds"],
                "ground_truth_verified": False
            }

            if pedagogy.debug:
                evidence["gemini"] = event["student"]
                evidence["whisper"] = result["transcript"]

            print(
                "[ASR EVIDENCE]",
                json.dumps(evidence, ensure_ascii=False),
                flush=True
            )

            # DUAL_ASR_FUSION_SHADOW_V1

            if os.getenv("GULDIA_ASR_FUSION") == "1":

                try:
                    import time

                    from asr_fusion_engine import (
                        fuse_transcripts
                    )

                    started = time.perf_counter()

                    fusion = fuse_transcripts(
                        event["student"],
                        result["transcript"]
                    )

                    elapsed_ms = (
                        time.perf_counter() - started
                    ) * 1000

                    fusion_evidence = {
                        "version": "V1",
                        "session": event["session"],
                        "turn": event["turn"],
                        "decision": fusion["decision"],
                        "textual_status":
                            fusion["textual_status"],
                        "character_similarity":
                            fusion["character_similarity"],
                        "word_similarity":
                            fusion["word_similarity"],
                        "lexical_preference":
                            fusion["lexical_preference"],
                        "semantic_status":
                            fusion["semantic_status"],
                        "candidate_source":
                            fusion["candidate_source"],
                        "requires_clarification":
                            fusion["requires_clarification"],
                        "ground_truth_verified": False,
                        "provisional": True,
                        "live_decision_modified": False,
                        "processing_ms":
                            round(elapsed_ms, 4)
                    }

                    if pedagogy.debug:

                        fusion_evidence.update({
                            "gemini": event["student"],
                            "whisper": result["transcript"],
                            "selected_transcript":
                                fusion["selected_transcript"],
                            "candidate_transcript":
                                fusion["candidate_transcript"]
                        })

                    print(
                        "[ASR FUSION]",
                        json.dumps(
                            fusion_evidence,
                            ensure_ascii=False
                        ),
                        flush=True
                    )

                except Exception as exc:

                    print(
                        "[ASR FUSION ERROR]",
                        type(exc).__name__,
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
                            "text": LIVE_RULES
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

            print("[BIOLOGY AGENT] HAZIR",
                  flush=True)

            # BIOLOGY_GREETING_V1

            await gemini.send(json.dumps({
                "clientContent": {
                    "turns": [{
                        "role": "user",
                        "parts": [{
                            "text": (
                                "Kendini kisaca Turkce tanit. "
                                "Biyoloji ogretmeni oldugunu belirt. "
                                "Hangi biyoloji konusunu ogrenmek "
                                "istedigimi sor ve cevabimi bekle."
                            )
                        }]
                    }],
                    "turnComplete": True
                }
            }))

            async def send_audio():

                # LOCAL_ENDPOINT_SHADOW_V1

                import os
                import time
                import uuid
                import hashlib

                endpoint_detector = None

                if os.getenv("GULDIA_ENDPOINT_SHADOW") == "1":

                    from speech_endpoint_detector import (
                        SpeechEndpointDetector
                    )

                    endpoint_detector = SpeechEndpointDetector()

                    print(
                        "[ENDPOINT SHADOW] HAZIR",
                        flush=True
                    )

                # ENDPOINT_TRIGGERED_ASR_V1

                import urllib.request

                endpoint_asr_enabled = (
                    os.getenv("GULDIA_ENDPOINT_ASR") == "1"
                )

                def request_endpoint_asr(pcm):

                    wav = BytesIO()

                    with wave.open(wav, "wb") as f:

                        f.setnchannels(1)
                        f.setsampwidth(2)
                        f.setframerate(16000)
                        f.writeframes(pcm)

                    request = urllib.request.Request(
                        "http://127.0.0.1:7866/transcribe",
                        data=wav.getvalue(),
                        headers={
                            "Content-Type": "audio/wav"
                        },
                        method="POST"
                    )

                    with urllib.request.urlopen(
                        request,
                        timeout=8
                    ) as response:

                        return json.loads(
                            response.read().decode("utf-8")
                        )

                async def endpoint_asr(pcm, evidence):

                    started = time.monotonic()

                    capture_id = evidence["capture_id"]

                    try:

                        result = await asyncio.to_thread(
                            request_endpoint_asr,
                            pcm
                        )

                        transcript = result.get("transcript")

                        if not isinstance(transcript, str):

                            raise ValueError(
                                "INVALID_ASR_RESPONSE"
                            )

                        finished = time.monotonic()

                        report = {
                            "capture_id": capture_id,
                            "provenance_stream_id":
                                evidence.get(
                                    "provenance_stream_id"
                                ),
                            "audio_provenance":
                                evidence.get(
                                    "audio_provenance"
                                ),
                            "audio_sha256":
                                evidence["audio_sha256"],
                            "endpoint_time":
                                evidence["time"],
                            "started_at":
                                round(started, 3),
                            "finished_at":
                                round(finished, 3),
                            "latency_ms": round(
                                (finished - started) * 1000,
                                2
                            ),
                            "endpoint_to_ready_ms": round(
                                (finished - evidence["time"])
                                * 1000,
                                2
                            ),
                            "processing_seconds":
                                result.get("processing_seconds"),
                            "asr_mode":
                                result.get("asr_mode"),
                            "transcript_chars":
                                len(transcript),
                            "status": (
                                "READY"
                                if transcript.strip()
                                else "EMPTY_TRANSCRIPT"
                            ),
                            "gemini_audio_binding_verified": False,
                            "ground_truth_verified": False,
                            "live_decision_modified": False
                        }

                        if os.getenv(
                            "GULDIA_DEBUG_TRANSCRIPTS"
                        ) == "1":

                            report["transcript"] = transcript

                        print(
                            "[ENDPOINT ASR]",
                            json.dumps(
                                report,
                                ensure_ascii=False
                            ),
                            flush=True
                        )

                    except asyncio.CancelledError:

                        print(
                            "[ENDPOINT ASR CANCELLED]",
                            capture_id,
                            flush=True
                        )

                        raise

                    except Exception as e:

                        print(
                            "[ENDPOINT ASR ERROR]",
                            json.dumps({
                                "capture_id": capture_id,
                                "error": type(e).__name__
                            }),
                            flush=True
                        )

                # GATE_AWARE_AUDIO_V1

                # LIVE_AUDIO_PROVENANCE_V1

                audio_ledger = None

                provenance_stream_id = uuid.uuid4().hex

                if os.getenv(
                    "GULDIA_AUDIO_PROVENANCE"
                ) == "1":

                    from audio_provenance import (
                        SubmittedAudioLedger
                    )

                    audio_ledger = SubmittedAudioLedger()

                    print(
                        "[AUDIO LEDGER] HAZIR",
                        provenance_stream_id,
                        flush=True
                    )

                protocol_mode = None
                previous_gate = None

                while True:

                    packet = await browser.receive_bytes()

                    # Gate-aware packets contain an odd
                    # number of bytes: header + PCM16.

                    if len(packet) % 2 == 1:

                        if (
                            len(packet) <= 5
                            or packet[:4] != b"GLD1"
                            or packet[4] not in (0, 1)
                        ):

                            raise ValueError(
                                "INVALID_AUDIO_PACKET"
                            )

                        current_mode = "GLD1"
                        microphone_gated = bool(packet[4])
                        microphone_gate_known = True
                        audio = packet[5:]

                        if microphone_gated:

                            # Gated payload must be silent.

                            if any(audio):

                                raise ValueError(
                                    "INVALID_GATED_PAYLOAD"
                                )

                    else:

                        # Legacy PCM compatibility.

                        if not packet:

                            raise ValueError(
                                "EMPTY_AUDIO_PACKET"
                            )

                        current_mode = "LEGACY_PCM"
                        microphone_gated = False
                        microphone_gate_known = False
                        audio = packet

                    # Do not mix protocols within a session.

                    if protocol_mode is None:

                        protocol_mode = current_mode

                        print(
                            "[AUDIO PROTOCOL]",
                            protocol_mode,
                            flush=True
                        )

                    elif protocol_mode != current_mode:

                        raise ValueError(
                            "AUDIO_PROTOCOL_CHANGED"
                        )

                    # Log only microphone state transitions.

                    if (
                        microphone_gate_known
                        and previous_gate != microphone_gated
                    ):

                        print(
                            "[MIC GATE]",
                            json.dumps({
                                "time": round(
                                    time.monotonic(), 3
                                ),
                                "gated": microphone_gated,
                                "state": (
                                    "MUTED"
                                    if microphone_gated
                                    else "OPEN"
                                )
                            }),
                            flush=True
                        )

                        previous_gate = microphone_gated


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

                    # Record only after local send succeeds.

                    packet_start_sample = None

                    if audio_ledger is not None:

                        try:

                            packet_start_sample = (
                                audio_ledger.append(audio)
                            )

                        except Exception as e:

                            print(
                                "[AUDIO LEDGER ERROR]",
                                type(e).__name__,
                                flush=True
                            )

                            audio_ledger = None

                    if endpoint_detector is not None:

                        try:

                            events = endpoint_detector.feed(
                                audio,
                                gated=microphone_gated
                            )

                            for event in events:

                                pcm = event.get("pcm")

                                evidence = {
                                    "capture_id": uuid.uuid4().hex,
                                    "time": round(time.monotonic(), 3),
                                    "status": event["status"],
                                    "reason": event["reason"],
                                    "duration_seconds": event.get(
                                        "duration_seconds"
                                    ),
                                    "trailing_silence_ms": event.get(
                                        "trailing_silence_ms"
                                    ),
                                    "audio_sha256": (
                                        hashlib.sha256(pcm).hexdigest()
                                        if pcm else None
                                    ),
                                    "audio_bytes": (
                                        len(pcm) if pcm else 0
                                    ),
                                    "microphone_gate_known":
                                        microphone_gate_known,
                                    "microphone_gated":
                                        microphone_gated,
                                    "utterance_binding_verified": False,
                                    "ground_truth_verified": False,
                                    "live_decision_modified": False
                                }

                                evidence[
                                    "provenance_stream_id"
                                ] = provenance_stream_id

                                alignment = {
                                    "status": "NOT_VERIFIED",
                                    "local_pcm_match_verified": False,
                                    "remote_asr_binding_verified": False
                                }

                                if (
                                    audio_ledger is not None
                                    and packet_start_sample is not None
                                    and pcm
                                    and event["status"]
                                        == "ENDPOINT_CANDIDATE"
                                    and microphone_gate_known
                                    and not microphone_gated
                                ):

                                    alignment = audio_ledger.locate(
                                        pcm,
                                        packet_start_sample
                                    )

                                evidence[
                                    "audio_provenance"
                                ] = alignment

                                print(
                                    "[LOCAL ENDPOINT]",
                                    json.dumps(
                                        evidence,
                                        ensure_ascii=False
                                    ),
                                    flush=True
                                )

                                if (
                                    endpoint_asr_enabled
                                    and event["status"]
                                        == "ENDPOINT_CANDIDATE"
                                    and pcm
                                    and microphone_gate_known
                                    and not microphone_gated
                                ):

                                    if not audit_tasks:

                                        task = asyncio.create_task(
                                            endpoint_asr(
                                                pcm,
                                                evidence
                                            )
                                        )

                                        audit_tasks.add(task)

                                        task.add_done_callback(
                                            audit_tasks.discard
                                        )

                                        print(
                                            "[ENDPOINT ASR SCHEDULED]",
                                            evidence["capture_id"],
                                            flush=True
                                        )

                                    else:

                                        print(
                                            "[ENDPOINT ASR SKIPPED]",
                                            json.dumps({
                                                "capture_id":
                                                    evidence["capture_id"],
                                                "reason": "ASR_BUSY"
                                            }),
                                            flush=True
                                        )

                        except Exception as e:

                            print(
                                "[ENDPOINT SHADOW ERROR]",
                                type(e).__name__,
                                flush=True
                            )

                            endpoint_detector = None


            async def receive_audio():

                # TURN_SYNC_V2
                tool_pending = False
                tool_pcm = None


                async for message in gemini:

                    data = json.loads(message)

                    # LIVE_EVENT_TRACE_V1

                    if pedagogy.debug:

                        import time

                        sc = data.get("serverContent", {})

                        trace = {
                            "time": round(time.monotonic(), 3),
                            "keys": list(data.keys()),
                            "content_keys": list(sc.keys())
                        }

                        for key in (
                            "inputTranscription",
                            "outputTranscription",
                            "turnComplete",
                            "generationComplete",
                            "interrupted",
                            "waitingForInput",
                            "turnCompleteReason"
                        ):
                            if key in sc:
                                trace[key] = sc[key]

                        calls = data.get(
                            "toolCall", {}
                        ).get("functionCalls", [])

                        if calls:
                            trace["calls"] = [
                                {
                                    "name": c.get("name"),
                                    "args": c.get("args")
                                }
                                for c in calls
                            ]

                        if "toolCallCancellation" in data:
                            trace["tool_cancelled"] = True

                        if len(trace) > 3:
                            print(
                                "[LIVE TRACE]",
                                json.dumps(
                                    trace,
                                    ensure_ascii=False
                                ),
                                flush=True
                            )



                    sc = data.get("serverContent", {})

                    tool_calls = data.get(
                        "toolCall", {}
                    ).get("functionCalls", [])

                    if (
                        tool_pending
                        and tool_pcm is not None
                        and sc.get(
                            "inputTranscription", {}
                        ).get("text")
                    ):
                        print(
                            "[TURN SYNC] Incomplete turn discarded",
                            flush=True
                        )

                        pedagogy.observe({
                            "serverContent": {
                                "interrupted": True,
                                "turnComplete": True
                            }
                        })

                        tool_pending = False
                        tool_pcm = None

                    if tool_calls:
                        tool_pending = True

                    if sc.get(
                        "outputTranscription", {}
                    ).get("text"):
                        tool_pending = False

                    if sc.get("interrupted"):
                        tool_pending = False

                    defer_turn = (
                        tool_pending
                        and sc.get("turnComplete")
                    )

                    if defer_turn:

                        if tool_pcm is None:
                            tool_pcm = bytes(pcm_buffer)
                            pcm_buffer.clear()

                        print(
                            "[TURN SYNC] Early boundary deferred",
                            flush=True
                        )

                        event = None

                    else:
                        event = pedagogy.observe(data)


                    content = data.get(
                        "serverContent", {}
                    )

                    if (
                        content.get("turnComplete")
                        and not defer_turn
                    ):

                        pcm = (
                            tool_pcm
                            if tool_pcm is not None
                            else bytes(pcm_buffer)
                        )

                        tool_pcm = None
                        tool_pending = False
                        pcm_buffer.clear()

                        if event and pcm:

                            if not audit_tasks:

                                task = asyncio.create_task(
                                    audit_asr(pcm, event)
                                )

                                audit_tasks.add(task)
                                task.add_done_callback(
                                    audit_tasks.discard
                                )

                            else:
                                print("[ASR BUSY] Audit skipped",
                                      flush=True)

                    calls = data.get(
                        "toolCall", {}
                    ).get("functionCalls", [])

                    if calls:

                        responses = []

                        for call in calls:

                            try:
                                if RAG_RESEARCH_CONTEXT and call.get("name") == "retrieve_knowledge":
                                    result = await asyncio.to_thread(pedagogy.execute, call)
                                else:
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


