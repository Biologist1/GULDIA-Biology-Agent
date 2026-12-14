import re
import unicodedata


def normalize_transcript(text):

    text = unicodedata.normalize("NFC", text)
    text = text.replace("İ", "i")
    text = text.replace("I", "ı").lower()

    return " ".join(re.findall(r"\w+", text))


def levenshtein(a, b):

    previous = list(range(len(b) + 1))

    for i, x in enumerate(a, 1):

        current = [i]

        for j, y in enumerate(b, 1):

            current.append(min(
                current[j - 1] + 1,
                previous[j] + 1,
                previous[j - 1] + int(x != y)
            ))

        previous = current

    return previous[-1]


def similarity(a, b):

    denominator = max(len(a), len(b))

    if denominator == 0:
        return None

    return 1 - levenshtein(a, b) / denominator


def compare_transcripts(gemini, whisper):

    g = normalize_transcript(gemini)
    w = normalize_transcript(whisper)

    result = {
        "gemini": gemini,
        "whisper": whisper,
        "normalized_gemini": g,
        "normalized_whisper": w,
        "character_similarity": None,
        "word_similarity": None,
        "selected_transcript": None,
        "ground_truth_verified": False
    }

    if not g and not w:

        result["status"] = "NO_TRANSCRIPT"
        return result

    if not g or not w:

        result["status"] = "SINGLE_ASR_ONLY"
        return result

    result["character_similarity"] = round(
        similarity(
            g.replace(" ", ""),
            w.replace(" ", "")
        ), 4
    )

    result["word_similarity"] = round(
        similarity(g.split(), w.split()), 4
    )

    if g == w:

        result["status"] = "EXACT_AGREEMENT"
        result["selected_transcript"] = g

    else:

        result["status"] = "DISAGREEMENT"

    return result


if __name__ == "__main__":

    tests = [
        ("Ribozom.", "ribozom",
         "EXACT_AGREEMENT"),

        ("Ribozom protein sentezler.",
         "Ribozom protein sentezler",
         "EXACT_AGREEMENT"),

        ("ribosoma", "Ribozom.",
         "DISAGREEMENT"),

        ("rebozar", "Ribozom.",
         "DISAGREEMENT"),

        ("Bilmiyorum.", "Bilimsel biyoloji.",
         "DISAGREEMENT"),

        ("ATP üretiliyor.", "ATP üretiyor.",
         "DISAGREEMENT"),

        ("biyolojiden sınav yap.",
         "Yeni biyolojiden mavi yap.",
         "DISAGREEMENT"),

        ("Ribozom protein sentezler.",
         "Ribozom protein sentezlemez.",
         "DISAGREEMENT"),

        ("", "Ribozom.",
         "SINGLE_ASR_ONLY"),

        ("Bilmiyorum.", "",
         "SINGLE_ASR_ONLY"),

        ("", "", "NO_TRANSCRIPT"),

        ("Net.", "net",
         "EXACT_AGREEMENT")
    ]

    passed = 0

    for g, w, expected in tests:

        result = compare_transcripts(g, w)

        actual = result["status"]

        success = actual == expected

        passed += int(success)

        print("\nGEMINI:", g)
        print("WHISPER:", w)
        print("CHARACTER SIMILARITY:",
              result["character_similarity"])
        print("WORD SIMILARITY:",
              result["word_similarity"])
        print("STATUS:", actual)
        print("SELECTED:",
              result["selected_transcript"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("DUAL ASR COMPARISON: HAZIR")
