from controlled_response import ControlledResponse
from input_evidence_validator import InputEvidenceValidator
from utterance_evidence import UtteranceEvidenceRegistry
from pedagogical_lifecycle import ASSESSMENTS


class EvidenceGatedAssessment:

    def __init__(self, coordinator, registry):

        self.coordinator = coordinator
        self.registry = registry
        self.validator = InputEvidenceValidator(registry)

        self.active = False
        self.reserved = False
        self.assessed = False
        self.failure = None

    def begin(
        self,
        utterance_id,
        delivery_id,
        input_boundary_confirmed=False
    ):

        if self.active:
            raise RuntimeError("ASSESSMENT_ALREADY_ACTIVE")

        policy = self.coordinator.transaction.committed.policy

        if policy.state not in {
            "WAITING_ANSWER",
            "WAITING_REASONING"
        }:
            raise ValueError("NO_ASSESSABLE_QUESTION")

        self.coordinator.begin()

        self.active = True
        self.reserved = False
        self.assessed = False
        self.failure = None

        self.utterance_id = utterance_id
        self.question_id = policy.question_id
        self.delivery_id = delivery_id

        self.input_boundary_confirmed = (
            input_boundary_confirmed is True
        )

        self.selected_transcript = None

    def block(self, reason):

        if self.failure is None:
            self.failure = reason

        return {
            "status": "blocked",
            "reason": self.failure
        }

    def execute(self, call):

        if not self.active:
            raise RuntimeError("NO_ACTIVE_ASSESSMENT")

        if self.failure:
            return self.block(self.failure)

        name = call.get("name")
        args = call.get("args", {})

        if not isinstance(args, dict):
            return self.block("INVALID_ARGS")

        # Once ogrenci cevabini degerlendir.

        if not self.assessed and name != "assess_answer":

            return self.block(
                "ASSESSMENT_REQUIRED_FIRST"
            )

        if name == "assess_answer":

            if self.assessed:

                return self.block(
                    "DUPLICATE_ASSESSMENT"
                )

            if (
                type(args.get("question_id")) is not int
                or args["question_id"] != self.question_id
            ):

                return self.block(
                    "QUESTION_CONTEXT_MISMATCH"
                )

            assessment = args.get("assessment")

            if (
                not isinstance(assessment, str)
                or assessment not in ASSESSMENTS
            ):

                return self.block(
                    "INVALID_ASSESSMENT"
                )

            evidence = self.validator.validate(
                self.utterance_id,
                self.question_id,
                self.delivery_id,
                self.input_boundary_confirmed
            )

            if evidence["status"] != "ELIGIBLE":

                return self.block(
                    evidence["reason"]
                )

            self.reserved = True

            self.selected_transcript = (
                evidence["selected_transcript"]
            )

            result = self.coordinator.execute(call)

            if result.get("status") != "ok":

                return self.block(
                    result.get("action", "FSM_REJECTED")
                )

            self.assessed = True

            return {
                **result,
                "utterance_id": self.utterance_id,
                "input_evidence_accepted": True,
                "scientifically_verified": False
            }

        # Degerlendirmeden sonraki pedagojik islemler.

        if name not in {
            "start_reasoning",
            "end_question",
            "start_question"
        }:

            return self.block("INVALID_FOLLOWUP_TOOL")

        result = self.coordinator.execute(call)

        if result.get("status") != "ok":

            return self.block(
                result.get("action", "FSM_REJECTED")
            )

        return result

    def stage(self, data):

        if not self.active:
            raise RuntimeError("NO_ACTIVE_ASSESSMENT")

        return self.coordinator.stage(data)

    def abort(self, reason):

        transaction = self.coordinator.transaction

        transaction.staged = None
        transaction.tool_results = []

        self.coordinator.buffer.reset()

        if self.reserved:

            self.registry.finalize(
                self.utterance_id, False
            )

        self.active = False
        self.reserved = False

        return {
            "decision": "ROLLBACK",
            "audio_status": "DISCARD",
            "reason": reason,
            "frames": [],
            "committed_question_id":
                transaction.committed.policy.question_id,
            "committed_state":
                transaction.committed.policy.state
        }

    def finalize(
        self,
        semantic_verified=False,
        output_boundary_confirmed=False
    ):

        if not self.active:
            raise RuntimeError("NO_ACTIVE_ASSESSMENT")

        if self.failure:

            return self.abort(self.failure)

        if not self.assessed or not self.reserved:

            return self.abort(
                "ASSESSMENT_NOT_AUTHORIZED"
            )

        result = self.coordinator.finalize(
            semantic_verified=semantic_verified,
            boundary_confirmed=output_boundary_confirmed
        )

        self.registry.finalize(
            self.utterance_id,
            result["decision"] == "COMMIT"
        )

        self.active = False
        self.reserved = False

        return result


if __name__ == "__main__":

    passed = 0
    total = 0

    q = "Ribozomun görevi nedir?"

    reasoning = (
        "Ribozom protein sentezini nasıl gerçekleştirir?"
    )

    def check(name, condition):

        global passed, total

        total += 1
        passed += int(condition)

        print(name, "PASS" if condition else "FAIL")

    def stage_output(target, text):

        target.stage({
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
        })

        target.stage({
            "serverContent": {
                "outputTranscription": {
                    "text": text
                }
            }
        })

        target.stage({
            "serverContent": {
                "generationComplete": True
            }
        })

    def prepare(
        gemini="Protein sentezler.",
        whisper="Protein sentezler.",
        boundary=True,
        delivery="delivery_1"
    ):

        c = ControlledResponse()

        # Test icin daha once iletilmis ana soru.

        c.begin()

        c.execute({
            "name": "start_question",
            "args": {
                "question": q,
                "expected_answer":
                    "Ribozom protein sentezler."
            }
        })

        stage_output(c, q)

        assert c.finalize(True, True)["decision"] == "COMMIT"

        registry = UtteranceEvidenceRegistry()

        record = registry.register(
            {
                "status": "ENDPOINT_CANDIDATE",
                "endpoint_detected": True,
                "pcm": b"\x01\x00" * 1600
            },
            1,
            "delivery_1",
            "capture_1"
        )

        uid = record["utterance_id"]

        for source, text in (
            ("gemini", gemini),
            ("whisper", whisper)
        ):

            if text is not None:

                registry.bind_asr(
                    uid,
                    record["audio_sha256"],
                    source,
                    text
                )

        engine = EvidenceGatedAssessment(
            c, registry
        )

        engine.begin(
            uid, delivery, boundary
        )

        return c, registry, engine, uid

    def assess(engine):

        return engine.execute({
            "name": "assess_answer",
            "args": {
                "question_id": 1,
                "assessment": "correct"
            }
        })

    def register_reasoning(engine):

        return engine.execute({
            "name": "start_reasoning",
            "args": {
                "question_id": 1,
                "question": reasoning,
                "expected_answer":
                    "Ribozom mRNA bilgisine göre protein sentezler."
            }
        })

    # TEST 1: Gecerli kanitla gecici degerlendirme

    c, reg, e, uid = prepare()

    r = assess(e)

    check(
        "EVIDENCE GATED ASSESSMENT",
        r["status"] == "ok"
        and r["input_evidence_accepted"]
        and not r["scientifically_verified"]
        and reg.get(uid)["assessment_status"] == "RESERVED"
        and c.transaction.committed.policy.state
            == "WAITING_ANSWER"
    )

    # TEST 2: Gecerli gerekce ve cikti

    register_reasoning(e)

    stage_output(e, reasoning)

    r = e.finalize(True, True)

    check(
        "COORDINATED COMMIT",
        r["decision"] == "COMMIT"
        and r["audio_status"] == "RELEASE"
        and reg.get(uid)["assessment_status"] == "CONSUMED"
        and r["committed_question_id"] == 2
    )

    # TEST 3: ASR uyusmazligi

    c, reg, e, uid = prepare(
        "Dios", "Görüşürüz."
    )

    r = assess(e)

    final = e.finalize(True, True)

    check(
        "ASR DISAGREEMENT BLOCKED",
        r["status"] == "blocked"
        and final["decision"] == "ROLLBACK"
        and final["committed_state"] == "WAITING_ANSWER"
        and not final["frames"]
    )

    # TEST 4: Eksik ASR kaniti

    c, reg, e, uid = prepare(whisper=None)

    r = assess(e)

    check(
        "INCOMPLETE EVIDENCE BLOCKED",
        r["reason"] == "INCOMPLETE_ASR_EVIDENCE"
    )

    e.abort("TEST_END")

    # TEST 5: Belirsiz girdi siniri

    c, reg, e, uid = prepare(boundary=False)

    r = assess(e)

    check(
        "UNCONFIRMED INPUT BLOCKED",
        r["reason"] == "BOUNDARY_NOT_CONFIRMED"
    )

    e.abort("TEST_END")

    # TEST 6: Eski soru iletimi

    c, reg, e, uid = prepare(
        delivery="delivery_new"
    )

    r = assess(e)

    check(
        "STALE DELIVERY BLOCKED",
        r["reason"] == "QUESTION_CONTEXT_MISMATCH"
    )

    e.abort("TEST_END")

    # TEST 7: Ayni cevabin tekrar degerlendirilmesi

    c, reg, e, uid = prepare()

    assess(e)

    r = assess(e)

    final = e.finalize(True, True)

    check(
        "DUPLICATE ASSESSMENT ROLLBACK",
        r["reason"] == "DUPLICATE_ASSESSMENT"
        and final["decision"] == "ROLLBACK"
        and reg.get(uid)["assessment_status"] == "DISCARDED"
    )

    # TEST 8: Degerlendirmeyi atlama girisimi

    c, reg, e, uid = prepare()

    r = register_reasoning(e)

    check(
        "ASSESSMENT BYPASS BLOCKED",
        r["reason"] == "ASSESSMENT_REQUIRED_FIRST"
    )

    e.abort("TEST_END")

    # TEST 9: Semantik onay bulunmamasi

    c, reg, e, uid = prepare()

    assess(e)
    register_reasoning(e)

    stage_output(e, reasoning)

    r = e.finalize(False, True)

    check(
        "SEMANTIC FAILURE ROLLBACK",
        r["decision"] == "ROLLBACK"
        and reg.get(uid)["assessment_status"] == "DISCARDED"
        and r["committed_question_id"] == 1
        and not r["frames"]
    )

    # TEST 10: Kayitli soruyla cikti uyusmazligi

    c, reg, e, uid = prepare()

    assess(e)
    register_reasoning(e)

    stage_output(e, "Mitoz bölünme nedir?")

    r = e.finalize(True, True)

    check(
        "OUTPUT FAILURE ROLLBACK",
        r["decision"] == "ROLLBACK"
        and reg.get(uid)["assessment_status"] == "DISCARDED"
        and r["committed_question_id"] == 1
        and not r["frames"]
    )

    print(f"\nPASSED: {passed}/{total}")

    assert passed == total

    print("EVIDENCE GATED ASSESSMENT: HAZIR")
