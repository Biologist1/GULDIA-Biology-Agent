import re
from scientific_retrieval import normalize


INTENT_PATTERNS = {
    "BOOLEAN": [
        r"\b(mı|mi|mu|mü)\s*$"
    ],
    "REASON": [
        r"\b(neden|niçin|niye)\b"
    ],
    "PROCESS": [
        r"\bnasıl\b"
    ],
    "LOCATION": [
        r"\bnerede\b",
        r"\bhangi organelde\b",
        r"\bhangi bölgede\b"
    ],
    "RELATION": [
        r"\bhangi bazla\b",
        r"\bhangi molekülle\b",
        r"\bneyle eşleşir\b"
    ],
    "FUNCTION": [
        r"\bgörevi\b",
        r"\bişlevi\b",
        r"\bne işe yarar\b",
        r"\bne yapar\b"
    ],
    "ENTITY": [
        r"\bhangi organel\b",
        r"\borganel hangisidir\b",
        r"\bhangi yapı\b",
        r"\byapı hangisidir\b",
        r"\bhangi molekül\b",
        r"\bmolekül hangisidir\b"
    ],
    "DEFINITION": [
        r"\bnedir\s*$",
        r"\bne demektir\s*$"
    ]
}


def detect_question_intent(question):

    text = normalize(question).rstrip("?.!").strip()

    matches = []

    for intent, patterns in INTENT_PATTERNS.items():

        for pattern in patterns:

            if re.search(pattern, text):

                matches.append({
                    "intent": intent,
                    "pattern": pattern
                })

                break

    # "Görevi nedir?" gibi daha özel
    # kalıplarda DEFINITION öncelikli değildir.

    specific = [
        m for m in matches
        if m["intent"] != "DEFINITION"
    ]

    candidates = specific or matches

    if len(candidates) == 1:

        return {
            "intent": candidates[0]["intent"],
            "status": "DETECTED",
            "method": "RULE_BASED"
        }

    return {
        "intent": "UNKNOWN",
        "status": (
            "AMBIGUOUS"
            if candidates
            else "NOT_DETECTED"
        ),
        "candidates": [
            m["intent"] for m in candidates
        ]
    }


if __name__ == "__main__":

    tests = [
        ("Ribozomun görevi nedir?", "FUNCTION"),

        ("Ribozomun hücredeki görevi nedir?",
         "FUNCTION"),

        ("Mitokondri ne işe yarar?", "FUNCTION"),

        ("Protein sentezinden sorumlu olan organel hangisidir?",
         "ENTITY"),

        ("ATP üreten yapı hangisidir?", "ENTITY"),

        ("Glikoliz nerede gerçekleşir?", "LOCATION"),

        ("Fotosentez hangi organelde gerçekleşir?",
         "LOCATION"),

        ("Adenin hangi bazla eşleşir?", "RELATION"),

        ("Protein sentezi nasıl gerçekleşir?", "PROCESS"),

        ("Mitokondri neden önemlidir?", "REASON"),

        ("Ribozom protein sentezler mi?", "BOOLEAN"),

        ("ATP nedir?", "DEFINITION"),

        ("Ribozomun görevi nedir ve neden önemlidir?",
         "UNKNOWN"),

        ("Bugün hava çok güzel.", "UNKNOWN"),

        ("Bilmiyorum.", "UNKNOWN")
    ]

    passed = 0

    for question, expected in tests:

        result = detect_question_intent(question)

        actual = result["intent"]
        success = actual == expected

        passed += int(success)

        print("\nQUESTION:", question)
        print("EXPECTED:", expected)
        print("PREDICTED:", actual)
        print("STATUS:", result["status"])
        print("TEST:", "PASS" if success else "FAIL")

    print(f"\nPASSED: {passed}/{len(tests)}")

    assert passed == len(tests)

    print("QUESTION INTENT DETECTION: HAZIR")
