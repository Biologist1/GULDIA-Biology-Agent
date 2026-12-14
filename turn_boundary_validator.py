class TurnBoundaryValidator:

    def __init__(self):

        self.reset()

    def reset(self):

        self.has_output = False
        self.generation_complete = False
        self.tool_seen = False
        self.early_boundaries = 0
        self.input_finished = None
        self.assessment_unconfirmed = False
        self.failure = None
        self.terminal = False

    def result(self, status, reason):

        return {
            "status": status,
            "reason": reason,
            "boundary_confirmed":
                status == "BOUNDARY_CONFIRMED",
            "input_finished": self.input_finished,
            "assessment_unconfirmed":
                self.assessment_unconfirmed,
            "early_boundaries": self.early_boundaries,
            "has_output": self.has_output,
            "generation_complete":
                self.generation_complete
        }

    def invalidate(self, reason):

        if self.failure is None:
            self.failure = reason

    def observe(self, data):

        if self.terminal:
            raise RuntimeError(
                "Turn already finalized"
            )

        sc = data.get("serverContent", {})

        calls = data.get(
            "toolCall", {}
        ).get("functionCalls", [])

        inp = sc.get("inputTranscription", {})
        out = sc.get("outputTranscription", {})

        # 1. Ogrenci transkripsiyonu

        if inp.get("text"):

            if self.tool_seen or self.has_output:

                self.invalidate(
                    "INPUT_AFTER_PROCESSING_STARTED"
                )

            self.input_finished = inp.get(
                "finished"
            )

        elif "finished" in inp:

            self.input_finished = inp["finished"]

        # 2. Arac cagrilari

        if calls:

            if self.has_output:

                self.invalidate(
                    "TOOL_CALL_AFTER_OUTPUT"
                )

            self.tool_seen = True

            for call in calls:

                if (
                    call.get("name") == "assess_answer"
                    and self.input_finished is not True
                ):

                    self.assessment_unconfirmed = True

        # 3. Kesinti veya arac iptali

        if sc.get("interrupted"):

            self.invalidate("OUTPUT_INTERRUPTED")

        if "toolCallCancellation" in data:

            self.invalidate("TOOL_CALL_CANCELLED")

        # 4. Model ciktisi

        if sc.get("modelTurn") or out.get("text"):

            if self.generation_complete:

                self.invalidate(
                    "OUTPUT_AFTER_GENERATION_COMPLETE"
                )

            self.has_output = True

        # 5. Model uretiminin tamamlanmasi

        if (
            sc.get("generationComplete") is True
            and self.has_output
        ):

            self.generation_complete = True

        # 6. Konusma siniri

        if sc.get("turnComplete") is True:

            # PERSISTENT_BOUNDARY_INVALIDATION_V1

            if self.tool_seen and not self.has_output:

                self.early_boundaries += 1

                return self.result(
                    "DEFER",
                    self.failure or "EARLY_TOOL_BOUNDARY"
                )

            if self.failure:

                self.terminal = True

                return self.result(
                    "REJECT",
                    self.failure
                )

            self.terminal = True

            if not self.has_output:

                return self.result(
                    "REJECT",
                    "NO_MODEL_OUTPUT"
                )

            if not self.generation_complete:

                return self.result(
                    "REJECT",
                    "GENERATION_NOT_COMPLETE"
                )

            return self.result(
                "BOUNDARY_CONFIRMED",
                "OUTPUT_EVENT_SEQUENCE_VALID"
            )

        return self.result(
            "WAITING",
            self.failure or "MORE_EVENTS_REQUIRED"
        )


if __name__ == "__main__":

    v = TurnBoundaryValidator()
    passed = 0

    def check(name, condition):

        global passed

        print(
            name,
            "PASS" if condition else "FAIL"
        )

        passed += int(condition)

    def event(**kwargs):

        return v.observe({
            "serverContent": kwargs
        })

    def tool(name):

        return v.observe({
            "toolCall": {
                "functionCalls": [{
                    "name": name
                }]
            }
        })

    def output():

        return event(
            outputTranscription={
                "text": "Ribozomun görevi nedir?"
            }
        )

    def finish():

        event(generationComplete=True)

        return event(turnComplete=True)

    # TEST 1: Normal konusma turu

    output()

    r = finish()

    check(
        "NORMAL TURN BOUNDARY",
        r["boundary_confirmed"]
    )

    # TEST 2: Erken arac siniri

    v.reset()

    tool("start_question")

    event(generationComplete=True)

    r = event(turnComplete=True)

    check(
        "EARLY TOOL BOUNDARY DEFERRED",
        r["status"] == "DEFER"
        and not r["boundary_confirmed"]
    )

    # TEST 3: Birden fazla arac cagrisi

    tool("start_reasoning")

    event(generationComplete=True)
    event(turnComplete=True)

    output()

    r = finish()

    check(
        "MULTIPLE TOOL BOUNDARIES",
        r["boundary_confirmed"]
        and r["early_boundaries"] == 2
    )

    # TEST 4: Konusma kesintisi

    v.reset()

    output()

    event(interrupted=True)

    r = event(turnComplete=True)

    check(
        "INTERRUPTED TURN REJECTED",
        r["reason"] == "OUTPUT_INTERRUPTED"
    )

    # TEST 5: Arac cagrisi sonrasinda yeni girdi

    v.reset()

    tool("assess_answer")

    event(turnComplete=True)

    event(inputTranscription={
        "text": "Olmaz yani."
    })

    output()

    r = finish()

    check(
        "AMBIGUOUS INPUT BOUNDARY REJECTED",
        r["reason"]
            == "INPUT_AFTER_PROCESSING_STARTED"
    )

    # TEST 6: Tamamlanmamis uretim

    v.reset()

    output()

    r = event(turnComplete=True)

    check(
        "INCOMPLETE GENERATION REJECTED",
        r["reason"] == "GENERATION_NOT_COMPLETE"
    )

    # TEST 7: Bitmemis ogrenci transkripsiyonu

    v.reset()

    event(inputTranscription={
        "text": "Protein"
    })

    tool("assess_answer")

    output()

    r = finish()

    check(
        "UNCONFIRMED INPUT DETECTED",
        r["assessment_unconfirmed"]
        and r["input_finished"] is None
    )

    # TEST 8: Tamamlanmis transkripsiyon bildirimi

    v.reset()

    event(inputTranscription={
        "text": "Protein sentezler.",
        "finished": True
    })

    tool("assess_answer")

    output()

    r = finish()

    check(
        "FINISHED INPUT FLAG PRESERVED",
        r["input_finished"] is True
        and not r["assessment_unconfirmed"]
    )

    # TEST 9: Arac iptali

    v.reset()

    tool("start_question")

    v.observe({
        "toolCallCancellation": {
            "ids": ["call_1"]
        }
    })

    output()

    r = finish()

    check(
        "CANCELLED TOOL REJECTED",
        r["reason"] == "TOOL_CALL_CANCELLED"
    )

    # TEST 10: Tamamlanma sonrasinda cikti

    v.reset()

    output()

    event(generationComplete=True)

    output()

    r = event(turnComplete=True)

    check(
        "LATE OUTPUT DETECTED",
        r["reason"]
            == "OUTPUT_AFTER_GENERATION_COMPLETE"
    )

    # TEST 11: Cikti olmadan tamamlanma

    v.reset()

    r = event(turnComplete=True)

    check(
        "EMPTY TURN REJECTED",
        r["reason"] == "NO_MODEL_OUTPUT"
    )

    # TEST 12: Cikti sonrasinda arac cagrisi

    v.reset()

    output()

    tool("start_question")

    r = finish()

    check(
        "LATE TOOL CALL REJECTED",
        r["reason"] == "TOOL_CALL_AFTER_OUTPUT"
    )

    print(f"\nPASSED: {passed}/12")

    assert passed == 12

    print("TURN BOUNDARY VALIDATOR: HAZIR")
