from scientific_claim_extraction import extract_claim
from scientific_verification import verify_claim


def analyze_statement(text, scope=None):

    extraction = extract_claim(text, scope)

    if extraction["status"] != "EXTRACTED":

        return {
            "text": text,
            "extraction": extraction,
            "label": "UNKNOWN",
            "reason": "CLAIM_NOT_EXTRACTED",
            "evidence": []
        }

    verification = verify_claim(
        subject=extraction["subject"],
        predicate=extraction["predicate"],
        obj=extraction["object"],
        scope=extraction["scope"],
        polarity=extraction["polarity"]
    )

    return {
        "text": text,
        "extraction": extraction,
        "label": verification["label"],
        "reason": verification["reason"],
        "evidence": verification["evidence"]
    }


if __name__ == "__main__":

    cell = "hücresel protein sentezi"
    dna = "çift zincirli dna"
    glycolysis = "prokaryotik ve ökaryotik hücreler"

    tests = [
        ("Ribozom protein sentezler.",
         cell, "ENTAILMENT"),

        ("Ribozom ATP sentezler.",
         cell, "CONTRADICTION"),

        ("Ribozom ATP sentezlemez.",
         cell, "ENTAILMENT"),

        ("Ribozom protein sentezlemez.",
         cell, "CONTRADICTION"),

        ("Adenin timinle eşleşir.",
         dna, "ENTAILMENT"),

        ("Guanin adeninle eşleşir.",
         dna, "CONTRADICTION"),

        ("Guanin adeninle eşleşmez.",
         dna, "ENTAILMENT"),

        ("Glikoliz çekirdekte gerçekleşir.",
         glycolysis, "CONTRADICTION"),

        ("Glikoliz sitoplazmada gerçekleşir.",
         glycolysis, "ENTAILMENT"),

        ("Adenin urasille eşleşir.",
         "rna", "UNKNOWN"),

        ("Nefron kanı filtreler.",
         "böbrek", "UNKNOWN"),

        ("Ribozom protein sentezler.",
         None, "UNKNOWN"),

        ("Ribozom protein sentezler mi?",
         cell, "UNKNOWN"),

        ("Bugün hava çok güzel.",
         None, "UNKNOWN"),

        ("Ribozom protein sentezler ve ATP üretir.",
         cell, "UNKNOWN")
    ]

    passed = 0

    for text, scope, expected in tests:

        result = analyze_statement(text, scope)

        actual = result["label"]

        success = actual == expected
        passed += int(success)

        print("\nINPUT:", text)
        print("SCOPE:", scope)
        print("EXPECTED:", expected)
        print("PREDICTED:", actual)
        print("REASON:", result["reason"])

        for e in result["evidence"]:

            print("EVIDENCE:", e["evidence"])
            print("SOURCE:", e["source"])

        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC NLP PIPELINE: HAZIR")
