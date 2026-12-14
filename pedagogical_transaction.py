from copy import deepcopy

from pedagogical_tools_v2 import TeachingToolsV2
from pedagogical_output_guard import inspect_output


class PedagogicalTransaction:

    def __init__(self):

        self.committed = TeachingToolsV2()
        self.staged = None
        self.tool_results = []

    def begin(self):

        if self.staged is not None:
            raise RuntimeError("Transaction already active")

        self.staged = deepcopy(self.committed)
        self.tool_results = []

    def execute(self, call):

        if self.staged is None:
            raise RuntimeError("No active transaction")

        result = self.staged.execute(call)

        self.tool_results.append(
            deepcopy(result)
        )

        return result

    def finalize(
        self,
        output_text,
        semantic_verified=False,
        boundary_confirmed=False
    ):

        if self.staged is None:
            raise RuntimeError("No active transaction")

        policy = self.staged.policy

        guard = inspect_output(
            output_text=output_text,
            state=policy.state,
            active_question=policy.question,
            tool_results=self.tool_results,
            exam_active=True
        )

        if guard["status"] != "STRUCTURAL_PASS":

            decision = "ROLLBACK"
            reason = guard["reason"]

        elif not boundary_confirmed:

            decision = "ROLLBACK"
            reason = "UNCONFIRMED_TURN_BOUNDARY"

        elif not semantic_verified:

            decision = "ROLLBACK"
            reason = "SEMANTIC_VALIDATION_REQUIRED"

        else:

            decision = "COMMIT"
            reason = "ALL_REQUIRED_CHECKS_PASSED"

            self.committed = self.staged

        self.staged = None
        self.tool_results = []

        return {
            "decision": decision,
            "reason": reason,
            "guard_status": guard["status"],
            "committed_state":
                self.committed.policy.state,
            "committed_question_id":
                self.committed.policy.question_id
        }


if __name__ == "__main__":

    t = PedagogicalTransaction()
    passed = 0

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    def call(name, **args):

        return t.execute({
            "name": name,
            "args": args
        })

    q = "Ribozomun görevi nedir?"

    reasoning = (
        "Ribozom protein sentezini nasıl gerçekleştirir?"
    )

    # TEST 1: Gecerli soru kaydi

    t.begin()

    call(
        "start_question",
        question=q,
        expected_answer="Ribozom protein sentezler."
    )

    r = t.finalize(q, True, True)

    check(
        "VALID COMMIT",
        r["decision"] == "COMMIT"
        and t.committed.policy.question_id == 1
    )

    # TEST 2: Aktif soruyu degistirme girisimi

    t.begin()

    call(
        "start_question",
        question="Mitokondrinin görevi nedir?",
        expected_answer="Mitokondri ATP üretir."
    )

    r = t.finalize(
        "Mitokondrinin görevi nedir?",
        True,
        True
    )

    check(
        "BLOCKED OPERATION ROLLBACK",
        r["decision"] == "ROLLBACK"
        and t.committed.policy.question == q
    )

    def stage_reasoning():

        t.begin()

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

    # TEST 3: Kayit ve cikti uyusmazligi

    stage_reasoning()

    r = t.finalize(
        "Mitoz bölünmenin önemi nedir?",
        True,
        True
    )

    check(
        "OUTPUT MISMATCH ROLLBACK",
        r["decision"] == "ROLLBACK"
        and t.committed.policy.state == "WAITING_ANSWER"
        and t.committed.policy.question_id == 1
    )

    # TEST 4: Bilimsel onay bulunmamasi

    stage_reasoning()

    r = t.finalize(reasoning, False, True)

    check(
        "SEMANTIC VALIDATION REQUIRED",
        r["reason"] == "SEMANTIC_VALIDATION_REQUIRED"
        and t.committed.policy.question_id == 1
    )

    # TEST 5: Konusma siniri belirsizligi

    stage_reasoning()

    r = t.finalize(reasoning, True, False)

    check(
        "TURN BOUNDARY PROTECTION",
        r["reason"] == "UNCONFIRMED_TURN_BOUNDARY"
        and t.committed.policy.question_id == 1
    )

    # TEST 6: Gerekce sorusunun onaylanmasi

    stage_reasoning()

    r = t.finalize(reasoning, True, True)

    check(
        "REASONING COMMIT",
        r["decision"] == "COMMIT"
        and t.committed.policy.question_id == 2
        and t.committed.policy.root_question_id == 1
    )

    # TEST 7: Onaylanmamis serbest metin

    t.begin()

    r = t.finalize(
        "Biraz daha düşün.",
        True,
        True
    )

    check(
        "UNVERIFIED FREE TEXT PROTECTION",
        r["decision"] == "ROLLBACK"
        and r["guard_status"] == "REVIEW_REQUIRED"
    )

    print(f"\nPASSED: {passed}/7")

    assert passed == 7

    print("PEDAGOGICAL TRANSACTION ENGINE: HAZIR")
