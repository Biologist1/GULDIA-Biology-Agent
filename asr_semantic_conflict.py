from dual_asr_fusion import normalize_transcript
from scientific_semantics import normalize_scientific_statement
from scientific_claim_extraction import extract_claim
from scientific_context import detect_context


NEGATION_MARKERS = {
    "sentezlemez",
    "üretmez",
    "aktarmaz",
    "eşleşmez",
    "gerçekleşmez",
    "azaltmaz",
    "değil",
    "değildir",
    "yok",
    "yapmaz"
}

UNCERTAINTY_PHRASES = {
    "bilmiyorum",
    "emin değilim",
    "fikrim yok"
}


def analyze_semantics(text):

    normalized = normalize_transcript(text)

    context = detect_context(text)

    statement = context["statement"]

    semantic = normalize_scientific_statement(
        statement
    )

    # POST_NORMALIZATION_CONTEXT_V1

    if (
        not context["scope"]
        and semantic["status"] == "NORMALIZED"
    ):

        normalized_context = detect_context(
            semantic["statement"]
        )

        if normalized_context["status"] == "INFERRED":
            context = normalized_context

    claim = extract_claim(
        semantic["statement"],
        context["scope"]
    )

    markers = sorted(
        set(normalized.split()) & NEGATION_MARKERS
    )

    return {
        "text": text,
        "normalized": normalized,
        "scope": context["scope"],
        "context_status": context["status"],
        "claim": (
            claim
            if claim["status"] == "EXTRACTED"
            else None
        ),
        "negation_markers": markers,
        "uncertainty": (
            normalized in UNCERTAINTY_PHRASES
        ),
        "is_question": (
            text.strip().endswith("?")
            or normalized.split()[-1:] in (
                ["mı"], ["mi"], ["mu"], ["mü"]
            )
        )
    }


def canonical_triple(claim):

    subject = claim["subject"]
    predicate = claim["predicate"]
    obj = claim["object"]

    if predicate == "eşleşir":

        subject, obj = sorted([subject, obj])

    return subject, predicate, obj


def compare_semantics(gemini, whisper):

    g = analyze_semantics(gemini)
    w = analyze_semantics(whisper)

    result = {
        "gemini": g,
        "whisper": w,
        "status": "UNRESOLVED",
        "selected_transcript": None,
        "ground_truth_verified": False
    }

    if not g["normalized"] or not w["normalized"]:

        result["status"] = "INSUFFICIENT_TRANSCRIPTS"
        return result

    if g["is_question"] != w["is_question"]:

        result["status"] = "UTTERANCE_TYPE_MISMATCH"
        return result

    if g["uncertainty"] != w["uncertainty"]:

        result["status"] = "UNCERTAINTY_MISMATCH"
        return result

    if g["uncertainty"] and w["uncertainty"]:

        result["status"] = "BOTH_UNCERTAIN"
        return result

    gc = g["claim"]
    wc = w["claim"]

    if gc and wc:

        if (
            g["scope"]
            and w["scope"]
            and g["scope"] != w["scope"]
        ):

            result["status"] = "CONTEXT_CONFLICT"

        elif canonical_triple(gc) == canonical_triple(wc):

            if gc["polarity"] != wc["polarity"]:

                result["status"] = "POLARITY_CONFLICT"

            else:

                result["status"] = "SAME_STRUCTURED_CLAIM"

        else:

            result["status"] = "CLAIM_CONTENT_DIFFERENCE"

    elif bool(g["negation_markers"]) != bool(
        w["negation_markers"]
    ):

        result["status"] = "POTENTIAL_NEGATION_CONFLICT"

    return result


if __name__ == "__main__":

    tests = [
        (
            "Ribozom protein sentezler.",
            "Ribozomlar protein üretir.",
            "SAME_STRUCTURED_CLAIM"
        ),
        (
            "Ribozom protein sentezler.",
            "Ribozom protein sentezlemez.",
            "POLARITY_CONFLICT"
        ),
        (
            "Mitokondri ATP üretir.",
            "Mitokondri ATP üretmez.",
            "POLARITY_CONFLICT"
        ),
        (
            "Ribozom protein sentezler.",
            "Ribozom ATP sentezler.",
            "CLAIM_CONTENT_DIFFERENCE"
        ),
        (
            "Glikoliz sitoplazmada gerçekleşir.",
            "Glikoliz çekirdekte gerçekleşir.",
            "CLAIM_CONTENT_DIFFERENCE"
        ),
        (
            "Adenin timinle eşleşir.",
            "Timin adeninle eşleşir.",
            "SAME_STRUCTURED_CLAIM"
        ),
        (
            "Adenin timinle eşleşir.",
            "Adenin timinle eşleşmez.",
            "POLARITY_CONFLICT"
        ),
        (
            "DNA'da adenin timinle eşleşir.",
            "RNA'da adenin timinle eşleşir.",
            "CONTEXT_CONFLICT"
        ),
        (
            "Bilmiyorum.",
            "Bilimsel biyoloji.",
            "UNCERTAINTY_MISMATCH"
        ),
        (
            "Bilmiyorum.",
            "Emin değilim.",
            "BOTH_UNCERTAIN"
        ),
        (
            "Ribozom protein sentezler.",
            "Ribozom protein sentezinden sorumlu değildir.",
            "POTENTIAL_NEGATION_CONFLICT"
        ),
        (
            "Ribozom protein sentezler.",
            "Ribozom protein sentezler mi?",
            "UTTERANCE_TYPE_MISMATCH"
        ),
        (
            "ribosoma",
            "Ribozom.",
            "UNRESOLVED"
        ),
        (
            "ATP üretiliyor.",
            "ATP üretiyor.",
            "UNRESOLVED"
        ),
        (
            "",
            "Ribozom.",
            "INSUFFICIENT_TRANSCRIPTS"
        )
    ]

    passed = 0

    for g, w, expected in tests:

        result = compare_semantics(g, w)

        actual = result["status"]

        success = (
            actual == expected
            and result["selected_transcript"] is None
        )

        passed += int(success)

        print("\nGEMINI:", g)
        print("WHISPER:", w)
        print("EXPECTED:", expected)
        print("PREDICTED:", actual)
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("ASR SEMANTIC CONFLICT: HAZIR")
