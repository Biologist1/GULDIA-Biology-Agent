from scientific_context import detect_context
from scientific_pipeline import analyze_statement
from scientific_retrieval import normalize


def analyze_with_context(text):

    context = detect_context(text)

    result = analyze_statement(
        context["statement"],
        context["scope"]
    )

    output = {
        "text": text,
        "context": context,
        "extraction": result["extraction"],
        "label": result["label"],
        "reason": result["reason"],
        "evidence": result["evidence"],
        "conditional_label": None
    }

    # Çıkarımsal bağlamı kesin bağlam
    # olarak kabul etmiyoruz.

    assumed_context = (
        context["status"] == "INFERRED"
        or (
            context["scope"] == "çift zincirli dna"
            and normalize(text).startswith("dna")
        )
    )

    if assumed_context:

        output["conditional_label"] = result["label"]
        output["label"] = "UNKNOWN"
        output["reason"] = "CONTEXT_CONFIRMATION_REQUIRED"

    return output


if __name__ == "__main__":

    tests = [
        ("Ribozom protein sentezler.",
         "UNKNOWN", "ENTAILMENT"),

        ("Ribozom ATP sentezler.",
         "UNKNOWN", "CONTRADICTION"),

        ("Ribozom ATP sentezlemez.",
         "UNKNOWN", "ENTAILMENT"),

        ("Mitokondri ATP üretir.",
         "UNKNOWN", "ENTAILMENT"),

        ("ATP enerji aktarır.",
         "UNKNOWN", "ENTAILMENT"),

        ("Glikoliz çekirdekte gerçekleşir.",
         "UNKNOWN", "CONTRADICTION"),

        ("Çift zincirli DNA'da adenin timinle eşleşir.",
         "ENTAILMENT", None),

        ("Çift zincirli DNA'da guanin adeninle eşleşir.",
         "CONTRADICTION", None),

        ("Çift zincirli DNA'da guanin adeninle eşleşmez.",
         "ENTAILMENT", None),

        ("DNA'da adenin timinle eşleşir.",
         "UNKNOWN", "ENTAILMENT"),

        ("RNA'da adenin urasille eşleşir.",
         "UNKNOWN", None),

        ("Ökaryotik hücrelerde fotosentez kloroplastta gerçekleşir.",
         "ENTAILMENT", None),

        ("Prokaryotik hücrelerde fotosentez kloroplastta gerçekleşir.",
         "UNKNOWN", None),

        ("Diploit hücrelerde mayoz kromozom takımı sayısını azaltır.",
         "ENTAILMENT", None),

        ("Adenin guaninle eşleşir.",
         "UNKNOWN", None),

        ("Nefron kanı filtreler.",
         "UNKNOWN", None),

        ("Bugün hava çok güzel.",
         "UNKNOWN", None),

        ("Ribozom protein sentezler mi?",
         "UNKNOWN", None)
    ]

    passed = 0

    for text, expected, conditional in tests:

        result = analyze_with_context(text)

        success = (
            result["label"] == expected
            and result["conditional_label"] == conditional
        )

        passed += int(success)

        print("\nINPUT:", text)
        print("CONTEXT:", result["context"]["scope"])
        print("CONTEXT STATUS:", result["context"]["status"])
        print("EXPECTED:", expected)
        print("PREDICTED:", result["label"])
        print("CONDITIONAL:", result["conditional_label"])
        print("REASON:", result["reason"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("CONTEXT AWARE PIPELINE: HAZIR")
