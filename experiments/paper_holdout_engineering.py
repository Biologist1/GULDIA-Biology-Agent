"""Locked, unlabelled holdout engineering capture, not scientific gold scoring.

Uses the already proposed v2 split (95 held-out questions), all six previously
defined retrieval conditions, no relevance labels or tuning. Exact/HNSW
ranking agreement and timing only. Candidate text stays in local results.
"""
import argparse
import collections
import hashlib
import json
import math
import statistics
from pathlib import Path

import paper_validation as v
from paper_ai_review_v3 import EXPECTED

DRAFT_SHA = "62db6efa963f12c8816eee11a73e22701a6611a5441005aa948b46192ada335e"
DEPTH = 20
KS = (1,3,5,10)
CONDS = tuple(f"{s}_{m}" for s in v.STRATEGIES for m in ("exact","hnsw"))
META = ("corpus_manifest_sha256","pilot_ids_sha256","pilot_vector_sha256","model","revision","depth")


def ensure_output(path):
    v.need(path.resolve().is_relative_to(v.OUTPUT.resolve()),"Output must stay in local paper_validation")


def write_once_or_verify(path,obj):
    ensure_output(path)
    if path.exists():
        v.need(v.load(path)==obj,"Existing output differs; preserved: "+str(path))
        print("VERIFIED",path)
    else:
        v.write(path,obj)


def freeze_questions(draft,out):
    v.need(v.sha(draft)==DRAFT_SHA,"Full v2 split hash changed")
    rows=v.read_rows(draft)
    qs=v.question_map(draft)
    v.need(len(rows)==len(qs)==120,"Unexpected full split")
    counts=collections.Counter(q["proposed_split"] for q in rows)
    v.need(counts=={"dev":25,"test":95},"Unexpected split counts")
    v.need(all(q.get("approved") is False and q.get("answerable") is None and not q.get("gold_ids") for q in rows),
           "Expected the original unlabelled proposal")
    test=[q for q in rows if q["proposed_split"]=="test"]
    strata=collections.Counter(q["probe_type"] for q in test)
    v.need(strata=={"ordinary":80,"fictional_identifier":7,"specialized_scope_candidate":8},"Unexpected test strata")
    # Match generator JSONL serialization exactly; existing files are never overwritten.
    data="".join(json.dumps(q,ensure_ascii=False)+"\n" for q in test).encode("utf-8")
    ensure_output(out)
    if out.exists():
        v.need(out.read_bytes()==data,"Existing test question file differs; preserved")
        print("VERIFIED",out)
    else:
        out.parent.mkdir(parents=True,exist_ok=True)
        with out.open("xb") as f:f.write(data)
        print("SAVED",out)
    return {q["question_id"]:q for q in test}


def plan_for(draft,test,dev_pool,dev_state):
    v.need(v.sha(dev_pool)==EXPECTED["pool_sha256"],"Dev pool changed")
    d=v.load(dev_pool);s=v.load(dev_state)
    v.need(s.get("binding")==EXPECTED and s.get("provenance",{}).get("review_version")==4,"Expected V4 development state")
    v.need(d.get("kind")=="candidate_pool_not_gold" and d["depth"]==DEPTH,"Unexpected dev pool")
    v.need(set(r["question_id"] for r in d["records"])==set(s["reviews"]),"Dev state/pool mismatch")
    qs=v.question_map(test);v.need(set(qs).isdisjoint(s["reviews"]),"Split overlap")
    return {
        "kind":"locked_engineering_only_holdout_plan_not_gold",
        "split_status":"original v2 proposal; final scientific approval pending",
        "full_split_sha256":v.sha(draft),"test_question_file_sha256":v.sha(test),
        "dev_pool_sha256":v.sha(dev_pool),"dev_v4_state_sha256":v.sha(dev_state),
        "conditions":list(CONDS),"retrieval_depth":DEPTH,"agreement_k":list(KS),
        "holdout_questions":len(qs),
        "strata":dict(collections.Counter(q["probe_type"] for q in qs.values())),
        "snapshot":{k:d[k] for k in META},
        "fixed_policy":"All six pre-existing conditions, no selection or tuning based on test output. Test relevance/claim labels and final scientific approval remain pending.",
        "metric_scope":"One capture per question; shared Turkish/English embedding batch latency; exact/HNSW overlap compares ranks rather than scientific relevance. No precision/recall/faithfulness scoring.",
    }


def verify_local_snapshot(plan):
    snapshot=plan["snapshot"]
    for k,path in (("corpus_manifest_sha256",v.DATA/"source_permissions_v1.json"),
                   ("pilot_ids_sha256",v.PILOT/"chunk_ids.json"),
                   ("pilot_vector_sha256",v.PILOT/"embeddings.npy")):
        v.need(v.sha(path)==snapshot[k],"Corpus snapshot changed: "+k)
    ids=set(v.load(v.PILOT/"chunk_ids.json"))
    v.need(len(ids)==6793,"Active pilot size mismatch")
    return ids


def report(questions,pool,plan,ids,pool_sha):
    v.need(pool["kind"]=="candidate_pool_not_gold" and pool["question_file_sha256"]==plan["test_question_file_sha256"],
           "Candidate file not bound to test questions")
    v.need(all(pool[k]==plan["snapshot"][k] for k in META),"Candidate snapshot differs from development snapshot")
    byq={r["question_id"]:r for r in pool["records"]}
    v.need(len(byq)==len(pool["records"]) and set(byq)==set(questions),"Incomplete held-out rankings")
    for qid,r in byq.items():
        ranks=r["rankings"]
        v.need(set(ranks)==set(r["search_ms"])==set(CONDS),"Unexpected retrieval conditions")
        for name in CONDS:
            a=ranks[name]
            v.need(len(a)==len(set(a))==DEPTH and set(a)<=ids,"Invalid rank list: "+qid)
        label_ids={c["id"] for c in r["candidates"]}
        v.need(len(label_ids)==len(r["candidates"]) and label_ids==set().union(*(set(ranks[c]) for c in CONDS)),"Candidate union mismatch")
        v.need(all(isinstance(c["text"],str) and c["char_end"]-c["char_start"]==len(c["text"]) for c in r["candidates"]),"Invalid evidence record")
        v.timing([r["embedding_ms"],*r["search_ms"].values()])
    groups={"all":list(byq)}
    for typ in ("ordinary","fictional_identifier","specialized_scope_candidate"):
        groups[typ]=[qid for qid in byq if questions[qid]["probe_type"]==typ]
    result={}
    for group,qids in groups.items():
        rows=[byq[qid] for qid in qids]
        v.need(bool(rows),"Empty stratum")
        overlap={}
        for strategy in v.STRATEGIES:
            pairs=[(r["rankings"][strategy+"_exact"],r["rankings"][strategy+"_hnsw"]) for r in rows]
            overlap[strategy]={f"overlap@{k}":statistics.mean(len(set(a[:k])&set(b[:k]))/k for a,b in pairs) for k in KS}
            overlap[strategy]["top1_count"]=sum(a[0]==b[0] for a,b in pairs)
        result[group]={
            "n":len(rows),
            "candidate_pair_occurrences":sum(len(r["candidates"]) for r in rows),
            "unique_candidate_chunks":len({c["id"] for r in rows for c in r["candidates"]}),
            "embedding_batch_ms":v.timing([r["embedding_ms"] for r in rows]),
            "search_ms":{c:v.timing([r["search_ms"][c] for r in rows]) for c in CONDS},
            "ann_overlap":overlap,
        }
    return {"kind":"holdout_engineering_metrics_not_gold","candidate_file_sha256":pool_sha,
            "plan":plan,"strata":result,
            "limitations":["ANN overlap is agreement with exact vector search, not scientific accuracy.",
                           "Timing is one shared embedding batch and one search per condition per question, not end-to-end audio latency or repeated stress testing.",
                           "Holdout proposal remains unapproved; no gold labels or pedagogical/learning claims."]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--draft",type=Path,default=v.OUTPUT/"draft_questions_v2.jsonl")
    p.add_argument("--dev-pool",type=Path,default=v.OUTPUT/"dev_candidates_v2.json")
    p.add_argument("--dev-state",type=Path,default=v.OUTPUT/"dev_review_working_v4.json")
    p.add_argument("--test-questions",type=Path,default=v.OUTPUT/"test_questions_v2.jsonl")
    p.add_argument("--plan",type=Path,default=v.OUTPUT/"test_engineering_plan_v1.json")
    p.add_argument("--candidates",type=Path,default=v.OUTPUT/"test_candidates_v2.json")
    p.add_argument("--summary",type=Path,default=v.OUTPUT/"test_engineering_summary_v1.json")
    p.add_argument("--plan-only",action="store_true",help="Freeze deterministic test question subset and plan without loading GPU")
    a=p.parse_args()
    qs=freeze_questions(a.draft,a.test_questions)
    plan=plan_for(a.draft,a.test_questions,a.dev_pool,a.dev_state)
    write_once_or_verify(a.plan,plan)
    if a.plan_only:
        print("LOCKED PROPOSAL",len(qs),"questions; no candidate retrieval performed")
        return
    ids=verify_local_snapshot(plan)
    ensure_output(a.candidates)
    if not a.candidates.exists():
        v.prepare_candidates(a.test_questions,a.candidates,DEPTH)
    else:
        print("USING EXISTING CAPTURE FOR VALIDATION",a.candidates)
    pool=v.load(a.candidates)
    result=report(qs,pool,plan,ids,v.sha(a.candidates))
    write_once_or_verify(a.summary,result)
    allr=result["strata"]["all"]
    print("HOLDOUT",allr["n"],"CANDIDATE PAIRS",allr["candidate_pair_occurrences"])
    print("EMBEDDING BATCH",json.dumps(allr["embedding_batch_ms"]))
    for name,x in allr["ann_overlap"].items():
        print(name,"ANN OVERLAP@10",round(100*x["overlap@10"],3),"% TOP1",x["top1_count"],"/",allr["n"])
    for name,x in allr["search_ms"].items():
        print(name,"MEDIAN",round(x["p50_ms"],3),"P95",round(x["p95_ms"],3),"ms")
    print("ENGINEERING METRICS ONLY — NOT GOLD, NO RELEVANCE SCORING")

if __name__=="__main__":
    main()
