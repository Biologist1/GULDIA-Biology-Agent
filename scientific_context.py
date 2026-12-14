import re

from scientific_retrieval import normalize
from scientific_claim_extraction import extract_claim

DEFAULT_CONTEXTS = {
    "ribozom": "hücresel protein sentezi",
    "mitokondri": "ökaryotik hücrelerde oksijenli solunum",
    "atp": "kısa süreli hücresel enerji aktarımı",
    "glikoliz": "prokaryotik ve ökaryotik hücreler"
}

EXPLICIT_CONTEXTS = [
    (
        r"^çift zincirli dna['’]?da ",
        "çift zincirli dna"
    ),
    (
        r"^dna['’]?da ",
        "çift zincirli dna"
    ),
    (
        r"^rna['’]?da ",
        "rna"
    ),
    (
        r"^ökaryotik hücrelerde ",
        "fotosentez yapan ökaryotik canlılar"
    ),
    (
        r"^prokaryotik hücrelerde ",
        "prokaryotik canlılar"
    ),
    (
        r"^diploit hücrelerde ",
        "diploit hücrede yarıya inme"
    )
]


def detect_context(text):

    sentence = normalize(text)

    for pattern, scope in EXPLICIT_CONTEXTS:

        match = re.match(pattern, sentence)

        if match:

            statement = sentence[match.end():]

            claim = extract_claim(statement)

            if claim["status"] != "EXTRACTED":
                break

            # Konu-bağlam uyumu
            if scope in ("çift zincirli dna", "rna"):
                compatible = claim["predicate"] == "eşleşir"

            elif scope in (
                "fotosentez yapan ökaryotik canlılar",
                "prokaryotik canlılar"
            ):
                compatible = claim["subject"] == "fotosentez"

            else:
                compatible = claim["subject"] == "mayoz"

            if not compatible:
                break

            return {
                "status": "DETECTED",
                "scope": scope,
                "statement": statement,
                "method": "EXPLICIT_CONTEXT"
            }

    claim = extract_claim(sentence)

    if claim["status"] == "EXTRACTED":

        subject = claim["subject"]

        if subject in DEFAULT_CONTEXTS:

            return {
                "status": "INFERRED",
                "scope": DEFAULT_CONTEXTS[subject],
                "statement": sentence,
                "method": "DOMAIN_DEFAULT"
            }

    return {
        "status": "UNKNOWN",
        "scope": None,
        "statement": sentence,
        "method": "INSUFFICIENT_CONTEXT"
    }


if __name__ == "__main__":

    tests = [
        (
            "Ribozom protein sentezler.",
            "hücresel protein sentezi"
        ),
        (
            "Mitokondri ATP üretir.",
            "ökaryotik hücrelerde oksijenli solunum"
        ),
        (
            "ATP enerji aktarır.",
            "kısa süreli hücresel enerji aktarımı"
        ),
        (
            "DNA'da adenin timinle eşleşir.",
            "çift zincirli dna"
        ),
        (
            "RNA'da adenin urasille eşleşir.",
            "rna"
        ),
        (
            "Adenin guaninle eşleşir.",
            None
        ),
        (
            "Glikoliz sitoplazmada gerçekleşir.",
            "prokaryotik ve ökaryotik hücreler"
        ),
        (
            "Ökaryotik hücrelerde fotosentez kloroplastta gerçekleşir.",
            "fotosentez yapan ökaryotik canlılar"
        ),
        (
            "Prokaryotik hücrelerde fotosentez kloroplastta gerçekleşir.",
            "prokaryotik canlılar"
        ),
        (
            "Fotosentez kloroplastta gerçekleşir.",
            None
        ),
        (
            "Diploit hücrelerde mayoz kromozom takımı sayısını azaltır.",
            "diploit hücrede yarıya inme"
        ),
        (
            "Mayoz kromozom takımı sayısını azaltır.",
            None
        ),
        (
            "DNA'da ribozom protein sentezler.",
            None
        ),
        (
            "Nefron kanı filtreler.",
            None
        ),
        (
            "Bugün hava çok güzel.",
            None
        )
    ]

    passed = 0

    for text, expected in tests:

        result = detect_context(text)

        actual = result["scope"]

        success = actual == expected
        passed += int(success)

        print("\nINPUT:", text)
        print("EXPECTED:", expected)
        print("DETECTED:", actual)
        print("STATUS:", result["status"])
        print("METHOD:", result["method"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC CONTEXT DETECTION: HAZIR")
