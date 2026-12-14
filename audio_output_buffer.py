import json
from copy import deepcopy


class AudioOutputBuffer:

    def __init__(
        self,
        max_bytes=8 * 1024 * 1024,
        max_frames=2048
    ):

        self.max_bytes = max_bytes
        self.max_frames = max_frames

        self.reset()

    def reset(self):

        self.frames = []
        self.text_parts = []
        self.buffer_bytes = 0
        self.audio_chunks = 0
        self.failure = None

    def discard(self, reason):

        self.reset()
        self.failure = reason

        return {
            "status": "DISCARDED",
            "reason": reason
        }

    def stage(self, data):

        if self.failure:

            return {
                "status": "BLOCKED",
                "reason": self.failure
            }

        content = data.get("serverContent", {})

        if content.get("interrupted"):

            return self.discard(
                "OUTPUT_INTERRUPTED"
            )

        # Yalnizca model ciktilarini tamponla.
        # Input transcription ve turnComplete
        # ayri mekanizmalar tarafindan yonetilecek.

        selected = {
            key: deepcopy(content[key])
            for key in (
                "modelTurn",
                "outputTranscription",
                "generationComplete"
            )
            if key in content
        }

        if not selected:

            return {"status": "IGNORED"}

        parts = selected.get(
            "modelTurn", {}
        ).get("parts", [])

        audio_count = sum(
            1 for part in parts
            if part.get(
                "inlineData", {}
            ).get(
                "mimeType", ""
            ).startswith("audio/")
            and part.get(
                "inlineData", {}
            ).get("data")
        )

        text = selected.get(
            "outputTranscription", {}
        ).get("text", "")

        # Arac cagrilarindan sonra gelen erken
        # generationComplete olaylarini alma.

        if not self.frames and not audio_count and not text:

            return {"status": "IGNORED"}

        frame = {
            "serverContent": selected
        }

        frame_size = len(
            json.dumps(
                frame,
                ensure_ascii=False
            ).encode("utf-8")
        )

        if (
            self.buffer_bytes + frame_size
            > self.max_bytes
            or len(self.frames) >= self.max_frames
        ):

            return self.discard(
                "BUFFER_LIMIT_EXCEEDED"
            )

        self.frames.append(frame)
        self.buffer_bytes += frame_size
        self.audio_chunks += audio_count

        if text:
            self.text_parts.append(text)

        return {
            "status": "STAGED",
            "frames": len(self.frames),
            "audio_chunks": self.audio_chunks
        }

    def snapshot(self):

        return {
            "output_text":
                "".join(self.text_parts).strip(),
            "audio_chunks": self.audio_chunks,
            "buffer_bytes": self.buffer_bytes,
            "frame_count": len(self.frames),
            "failure": self.failure
        }

    def finalize(
        self,
        transaction_decision,
        boundary_confirmed=False
    ):

        snapshot = self.snapshot()

        if self.failure:

            reason = self.failure

        elif transaction_decision != "COMMIT":

            reason = "TRANSACTION_NOT_APPROVED"

        elif not boundary_confirmed:

            reason = "UNCONFIRMED_BOUNDARY"

        elif not self.audio_chunks:

            reason = "NO_AUDIO"

        elif not snapshot["output_text"]:

            reason = "NO_TRANSCRIPT"

        else:

            frames = self.frames

            self.reset()

            return {
                "status": "RELEASE",
                "reason": "OUTPUT_APPROVED",
                "frames": frames,
                "snapshot": snapshot
            }

        self.reset()

        return {
            "status": "DISCARD",
            "reason": reason,
            "frames": [],
            "snapshot": snapshot
        }


if __name__ == "__main__":

    b = AudioOutputBuffer()

    passed = 0

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    audio = {
        "serverContent": {
            "modelTurn": {
                "parts": [{
                    "inlineData": {
                        "mimeType": "audio/pcm;rate=24000",
                        "data": "AAAAAA=="
                    }
                }]
            }
        }
    }

    transcript = {
        "serverContent": {
            "outputTranscription": {
                "text": "Ribozomun görevi nedir?"
            }
        }
    }

    complete = {
        "serverContent": {
            "generationComplete": True
        }
    }

    def prepare():

        b.reset()
        b.stage(audio)
        b.stage(transcript)
        b.stage(complete)

    # TEST 1

    r = b.stage(complete)

    check(
        "EARLY COMPLETION IGNORED",
        r["status"] == "IGNORED"
        and not b.frames
    )

    # TEST 2

    prepare()

    check(
        "AUDIO AND TRANSCRIPT BUFFERING",
        b.audio_chunks == 1
        and len(b.frames) == 3
        and b.snapshot()["output_text"]
            == "Ribozomun görevi nedir?"
    )

    # TEST 3

    r = b.finalize("COMMIT", True)

    check(
        "APPROVED AUDIO RELEASE",
        r["status"] == "RELEASE"
        and len(r["frames"]) == 3
        and not b.frames
    )

    # TEST 4

    prepare()

    r = b.finalize("ROLLBACK", True)

    check(
        "REJECTED AUDIO DISCARDED",
        r["status"] == "DISCARD"
        and not r["frames"]
    )

    # TEST 5

    prepare()

    r = b.finalize("COMMIT", False)

    check(
        "UNCONFIRMED BOUNDARY PROTECTION",
        r["reason"] == "UNCONFIRMED_BOUNDARY"
        and not r["frames"]
    )

    # TEST 6

    prepare()

    b.stage({
        "serverContent": {
            "interrupted": True
        }
    })

    r = b.finalize("COMMIT", True)

    check(
        "INTERRUPTION PROTECTION",
        r["reason"] == "OUTPUT_INTERRUPTED"
        and not r["frames"]
    )

    # TEST 7

    b.stage(audio)

    r = b.finalize("COMMIT", True)

    check(
        "MISSING TRANSCRIPT PROTECTION",
        r["reason"] == "NO_TRANSCRIPT"
    )

    # TEST 8

    b.stage(transcript)

    r = b.finalize("COMMIT", True)

    check(
        "MISSING AUDIO PROTECTION",
        r["reason"] == "NO_AUDIO"
    )

    # TEST 9

    small = AudioOutputBuffer(max_bytes=10)

    small.stage(audio)

    r = small.finalize("COMMIT", True)

    check(
        "MEMORY LIMIT PROTECTION",
        r["reason"] == "BUFFER_LIMIT_EXCEEDED"
        and not r["frames"]
    )

    # TEST 10

    r = b.stage({
        "serverContent": {
            "inputTranscription": {
                "text": "Protein sentezi."
            }
        }
    })

    check(
        "INPUT OUTPUT ISOLATION",
        r["status"] == "IGNORED"
        and not b.frames
    )

    print(f"\nPASSED: {passed}/10")

    assert passed == 10

    print("AUDIO OUTPUT BUFFER: HAZIR")
