from dual_asr_fusion import normalize_transcript
from asr_terminology import load_lexicon


SUFFIXES = {
    "lar", "ler",
    "ın", "in", "un", "ün",
    "ı", "i", "u", "ü",
    "a", "e",
    "da", "de", "ta", "te",
    "dan", "den", "tan", "ten",
    "la", "le",
    "ya", "ye",
    "yı", "yi", "yu", "yü",
    "nın", "nin", "nun", "nün",
    "ların", "lerin",
    "larda", "lerde",
    "lardan", "lerden",
    "ları", "leri",
    "yla", "yle"
}


def analyze_token(token, lexicon):

    normalized = normalize_transcript(token)

    result = {
        "original": token,
        "normalized": normalized,
        "lemma": None,
        "suffix": None,
        "candidates": []
    }

    if normalized in lexicon:

        result["lemma"] = normalized
        result["status"] = "EXACT_MATCH"

        return result

    candidates = []

    for term in lexicon:

        if " " in term:
            continue

        if not normalized.startswith(term):
            continue

        suffix = normalized[len(term):]

        if suffix in SUFFIXES:

            candidates.append({
                "lemma": term,
                "suffix": suffix
            })

    result["candidates"] = sorted(
        candidates,
        key=lambda x: x["lemma"]
    )

    if len(candidates) == 1:

        result["lemma"] = candidates[0]["lemma"]
        result["suffix"] = candidates[0]["suffix"]
        result["status"] = "INFLECTED_MATCH"

    elif len(candidates) > 1:

        result["status"] = "AMBIGUOUS"

    else:

        result["status"] = "NO_MATCH"

    return result


if __name__ == "__main__":

    lexicon = load_lexicon()

    tests = [
        ("Ribozom", "ribozom", "EXACT_MATCH"),
        ("Ribozomlar", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomun", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomda", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomdan", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomla", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomu", "ribozom", "INFLECTED_MATCH"),
        ("Ribozomların", "ribozom", "INFLECTED_MATCH"),
        ("Mitokondriler", "mitokondri", "INFLECTED_MATCH"),
        ("Timinle", "timin", "INFLECTED_MATCH"),
        ("Adeninin", "adenin", "INFLECTED_MATCH"),
        ("ATP", "atp", "EXACT_MATCH"),
        ("ribosoma", None, "NO_MATCH"),
        ("rebozar", None, "NO_MATCH"),
        ("Bilmiyorum", None, "NO_MATCH"),
        ("sentezlemez", None, "NO_MATCH")
    ]

    passed = 0

    for token, lemma, status in tests:

        result = analyze_token(token, lexicon)

        success = (
            result["lemma"] == lemma
            and result["status"] == status
        )

        passed += int(success)

        print("\nTOKEN:", token)
        print("LEMMA:", result["lemma"])
        print("SUFFIX:", result["suffix"])
        print("STATUS:", result["status"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("ASR MORPHOLOGICAL NORMALIZATION: HAZIR")
