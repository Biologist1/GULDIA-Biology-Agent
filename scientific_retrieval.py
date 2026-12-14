import json
import unicodedata
from pathlib import Path

CLAIMS_PATH = (
    Path(__file__).resolve().parent
    / "data/knowledge/scientific_claims.json"
)


def normalize(text):

    text = unicodedata.normalize("NFC", text)

    text = text.replace("İ", "i")
    text = text.replace("I", "ı")

    return " ".join(text.lower().split())


def retrieve_evidence(
    subject, predicate, obj=None, top_k=3
):

    claims = json.loads(
        CLAIMS_PATH.read_text(encoding="utf-8")
    )

    subject = normalize(subject)
    predicate = normalize(predicate)
    obj = normalize(obj) if obj else None

    results = []

    for claim in claims:

        s = normalize(claim["subject"])
        p = normalize(claim["predicate"])
        o = normalize(claim["object"])

        # Baz eşleşmesi simetrik bir ilişkidir.
        if p == "eşleşir" and subject == o:
            s, o = o, s

        if subject != s:
            continue

        score = 4

        relation_match = predicate == p
        object_match = obj == o if obj else None

        if relation_match:
            score += 3

        if object_match:
            score += 2

        results.append({
            **claim,
            "matched_subject": s,
            "matched_object": o,
            "relation_match": relation_match,
            "object_match": object_match,
            "retrieval_score": score
        })

    results.sort(
        key=lambda x: x["retrieval_score"],
        reverse=True
    )

    return {
        "subject": subject,
        "predicate": predicate,
        "object": obj,
        "found": bool(results),
        "evidence": results[:top_k]
    }


if __name__ == "__main__":

    tests = [
        ("ribozom", "sentezler", "protein",
         "CLAIM001"),

        ("ribozom", "sentezler", "atp",
         "CLAIM001"),

        ("mitokondri", "üretir", "atp",
         "CLAIM002"),

        ("adenin", "eşleşir", "guanin",
         "CLAIM004"),

        ("timin", "eşleşir", "adenin",
         "CLAIM004"),

        ("glikoliz", "gerçekleşir", "çekirdek",
         "CLAIM006"),

        ("fotosentez", "gerçekleşir", "kloroplast",
         "CLAIM007"),

        ("nefron", "filtreler", "kan",
         None)
    ]

    passed = 0

    for s, p, o, expected in tests:

        result = retrieve_evidence(s, p, o)

        actual = (
            result["evidence"][0]["id"]
            if result["found"] else None
        )

        success = actual == expected
        passed += int(success)

        print("\nCLAIM:", s, p, o)
        print("EXPECTED:", expected)
        print("RETRIEVED:", actual)

        if result["found"]:
            evidence = result["evidence"][0]

            print("SCORE:", evidence["retrieval_score"])
            print("EVIDENCE:", evidence["evidence"])
            print("RELATION MATCH:", evidence["relation_match"])
            print("OBJECT MATCH:", evidence["object_match"])

        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("SCIENTIFIC RETRIEVAL: HAZIR")
