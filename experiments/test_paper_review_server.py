"""Synthetic tests only; no real reviewer decisions or corpus data."""
import json
import tempfile
import unittest
from pathlib import Path

import paper_validation as v
from paper_review_server import Review
from paper_benchmark_questions import rows


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        p = Path(self.tmp.name)
        self.draft, self.pool, self.state, self.out = [p / x for x in ("draft.jsonl", "pool.json", "state.json", "gold.jsonl")]
        self.q = next(x for x in rows() if x["proposed_split"] == "dev")
        self.qid = self.q["question_id"]
        self.draft.write_text(json.dumps(self.q) + "\n")
        self.docs = {str(i): {"id": str(i), "source": "fixture.pdf", "page": i,
                            "char_start": 0, "char_end": 7, "text": "fixture"} for i in range(21)}
        ranks = {f"{s}_{m}": list(self.docs)[:20] for s in v.STRATEGIES for m in ("exact", "hnsw")}
        self.pool.write_text(json.dumps({"question_file_sha256": v.sha(self.draft), "kind": "candidate_pool_not_gold",
                                        "depth": 20, "records": [{"question_id": self.qid, "rankings": ranks,
                                        "candidates": [self.docs[x] for x in list(self.docs)[:20]]}]}))
        self.review = self.make()
    def tearDown(self):
        self.tmp.cleanup()
    def make(self):
        return Review(self.draft, self.pool, self.state, self.out, self.docs)
    def full(self):
        return {"reviewer": "synthetic", "answerable": True,
                "labels": {**{x: "irrelevant" for x in self.review.pools[self.qid]}, "20": "relevant"},
                "expected_claims": ["fixture assertion"], "key_terms": [],
                "search_note": "synthetic search", "search_checked": True, "approved": True}
    def test_blind_and_search(self):
        q = self.review.question(self.qid)
        self.assertNotIn("rankings", q)
        self.assertEqual(len(q["candidates"]), 20)
        self.assertEqual(self.review.search("fixture")["total"], 21)
    def test_unreviewed_export(self):
        with self.assertRaises(ValueError):
            self.review.export()
    def test_incomplete_approval(self):
        d = self.full()
        d["labels"].pop("0")
        with self.assertRaises(ValueError):
            self.review.save(self.qid, d)
        self.assertFalse(self.state.exists())
    def test_no_outside_search(self):
        d = self.full()
        d["search_checked"] = False
        with self.assertRaises(ValueError):
            self.review.save(self.qid, d)
    def test_reopen_export_exclusive(self):
        self.review.save(self.qid, self.full())
        reopened = self.make()
        self.assertTrue(reopened.overview()[0]["done"])
        reopened.export()
        row = v.question_map(self.out, reviewed=True)[self.qid]
        self.assertEqual(row["gold_ids"], ["20"])
        with self.assertRaises(FileExistsError):
            reopened.export()
    def test_reject_other_corpus(self):
        d = self.full(); d["labels"]["not-in-pilot"] = "relevant"
        with self.assertRaises(ValueError):
            self.review.save(self.qid, d)
    def test_bad_answerability(self):
        d = self.full(); d["answerable"] = False
        with self.assertRaises(ValueError):
            self.review.save(self.qid, d)
    def test_pool_hash_mismatch(self):
        self.draft.write_text(self.draft.read_text() + "\n")
        with self.assertRaises(ValueError):
            self.make()

if __name__ == "__main__":
    unittest.main(verbosity=2)
