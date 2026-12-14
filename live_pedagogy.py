import json

from camiid_analysis import diagnose_camiid, D6_TASK
from claim_analysis import analyze_cilia_claim
from knowledge_retrieval import retrieve_knowledge
from student_model import StudentModel


LIVE_TOOLS = [{
    "functionDeclarations": [
        {
            "name": "assess_d6",
            "description": (
                "Etkin D6 gorevinde ogrencinin "
                "biyolojik aciklamasini degerlendirir."
            ),
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "status": {
                        "type": "STRING",
                        "enum": [
                            "present",
                            "absent",
                            "uncertain"
                        ]
                    },
                    "evidence": {
                        "type": "STRING",
                        "description": (
                            "Ogrencinin son yanitindan "
                            "degistirilmemis dogrudan alinti."
                        )
                    }
                },
                "required": ["status", "evidence"]
            }
        },
        {
            "name": "retrieve_knowledge",
            "description": (
                "Yerel biyoloji bilgi tabaninda "
                "bilimsel kaynak arar."
            ),
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "query": {"type": "STRING"}
                },
                "required": ["query"]
            }
        }
    ]
}]


LIVE_RULES = """
Sen CAMIID tabanli pedagojik bir ajansin.

ETKIN GOREV: PROTOTYPE_D6_001

Soru:
Paramesyum nasıl ve hangi yapılarla hareket eder?

Bilimsel referans:
Paramesyum hucre yuzeyindeki cok sayida
silin koordineli hareketiyle ilerler.

Bu bilgi sabit goruntude hareketin
gozlemlendigi anlamina gelmez.

Ogrenciye cevabi hemen verme.
Once kendi aciklamasini iste.

Ogrenci D6 gorevine yanit verdiginde
assess_d6 aracini bir kez kullan.

CAMIID kodlama kurallari:

present:
Bilimsel referansla celisen acik
biyolojik aciklama.

absent:
Bilimsel olarak dogru ve yeterli
biyolojik aciklama.

uncertain:
Eksik, yetersiz veya belirsiz kanit.

Tek bir hata kalici kavram yanilgisini
kanitlamaz.

Sadece yanlis etiket D6 kaniti degildir.

Kaniti ogrencinin ifadesinden aynen al.
Kaniti uydurma.
Diger CAMIID boyutlarini tahmin etme.

Gerektiginde retrieve_knowledge aracini kullan.

Arac sonucu kesin tani degildir.
Bos veya belirsiz sonuc icin tekrar tekrar
arac cagirma.

Ogrenci modelinden yararlanarak
geribildirimini uyarla.

Hatali aciklamada once kisa ipucu ver.
Ogrenciden yeniden dusunmesini iste.
Dogru yanitta nedenini aciklamasini iste.

CAMIID kodlarini veya JSON verisini seslendirme.

Gunluk sohbetlerde gereksiz arac kullanma.

Her zaman dogal ve akici Turkce konus.
Yanitlarini kisa tut.
Tek seferde tek pedagojik soru sor.
"""



# CAMIID_GUARD_V1

import re


LIVE_RULES += """
Ogrenci hareket sorusuna cevap verdiginde
assess_d6 aracini kullan.

Ogrenci bilmiyorum dediginde de
degerlendirme yap.

Anlamsiz veya bozuk transkripsiyonda
kavram yanilgisi varsayma.
Ogrenciden ifadesini tekrar etmesini iste.

Gorev disindaki sorulari D6 olarak kodlama.
"""


def checked_d6(text, proposals=()):

    t = text.replace("İ", "i").replace(
        "I", "ı"
    ).lower()

    t = " ".join(t.split())

    movement = bool(re.search(
        r"hareket|ilerle|yer değişt|yüzme|yüzer",
        t
    ))

    unknown = bool(re.search(
        r"bilmiyorum|emin değilim|kararsızım",
        t
    ))

    question = bool(re.search(
        r"\?|\b(?:mi|mı|mu|mü)\b",
        t
    ))

    short_unknown = t.strip(
        " .,!?"
    ) in (
        "bilmiyorum",
        "hiç bilmiyorum",
        "emin değilim",
        "kararsızım",
        "fikrim yok"
    )

    unknown = unknown or short_unknown

    if not movement and not short_unknown:
        return None

    if question and not unknown:
        return None

    cilia = bool(re.search(
        r"\b(?:sil\w*|kirpik\w*)\b",
        t
    ))

    coordination = bool(re.search(
        r"koordineli|eşgüdümlü|uyumlu|ritmik",
        t
    ))

    alternative = bool(re.search(
        r"yalancı ayak|psödopod|pseudopod|kamçı",
        t
    ))

    negation = bool(re.search(
        r"değil|etmez|etmiyor|edemez|ilerlemez|"
        r"ilerlemiyor|kullanmaz|kullanmıyor|"
        r"yok|olmaz|olamaz",
        t
    ))

    if unknown:
        status = "uncertain"

    elif cilia and coordination and not (
        negation or alternative
    ):
        status = "absent"

    elif alternative and not (
        negation or cilia
    ):
        status = "present"

    else:
        status = "uncertain"

    source = "local_fallback"

    valid = [
        a for a in proposals
        if isinstance(a.get("evidence"), str)
        and a["evidence"].strip()
        and a["evidence"] in text
    ]

    if valid:
        if any(
            a.get("status") != status
            for a in valid
        ):
            status = "uncertain"
            source = "local_guard"

        else:
            source = "model_local_agreement"

    result = diagnose_camiid(
        text=text,
        task=D6_TASK,
        status=status,
        evidence=text
    )

    result["coding_source"] = source

    return result



# GULDIA_TR_V1

LIVE_RULES += """
KESIN DIL KURALI:

Bu oturumun dili Turkcedir.
Ogrenci her zaman Turkce konusuyor
kabul edilmelidir.

Baska dil algilasan bile Turkce yanit ver.
Ispanyolca veya baska bir dile gecme.

Anlayamadigin ifadelerde Turkce olarak
tekrar etmesini iste.

Biyoloji terimlerini dikkatle yorumla:
paramesyum, sil, kamci, yalanci ayak,
koordineli hareket.

Etkin D6 sorusuna verilen "bilmiyorum",
"emin degilim" ve "kararsizim" yanitlari
uncertain olarak kodlanir.

Bunlar absent olarak kodlanamaz.
"""

class LivePedagogy:

    def __init__(self):

        self.student = StudentModel()
        self.input_parts = []
        self.output_parts = []
        self.proposals = {}
        self.active = False
        self.interrupted = False

    @property
    def text(self):
        return "".join(self.input_parts).strip()

    def execute(self, call):

        name = call.get("name")
        args = call.get("args") or {}

        if not isinstance(args, dict):
            return {"status": "invalid_args"}

        if name == "retrieve_knowledge":

            query = args.get("query", "")

            if not isinstance(query, str):
                return {"status": "invalid_query"}

            result = retrieve_knowledge(query)

            return {
                "status": "ok",
                "retryable": False,
                **result
            }

        if name == "assess_d6":

            if not self.active:
                return {
                    "status": "task_not_active",
                    "retryable": False
                }

            self.proposals[call["id"]] = args

            result = checked_d6(
                self.text, [args]
            )

            return {
                "status": "provisional",
                "retryable": False,
                "transcript_available": bool(self.text),
                "camiid": result,
                "nlp": analyze_cilia_claim(self.text),
                "student_model": self.student.summary()
            }

        return {
            "status": "unknown_tool",
            "retryable": False
        }

    def observe(self, data):

        cancelled = data.get(
            "toolCallCancellation", {}
        ).get("ids", [])

        for call_id in cancelled:
            self.proposals.pop(call_id, None)

        content = data.get("serverContent", {})

        inp = content.get(
            "inputTranscription", {}
        ).get("text")

        out = content.get(
            "outputTranscription", {}
        ).get("text")

        if inp:
            self.input_parts.append(inp)

        if out:
            self.output_parts.append(out)

        if content.get("interrupted"):
            self.interrupted = True

        if not content.get("turnComplete"):
            return

        if self.active and not self.interrupted:

            if self.text or self.proposals:

                result = checked_d6(
                    self.text,
                    self.proposals.values()
                )

                results = [result] if result else []

                event = self.student.record(
                    task=D6_TASK,
                    text=self.text,
                    reply="".join(self.output_parts),
                    results=results
                )

                # CAMIID_AUDIT_V1

                audit = {
                    "turn": event["turn"],
                    "task": event["task_id"],
                    "student_transcript": self.text,
                    "model_proposals": list(
                        self.proposals.values()
                    ),
                    "final_code": event["D6"],
                    "coding_source": (
                        result["coding_source"]
                        if result else "not_assessed"
                    ),
                    "evidence": event["evidence"],
                    "feedback": event["feedback"],
                    "human_review_required": True
                }

                print(
                    "[CAMIID AUDIT]",
                    json.dumps(
                        audit,
                        ensure_ascii=False
                    ),
                    flush=True
                )

                print(
                    "[CAMIID] D6:", event["D6"],
                    "| UZMAN INCELEMESI GEREKLI",
                    flush=True
                )

                print(
                    "[STUDENT MODEL]",
                    json.dumps(
                        self.student.summary(),
                        ensure_ascii=False
                    ),
                    flush=True
                )

        self.active = True
        self.input_parts.clear()
        self.output_parts.clear()
        self.proposals.clear()
        self.interrupted = False
