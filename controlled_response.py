from pedagogical_transaction import (
    PedagogicalTransaction
)

from audio_output_buffer import AudioOutputBuffer


class ControlledResponse:

    def __init__(self):

        self.transaction = PedagogicalTransaction()
        self.buffer = AudioOutputBuffer()

    def begin(self):

        self.transaction.begin()
        self.buffer.reset()

    def execute(self, call):

        return self.transaction.execute(call)

    def stage(self, data):

        if self.transaction.staged is None:
            raise RuntimeError("No active transaction")

        return self.buffer.stage(data)

    def finalize(
        self,
        semantic_verified=False,
        boundary_confirmed=False
    ):

        if self.transaction.staged is None:
            raise RuntimeError("No active transaction")

        snapshot = self.buffer.snapshot()

        def reject(reason):

            result = self.transaction.finalize(
                snapshot["output_text"],
                semantic_verified=False,
                boundary_confirmed=False
            )

            self.buffer.reset()

            return {
                "decision": "ROLLBACK",
                "audio_status": "DISCARD",
                "reason": reason,
                "frames": [],
                "committed_question_id":
                    result["committed_question_id"],
                "committed_state":
                    result["committed_state"]
            }

        # 1. Tampon on kontrolleri

        if snapshot["failure"]:
            return reject(snapshot["failure"])

        if not snapshot["audio_chunks"]:
            return reject("NO_AUDIO")

        if not snapshot["output_text"]:
            return reject("NO_TRANSCRIPT")

        # 2. Ses uretiminin tamamlanma kontrolu

        complete = (
            bool(self.buffer.frames)
            and self.buffer.frames[-1]
                .get("serverContent", {})
                .get("generationComplete") is True
        )

        if not complete:
            return reject("GENERATION_NOT_COMPLETE")

        # 3. Konusma siniri kontrolu

        if boundary_confirmed is not True:
            return reject("UNCONFIRMED_BOUNDARY")

        # 4. Sesi yerel olarak iletime hazirla.
        # Henuz tarayiciya hicbir veri gonderilmez.

        prepared = self.buffer.finalize(
            "COMMIT",
            boundary_confirmed=True
        )

        if prepared["status"] != "RELEASE":
            return reject(prepared["reason"])

        # 5. Pedagojik transaction karari

        result = self.transaction.finalize(
            snapshot["output_text"],
            semantic_verified=semantic_verified is True,
            boundary_confirmed=True
        )

        if result["decision"] != "COMMIT":

            return {
                **result,
                "audio_status": "DISCARD",
                "frames": []
            }

        # 6. Onaylanan ses paketlerini dondur.

        return {
            **result,
            "audio_status": "RELEASE",
            "frames": prepared["frames"],
            "buffer_bytes": snapshot["buffer_bytes"],
            "audio_chunks": snapshot["audio_chunks"]
        }


if __name__ == "__main__":

    c = ControlledResponse()
    passed = 0

    q = "Ribozomun görevi nedir?"

    reasoning = (
        "Ribozom protein sentezini nasıl gerçekleştirir?"
    )

    def check(name, condition):

        global passed

        print(name, "PASS" if condition else "FAIL")

        passed += int(condition)

    def call(name, **args):

        return c.execute({
            "name": name,
            "args": args
        })

    def stage_output(
        text,
        audio=True,
        complete=True
    ):

        if audio:

            c.stage({
                "serverContent": {
                    "modelTurn": {
                        "parts": [{
                            "inlineData": {
                                "mimeType":
                                    "audio/pcm;rate=24000",
                                "data": "AAAAAA=="
                            }
                        }]
                    }
                }
            })

        if text:

            c.stage({
                "serverContent": {
                    "outputTranscription": {
                        "text": text
                    }
                }
            })

        if complete:

            c.stage({
                "serverContent": {
                    "generationComplete": True
                }
            })

    def stage_reasoning():

        c.begin()

        call(
            "assess_answer",
            question_id=1,
            assessment="correct"
        )

        call(
            "start_reasoning",
            question_id=1,
            question=reasoning,
            expected_answer=(
                "Ribozom mRNA bilgisine göre "
                "protein sentezler."
            )
        )

    def rolled_back(result):

        return (
            result["decision"] == "ROLLBACK"
            and result["audio_status"] == "DISCARD"
            and not result["frames"]
            and c.transaction.committed.policy.question_id == 1
            and c.transaction.committed.policy.state
                == "WAITING_ANSWER"
        )

    # TEST 1: Gecerli soru ve ses

    c.begin()

    call(
        "start_question",
        question=q,
        expected_answer="Ribozom protein sentezler."
    )

    stage_output(q)

    r = c.finalize(True, True)

    check(
        "ATOMIC QUESTION AND AUDIO RELEASE",
        r["decision"] == "COMMIT"
        and r["audio_status"] == "RELEASE"
        and len(r["frames"]) == 3
        and r["committed_question_id"] == 1
    )

    # TEST 2: Kayitli soruyla cikti uyusmazligi

    stage_reasoning()

    stage_output("Mitoz bölünme nedir?")

    r = c.finalize(True, True)

    check(
        "OUTPUT MISMATCH ROLLBACK",
        rolled_back(r)
    )

    # TEST 3: Semantik onay yok

    stage_reasoning()
    stage_output(reasoning)

    r = c.finalize(False, True)

    check(
        "SEMANTIC VALIDATION PROTECTION",
        rolled_back(r)
        and r["reason"]
            == "SEMANTIC_VALIDATION_REQUIRED"
    )

    # TEST 4: Konusma siniri belirsiz

    stage_reasoning()
    stage_output(reasoning)

    r = c.finalize(True, False)

    check(
        "BOUNDARY PROTECTION",
        rolled_back(r)
    )

    # TEST 5: Ses bulunmuyor

    stage_reasoning()
    stage_output(reasoning, audio=False)

    r = c.finalize(True, True)

    check(
        "NO AUDIO NO COMMIT",
        rolled_back(r)
        and r["reason"] == "NO_AUDIO"
    )

    # TEST 6: Transkripsiyon bulunmuyor

    stage_reasoning()
    stage_output("")

    r = c.finalize(True, True)

    check(
        "NO TRANSCRIPT NO COMMIT",
        rolled_back(r)
        and r["reason"] == "NO_TRANSCRIPT"
    )

    # TEST 7: Ses uretimi tamamlanmamis

    stage_reasoning()

    stage_output(
        reasoning,
        complete=False
    )

    r = c.finalize(True, True)

    check(
        "INCOMPLETE GENERATION PROTECTION",
        rolled_back(r)
        and r["reason"] == "GENERATION_NOT_COMPLETE"
    )

    # TEST 8: Model ciktisi kesintiye ugradi

    stage_reasoning()
    stage_output(reasoning)

    c.stage({
        "serverContent": {
            "interrupted": True
        }
    })

    r = c.finalize(True, True)

    check(
        "INTERRUPTION ROLLBACK",
        rolled_back(r)
        and r["reason"] == "OUTPUT_INTERRUPTED"
    )

    # TEST 9: FSM islemi engelledi

    c.begin()

    call(
        "start_question",
        question="Mitokondrinin görevi nedir?",
        expected_answer="Mitokondri ATP üretir."
    )

    stage_output("Mitokondrinin görevi nedir?")

    r = c.finalize(True, True)

    check(
        "BLOCKED TOOL AUDIO SUPPRESSION",
        rolled_back(r)
    )

    # TEST 10: Gecerli gerekce sorusu

    stage_reasoning()
    stage_output(reasoning)

    r = c.finalize(True, True)

    check(
        "ATOMIC REASONING AND AUDIO RELEASE",
        r["decision"] == "COMMIT"
        and r["audio_status"] == "RELEASE"
        and r["committed_question_id"] == 2
        and r["committed_state"] == "WAITING_REASONING"
        and len(r["frames"]) == 3
    )

    print(f"\nPASSED: {passed}/10")

    assert passed == 10

    print("CONTROLLED RESPONSE COORDINATOR: HAZIR")
