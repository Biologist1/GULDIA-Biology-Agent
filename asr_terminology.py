import json
from pathlib import Path

from dual_asr_fusion import normalize_transcript


LEXICON_PATH = (
    Path(__file__).resolve().parent
    / "data/knowledge/biology_lexicon.json"
)


def load_lexicon():

    data = json.loads(
        LEXICON_PATH.read_text(encoding="utf-8")
    )

    terms = set()

    def collect(node):

        if isinstance(node, dict):

            for value in node.values():
                collect(value)

        elif isinstance(node, list):

            for item in node:

                if isinstance(item, str):

                    term = normalize_transcript(item)

                    if term:
                        terms.add(term)

                elif isinstance(item, (dict, list)):
                    collect(item)

    collect(data)

    if not terms:
        raise ValueError("Biology lexicon is empty")

    return terms


def score_terminology(text, lexicon):

    normalized = normalize_transcript(text)
    tokens = normalized.split()

    matched_terms = set()
    covered_positions = set()

    for term in lexicon:

        term_tokens = normalize_transcript(term).split()
        n = len(term_tokens)

        if not n:
            continue

        for i in range(len(tokens) - n + 1):

            if tokens[i:i+n] == term_tokens:

                matched_terms.add(term)

                covered_positions.update(
                    range(i, i+n)
                )

    coverage = (
        len(covered_positions) / len(tokens)
        if tokens else None
    )

    return {
        "normalized": normalized,
        "token_count": len(tokens),
        "matched_terms": sorted(matched_terms),
        "unique_term_count": len(matched_terms),
        "matched_token_count": len(covered_positions),
        "terminology_coverage": (
            round(coverage, 4)
            if coverage is not None else None
        ),
        "ground_truth_verified": False
    }


def compare_terminology(gemini, whisper, lexicon):

    g = score_terminology(gemini, lexicon)
    w = score_terminology(whisper, lexicon)

    g_count = g["matched_token_count"]
    w_count = w["matched_token_count"]

    if g_count == w_count:
        preference = "NO_PREFERENCE"

    elif g_count > w_count:
        preference = "GEMINI_LEXICAL_ADVANTAGE"

    else:
        preference = "WHISPER_LEXICAL_ADVANTAGE"

    return {
        "gemini": g,
        "whisper": w,
        "lexical_preference": preference,
        "selected_transcript": None,
        "ground_truth_verified": False
    }


if __name__ == "__main__":

    # Kontrollu test sozlugu
    lexicon = {
        "ribozom",
        "protein",
        "atp",
        "mitokondri",
        "protein sentezi",
        "dna",
        "adenin",
        "timin"
    }

    tests = [
        ("ribosoma", "Ribozom.",
         "WHISPER_LEXICAL_ADVANTAGE"),

        ("rebozar", "Ribozom.",
         "WHISPER_LEXICAL_ADVANTAGE"),

        ("Mitokondri ATP üretir.",
         "Mitokondri ATP üretir.",
         "NO_PREFERENCE"),

        ("Ribozom protein sentezler.",
         "Ribozom protein sentezlemez.",
         "NO_PREFERENCE"),

        ("Bilmiyorum.", "Bilmiyorum.",
         "NO_PREFERENCE"),

        ("Ribozom.", "rebozar",
         "GEMINI_LEXICAL_ADVANTAGE"),

        ("ATP üretiliyor.", "ATP üretiyor.",
         "NO_PREFERENCE"),

        ("", "", "NO_PREFERENCE"),

        ("Bugün hava çok güzel.",
         "Bugün hava çok güzel.",
         "NO_PREFERENCE"),

        ("Adenin timinle eşleşir.",
         "Adenin timin ile eşleşir.",
         "WHISPER_LEXICAL_ADVANTAGE")
    ]

    passed = 0

    for g, w, expected in tests:

        result = compare_terminology(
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
        print("GEMINI TERMS:",
              result["gemini"]["matched_terms"])
        print("WHISPER TERMS:",
              result["whisper"]["matched_terms"])
        print("PREFERENCE:", actual)
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    real_lexicon = load_lexicon()

    print("\nBIOLOGY LEXICON SIZE:",
          len(real_lexicon))

    print("LEXICON SAMPLE:",
          sorted(real_lexicon)[:15])

    print("SCIENTIFIC TERMINOLOGY SCORING: HAZIR")
