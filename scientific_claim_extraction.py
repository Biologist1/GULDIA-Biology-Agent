import re
from scientific_retrieval import normalize

PATTERNS = [
    (
        r"(?P<s>ribozom)(?:lar)? "
        r"(?P<o>protein|atp|glikoz) "
        r"(?P<v>sentezler|sentezlemez)",
        "sentezler"
    ),
    (
        r"(?P<s>mitokondri)(?:ler)? "
        r"(?P<o>atp|protein|glikoz) "
        r"(?P<v>üretir|üretmez)",
        "üretir"
    ),
    (
        r"(?P<s>atp) "
        r"(?P<o>enerji) "
        r"(?P<v>aktarır|aktarmaz)",
        "aktarır"
    ),
    (
        r"(?P<s>adenin|timin|guanin|sitozin|urasil) "
        r"(?P<o>adenin|timin|guanin|sitozin|urasil)"
        r"(?:le|la) "
        r"(?P<v>eşleşir|eşleşmez)",
        "eşleşir"
    ),
    (
        r"(?P<s>glikoliz|fotosentez) "
        r"(?P<o>sitoplazmada|çekirdekte|kloroplastta) "
        r"(?P<v>gerçekleşir|gerçekleşmez)",
        "gerçekleşir"
    ),
    (
        r"(?P<s>mayoz)(?: bölünme)? "
        r"(?P<o>kromozom takımı sayısını) "
        r"(?P<v>azaltır|azaltmaz)",
        "azaltır"
    )
]

OBJECT_MAP = {
    "sitoplazmada": "sitoplazma",
    "çekirdekte": "çekirdek",
    "kloroplastta": "kloroplast",
    "kromozom takımı sayısını":
        "kromozom takımı sayısı"
}

NEGATIVE_VERBS = {
    "sentezlemez",
    "üretmez",
    "aktarmaz",
    "eşleşmez",
    "gerçekleşmez",
    "azaltmaz"
}


def extract_claim(text, scope=None):

    sentence = normalize(text).rstrip(".").strip()

    for pattern, predicate in PATTERNS:

        match = re.fullmatch(pattern, sentence)

        if not match:
            continue

        subject = match.group("s")
        obj = match.group("o")
        verb = match.group("v")

        return {
            "status": "EXTRACTED",
            "original_text": text,
            "subject": subject,
            "predicate": predicate,
            "object": OBJECT_MAP.get(obj, obj),
            "polarity": (
                "negative"
                if verb in NEGATIVE_VERBS
                else "positive"
            ),
            "scope": scope
        }

    return {
        "status": "NOT_EXTRACTED",
        "original_text": text,
        "reason": "UNSUPPORTED_SENTENCE_PATTERN"
    }


if __name__ == "__main__":

    tests = [
        ("Ribozom protein sentezler.",
         ("ribozom", "sentezler", "protein", "positive")),

        ("Ribozomlar protein sentezler.",
         ("ribozom", "sentezler", "protein", "positive")),

        ("Ribozom ATP sentezlemez.",
         ("ribozom", "sentezler", "atp", "negative")),

        ("Mitokondri ATP üretir.",
         ("mitokondri", "üretir", "atp", "positive")),

        ("Mitokondriler ATP üretmez.",
         ("mitokondri", "üretir", "atp", "negative")),

        ("ATP enerji aktarır.",
         ("atp", "aktarır", "enerji", "positive")),

        ("Adenin timinle eşleşir.",
         ("adenin", "eşleşir", "timin", "positive")),

        ("Guanin adeninle eşleşmez.",
         ("guanin", "eşleşir", "adenin", "negative")),

        ("Glikoliz sitoplazmada gerçekleşir.",
         ("glikoliz", "gerçekleşir",
          "sitoplazma", "positive")),

        ("Fotosentez kloroplastta gerçekleşir.",
         ("fotosentez", "gerçekleşir",
          "kloroplast", "positive")),

        ("Mayoz kromozom takımı sayısını azaltır.",
         ("mayoz", "azaltır",
          "kromozom takımı sayısı", "positive")),

        ("Nefron kanı filtreler.", None),

        ("Ribozom protein sentezler mi?", None),

        ("Bugün hava çok güzel.", None),

        ("Ribozom protein sentezler ve ATP üretir.",
         None)
    ]

    passed = 0

    for text, expected in tests:

        result = extract_claim(text)

        actual = (
            (
                result["subject"],
                result["predicate"],
                result["object"],
                result["polarity"]
            )
            if result["status"] == "EXTRACTED"
            else None
        )

        success = actual == expected
        passed += int(success)

        print("\nINPUT:", text)
        print("OUTPUT:", actual)
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC CLAIM EXTRACTION: HAZIR")
