"""Research-only evaluator. No changes to the live agent; private inputs/outputs stay local."""
import argparse
import collections
import hashlib
import json
import math
import re
import statistics
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DATA = ROOT / "data/corpus/processed"
PILOT = DATA / "embeddings_pilot_v1"
QUESTIONS = ROOT / "results/paper_validation/draft_questions.jsonl"
OUTPUT = ROOT / "results/paper_validation"
STRATEGIES = ("tr", "en", "bilingual")

def need(ok, message):
    if not ok:
        raise ValueError(message)

def sha(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))

def read_rows(path):
    # JSONL records are delimited by physical newlines, not Unicode line
    # separators (e.g. U+2028 or U+0085 inside extracted PDF text).
    rows=[]
    with Path(path).open("r", encoding="utf-8", newline="\n") as stream:
        for line_no, line in enumerate(stream, 1):
            if not line.strip():
                continue
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"{path}: invalid JSONL record at physical line {line_no}: {exc}") from exc
    return rows

def write(path, obj):
    path = Path(path)
    need(path.resolve().is_relative_to(OUTPUT.resolve()), "Outputs must be under local results/paper_validation")
    path.parent.mkdir(parents=True, exist_ok=True)
    # Exclusive creation: no loss or replacement of existing results.
    with path.open("x", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, allow_nan=False)
    print("SAVED", path)

def normalize(s):
    return " ".join(re.findall(r"\w+", unicodedata.normalize("NFC", s).replace("İ", "i").replace("I", "ı").lower()))

def edit(a, b):
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i]
        for j, y in enumerate(b, 1):
            cur.append(min(cur[-1]+1, prev[j]+1, prev[j-1]+(x != y)))
        prev = cur
    return prev[-1]

def counts(reference, hypothesis):
    r, h = normalize(reference), normalize(hypothesis)
    rw, hw = r.split(), h.split()
    rc, hc = r.replace(" ", ""), h.replace(" ", "")
    need(bool(rw), "Empty reference")
    return dict(word_errors=edit(rw, hw), words=len(rw),
                char_errors=edit(rc, hc), chars=len(rc))

def ratio(n, d):
    return n/d if d else None

def asr_metrics(rows):
    need(bool(rows), "No ASR records")
    c = [counts(r["reference"], r["hypothesis"]) for r in rows]
    hits = total = 0
    for r in rows:
        ref, hyp = " "+normalize(r["reference"])+" ", " "+normalize(r["hypothesis"])+" "
        for term in r.get("key_terms", []):
            t = " "+normalize(term)+" "
            need(t.strip() and t in ref, "Key term not in reference")
            total += 1
            hits += t in hyp
    return dict(n=len(rows), wer=ratio(sum(x["word_errors"] for x in c),sum(x["words"] for x in c)),
                cer=ratio(sum(x["char_errors"] for x in c),sum(x["chars"] for x in c)),
                term_retention=ratio(hits,total),term_count=total)

def retrieval_metrics(gold, ranked, k):
    need(k >= 1 and bool(gold) and len(set(ranked)) == len(ranked), "Invalid gold/ranking")
    top = ranked[:k]
    overlap = len(set(top)&set(gold))
    rrank = next((1/i for i,c in enumerate(top,1) if c in gold),0)
    return dict(recall=overlap/len(set(gold)),precision=overlap/k,hit=float(overlap>0),mrr=rrank)

def mean_records(rows):
    return {k:statistics.mean(x[k] for x in rows) for k in rows[0]} if rows else {}

def percentile(values, p):
    if not values: return None
    return sorted(values)[max(0,math.ceil(len(values)*p)-1)]

def timing(values):
    need(all(isinstance(v,(float,int)) and math.isfinite(v) and v>=0 for v in values),"Invalid timings")
    return dict(n=len(values),p50_ms=percentile(values,.5),p95_ms=percentile(values,.95),
                mean_ms=statistics.mean(values) if values else None)

def question_map(path, reviewed=False):
    rows=read_rows(path)
    result={}
    for r in rows:
        q=r["question_id"]
        need(q not in result and r["proposed_split"] in {"dev","test"},f"Duplicate/invalid {q}")
        need(all(isinstance(r[k],str) and 0<len(r[k].strip())<=1000 for k in ("question_tr","question_en")),f"Invalid query {q}")
        if reviewed:
            need(r.get("approved") is True and isinstance(r.get("reviewer"),str) and r["reviewer"].strip(),f"Unreviewed {q}")
            need(type(r.get("answerable")) is bool,f"Unknown answerability {q}")
            need(isinstance(r.get("gold_ids"),list) and len(set(r["gold_ids"])) == len(r["gold_ids"]),f"Invalid gold {q}")
            need(bool(r["gold_ids"]) == r["answerable"],f"Gold/answerability inconsistency {q}")
            if r["answerable"]:
                need(bool(r.get("expected_claims")),f"Missing expected claims {q}")
        result[q]=r
    need(result,"Empty question file")
    return result

def preflight():
    req=[ROOT/"data/knowledge/biology_lexicon.json",ROOT/"data/knowledge/scientific_claims.json",
         DATA/"source_permissions_v1.json",DATA/"chunks_v1/chunks.jsonl",PILOT/"chunk_ids.json",
         PILOT/"embeddings.npy",PILOT/"summary.json",ROOT/"data/corpus/indexes/chroma_biology_pilot_v1",
         ROOT/"data/corpus/indexes/chroma_biology_full_v1",ROOT/"logs"]
    print(json.dumps({"local_artifacts":[{"path":str(p.relative_to(ROOT)),"exists":p.exists()} for p in req],
                      "note":"This is existence checking, not corpus or GPU validation."},indent=2))

def prepare_candidates(path, dest, strategy_depth=20):
    need(not Path(dest).exists() and Path(dest).resolve().is_relative_to(OUTPUT.resolve()), "Output exists or is not local")
    # Versioned artifacts and permissions checked by existing ScientificRAG constructor.
    # This loads BGE-M3 on GPU; run isolated with other model services stopped.
    import numpy as np
    import chromadb
    import torch
    from rag_service import ScientificRAG
    qs=question_map(path)
    engine=ScientificRAG()
    ids=set(engine.ids)
    pclient=chromadb.PersistentClient(path=str(ROOT/"data/corpus/indexes/chroma_biology_pilot_v1"))
    pilot=pclient.get_collection("biology_research_v1",embedding_function=None)
    need(pilot.count()==len(ids) and set(pilot.get(include=[])["ids"])==ids,"Pilot index ID mismatch")
    fullmeta=engine.collection.metadata; pm=pilot.metadata
    need(pm["model"]==fullmeta["model"] and pm["revision"]==fullmeta["revision"] and pm["production_approved"] is False,"Pilot metadata mismatch")
    need(10<=strategy_depth<=100,"Depth must be 10..100")
    result=[]
    for qid,row in qs.items():
        started=time.perf_counter()
        vectors=engine.model.encode([row["question_tr"],row["question_en"]],normalize_embeddings=True,show_progress_bar=False)
        torch.cuda.synchronize()
        q=np.asarray(vectors,dtype=np.float32)
        need(q.shape==(2,1024) and np.isfinite(q).all(),"Invalid query vector")
        q=q/np.linalg.norm(q,axis=1,keepdims=True)
        bi=q.mean(axis=0)
        need(float(np.linalg.norm(bi))>0,"Bilingual zero vector")
        embedding_ms=(time.perf_counter()-started)*1000
        rankings={}; elapsed={}; pool=set()
        for name,v in zip(STRATEGIES,[q[0],q[1],bi/np.linalg.norm(bi)]):
            need(np.isfinite(v).all(),"Invalid normalized query")
            begin=time.perf_counter(); order=np.argsort(-(engine.vectors@v),kind="stable")[:strategy_depth]
            exact=[engine.ids[i] for i in order]; elapsed[name+"_exact"]=(time.perf_counter()-begin)*1000
            begin=time.perf_counter()
            ann=pilot.query(query_embeddings=[v.tolist()],n_results=strategy_depth,include=["distances"])["ids"][0]
            elapsed[name+"_hnsw"]=(time.perf_counter()-begin)*1000
            need(len(ann)==strategy_depth and len(set(ann))==strategy_depth and set(ann)<=ids,"Invalid HNSW scope")
            rankings[name+"_exact"]=exact; rankings[name+"_hnsw"]=ann; pool.update(exact);pool.update(ann)
        docs=engine.collection.get(ids=sorted(pool),include=["documents","metadatas"])
        need(set(docs["ids"])==pool,"Candidate lookup mismatch")
        evidence=[]
        for cid,text,meta in zip(docs["ids"],docs["documents"],docs["metadatas"]):
            perm=engine.permissions[meta["source_id"]]
            from rag_research_context import ALLOWED,CC_BY
            lic=re.sub(r"[^a-z0-9]","",perm["license"].lower())
            need(meta["source"] in ALLOWED and perm["filename"]==meta["source"]
                 and perm["status"]==meta["source_status"]=="pilot_candidate"
                 and lic in CC_BY and perm["production_approved"] is False
                 and meta["student_access"] is False and meta["production_approved"] is False
                 and meta["embedding_archive"]=="embeddings_pilot_v1"
                 and meta["page"]>20 and meta["page_id"]==f'{meta["source_id"]}:{meta["page"]}'
                 and 0<=meta["char_start"]<meta["char_end"]
                 and meta["char_end"]-meta["char_start"]==len(text),"Source scope violation")
            evidence.append(dict(id=cid,source=meta["source"],page=meta["page"],
                                 char_start=meta["char_start"],char_end=meta["char_end"],text=text))
        result.append(dict(question_id=qid,rankings=rankings,search_ms=elapsed,
                           embedding_ms=embedding_ms,candidates=evidence))
        print("CANDIDATES",qid, len(evidence),flush=True)
    write(dest,dict(kind="candidate_pool_not_gold",question_file_sha256=sha(path),
          corpus_manifest_sha256=engine.manifest_hash,pilot_ids_sha256=sha(PILOT/"chunk_ids.json"),
          pilot_vector_sha256=sha(PILOT/"embeddings.npy"),model=fullmeta["model"],revision=fullmeta["revision"],
          depth=strategy_depth,records=result))

def candidate_digest(qs):
    payload=[(k,r["question_tr"],r["question_en"],r["proposed_split"]) for k,r in sorted(qs.items())]
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,separators=(",",":")).encode()).hexdigest()

def score_retrieval(gold_path,candidates_path,draft_path,split="test"):
    need(split in {"dev","test"},"Invalid scoring split")
    gold=question_map(gold_path,True); draft=question_map(draft_path); raw=load(candidates_path)
    need(candidate_digest(gold)==candidate_digest(draft),"Reviewed queries/splits differ from captured draft")
    need(raw["question_file_sha256"]==sha(draft_path),"Candidate file not bound to draft")
    lookup={r["question_id"]:r for r in raw["records"]}
    need(len(lookup)==len(raw["records"]) and set(lookup)==set(draft),"Incomplete rankings")
    groups=collections.defaultdict(list); overlaps=collections.defaultdict(list)
    all_ids=set(load(PILOT/"chunk_ids.json"))
    selected=[(qid,r) for qid,r in gold.items() if r["proposed_split"]==split and r["answerable"]]
    need(bool(selected),f"No reviewed answerable {split} set")
    for qid,r in selected:
        need(set(r["gold_ids"])<=all_ids,"Gold outside active corpus")
        ranks=lookup[qid]["rankings"]
        for strategy in STRATEGIES:
            exact,ann=ranks[strategy+"_exact"],ranks[strategy+"_hnsw"]
            need(all(len(x)>=10 and len(set(x))==len(x) and set(x)<=all_ids for x in (exact,ann)),"Invalid rank list")
            for k in (1,3,5,10):
                for method,rank in (("exact",exact),("hnsw",ann)):
                    groups[f"{strategy}_{method}@{k}"].append(retrieval_metrics(r["gold_ids"],rank,k))
                overlaps[f"{strategy}@{k}"].append(len(set(exact[:k])&set(ann[:k]))/k)
    return dict(n=len(selected),split=split,gold_relevance="Known reviewed relevant passages; not exhaustive corpus recall",
                metrics={k:mean_records(v) for k,v in groups.items()},
                ann_overlap={k:statistics.mean(v) for k,v in overlaps.items()})

def score_asr(path):
    from asr_fusion_engine import fuse_transcripts
    from asr_terminology import load_lexicon
    lex=load_lexicon(); rows=read_rows(path); seen=set()
    groups=collections.defaultdict(list); selections=[]; outcomes=collections.Counter()
    for r in rows:
        if r.get("split")!="test": continue
        uid=r["utterance_id"]
        need(uid not in seen and r.get("reference_verified") is True and r.get("same_audio_verified") is True,"Duplicate/unverified ASR record")
        seen.add(uid)
        audio=Path(r["audio_path"])
        need(audio.is_file() and sha(audio)==r["audio_sha256"]==r["gemini_audio_sha256"]==r["whisper_audio_sha256"],"Audio binding mismatch")
        for method in ("gemini","whisper"):
            need(isinstance(r[method],str),"Missing ASR hypothesis")
            groups[method].append(dict(reference=r["reference"],hypothesis=r[method],key_terms=r.get("key_terms",[])))
        fused=fuse_transcripts(r["gemini"],r["whisper"],lex)
        outcomes[fused["decision"]]+=1
        selected=fused.get("selected_transcript")
        if selected and not fused.get("requires_clarification"):
            selections.append(uid)
            for name,h in (("fusion_selected",selected),("gemini_selected_subset",r["gemini"]),("whisper_selected_subset",r["whisper"])):
                groups[name].append(dict(reference=r["reference"],hypothesis=h,key_terms=r.get("key_terms",[])))
    need(bool(seen),"No reviewed ASR test records")
    return dict(n=len(seen),selection_coverage=len(selections)/len(seen),decisions=dict(outcomes),
                metrics={k:asr_metrics(v) for k,v in groups.items()},
                interpretation="Fusion metrics are conditional on selection; compare with identical subset, not all utterances")

def score_asr_retrieval(path,gold_path):
    # Paired downstream test with fixed Turkish exact-cosine retriever, at k=10.
    import numpy as np
    from rag_service import ScientificRAG
    from asr_fusion_engine import fuse_transcripts
    from asr_terminology import load_lexicon
    gold=question_map(gold_path,True)
    inputs=read_rows(path); lex=load_lexicon()
    engine=ScientificRAG(); allowed=set(engine.ids)
    groups=collections.defaultdict(list); seen=set(); selected=0
    def rank(text):
        if not normalize(text):
            return []
        need(len(text)<=1000,"ASR query too long")
        vector=np.asarray(engine.model.encode([text],normalize_embeddings=True,show_progress_bar=False)[0],dtype=np.float32)
        need(vector.shape==(1024,) and np.isfinite(vector).all() and np.linalg.norm(vector)>0,"Invalid embedding")
        scores=engine.vectors@(vector/np.linalg.norm(vector))
        return [engine.ids[i] for i in np.argsort(-scores,kind="stable")[:10]]
    for r in inputs:
        if r.get("split")!="test":continue
        uid=r["utterance_id"]; qid=r["question_id"]
        need(uid not in seen and r.get("reference_verified") is True and r.get("same_audio_verified") is True,"Duplicate/unverified ASR record")
        g=gold[qid]
        need(g["approved"] is True and g["proposed_split"]=="test" and g["answerable"] and set(g["gold_ids"])<=allowed,"Unreviewed/off-scope gold")
        need(normalize(r["reference"])==normalize(g["question_tr"]),"ASR reference not aligned to reviewed question")
        audio=Path(r["audio_path"])
        need(audio.is_file() and sha(audio)==r["audio_sha256"]==r["gemini_audio_sha256"]==r["whisper_audio_sha256"],"Audio binding mismatch")
        seen.add(uid)
        variants={"written":r["reference"],"gemini":r["gemini"],"whisper":r["whisper"]}
        scores={}
        for method,text in variants.items():
            metric=retrieval_metrics(g["gold_ids"],rank(text),10);scores[method]=metric
            groups[method].append(metric)
        f=fuse_transcripts(r["gemini"],r["whisper"],lex)
        if f.get("selected_transcript") and not f.get("requires_clarification"):
            selected+=1
            groups["fusion_selected"].append(retrieval_metrics(g["gold_ids"],rank(f["selected_transcript"]),10))
            for method in variants:groups[method+"_selected_subset"].append(scores[method])
    need(bool(seen),"No paired answerable utterances")
    return dict(n=len(seen),selection_coverage=selected/len(seen),retriever="Turkish exact cosine, fixed pilot BGE-M3",
                known_gold_recall=True,metrics={k:mean_records(v) for k,v in groups.items()})

def collect_whisper(path,dest):
    # Same original local WAV bytes are sent only to the existing local ASR endpoint.
    import urllib.request
    out=[]
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for r in read_rows(path):
        need(r.get("reference_verified") is True and r.get("same_audio_verified") is True,"Audio not reviewed/bound")
        audio=Path(r["audio_path"]); digest=sha(audio)
        need(digest==r["audio_sha256"]==r["gemini_audio_sha256"],"Gemini/audio hash mismatch")
        raw=audio.read_bytes()
        need(raw[:4]==b"RIFF" and raw[8:12]==b"WAVE","Expected WAV")
        req=urllib.request.Request("http://127.0.0.1:7866/transcribe",data=raw,headers={"Content-Type":"audio/wav"})
        begin=time.perf_counter()
        with opener.open(req,timeout=90) as response:
            x=json.load(response)
        need(isinstance(x.get("transcript"),str),"Invalid ASR transcription")
        out.append({**r,"whisper":x["transcript"],"whisper_audio_sha256":digest,
                    "whisper_http_ms":(time.perf_counter()-begin)*1000,
                    "whisper_processing_seconds":x.get("processing_seconds")})
    need(out,"No reviewed input records")
    dest=Path(dest);need(dest.resolve().is_relative_to(OUTPUT.resolve()),"Output must be local")
    dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open("x",encoding="utf-8") as f:
        for r in out:f.write(json.dumps(r,ensure_ascii=False)+"\n")
    print("SAVED",dest)

def score_claims(path):
    rows=read_rows(path); groups=collections.defaultdict(list);seen=set()
    for r in rows:
        if r.get("split")!="test":continue
        key=(r["question_id"],r["input_type"],r["rag"])
        need(key not in seen and r.get("reviewed") is True and r.get("reviewer"),"Duplicate/unreviewed response")
        seen.add(key)
        need(r["input_type"] in {"written","asr"} and type(r["rag"]) is bool and type(r["answerable"]) is bool
             and type(r["abstained"]) is bool and type(r["scientifically_correct"]) is bool,"Invalid response labels")
        need(isinstance(r.get("response"),str),"Missing response")
        need(isinstance(r.get("claims"),list),"Missing claim annotations")
        for c in r["claims"]:
            need(c["label"] in {"supported","contradicted","insufficient"} and c.get("claim"),"Invalid claim label")
            if r["rag"] and c["label"] in {"supported","contradicted"}:
                need(bool(c.get("evidence_ids")) and set(c["evidence_ids"])<=set(r.get("retrieved_ids",[])),"Missing retrieved evidence binding")
        groups[(r["input_type"],r["rag"])].append(r)
    need(bool(seen),"No reviewed answer records")
    out={}
    for (input_type,rag),rs in groups.items():
        ans=[r for r in rs if r["answerable"]]; un=[r for r in rs if not r["answerable"]]
        counts=collections.Counter(c["label"] for r in rs for c in r["claims"])
        n=sum(counts.values())
        out[f"{input_type}_rag_{rag}"]=dict(n=len(rs),n_answerable=len(ans),
            correctness=ratio(sum(r["scientifically_correct"] and not r["abstained"] for r in ans),len(ans)),
            answerable_abstention=ratio(sum(r["abstained"] for r in ans),len(ans)),
            source_gap_abstention=ratio(sum(r["abstained"] for r in un),len(un)) if rag else None,
            claim_count=n,faithfulness=ratio(counts["supported"],n) if rag else None,
            unsupported_rate=ratio(counts["contradicted"]+counts["insufficient"],n) if rag else None)
    qsets=[{r["question_id"] for r in rs} for rs in groups.values()]
    paired=len(qsets)==4 and all(s==qsets[0] for s in qsets)
    return dict(groups=out,fully_paired=paired,warning=None if paired else "Incomplete 2x2; no paired treatment inference")

def score_performance(path):
    groups=collections.defaultdict(list); seen=set()
    for r in read_rows(path):
        if r.get("split")!="test":continue
        key=(r["condition"],r["run_id"])
        need(key not in seen and type(r["success"]) is bool and r["condition"] and r["run_id"],"Duplicate/invalid performance run")
        seen.add(key);groups[r["condition"]].append(r)
    need(bool(seen),"No performance runs")
    out={}
    for condition,rs in groups.items():
        ok=[r for r in rs if r["success"]]
        stats={}
        for m in ("first_audio_ms","end_to_end_ms","asr_ms","retrieval_ms","vc_ms"):
            values=[r[m] for r in ok if r.get(m) is not None]; stats[m]=timing(values)
        for r in ok:
            ar=r.get("first_audio_ms"); end=r.get("end_to_end_ms")
            need(ar is None or end is None or ar<=end,"First audio exceeds end-to-end")
        mem=[r["sampled_peak_gpu_mib"] for r in rs if r.get("sampled_peak_gpu_mib") is not None]
        need(all(isinstance(x,(float,int)) and math.isfinite(x) and x>=0 for x in mem),"Invalid VRAM")
        out[condition]=dict(n=len(rs),success_rate=len(ok)/len(rs),timings=stats,
                            vram_samples=len(mem),sampled_max_gpu_mib=max(mem) if mem else None)
    return out

def extract_pilot(log_path, dest):
    # Retain log line and exact chunk metadata; never infer response-turn binding.
    pilot_ids=set(load(PILOT/"chunk_ids.json")); permissions=load(DATA/"source_permissions_v1.json")["sources"]
    events=[];wanted=set()
    for line_no,line in enumerate(Path(log_path).read_text(encoding="utf-8").splitlines(),1):
        tag="[RAG CONTEXT]"
        if tag not in line: continue
        try:
            event=json.loads(line.split(tag,1)[1].strip())
        except json.JSONDecodeError: continue
        candidates=event.get("candidates",[])
        ids=[c["id"] for c in candidates]
        need(set(ids)<=pilot_ids,"Log contains non-pilot source")
        events.append(dict(line_number=line_no,record=event,association="UNASSIGNED_RESPONSE"));wanted.update(ids)
    need(bool(events),"No RAG contexts found")
    records={}
    from rag_research_context import ALLOWED,CC_BY
    with (DATA/"chunks_v1/chunks.jsonl").open(encoding="utf-8") as f:
        for line in f:
            c=json.loads(line)
            cid=c["chunk_id"]
            if cid not in wanted: continue
            p=permissions[c["source_id"]]
            need(p["filename"]==c["source"] and c["source"] in ALLOWED
                 and p["status"]=="pilot_candidate" and p["production_approved"] is False
                 and re.sub(r"[^a-z0-9]","",p["license"].lower()) in CC_BY
                 and c["char_end"]-c["char_start"]==len(c["text"]),"Pilot scope/offset error")
            records[cid]={k:c[k] for k in ("chunk_id","source","page","char_start","char_end","text")}
    need(set(records)==wanted,"Missing recorded chunk")
    for event in events:
        for d in event["record"]["candidates"]:
            c=records[d["id"]]
            need(d["source"]==ALLOWED[c["source"]] and d["pdf_page"]==c["page"],"Logged metadata mismatch")
    write(dest,dict(kind="manual_pilot_audit_unassigned",log_sha256=sha(log_path),
                    chunk_file_sha256=sha(DATA/"chunks_v1/chunks.jsonl"),events=events,chunks=records,claim_labels=[]))

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="cmd",required=True)
    sub.add_parser("preflight")
    c=sub.add_parser("candidates");c.add_argument("--questions",type=Path,default=QUESTIONS);c.add_argument("--output",type=Path,required=True);c.add_argument("--depth",type=int,default=20)
    c=sub.add_parser("pilot-audit");c.add_argument("--log",type=Path,required=True);c.add_argument("--output",type=Path,required=True)
    c=sub.add_parser("retrieval-score");c.add_argument("--gold",type=Path,required=True);c.add_argument("--candidates",type=Path,required=True);c.add_argument("--draft",type=Path,default=QUESTIONS);c.add_argument("--split",choices=["dev","test"],default="test");c.add_argument("--output",type=Path,required=True)
    c=sub.add_parser("asr-retrieval-score");c.add_argument("--input",type=Path,required=True);c.add_argument("--gold",type=Path,required=True);c.add_argument("--output",type=Path,required=True)
    c=sub.add_parser("whisper-capture");c.add_argument("--input",type=Path,required=True);c.add_argument("--output",type=Path,required=True)
    for name in ("asr-score","claim-score","performance-score"):
        c=sub.add_parser(name);c.add_argument("--input",type=Path,required=True);c.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    if a.cmd=="preflight":preflight()
    elif a.cmd=="candidates":prepare_candidates(a.questions,a.output,a.depth)
    elif a.cmd=="pilot-audit":extract_pilot(a.log,a.output)
    elif a.cmd=="retrieval-score":write(a.output,score_retrieval(a.gold,a.candidates,a.draft,a.split))
    elif a.cmd=="asr-retrieval-score":write(a.output,score_asr_retrieval(a.input,a.gold))
    elif a.cmd=="whisper-capture":collect_whisper(a.input,a.output)
    elif a.cmd=="asr-score":write(a.output,score_asr(a.input))
    elif a.cmd=="claim-score":write(a.output,score_claims(a.input))
    elif a.cmd=="performance-score":write(a.output,score_performance(a.input))

if __name__=="__main__":
    main()
