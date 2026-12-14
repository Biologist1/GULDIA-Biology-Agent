from dual_asr_fusion import compare_transcripts
from asr_terminology import load_lexicon
from asr_terminology_v2 import compare_terminology_v2
from asr_semantic_conflict import compare_semantics


SEMANTIC_BLOCKERS = {
    "POLARITY_CONFLICT",
    "CLAIM_CONTENT_DIFFERENCE",
    "CONTEXT_CONFLICT",
    "UNCERTAINTY_MISMATCH",
    "POTENTIAL_NEGATION_CONFLICT",
    "UTTERANCE_TYPE_MISMATCH"
}

# Deneysel esik; kalibre edilmis guven skoru degildir.
MIN_CHARACTER_SIMILARITY = 0.55


def fuse_transcripts(gemini, whisper, lexicon=None):

    if lexicon is None:
        lexicon = load_lexicon()

    textual = compare_transcripts(
        gemini, whisper
    )

    lexical = compare_terminology_v2(
        gemini, whisper, lexicon
    )

    semantic = compare_semantics(
        gemini, whisper
    )

    result = {
        "textual_status": textual["status"],
        "character_similarity":
            textual["character_similarity"],
        "word_similarity":
            textual["word_similarity"],
        "lexical_preference":
            lexical["lexical_preference"],
        "semantic_status": semantic["status"],
        "decision": None,
        "selected_transcript": None,
        "candidate_transcript": None,
        "candidate_source": None,
        "requires_clarification": False,
        "ground_truth_verified": False,
        "provisional": True
    }

    # 1. Semantik celiskiler onceliklidir.

    if semantic["status"] in SEMANTIC_BLOCKERS:

        result["decision"] = "SEMANTIC_CONFLICT"
        result["requires_clarification"] = True

        return result

    # 2. Ortak transkripsiyon.

    if textual["status"] == "EXACT_AGREEMENT":

        result["decision"] = "EXACT_AGREEMENT"
        result["selected_transcript"] = gemini

        return result

    # 3. Eksik transkripsiyonlar.

    if textual["status"] == "NO_TRANSCRIPT":

        result["decision"] = "NO_TRANSCRIPT"
        result["requires_clarification"] = True

        return result

    if textual["status"] == "SINGLE_ASR_ONLY":

        result["decision"] = "SINGLE_ASR_UNVERIFIED"
        result["requires_clarification"] = True

        return result

    # 4. Semantik uyum.

    if semantic["status"] == "SAME_STRUCTURED_CLAIM":

        g = semantic["gemini"]
        w = semantic["whisper"]

        if (
            g["scope"] == w["scope"]
            and g["context_status"] == w["context_status"]
        ):

            result["decision"] = "SEMANTIC_AGREEMENT"

        else:

            result["decision"] = "CONTEXT_UNCERTAINTY"
            result["requires_clarification"] = True

        return result

    if semantic["status"] == "BOTH_UNCERTAIN":

        result["decision"] = "SHARED_UNCERTAINTY"

        return result

    # 5. Terminolojik alternatif aday.
    # Yalnizca tek kelimelik transkripsiyonlarda.

    g_tokens = textual["normalized_gemini"].split()
    w_tokens = textual["normalized_whisper"].split()

    char_sim = textual["character_similarity"]

    if (
        len(g_tokens) == 1
        and len(w_tokens) == 1
        and char_sim is not None
        and char_sim >= MIN_CHARACTER_SIMILARITY
    ):

        preference = lexical["lexical_preference"]

        if preference == "WHISPER_LEXICAL_ADVANTAGE":

            result["candidate_transcript"] = whisper
            result["candidate_source"] = "whisper"

        elif preference == "GEMINI_LEXICAL_ADVANTAGE":

            result["candidate_transcript"] = gemini
            result["candidate_source"] = "gemini"

        if result["candidate_transcript"] is not None:

            result["decision"] = "LEXICAL_CANDIDATE"
            result["requires_clarification"] = True

            return result

    # 6. Cozumlenemeyen farklilik.

    result["decision"] = "UNRESOLVED_DISAGREEMENT"
    result["requires_clarification"] = True

    return result


if __name__ == "__main__":

    lexicon = load_lexicon()

    tests = [
        ("Ribozom.", "ribozom",
         "EXACT_AGREEMENT"),

        ("ribosoma", "Ribozom.",
         "LEXICAL_CANDIDATE"),

        ("rebozar", "Ribozom.",
         "LEXICAL_CANDIDATE"),

        ("Ribozom.", "rebozar",
         "LEXICAL_CANDIDATE"),

        ("Ribozom protein sentezler.",
         "Ribozomlar protein üretir.",
         "SEMANTIC_AGREEMENT"),

        ("Ribozom protein sentezler.",
         "Ribozom protein sentezlemez.",
         "SEMANTIC_CONFLICT"),

        ("Ribozom protein sentezler.",
         "Ribozom ATP sentezler.",
         "SEMANTIC_CONFLICT"),

        ("Bilmiyorum.", "Bilimsel biyoloji.",
         "SEMANTIC_CONFLICT"),

        ("Bilmiyorum.", "Emin değilim.",
         "SHARED_UNCERTAINTY"),

        ("DNA'da adenin timinle eşleşir.",
         "RNA'da adenin timinle eşleşir.",
         "SEMANTIC_CONFLICT"),

        ("ATP üretiliyor.", "ATP üretiyor.",
         "UNRESOLVED_DISAGREEMENT"),

        ("", "Ribozom.",
         "SINGLE_ASR_UNVERIFIED"),

        ("", "",
         "NO_TRANSCRIPT"),

        ("Beni biyolojiden sınav yap.",
         "Yeni biyolojiden mavi yap.",
         "UNRESOLVED_DISAGREEMENT"),

        ("Net.", "net",
         "EXACT_AGREEMENT"),

        ("Ribozom protein sentezler.",
         "Ribozom protein sentezler?",
         "SEMANTIC_CONFLICT"),

        ("DNA'da adenin timinle eşleşir.",
         "Adenin timinle eşleşir.",
         "CONTEXT_UNCERTAINTY"),

        ("elma", "Ribozom.",
         "UNRESOLVED_DISAGREEMENT")
    ]

    passed = 0

    for g, w, expected in tests:

        result = fuse_transcripts(g, w, lexicon)

        actual = result["decision"]

        safe_selection = (
            actual == "EXACT_AGREEMENT"
            or result["selected_transcript"] is None
        )

        success = (
            actual == expected
            and safe_selection
            and not result["ground_truth_verified"]
        )

        passed += int(success)

        print("\nGEMINI:", g)
        print("WHISPER:", w)
        print("SEMANTIC:", result["semantic_status"])
        print("LEXICAL:", result["lexical_preference"])
        print("EXPECTED:", expected)
        print("DECISION:", actual)
        print("SELECTED:", result["selected_transcript"])
        print("CANDIDATE:", result["candidate_transcript"])
        print("CLARIFICATION:",
              result["requires_clarification"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("DUAL ASR FUSION ENGINE: HAZIR")
