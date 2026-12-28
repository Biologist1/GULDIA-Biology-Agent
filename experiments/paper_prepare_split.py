"""Prepare a versioned, unlabelled holdout proposal without overwriting v1.

The replacement list is a conservative manual screen against the visible
LOG-020/049/051-053/095 retrieval pilots and public semantic/ASR fixtures.
It is not a claim of exhaustive leakage detection or expert gold review.
"""
import argparse
import collections
import hashlib
import json
from pathlib import Path

from paper_benchmark_questions import rows

ROOT = Path(__file__).resolve().parents[1] / "results/paper_validation"

# Old IDs intentionally retire; new IDs end in -r2. No changes to dev rows.
REPLACEMENTS = {
    "cell-01": ("mitochondria function", "Hücre zarında kolesterol zar akışkanlığını nasıl etkiler?", "How does cholesterol influence membrane fluidity?"),
    "cell-09": ("light-dependent photosynthesis context", "Oluklu bağlantılar komşu hayvan hücreleri arasında iletişimi nasıl sağlar?", "How do gap junctions enable communication between adjacent animal cells?"),
    "genetics-01": ("DNA replication", "Çok alellilik ve poligenik kalıtım arasındaki fark nedir?", "What is the difference between multiple alleles and polygenic inheritance?"),
    "genetics-03": ("DNA replication mechanism", "Bir soy ağacında otozomal çekinik bir özelliğin izlenmesinde hangi örüntüler aranır?", "What patterns indicate an autosomal recessive trait in a pedigree?"),
    "genetics-04": ("protein synthesis process", "Bir popülasyonda alel sıklığı ile genotip sıklığı arasındaki fark nedir?", "What is the difference between allele frequency and genotype frequency in a population?"),
    "genetics-05": ("protein synthesis process", "Pleiotropi ne anlama gelir?", "What does pleiotropy mean?"),
    "genetics-06": ("protein synthesis process", "Epistaz, bir genin fenotip üzerindeki etkisini nasıl değiştirebilir?", "How can epistasis alter the effect of a gene on phenotype?"),
    "genetics-09": ("meiosis chromosome number", "Hardy-Weinberg dengesinin temel varsayımları nelerdir?", "What are the main assumptions of Hardy-Weinberg equilibrium?"),
    "genetics-10": ("meiosis significance", "Orak hücre alelinin heterozigot bireylerde sıtmaya karşı koruyucu etkisi doğal seçilimle nasıl ilişkilidir?", "How is the protective effect of the sickle-cell allele against malaria in heterozygotes related to natural selection?"),
    "metabolism-01": ("ATP energy transfer", "Metabolik yolaklarda geri besleme inhibisyonu nasıl çalışır?", "How does feedback inhibition work in metabolic pathways?"),
    "metabolism-05": ("glycolysis location", "Kofaktör ile koenzim arasındaki ilişki nedir?", "What is the relationship between a cofactor and a coenzyme?"),
    "metabolism-08": ("electron transport / ATP synthesis", "Trigliseritlerin hidrolizi sonucunda hangi bileşenler oluşur?", "What components result from triglyceride hydrolysis?"),
    "metabolism-09": ("proton gradient / ATP synthase", "Yağ asitlerinin beta oksidasyonunda hangi iki karbonlu molekül oluşur?", "Which two-carbon molecule is produced during fatty acid beta oxidation?"),
    "metabolism-10": ("oxygen in cellular respiration", "Amino asitlerin deaminasyonu sırasında amino grubuna ne olur?", "What happens to the amino group during amino acid deamination?"),
    "metabolism-13": ("light-dependent photosynthesis products", "Bir kimyasal tepkimenin ekzergonik olması ne anlama gelir?", "What does it mean for a chemical reaction to be exergonic?"),
    "metabolism-14": ("general photosynthesis pilot", "Laktozun hidrolizi hangi monosakkaritleri oluşturur?", "Which monosaccharides are produced by lactose hydrolysis?"),
    "metabolism-15": ("photosynthesis oxygen source", "Doymuş ve doymamış yağ asitleri yapısal olarak nasıl farklıdır?", "How do saturated and unsaturated fatty acids differ structurally?"),
    "metabolism-16": ("pigment and light absorption", "Kondenzasyon tepkimeleri biyolojik makromoleküllerin oluşumuna nasıl katkı sağlar?", "How do condensation reactions contribute to the formation of biological macromolecules?"),
    "ecology-03": ("ecosystem energy flow", "Popülasyon yoğunluğu ne anlama gelir ve nasıl hesaplanır?", "What does population density mean, and how is it calculated?"),
    "ecology-04": ("energy flow and producers", "Yaşam tablolarındaki yaşa özgü hayatta kalma bilgisi neyi gösterir?", "What does age-specific survivorship in a life table indicate?"),
    "ecology-08": ("prior mutualism semantic fixture", "Kilittaşı türler ekosistem yapısını nasıl etkileyebilir?", "How can keystone species influence ecosystem structure?"),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def prepare(src, dst, manifest):
    # Require untouched generator output; refuse reviewed/edited v1 inputs.
    old = [json.loads(line) for line in src.read_text(encoding="utf-8").splitlines() if line.strip()]
    if old != rows():
        raise ValueError("v1 is not identical to the original draft generator; review changes before proceeding")
    if len({src.resolve(), dst.resolve(), manifest.resolve()}) != 3:
        raise ValueError("Input/output paths must be distinct")
    if any(p.exists() for p in (dst, manifest)):
        raise FileExistsError("An output already exists; originals are not overwritten")
    new, changes = [], []
    for row in old:
        qid = row["question_id"]
        if qid in REPLACEMENTS:
            if row["proposed_split"] != "test" or row["probe_type"] != "ordinary":
                raise ValueError(f"Unexpected split/type: {qid}")
            reason, tr, en = REPLACEMENTS[qid]
            updated = dict(row, question_id=qid + "-r2", question_tr=tr, question_en=en)
            new.append(updated)
            changes.append({"old_id": qid, "new_id": updated["question_id"],
                            "reason": reason, "old_tr": row["question_tr"],
                            "new_tr": tr, "new_en": en})
        else:
            new.append(dict(row))
    def balance(items):
        return collections.Counter((r["topic"], r["proposed_split"]) for r in items)
    if len(changes) != len(REPLACEMENTS) or balance(old) != balance(new):
        raise ValueError("Incomplete replacement or changed topic/split balance")
    for key in ("question_id", "question_tr", "question_en"):
        if len({r[key].casefold().strip() for r in new}) != len(new):
            raise ValueError(f"Duplicate {key} in v2")
    if any(r["approved"] or r["answerable"] is not None or r["gold_ids"] for r in new):
        raise ValueError("Draft must remain unapproved and unlabelled")
    with dst.open("x", encoding="utf-8") as f:
        for row in new:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    summary = {
        "kind": "proposed_holdout_v2_unreviewed",
        "source_sha256": digest(src), "draft_sha256": digest(dst),
        "total": len(new), "counts": dict(collections.Counter(r["proposed_split"] for r in new)),
        "topic_split_counts": {f"{topic}/{split}": n for (topic, split), n in sorted(balance(new).items())},
        "replacements": changes,
        "limitations": [
            "Manual screen against visible prior pilots and public fixtures; private previous ASR recordings/fixtures and remaining near-duplicates still need review.",
            "No corpus search, gold labels, expert approval or final answerability adjudication.",
            "Fictional-identifier probes in dev/test reuse a template and are a separate scope stratum."
        ],
    }
    with manifest.open("x", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input", type=Path, default=ROOT / "draft_questions.jsonl")
    p.add_argument("--output", type=Path, default=ROOT / "draft_questions_v2.jsonl")
    p.add_argument("--manifest", type=Path, default=ROOT / "split_review_v2.json")
    a = p.parse_args()
    for path in (a.input, a.output, a.manifest):
        if not path.resolve().is_relative_to(ROOT.resolve()):
            p.error("All paths must be under local results/paper_validation")
    s = prepare(a.input, a.output, a.manifest)
    print("REPLACEMENTS:", len(s["replacements"]))
    print("TOTAL:", s["total"], "SPLIT:", s["counts"])
    print("DRAFT_SHA256:", s["draft_sha256"])
    print("UNREVIEWED: gold labels and final split approval pending")
    print("SAVED", a.output)
    print("SAVED", a.manifest)


if __name__ == "__main__":
    main()
