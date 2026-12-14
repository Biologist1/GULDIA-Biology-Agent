from asr_terminology import (
    load_lexicon,
    score_terminology
)
from asr_morphology import analyze_token


def score_morphological_terminology(text, lexicon):

    exact = score_terminology(text, lexicon)

    tokens = exact["normalized"].split()

    matched_terms = set(exact["matched_terms"])
    covered_positions = set()
    morphological_matches = []

    # Birebir eslesen terimlerin konumlarini belirle.

    for term in matched_terms:

        parts = term.split()
        n = len(parts)

        for i in range(len(tokens) - n + 1):

            if tokens[i:i+n] == parts:

                covered_positions.update(
                    range(i, i+n)
                )

    # Henuz eslesmeyen kelimeleri morfolojik
    # olarak incele.

    for i, token in enumerate(tokens):

        if i in covered_positions:
            continue

        analysis = analyze_token(token, lexicon)

        if analysis["status"] == "INFLECTED_MATCH":

            matched_terms.add(analysis["lemma"])
            covered_positions.add(i)

            morphological_matches.append({
                "token": token,
                "lemma": analysis["lemma"],
                "suffix": analysis["suffix"],
                "position": i
            })

    return {
        "original_text": text,
        "normalized": exact["normalized"],
        "token_count": len(tokens),
        "exact_terms": exact["matched_terms"],
        "morphological_matches": morphological_matches,
        "matched_terms": sorted(matched_terms),
        "unique_term_count": len(matched_terms),
        "matched_token_count": len(covered_positions),
        "terminology_coverage": (
            round(
                len(covered_positions) / len(tokens),
                4
            )
            if tokens else None
        ),
        "ground_truth_verified": False
    }


def compare_terminology_v2(
    gemini, whisper, lexicon
):

    g = score_morphological_terminology(
        gemini, lexicon
    )

    w = score_morphological_terminology(
        whisper, lexicon
    )

    g_count = g["matched_token_count"]
    w_count = w["matched_token_count"]

    if g_count > w_count:

        preference = "GEMINI_LEXICAL_ADVANTAGE"

    elif w_count > g_count:

        preference = "WHISPER_LEXICAL_ADVANTAGE"

    else:

        preference = "NO_PREFERENCE"

    return {
        "version": "V2",
        "gemini": g,
        "whisper": w,
        "lexical_preference": preference,
        "selected_transcript": None,
        "ground_truth_verified": False
    }


if __name__ == "__main__":

    lexicon = load_lexicon()

    tests = [
        (
            "Adenin timinle eşleşir.",
            "Adenin timin ile eşleşir.",
            "NO_PREFERENCE"
        ),
        (
            "Ribozomlar",
            "Ribozom",
            "NO_PREFERENCE"
        ),
        (
            "Mitokondriler",
            "Mitokondri",
            "NO_PREFERENCE"
        ),
        (
            "ribosoma",
            "Ribozom.",
            "WHISPER_LEXICAL_ADVANTAGE"
        ),
        (
            "rebozar",
            "Ribozom.",
            "WHISPER_LEXICAL_ADVANTAGE"
        ),
        (
            "Ribozom.",
            "rebozar",
            "GEMINI_LEXICAL_ADVANTAGE"
        ),
        (
            "Ribozom protein sentezler.",
            "Ribozom protein sentezlemez.",
            "NO_PREFERENCE"
        ),
        (
            "Bilmiyorum.",
            "Bilimsel biyoloji.",
            "NO_PREFERENCE"
        ),
        (
            "Ribozomların görevi.",
            "Ribozomun görevi.",
            "NO_PREFERENCE"
        ),
        (
            "",
            "",
            "NO_PREFERENCE"
        ),
        (
            "Amino asit",
            "Amino asit",
            "NO_PREFERENCE"
        ),
        (
            "Ribozomda",
            "rebozar",
            "GEMINI_LEXICAL_ADVANTAGE"
        )
    ]

    passed = 0

    for g, w, expected in tests:

        result = compare_terminology_v2(
            g, w, lexicon
        )

        actual = result["lexical_preference"]

        success = (
            actual == expected
            and result["selected_transcript"] is None
        )

        passed += int(success)

        print("\nGEMINI:", g)
        print("WHISPER:", w)

        print(
            "GEMINI TERMS:",
            result["gemini"]["matched_terms"]
        )

        print(
            "WHISPER TERMS:",
            result["whisper"]["matched_terms"]
        )

        print(
            "GEMINI MORPHOLOGY:",
            result["gemini"]["morphological_matches"]
        )

        print(
            "WHISPER MORPHOLOGY:",
            result["whisper"]["morphological_matches"]
        )

        print("EXPECTED:", expected)
        print("PREFERENCE:", actual)
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("MORPHOLOGICAL TERMINOLOGY V2: HAZIR")
