import hashlib
import uuid

from copy import deepcopy


class UtteranceEvidenceRegistry:

    SOURCES = {"gemini", "whisper"}

    def __init__(self, session_id=None):

        self.session_id = (
            session_id or uuid.uuid4().hex
        )

        self.counter = 0
        self.records = {}
        self.captures = {}

    def register(
        self,
        endpoint,
        question_id,
        delivery_id,
        capture_id
    ):

        if (
            endpoint.get("status")
                != "ENDPOINT_CANDIDATE"
            or endpoint.get("endpoint_detected")
                is not True
        ):

            raise ValueError("INVALID_ENDPOINT")

        if type(question_id) is not int or question_id < 1:

            raise ValueError("INVALID_QUESTION_ID")

        if not isinstance(delivery_id, str) or not delivery_id.strip():

            raise ValueError("INVALID_DELIVERY_ID")

        if not isinstance(capture_id, str) or not capture_id.strip():

            raise ValueError("INVALID_CAPTURE_ID")

        pcm = endpoint.get("pcm")

        if (
            not isinstance(pcm, bytes)
            or not pcm
            or len(pcm) % 2
        ):

            raise ValueError("INVALID_PCM")

        digest = hashlib.sha256(pcm).hexdigest()

        # Ayni yakalama olayi yeniden kaydedilmesin.

        if capture_id in self.captures:

            uid = self.captures[capture_id]
            previous = self.records[uid]

            if (
                previous["audio_sha256"] != digest
                or previous["question_id"] != question_id
                or previous["delivery_id"] != delivery_id
            ):

                raise ValueError("CAPTURE_CONFLICT")

            return deepcopy(previous)

        self.counter += 1

        uid = f"{self.session_id}:{self.counter}"

        record = {
            "session_id": self.session_id,
            "utterance_id": uid,
            "capture_id": capture_id,
            "question_id": question_id,
            "delivery_id": delivery_id,
            "audio_sha256": digest,
            "audio_bytes": len(pcm),
            "duration_seconds": len(pcm) / 32000,
            "endpoint_detected": True,
            "transcripts": {},
            "assessment_status": "PENDING",
            "ground_truth_verified": False
        }

        self.records[uid] = record
        self.captures[capture_id] = uid

        return deepcopy(record)

    def get(self, utterance_id):

        return deepcopy(
            self.records[utterance_id]
        )

    def bind_asr(
        self,
        utterance_id,
        audio_sha256,
        source,
        transcript
    ):

        r = self.records[utterance_id]

        if r["assessment_status"] != "PENDING":

            raise ValueError("EVIDENCE_LOCKED")

        if source not in self.SOURCES:

            raise ValueError("INVALID_ASR_SOURCE")

        if audio_sha256 != r["audio_sha256"]:

            raise ValueError("AUDIO_DIGEST_MISMATCH")

        if (
            not isinstance(transcript, str)
            or not transcript.strip()
        ):

            raise ValueError("EMPTY_TRANSCRIPT")

        transcript = transcript.strip()

        previous = r["transcripts"].get(source)

        if previous is not None:

            if previous != transcript:

                raise ValueError("ASR_EVIDENCE_CONFLICT")

            return self.get(utterance_id)

        r["transcripts"][source] = transcript

        return self.get(utterance_id)

    def reserve(
        self,
        utterance_id,
        question_id,
        delivery_id
    ):

        r = self.records[utterance_id]

        if r["assessment_status"] != "PENDING":

            raise ValueError("ASSESSMENT_ALREADY_RESERVED")

        if (
            r["question_id"] != question_id
            or r["delivery_id"] != delivery_id
        ):

            raise ValueError("QUESTION_CONTEXT_MISMATCH")

        if set(r["transcripts"]) != self.SOURCES:

            raise ValueError("ASR_EVIDENCE_INCOMPLETE")

        # Rezervasyon akademik onay degildir.

        r["assessment_status"] = "RESERVED"

        return self.get(utterance_id)

    def finalize(
        self,
        utterance_id,
        committed
    ):

        r = self.records[utterance_id]

        if r["assessment_status"] != "RESERVED":

            raise ValueError("NO_ACTIVE_RESERVATION")

        if type(committed) is not bool:

            raise ValueError("INVALID_COMMIT_STATUS")

        r["assessment_status"] = (
            "CONSUMED" if committed
            else "DISCARDED"
        )

        return self.get(utterance_id)


if __name__ == "__main__":

    registry = UtteranceEvidenceRegistry(
        "test_session"
    )

    passed = 0

    endpoint = {
        "status": "ENDPOINT_CANDIDATE",
        "endpoint_detected": True,
        "pcm": b"\x01\x00" * 1600
    }

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    def rejects(fn, reason):

        try:

            fn()

        except ValueError as e:

            return str(e) == reason

        return False

    def register(capture):

        return registry.register(
            endpoint,
            3,
            "prompt_003",
            capture
        )

    # TEST 1: Benzersiz kimlik

    a = register("capture_1")
    b = register("capture_2")

    uid = a["utterance_id"]
    digest = a["audio_sha256"]

    check(
        "UNIQUE UTTERANCE ID",
        uid != b["utterance_id"]
    )

    # TEST 2: SHA-256

    check(
        "AUDIO FINGERPRINT",
        digest == hashlib.sha256(
            endpoint["pcm"]
        ).hexdigest()
    )

    # TEST 3: Tekrar kayit

    duplicate = register("capture_1")

    check(
        "DUPLICATE CAPTURE PROTECTION",
        duplicate["utterance_id"] == uid
        and len(registry.records) == 2
    )

    # TEST 4: Gecersiz endpoint

    check(
        "INVALID ENDPOINT PROTECTION",
        rejects(
            lambda: registry.register(
                {"status": "REJECT"},
                3,
                "prompt_003",
                "capture_bad"
            ),
            "INVALID_ENDPOINT"
        )
    )

    # TEST 5: Gemini transkripsiyonu

    registry.bind_asr(
        uid, digest, "gemini",
        "Protein sentezler."
    )

    check(
        "GEMINI EVIDENCE BOUND",
        registry.get(uid)["transcripts"]["gemini"]
            == "Protein sentezler."
    )

    # TEST 6: Eksik ASR kaniti

    check(
        "INCOMPLETE EVIDENCE PROTECTION",
        rejects(
            lambda: registry.reserve(
                uid, 3, "prompt_003"
            ),
            "ASR_EVIDENCE_INCOMPLETE"
        )
    )

    # TEST 7: Yanlis ses parmak izi

    check(
        "AUDIO MISMATCH PROTECTION",
        rejects(
            lambda: registry.bind_asr(
                uid, "wrong_digest",
                "whisper", "Protein sentezler."
            ),
            "AUDIO_DIGEST_MISMATCH"
        )
    )

    registry.bind_asr(
        uid, digest, "whisper",
        "Protein sentezler."
    )

    # TEST 8: ASR kanitinin degistirilmesi

    check(
        "ASR EVIDENCE IMMUTABILITY",
        rejects(
            lambda: registry.bind_asr(
                uid, digest, "whisper",
                "ATP sentezler."
            ),
            "ASR_EVIDENCE_CONFLICT"
        )
    )

    # TEST 9: Yanlis soru baglami

    check(
        "QUESTION CONTEXT PROTECTION",
        rejects(
            lambda: registry.reserve(
                uid, 4, "prompt_004"
            ),
            "QUESTION_CONTEXT_MISMATCH"
        )
    )

    # TEST 10: Ayni soru ID, farkli iletim

    check(
        "STALE DELIVERY PROTECTION",
        rejects(
            lambda: registry.reserve(
                uid, 3, "prompt_new"
            ),
            "QUESTION_CONTEXT_MISMATCH"
        )
    )

    # TEST 11: Degerlendirme rezervasyonu

    r = registry.reserve(
        uid, 3, "prompt_003"
    )

    check(
        "ASSESSMENT RESERVATION",
        r["assessment_status"] == "RESERVED"
        and not r["ground_truth_verified"]
    )

    # TEST 12: Cift degerlendirme

    check(
        "DUPLICATE ASSESSMENT PROTECTION",
        rejects(
            lambda: registry.reserve(
                uid, 3, "prompt_003"
            ),
            "ASSESSMENT_ALREADY_RESERVED"
        )
    )

    # TEST 13: Commit

    r = registry.finalize(uid, True)

    check(
        "EVIDENCE CONSUMED",
        r["assessment_status"] == "CONSUMED"
    )

    # TEST 14: Kullanilmis kanit korumasi

    check(
        "CONSUMED EVIDENCE PROTECTION",
        rejects(
            lambda: registry.reserve(
                uid, 3, "prompt_003"
            ),
            "ASSESSMENT_ALREADY_RESERVED"
        )
    )

    # TEST 15: Rollback

    uid2 = b["utterance_id"]

    for source in ("gemini", "whisper"):

        registry.bind_asr(
            uid2,
            b["audio_sha256"],
            source,
            "Protein sentezler."
        )

    registry.reserve(
        uid2, 3, "prompt_003"
    )

    r = registry.finalize(uid2, False)

    check(
        "ROLLBACK EVIDENCE DISCARDED",
        r["assessment_status"] == "DISCARDED"
        and rejects(
            lambda: registry.reserve(
                uid2, 3, "prompt_003"
            ),
            "ASSESSMENT_ALREADY_RESERVED"
        )
    )

    print(f"\nPASSED: {passed}/15")

    assert passed == 15

    print("UTTERANCE EVIDENCE REGISTRY: HAZIR")
