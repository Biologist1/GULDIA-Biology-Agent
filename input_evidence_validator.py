from utterance_evidence import UtteranceEvidenceRegistry
from asr_fusion_engine import fuse_transcripts


class InputEvidenceValidator:

    def __init__(
        self,
        registry,
        fusion_engine=fuse_transcripts
    ):

        self.registry = registry
        self.fusion_engine = fusion_engine

    def validate(
        self,
        utterance_id,
        question_id,
        delivery_id,
        boundary_confirmed=False
    ):

        result = {
            "utterance_id": utterance_id,
            "question_id": question_id,
            "delivery_id": delivery_id,
            "status": None,
            "reason": None,
            "selected_transcript": None,
            "fusion_decision": None,
            "eligible_for_assessment": False,
            "scientifically_verified": False,
            "ground_truth_verified": False,
            "provisional": True
        }

        def finish(status, reason):

            result["status"] = status
            result["reason"] = reason

            return result

        # 1. Kayit kontrolu

        try:

            record = self.registry.get(
                utterance_id
            )

        except KeyError:

            return finish(
                "REJECT",
                "UNKNOWN_UTTERANCE"
            )

        # 2. Tekrar degerlendirme kontrolu

        if record["assessment_status"] != "PENDING":

            return finish(
                "REJECT",
                "EVIDENCE_ALREADY_USED"
            )

        # 3. Soru baglami kontrolu

        if (
            type(question_id) is not int
            or record["question_id"] != question_id
            or record["delivery_id"] != delivery_id
        ):

            return finish(
                "REJECT",
                "QUESTION_CONTEXT_MISMATCH"
            )

        # 4. Konusma bitisi kontrolu

        if record["endpoint_detected"] is not True:

            return finish(
                "REJECT",
                "ENDPOINT_NOT_DETECTED"
            )

        if boundary_confirmed is not True:

            return finish(
                "REJECT",
                "BOUNDARY_NOT_CONFIRMED"
            )

        # 5. ASR kanitlarinin eksiksizligi

        transcripts = record["transcripts"]

        if set(transcripts) != {
            "gemini", "whisper"
        }:

            return finish(
                "CLARIFY",
                "INCOMPLETE_ASR_EVIDENCE"
            )

        # 6. Dual-ASR Fusion

        try:

            fusion = self.fusion_engine(
                transcripts["gemini"],
                transcripts["whisper"]
            )

        except Exception:

            return finish(
                "REJECT",
                "FUSION_ENGINE_ERROR"
            )

        result["fusion_decision"] = fusion["decision"]

        # 7. Belirsizlik kontrolu

        if fusion.get("requires_clarification"):

            return finish(
                "CLARIFY",
                fusion["decision"]
            )

        # 8. Ortak transkripsiyon kontrolu

        if fusion["decision"] != "EXACT_AGREEMENT":

            return finish(
                "CLARIFY",
                fusion["decision"]
            )

        selected = fusion.get(
            "selected_transcript"
        )

        if (
            not isinstance(selected, str)
            or not selected.strip()
            or selected != transcripts["gemini"]
        ):

            return finish(
                "REJECT",
                "INVALID_SELECTED_TRANSCRIPT"
            )

        # 9. Iki ASR motorunun da ayni belirsiz
        # ifadeyi uretmesi yeterli kanit degildir.

        from dual_asr_fusion import normalize_transcript

        uncertain = {
            "bilmiyorum",
            "emin değilim",
            "belki",
            "hatırlamıyorum",
            "anlamadım"
        }

        if normalize_transcript(selected) in {
            normalize_transcript(x)
            for x in uncertain
        }:

            return finish(
                "CLARIFY",
                "STUDENT_UNCERTAINTY"
            )

        # 10. Degerlendirme icin rezervasyon

        try:

            self.registry.reserve(
                utterance_id,
                question_id,
                delivery_id
            )

        except ValueError:

            return finish(
                "REJECT",
                "RESERVATION_FAILED"
            )

        result["selected_transcript"] = selected
        result["eligible_for_assessment"] = True

        return finish(
            "ELIGIBLE",
            "INPUT_EVIDENCE_ACCEPTED"
        )


if __name__ == "__main__":

    registry = UtteranceEvidenceRegistry(
        "validator_test"
    )

    validator = InputEvidenceValidator(
        registry
    )

    passed = 0
    total = 0
    counter = 0

    def check(name, condition):

        global passed, total

        total += 1
        passed += int(condition)

        print(
            name,
            "PASS" if condition else "FAIL"
        )

    def prepare(gemini=None, whisper=None):

        global counter

        counter += 1

        record = registry.register(
            {
                "status": "ENDPOINT_CANDIDATE",
                "endpoint_detected": True,
                "pcm": b"\x01\x00" * 1600
            },
            3,
            "prompt_003",
            f"capture_{counter}"
        )

        uid = record["utterance_id"]
        digest = record["audio_sha256"]

        for source, text in (
            ("gemini", gemini),
            ("whisper", whisper)
        ):

            if text is not None:

                registry.bind_asr(
                    uid, digest, source, text
                )

        return uid

    def validate(uid, boundary=True):

        return validator.validate(
            uid, 3, "prompt_003", boundary
        )

    # TEST 1: Ortak transkripsiyon

    uid = prepare(
        "Ribozom protein sentezler.",
        "Ribozom protein sentezler."
    )

    r = validate(uid)

    check(
        "EXACT AGREEMENT ELIGIBLE",
        r["status"] == "ELIGIBLE"
        and r["eligible_for_assessment"]
        and not r["ground_truth_verified"]
    )

    # TEST 2: Rezervasyon

    check(
        "EVIDENCE RESERVED",
        registry.get(uid)["assessment_status"]
            == "RESERVED"
    )

    # TEST 3: Tekrar degerlendirme

    r = validate(uid)

    check(
        "DUPLICATE ASSESSMENT BLOCKED",
        r["reason"] == "EVIDENCE_ALREADY_USED"
    )

    # TEST 4: Bilinmeyen cevap kimligi

    r = validate("nonexistent")

    check(
        "UNKNOWN UTTERANCE REJECTED",
        r["reason"] == "UNKNOWN_UTTERANCE"
    )

    # TEST 5: Konusma siniri belirsiz

    uid = prepare("Mitokondri.", "Mitokondri.")

    r = validate(uid, False)

    check(
        "UNCONFIRMED BOUNDARY REJECTED",
        r["reason"] == "BOUNDARY_NOT_CONFIRMED"
    )

    # TEST 6: Yanlis soru baglami

    r = validator.validate(
        uid, 4, "prompt_004", True
    )

    check(
        "QUESTION CONTEXT MISMATCH",
        r["reason"] == "QUESTION_CONTEXT_MISMATCH"
    )

    # TEST 7: Tek ASR sonucu

    uid = prepare("Mitokondri.")

    r = validate(uid)

    check(
        "SINGLE ASR EVIDENCE REJECTED",
        r["reason"] == "INCOMPLETE_ASR_EVIDENCE"
    )

    # TEST 8: ASR uyusmazligi

    uid = prepare(
        "Dios",
        "Görüşürüz."
    )

    r = validate(uid)

    check(
        "ASR DISAGREEMENT CLARIFICATION",
        r["status"] == "CLARIFY"
        and not r["eligible_for_assessment"]
    )

    # TEST 9: Terminolojik alternatif

    uid = prepare(
        "ribosome",
        "Ribozom."
    )

    r = validate(uid)

    check(
        "LEXICAL CANDIDATE NOT ACCEPTED",
        r["status"] == "CLARIFY"
    )

    # TEST 10: Iki motorun ortak belirsizligi

    uid = prepare(
        "Bilmiyorum.",
        "Bilmiyorum."
    )

    r = validate(uid)

    check(
        "STUDENT UNCERTAINTY DETECTED",
        r["status"] == "CLARIFY"
    )

    # TEST 11: Reddedilen cevap rezerve edilmez

    check(
        "REJECTED EVIDENCE REMAINS PENDING",
        registry.get(uid)["assessment_status"]
            == "PENDING"
    )

    # TEST 12: Commit sonrasi tekrar kullanim

    uid = prepare(
        "Mitokondri.",
        "Mitokondri."
    )

    r = validate(uid)

    assert r["status"] == "ELIGIBLE"

    registry.finalize(uid, True)

    r = validate(uid)

    check(
        "CONSUMED EVIDENCE REJECTED",
        r["reason"] == "EVIDENCE_ALREADY_USED"
    )

    # TEST 13: Rollback sonrasi tekrar kullanim

    uid = prepare(
        "Ribozom.",
        "Ribozom."
    )

    r = validate(uid)

    assert r["status"] == "ELIGIBLE"

    registry.finalize(uid, False)

    r = validate(uid)

    check(
        "DISCARDED EVIDENCE REJECTED",
        r["reason"] == "EVIDENCE_ALREADY_USED"
    )

    print(f"\nPASSED: {passed}/{total}")

    assert passed == total

    print("INPUT EVIDENCE VALIDATOR: HAZIR")
