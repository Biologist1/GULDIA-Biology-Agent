class SubmittedAudioLedger:

    SAMPLE_RATE = 16000

    def __init__(self, capacity_samples=16000 * 45):

        if capacity_samples < 1:
            raise ValueError("INVALID_CAPACITY")

        self.capacity_bytes = capacity_samples * 2
        self.history = bytearray()
        self.total_bytes = 0

    def append(self, pcm):

        if not pcm or len(pcm) % 2:
            raise ValueError("INVALID_PCM16")

        start_sample = self.total_bytes // 2

        self.history.extend(pcm)
        self.total_bytes += len(pcm)

        excess = (
            len(self.history) - self.capacity_bytes
        )

        if excess > 0:
            del self.history[:excess]

        return start_sample

    def locate(self, pcm, packet_start_sample):

        if not pcm or len(pcm) % 2:

            return {
                "status": "INVALID_PCM16"
            }

        history_start = (
            self.total_bytes - len(self.history)
        )

        packet_start = packet_start_sample * 2

        if not (
            0 <= packet_start < self.total_bytes
        ):

            return {
                "status": "INVALID_PACKET_BOUNDARY"
            }

        search_from = max(
            0,
            packet_start - len(pcm) + 2
            - history_start
        )

        matches = []

        while True:

            index = self.history.find(
                pcm,
                search_from
            )

            if index < 0:
                break

            absolute_start = history_start + index
            absolute_end = absolute_start + len(pcm)

            if (
                absolute_start % 2 == 0
                and absolute_end > packet_start
            ):

                matches.append(
                    (absolute_start, absolute_end)
                )

                if len(matches) > 1:

                    return {
                        "status": "AMBIGUOUS_MATCH"
                    }

            search_from = index + 1

        if not matches:

            return {
                "status": "NO_EXACT_MATCH"
            }

        start, end = matches[0]

        return {
            "status": "EXACT_LOCAL_MATCH",
            "start_sample": start // 2,
            "end_sample_exclusive": end // 2,
            "sample_count": (end - start) // 2,
            "start_seconds": start / 32000,
            "end_seconds": end / 32000,
            "local_pcm_match_verified": True,
            "remote_asr_binding_verified": False
        }


if __name__ == "__main__":

    from struct import pack

    def pcm(*samples):

        return pack(
            "<" + "h" * len(samples),
            *samples
        )

    tests = []

    ledger = SubmittedAudioLedger()

    start = ledger.append(pcm(1, 2, 3, 4))

    result = ledger.locate(
        pcm(2, 3),
        start
    )

    tests.append((
        "EXACT SAMPLE RANGE",
        result.get("start_sample") == 1
        and result.get("end_sample_exclusive") == 3
    ))

    start = ledger.append(pcm(5, 6, 7))

    result = ledger.locate(
        pcm(3, 4, 5, 6),
        start
    )

    tests.append((
        "CROSS PACKET ALIGNMENT",
        result.get("start_sample") == 2
        and result.get("end_sample_exclusive") == 6
    ))

    tests.append((
        "STALE SEGMENT REJECTED",
        ledger.locate(
            pcm(1, 2), start
        )["status"] == "NO_EXACT_MATCH"
    ))

    tests.append((
        "UNKNOWN SEGMENT REJECTED",
        ledger.locate(
            pcm(90, 91), start
        )["status"] == "NO_EXACT_MATCH"
    ))

    ledger = SubmittedAudioLedger()

    start = ledger.append(
        pcm(10, 20, 10, 20)
    )

    tests.append((
        "AMBIGUOUS MATCH REJECTED",
        ledger.locate(
            pcm(10, 20), start
        )["status"] == "AMBIGUOUS_MATCH"
    ))

    ledger = SubmittedAudioLedger(
        capacity_samples=4
    )

    ledger.append(pcm(1, 2, 3, 4))

    start = ledger.append(pcm(5, 6, 7, 8))

    result = ledger.locate(
        pcm(6, 7),
        start
    )

    tests.append((
        "ABSOLUTE INDEX AFTER TRIMMING",
        result.get("start_sample") == 5
        and result.get("end_sample_exclusive") == 7
        and len(ledger.history) == 8
    ))

    tests.append((
        "REMOTE BINDING NOT ASSUMED",
        result.get(
            "remote_asr_binding_verified"
        ) is False
    ))

    tests.append((
        "INVALID PCM REJECTED",
        ledger.locate(
            b"\x01", start
        )["status"] == "INVALID_PCM16"
    ))

    for name, passed in tests:

        print(
            name,
            "PASS" if passed else "FAIL"
        )

    passed = sum(
        bool(result) for _, result in tests
    )

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("AUDIO PROVENANCE LEDGER: HAZIR")
