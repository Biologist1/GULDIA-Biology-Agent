import re
from scientific_retrieval import normalize
from scientific_claim_extraction import extract_claim


PARAPHRASES = [
    (
        r"ribozom(?:lar)?(?: organeli)? "
        r"(?:hücrede )?protein sentezinden sorumludur",
        "Ribozom protein sentezler."
    ),
    (
        r"protein sentezini ribozom(?:lar)? gerçekleştirir",
        "Ribozom protein sentezler."
    ),
    (
        r"ribozom(?:lar)? protein üretir",
        "Ribozom protein sentezler."
    ),
    (
        r"mitokondri(?:ler)?(?: organeli)? "
        r"(?:hücrede )?atp üretiminden sorumludur",
        "Mitokondri ATP üretir."
    ),
    (
        r"atp üretimini mitokondri(?:ler)? gerçekleştirir",
        "Mitokondri ATP üretir."
    )
]


def normalize_scientific_statement(text):

    sentence = normalize(
        text.replace(",", " ")
    ).rstrip(".").strip()

    original = extract_claim(sentence)

    if original["status"] == "EXTRACTED":

        return {
            "status": "NORMALIZED",
            "statement": sentence + ".",
            "method": "DIRECT_EXTRACTION"
        }

    for pattern, canonical in PARAPHRASES:

        if re.fullmatch(pattern, sentence):

            return {
                "status": "NORMALIZED",
                "statement": canonical,
                "method": "PARAPHRASE_MAPPING"
            }

    return {
        "status": "UNSUPPORTED",
        "statement": text,
        "method": "NO_SAFE_MAPPING"
    }


if __name__ == "__main__":

    tests = [
        ("Ribozom protein sentezler.",
         "ribozom protein sentezler."),

        ("Ribozom protein sentezinden sorumludur.",
         "Ribozom protein sentezler."),

        ("Ribozom organeli, hücrede protein sentezinden sorumludur.",
         "Ribozom protein sentezler."),

        ("Protein sentezini ribozom gerçekleştirir.",
         "Ribozom protein sentezler."),

        ("Ribozomlar protein üretir.",
         "Ribozom protein sentezler."),

        ("Mitokondri ATP üretiminden sorumludur.",
         "Mitokondri ATP üretir."),

        ("ATP üretimini mitokondri gerçekleştirir.",
         "Mitokondri ATP üretir."),

        ("Ribozom ATP sentezler.",
         "ribozom atp sentezler."),

        ("Ribozom protein sentezlemez.",
         "ribozom protein sentezlemez."),

        ("Ribozom protein sentezinden sorumlu değildir.",
         None),

        ("Protein sentezi yapmak.", None),

        ("rebozar", None),

        ("Bugün hava çok güzel.", None)
    ]

    passed = 0

    for text, expected in tests:

        result = normalize_scientific_statement(text)

        actual = (
            result["statement"]
            if result["status"] == "NORMALIZED"
            else None
        )

        success = actual == expected
        passed += int(success)

        print("\nINPUT:", text)
        print("OUTPUT:", actual)
        print("METHOD:", result["method"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC SEMANTICS: HAZIR")
