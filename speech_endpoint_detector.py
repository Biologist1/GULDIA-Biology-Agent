import math
import struct

from collections import deque


class SpeechEndpointDetector:

    SAMPLE_RATE = 16000
    FRAME_MS = 20
    FRAME_SAMPLES = 320
    FRAME_BYTES = 640

    def __init__(
        self,
        rms_threshold=500,
        onset_frames=3,
        silence_frames=35,
        pre_roll_frames=10,
        max_frames=1000
    ):

        self.rms_threshold = rms_threshold
        self.onset_frames = onset_frames
        self.silence_frames = silence_frames
        self.pre_roll_frames = pre_roll_frames
        self.max_frames = max_frames

        self.reset()

    def reset(self):

        self.pending = bytearray()

        self.pre_roll = deque(
            maxlen=self.pre_roll_frames
        )

        self.active = None
        self.voice_run = 0
        self.silence_run = 0
        self.suppress_until_silence = False

    def rms(self, frame):

        samples = struct.unpack(
            "<320h", frame
        )

        return math.sqrt(
            sum(x * x for x in samples)
            / len(samples)
        )

    def feed(self, pcm, gated=False):

        events = []

        # Mikrofon kapaliysa mevcut aday sesi iptal et.

        if gated:

            if self.active is not None:

                events.append({
                    "status": "REJECT",
                    "reason": "MICROPHONE_GATED"
                })

            self.reset()

            return events

        self.pending.extend(pcm)

        while len(self.pending) >= self.FRAME_BYTES:

            frame = bytes(
                self.pending[:self.FRAME_BYTES]
            )

            del self.pending[:self.FRAME_BYTES]

            voiced = (
                self.rms(frame)
                >= self.rms_threshold
            )

            # Azami sureyi asan sesi parcalayarak
            # yeni bir cevap gibi kabul etme.

            if self.suppress_until_silence:

                self.silence_run = (
                    0 if voiced
                    else self.silence_run + 1
                )

                if self.silence_run >= self.silence_frames:

                    self.suppress_until_silence = False
                    self.silence_run = 0
                    self.pre_roll.clear()

                continue

            # Konusma baslangicini ara.

            if self.active is None:

                self.pre_roll.append(frame)

                self.voice_run = (
                    self.voice_run + 1
                    if voiced else 0
                )

                if self.voice_run >= self.onset_frames:

                    self.active = list(self.pre_roll)
                    self.pre_roll.clear()
                    self.silence_run = 0
                    self.voice_run = 0

                continue

            # Aktif konusmayi biriktir.

            self.active.append(frame)

            self.silence_run = (
                0 if voiced
                else self.silence_run + 1
            )

            # Konusma bitisi adayi

            if self.silence_run >= self.silence_frames:

                audio = b"".join(self.active)

                events.append({
                    "status": "ENDPOINT_CANDIDATE",
                    "reason": "SILENCE_THRESHOLD_REACHED",
                    "pcm": audio,
                    "duration_seconds":
                        len(audio) / 32000,
                    "trailing_silence_ms":
                        self.silence_run * self.FRAME_MS,
                    "endpoint_detected": True,
                    "transcript_verified": False,
                    "ground_truth_verified": False
                })

                self.active = None
                self.voice_run = 0
                self.silence_run = 0
                self.pre_roll.clear()

            elif len(self.active) >= self.max_frames:

                events.append({
                    "status": "REJECT",
                    "reason": "MAX_UTTERANCE_DURATION"
                })

                self.active = None
                self.voice_run = 0
                self.silence_run = 0
                self.pre_roll.clear()

                self.suppress_until_silence = True

        return events


if __name__ == "__main__":

    d = SpeechEndpointDetector()

    passed = 0

    # Sentetik PCM verileri

    silence = b"\x00" * 640

    voice = struct.pack(
        "<320h", *([1500, -1500] * 160)
    )

    def check(name, condition):

        global passed

        print(name, "PASS" if condition else "FAIL")

        passed += int(condition)

    # TEST 1: Sessizlik konusma sayilmaz.

    r = d.feed(silence * 100)

    check(
        "SILENCE REJECTED",
        not r and d.active is None
    )

    # TEST 2: Tek cercevelik gurultu.

    d.reset()

    r = d.feed(
        voice + silence * 40
    )

    check(
        "SHORT NOISE IGNORED",
        not r and d.active is None
    )

    # TEST 3: Kisa konusma.

    d.reset()

    r = d.feed(
        silence * 10
        + voice * 8
        + silence * 35
    )

    check(
        "SHORT UTTERANCE DETECTED",
        len(r) == 1
        and r[0]["status"] == "ENDPOINT_CANDIDATE"
        and r[0]["trailing_silence_ms"] == 700
    )

    # TEST 4: Konusma icindeki kisa duraklama.

    d.reset()

    r = d.feed(
        voice * 10
        + silence * 20
        + voice * 10
    )

    check(
        "INTERNAL PAUSE PRESERVED",
        not r and d.active is not None
    )

    # TEST 5: Parcalanmis PCM paketleri.

    d.reset()

    stream = voice * 8 + silence * 35

    r = []

    for i in range(0, len(stream), 313):

        r.extend(
            d.feed(stream[i:i + 313])
        )

    check(
        "ARBITRARY PCM CHUNKS",
        len(r) == 1
        and r[0]["status"] == "ENDPOINT_CANDIDATE"
    )

    # TEST 6: Mikrofon kapatma korumasi.

    d.reset()

    d.feed(voice * 10)

    r = d.feed(
        silence,
        gated=True
    )

    check(
        "MICROPHONE GATE PROTECTION",
        len(r) == 1
        and r[0]["reason"] == "MICROPHONE_GATED"
        and d.active is None
    )

    # TEST 7: Iki ayri konusma.

    d.reset()

    r = d.feed(
        voice * 8
        + silence * 35
        + voice * 8
        + silence * 35
    )

    check(
        "MULTIPLE UTTERANCES",
        len(r) == 2
        and all(
            x["status"] == "ENDPOINT_CANDIDATE"
            for x in r
        )
    )

    # TEST 8: Uzun konusma siniri.

    small = SpeechEndpointDetector(
        max_frames=10
    )

    r = small.feed(voice * 30)

    check(
        "MAX DURATION PROTECTION",
        len(r) == 1
        and r[0]["reason"] == "MAX_UTTERANCE_DURATION"
        and small.suppress_until_silence
    )

    print(f"\nPASSED: {passed}/8")

    assert passed == 8

    print("SPEECH ENDPOINT DETECTOR: HAZIR")
