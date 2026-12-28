"""Deterministic synthetic tests, not scientific benchmark results."""
from pathlib import Path
import json
import tempfile
import unittest
from unittest.mock import patch
import paper_validation as v
from paper_benchmark_questions import rows

class ValidationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.root=Path(self.temp.name)
    def tearDown(self):
        self.temp.cleanup()
    def jsonl(self,name,values):
        p=self.root/name
        p.write_text("".join(json.dumps(x,ensure_ascii=False)+"\n" for x in values),encoding="utf-8")
        return p
    def test_read_rows_unicode_separators(self):
        values=[{"text":"alpha\u2028beta\u0085gamma\u2029delta"},
                {"text":"literal escaped newline\nnext line"}]
        path=self.jsonl("unicode.jsonl",values)
        self.assertEqual(v.read_rows(path),values)
    def test_read_rows_reports_malformed_physical_line(self):
        p=self.root/"malformed.jsonl"
        p.write_text('{"text":"alpha\u2028beta"}\nnot-json\n',encoding="utf-8")
        with self.assertRaisesRegex(ValueError,"physical line 2"):
            v.read_rows(p)
    def test_draft_counts(self):
        data=rows()
        self.assertEqual(len(data),120)
        self.assertEqual(len({r["question_id"] for r in data}),120)
        self.assertEqual(sum(r["proposed_split"]=="dev" for r in data),25)
        self.assertTrue(all(not r["approved"] and r["answerable"] is None and not r["gold_ids"] for r in data))
    def test_turkish_normalization(self):
        self.assertEqual(v.normalize("İNSAN, IŞIK!"),"insan ışık")
    def test_edit_known(self):
        self.assertEqual(v.edit(["a","b","c"],["a","x"]),2)
        self.assertEqual(v.counts("a b c","a x")["word_errors"],2)
    def test_asr_micro_and_terms(self):
        a=v.asr_metrics([dict(reference="DNA enerji",hypothesis="DNA",key_terms=["DNA"]),
                         dict(reference="ATP",hypothesis="",key_terms=["ATP"])])
        self.assertAlmostEqual(a["wer"],2/3)
        self.assertEqual(a["term_retention"],.5)
    def test_unverified_questions_fail(self):
        p=self.jsonl("draft.jsonl",rows()[:1])
        with self.assertRaises(ValueError):v.question_map(p,True)
    def test_metrics_separate(self):
        a=v.retrieval_metrics({"a","b"},["x","a","z"],3)
        self.assertEqual(a,dict(recall=.5,precision=1/3,hit=1.0,mrr=.5))
        self.assertEqual(v.retrieval_metrics({"a"},[],10)["recall"],0)
    def test_duplicate_rank_rejected(self):
        with self.assertRaises(ValueError):v.retrieval_metrics({"a"},["a","a"],2)
    def test_gold_and_ann(self):
        draft=rows()[0].copy()
        draft["proposed_split"]="test"
        gold={**draft,"approved":True,"reviewer":"synthetic","answerable":True,"gold_ids":["x0","x10"],"expected_claims":["test"]}
        dp=self.jsonl("draft.jsonl",[draft]); gp=self.jsonl("gold.jsonl",[gold])
        ids=[f"x{i}" for i in range(11)]
        (self.root/"chunk_ids.json").write_text(json.dumps(ids))
        ranking={f"{s}_{m}":ids[:10] if m=="exact" else ids[1:] for s in v.STRATEGIES for m in ("exact","hnsw")}
        cp=self.root/"pool.json"; cp.write_text(json.dumps(dict(question_file_sha256=v.sha(dp),records=[dict(question_id=draft["question_id"],rankings=ranking)])))
        with patch.object(v,"PILOT",self.root):
            result=v.score_retrieval(gp,cp,dp)
            self.assertEqual(result["metrics"]["tr_exact@10"]["recall"],.5)
            self.assertEqual(result["ann_overlap"]["tr@10"],.9)
            cp.write_text(json.dumps(dict(question_file_sha256="wrong",records=[])))
            with self.assertRaises(ValueError):v.score_retrieval(gp,cp,dp)
    def test_development_scoring_explicit(self):
        draft=next(r for r in rows() if r["proposed_split"]=="dev")
        gold={**draft,"approved":True,"reviewer":"synthetic","answerable":True,
              "gold_ids":["x0"],"expected_claims":["fixture"]}
        dp=self.jsonl("dev.jsonl",[draft]); gp=self.jsonl("gold.jsonl",[gold])
        ids=[f"x{i}" for i in range(10)]
        (self.root/"chunk_ids.json").write_text(json.dumps(ids))
        ranking={f"{s}_{m}":ids for s in v.STRATEGIES for m in ("exact","hnsw")}
        cp=self.root/"pool.json"
        cp.write_text(json.dumps(dict(question_file_sha256=v.sha(dp),
                                     records=[dict(question_id=draft["question_id"],rankings=ranking)])))
        with patch.object(v,"PILOT",self.root):
            with self.assertRaises(ValueError): v.score_retrieval(gp,cp,dp)
            result=v.score_retrieval(gp,cp,dp,"dev")
            self.assertEqual(result["split"],"dev")
            self.assertEqual(result["n"],1)
            self.assertEqual(result["metrics"]["tr_exact@10"]["recall"],1.0)
    def test_fusion_selection_is_conditional(self):
        audio=self.root/"fixture.wav";audio.write_bytes(b"synthetic")
        sh=v.sha(audio)
        base=dict(split="test",reference_verified=True,same_audio_verified=True,audio_path=str(audio),
                  audio_sha256=sh,gemini_audio_sha256=sh,whisper_audio_sha256=sh,key_terms=["ribozom"])
        path=self.jsonl("asr.jsonl",[
            dict(base,utterance_id="one",reference="ribozom",gemini="ribozom",whisper="ribozom"),
            dict(base,utterance_id="two",reference="ribozom",gemini="dios",whisper="ribozom")])
        with patch("asr_terminology.load_lexicon",return_value={"ribozom"}):
            result=v.score_asr(path)
            self.assertEqual(result["n"],2)
            self.assertEqual(result["selection_coverage"],.5)
            self.assertEqual(result["metrics"]["fusion_selected"]["n"],1)
    def test_audio_hash_mismatch(self):
        audio=self.root/"x";audio.write_bytes(b"x")
        p=self.jsonl("in.jsonl",[dict(split="test",utterance_id="a",reference_verified=True,same_audio_verified=True,
            audio_path=str(audio),audio_sha256="bad",gemini_audio_sha256="bad",whisper_audio_sha256="bad")])
        with patch("asr_terminology.load_lexicon",return_value={"dna"}):
            with self.assertRaises(ValueError):v.score_asr(p)
    def test_claim_grounding(self):
        base=dict(question_id="q1",split="test",reviewed=True,reviewer="synthetic",input_type="written",
                  rag=True,answerable=True,abstained=False,scientifically_correct=True,response="test",retrieved_ids=["e1"])
        path=self.jsonl("claim.jsonl",[dict(base,claims=[dict(claim="c",label="supported",evidence_ids=["e1"]),
                                                   dict(claim="d",label="insufficient",evidence_ids=[])])])
        r=v.score_claims(path)
        self.assertFalse(r["fully_paired"])
        self.assertEqual(r["groups"]["written_rag_True"]["faithfulness"],.5)
        p=self.jsonl("bad.jsonl",[dict(base,claims=[dict(claim="c",label="supported",evidence_ids=["other"])])])
        with self.assertRaises(ValueError):v.score_claims(p)
    def test_performance_failures_and_missing_metrics(self):
        p=self.jsonl("perf.jsonl",[
            dict(split="test",condition="fixed",run_id="1",success=True,first_audio_ms=100,end_to_end_ms=300,sampled_peak_gpu_mib=3500),
            dict(split="test",condition="fixed",run_id="2",success=False)])
        r=v.score_performance(p)["fixed"]
        self.assertEqual(r["success_rate"],.5)
        self.assertEqual(r["timings"]["first_audio_ms"]["p95_ms"],100)
        self.assertIsNone(r["timings"]["retrieval_ms"]["p50_ms"])
    def test_bad_performance_order(self):
        p=self.jsonl("badperf.jsonl",[dict(split="test",condition="x",run_id="1",success=True,first_audio_ms=200,end_to_end_ms=100)])
        with self.assertRaises(ValueError):v.score_performance(p)
    def test_exclusive_output(self):
        with patch.object(v,"OUTPUT",self.root):
            dest=self.root/"out.json"
            v.write(dest,{"fixture":True})
            with self.assertRaises(FileExistsError):v.write(dest,{"fixture":False})
            with self.assertRaises(ValueError):v.write(self.root.parent/"unwanted.json",{})

if __name__=="__main__":
    unittest.main(verbosity=2)
