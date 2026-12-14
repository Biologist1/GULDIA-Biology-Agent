DIMENSIONS = {
    "D1": "Recognition and Localization",
    "D2": "Visual Feature Discrimination",
    "D3": "Morphological Interpretation",
    "D4": "Boundary Segmentation",
    "D5": "Scale and Spatial Reasoning",
    "D6": "Conceptual Misconception",
    "D7": "Image Quality Sensitivity",
    "D8": "Confidence Accuracy Mismatch"
}

D6_TASK = {
    "id": "PROTOTYPE_D6_001",
    "question": "Paramesyum nasil ve hangi yapilarla hareket eder?",
    "dimension": "D6",
    "reference": (
        "Paramesyum hucre yuzeyindeki cok sayida "
        "silin koordineli hareketiyle ilerler."
    ),
    "reference_id": "BIO001"
}


def diagnose_camiid(text, task=None,
                    status=None, evidence=""):

    codes = {
        code: {
            "status": "not_assessed",
            "evidence": ""
        }
        for code in DIMENSIONS
    }

    result = {
        "task_id": task["id"] if task else None,
        "codes": codes,
        "human_review_required": True,
        "validated_diagnosis": False
    }

    if not task or task.get("dimension") != "D6":
        return result

    allowed = [
        "present",
        "absent",
        "uncertain"
    ]

    if status not in allowed:
        status = "uncertain"

    if not isinstance(evidence, str):
        evidence = ""

    # Kanit ogrencinin kendi ifadesinden gelmeli.
    if not evidence.strip() or evidence not in text:
        status = "uncertain"
        evidence = ""

    codes["D6"] = {
        "status": status,
        "evidence": evidence,
        "reference": task["reference"],
        "reference_id": task["reference_id"]
    }

    return result
