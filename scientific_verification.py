from scientific_retrieval import (
    retrieve_evidence,
    normalize
)

# Kuratör tarafından tanımlanan,
# belirli bilimsel bağlamlarda geçerli
# negatif bilgi kuralları.

NEGATIVE_RULES = {
    ("ribozom", "sentezler", "atp"):
        "CLAIM001",

    ("adenin", "eşleşir", "guanin"):
        "CLAIM004",

    ("glikoliz", "gerçekleşir", "çekirdek"):
        "CLAIM006"
}



# SYMMETRIC_DNA_INFERENCE_V1

DNA_PAIRS = {
    "adenin": "timin",
    "timin": "adenin",
    "guanin": "sitozin",
    "sitozin": "guanin"
}


def standard_dna_mismatch(
    subject, predicate, obj, scope, evidence
):

    return (
        predicate == "eşleşir"
        and normalize(scope) == "çift zincirli dna"
        and subject in DNA_PAIRS
        and obj in DNA_PAIRS
        and evidence["polarity"] == "positive"
        and evidence["relation_match"]
        and evidence["matched_object"] == DNA_PAIRS[subject]
        and obj != DNA_PAIRS[subject]
    )


def verify_claim(
    subject,
    predicate,
    obj,
    scope=None,
    polarity="positive"
):

    if polarity not in ("positive", "negative"):
        raise ValueError("Gecersiz polarity")

    subject = normalize(subject)
    predicate = normalize(predicate)
    obj = normalize(obj)

    retrieval = retrieve_evidence(
        subject, predicate, obj
    )

    result = {
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "scope": scope,
        "polarity": polarity,
        "label": "UNKNOWN",
        "reason": "",
        "evidence": []
    }

    if not retrieval["found"]:

        result["reason"] = "NO_EVIDENCE"

        return result

    if not scope:

        result["reason"] = "SCOPE_REQUIRED"

        return result

    evidence = [
        e for e in retrieval["evidence"]
        if normalize(e["scope"]) == normalize(scope)
        and e["relation_match"]
    ]

    if not evidence:

        result["reason"] = "NO_CONTEXTUAL_EVIDENCE"

        return result

    support = []
    opposition = []

    for e in evidence:

        if e["object_match"]:

            if e["polarity"] == polarity:
                support.append(e)
            else:
                opposition.append(e)

        rule = NEGATIVE_RULES.get(
            (subject, predicate, obj)
        )

        dna_mismatch = standard_dna_mismatch(
            subject, predicate, obj, scope, e
        )

        if rule == e["id"] or dna_mismatch:

            annotated = {
                **e,
                "verification_basis":
                    (
                        "STANDARD_DNA_PAIR_RULE"
                        if dna_mismatch
                        else "CURATED_NEGATIVE_RULE"
                    )
            }

            if polarity == "positive":
                opposition.append(annotated)
            else:
                support.append(annotated)

    if support and opposition:

        result["reason"] = "CONFLICTING_EVIDENCE"

        result["evidence"] = support + opposition

    elif support:

        result["label"] = "ENTAILMENT"

        result["reason"] = "SUPPORTED"

        result["evidence"] = support

    elif opposition:

        result["label"] = "CONTRADICTION"

        result["reason"] = "CONTRADICTED"

        result["evidence"] = opposition

    else:

        result["reason"] = "INSUFFICIENT_EVIDENCE"

        result["evidence"] = evidence

    return result


if __name__ == "__main__":

    cell = "hücresel protein sentezi"

    respiration = (
        "ökaryotik hücrelerde oksijenli solunum"
    )

    dna = "çift zincirli dna"

    glycolysis = (
        "prokaryotik ve ökaryotik hücreler"
    )

    photosynthesis = (
        "fotosentez yapan ökaryotik canlılar"
    )

    tests = [
        ("ribozom", "sentezler", "protein",
         cell, "positive", "ENTAILMENT"),

        ("ribozom", "sentezler", "atp",
         cell, "positive", "CONTRADICTION"),

        ("ribozom", "sentezler", "protein",
         cell, "negative", "CONTRADICTION"),

        ("ribozom", "sentezler", "atp",
         cell, "negative", "ENTAILMENT"),

        ("mitokondri", "üretir", "atp",
         respiration, "positive", "ENTAILMENT"),

        ("adenin", "eşleşir", "timin",
         dna, "positive", "ENTAILMENT"),

        ("timin", "eşleşir", "adenin",
         dna, "positive", "ENTAILMENT"),

        ("adenin", "eşleşir", "guanin",
         dna, "positive", "CONTRADICTION"),

        ("glikoliz", "gerçekleşir", "çekirdek",
         glycolysis, "positive", "CONTRADICTION"),

        ("glikoliz", "gerçekleşir", "sitoplazma",
         glycolysis, "positive", "ENTAILMENT"),

        ("fotosentez", "gerçekleşir", "kloroplast",
         photosynthesis, "positive", "ENTAILMENT"),

        ("nefron", "filtreler", "kan",
         "böbrek", "positive", "UNKNOWN"),

        ("mitokondri", "üretir", "protein",
         respiration, "positive", "UNKNOWN"),

        ("adenin", "eşleşir", "urasil",
         "rna", "positive", "UNKNOWN"),

        ("ribozom", "sentezler", "protein",
         None, "positive", "UNKNOWN")
    ]

    passed = 0

    for s, p, o, scope, polarity, expected in tests:

        result = verify_claim(
            s, p, o, scope, polarity
        )

        actual = result["label"]

        success = actual == expected

        passed += int(success)

        print("\nCLAIM:", s, p, o)
        print("POLARITY:", polarity)
        print("EXPECTED:", expected)
        print("PREDICTED:", actual)
        print("REASON:", result["reason"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC VERIFICATION: HAZIR")
