"""Loopback-only, blinded development-pool relevance review; no model calls.

Annotations stay in results/paper_validation. Expert decisions are explicit.
Search is a case-insensitive substring search over the active pilot corpus,
not a proof of absence or exhaustive relevance assessment.
"""
import argparse
import hashlib
import json
import os
import re
import secrets
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

import paper_validation as v
from rag_research_context import ALLOWED, CC_BY

ROOT = v.ROOT
OUT = v.OUTPUT
FIELDS = ("approved", "answerable", "gold_ids", "expected_claims", "key_terms", "reviewer")
LABELS = {"relevant", "irrelevant", "uncertain"}


def atomic_json(path, payload):
    tmp = path.with_name(path.name + "." + secrets.token_hex(6) + ".tmp")
    try:
        with tmp.open("x", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        os.replace(tmp, path)
    finally:
        if tmp.exists():
            tmp.unlink()


def load_active():
    ids = set(v.load(v.PILOT / "chunk_ids.json"))
    perms = v.load(v.DATA / "source_permissions_v1.json")["sources"]
    docs = {}
    for c in v.read_rows(v.DATA / "chunks_v1/chunks.jsonl"):
        cid = c["chunk_id"]
        if cid not in ids:
            continue
        p = perms[c["source_id"]]
        v.need(cid not in docs and c["source"] in ALLOWED
               and p["filename"] == c["source"]
               and p["status"] == "pilot_candidate"
               and p["production_approved"] is False
               and re.sub(r"[^a-z0-9]", "", p["license"].lower()) in CC_BY
               and c["char_end"] - c["char_start"] == len(c["text"]), "Corpus scope mismatch")
        docs[cid] = {"id": cid, **{k: c[k] for k in
                                  ("source", "page", "char_start", "char_end", "text")}}
    v.need(set(docs) == ids, "Active corpus IDs mismatch")
    return docs


class Review:
    def __init__(self, draft, pool, state, export, docs):
        self.questions = v.question_map(draft)
        self.docs = docs
        self.state_path, self.export_path = state, export
        raw = v.load(pool)
        v.need(raw["question_file_sha256"] == v.sha(draft), "Draft/pool hash mismatch")
        v.need(raw.get("kind") == "candidate_pool_not_gold", "Unexpected pool type")
        v.need(all(q["proposed_split"] == "dev" for q in self.questions.values()), "Only development data allowed")
        v.need(raw["depth"] == 20, "Unexpected depth")
        self.pools = {}
        for rec in raw["records"]:
            qid = rec["question_id"]
            v.need(qid in self.questions and qid not in self.pools, "Question mismatch")
            ranks = rec["rankings"]
            expected = {f"{s}_{m}" for s in v.STRATEGIES for m in ("exact", "hnsw")}
            v.need(set(ranks) == expected, "Ranking strategy mismatch")
            v.need(all(len(r) == len(set(r)) == raw["depth"] and set(r) <= docs.keys() for r in ranks.values()), "Ranking integrity error")
            cids = {c["id"] for c in rec["candidates"]}
            v.need(len(cids) == len(rec["candidates"]) and cids == set().union(*map(set, ranks.values())), "Pool mismatch")
            for c in rec["candidates"]:
                v.need(c == docs[c["id"]], "Candidate content changed")
            # Deterministic order independent of ranking and strategy.
            self.pools[qid] = sorted(cids, key=lambda c: hashlib.sha256((qid + ":" + c).encode()).digest())
        v.need(set(self.pools) == set(self.questions), "Incomplete pool")
        self.binding = {"draft_sha256": v.sha(draft), "pool_sha256": v.sha(pool)}
        self.state = {"binding": self.binding, "reviews": {}}
        if state.exists():
            prior = v.load(state)
            v.need(prior["binding"] == self.binding, "Progress belongs to a different dataset")
            v.need(set(prior["reviews"]) <= self.questions.keys(), "Unexpected saved question")
            self.state = prior

    def overview(self):
        return [{"id": qid, "question_tr": q["question_tr"],
                 "probe": q["probe_type"], "count": len(self.pools[qid]),
                 "done": self.state["reviews"].get(qid, {}).get("approved", False)}
                for qid, q in self.questions.items()]

    def question(self, qid):
        q = self.questions[qid]
        saved = self.state["reviews"].get(qid, {})
        extras = [c for c in saved.get("labels", {}) if c not in self.pools[qid]]
        return {"question": q, "review": saved,
                "candidates": [self.docs[c] for c in self.pools[qid]],
                "extra": [self.docs[c] for c in extras]}

    def search(self, term):
        terms = [x.strip().casefold() for x in term.split("|") if x.strip()]
        v.need(terms and all(len(x) >= 2 for x in terms), "Enter at least two characters per term")
        found = [c for c in self.docs.values() if all(x in c["text"].casefold() for x in terms)]
        found.sort(key=lambda c: (c["source"], c["page"], c["char_start"]))
        return {"total": len(found), "results": found[:50]}

    def save(self, qid, data):
        v.need(qid in self.questions, "Unknown question")
        labels = data.get("labels", {})
        v.need(isinstance(labels, dict) and set(labels) <= self.docs.keys()
               and set(labels.values()) <= LABELS, "Invalid passage labels")
        # A reviewer may save incomplete work and later edit it.
        reviewer = str(data.get("reviewer", "")).strip()[:200]
        answer = data.get("answerable")
        v.need(answer is None or type(answer) is bool, "Invalid answerability")
        claims = data.get("expected_claims", [])
        terms = data.get("key_terms", [])
        v.need(isinstance(claims, list) and isinstance(terms, list)
               and all(isinstance(x, str) and x.strip() for x in claims + terms), "Invalid claim/term list")
        reference = " " + v.normalize(self.questions[qid]["question_tr"]) + " "
        v.need(all(" " + v.normalize(t) + " " in reference for t in terms),
               "Key terms must occur in the Turkish question")
        note = str(data.get("search_note", "")).strip()[:5000]
        if data.get("approved") is True:
            v.need(reviewer and type(answer) is bool and data.get("search_checked") is True and note,
                   "Expert name, answerability and outside-pool search note are required")
            v.need(set(self.pools[qid]) <= labels.keys() and "uncertain" not in labels.values(),
                   "Review every pooled candidate and resolve uncertain labels first")
            relevant = [c for c, val in labels.items() if val == "relevant"]
            v.need(bool(relevant) == answer, "Answerability and relevance labels conflict")
            v.need(not answer or bool(claims), "Answerable questions require expected claims")
        saved = {"reviewer": reviewer, "answerable": answer, "labels": labels,
                 "expected_claims": claims, "key_terms": terms, "search_note": note,
                 "search_checked": data.get("search_checked") is True,
                 "approved": data.get("approved") is True}
        # Only report successful persistence after atomic file write.
        updated = {**self.state, "reviews": {**self.state["reviews"], qid: saved}}
        atomic_json(self.state_path, updated)
        self.state = updated
        return saved

    def export(self):
        rows = []
        for qid, q in self.questions.items():
            saved = self.state["reviews"].get(qid, {})
            v.need(saved.get("approved") is True, "All questions must be explicitly approved before gold export")
            # Revalidate restored state upon export without relying on client-side display.
            labels = saved["labels"]
            self.save(qid, saved)
            row = dict(q)
            row.update({k: saved[k] for k in FIELDS if k != "gold_ids"})
            row["gold_ids"] = sorted(c for c, lab in labels.items() if lab == "relevant")
            rows.append(row)
        with self.export_path.open("x", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
        return str(self.export_path)


HTML = r"""<!doctype html>
<html lang="tr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GÜLDİA | Geliştirme kümesi kanıt incelemesi</title>
<style>
:root{color-scheme:light;font:16px system-ui;color:#172626;background:#f4f6f5}
body{max-width:1160px;margin:0 auto;padding:24px 20px 64px}h1{font-size:1.6rem;margin:0 0 12px}h2{font-size:1.2rem;margin:0 0 10px}header{position:sticky;top:0;background:#f4f6f5;padding:12px 0;z-index:2;border-bottom:1px solid #d6deda}button,input,select,textarea{font:inherit;border:1px solid #aebdb6;border-radius:6px;padding:8px;color:inherit;background:white}button{cursor:pointer;font-weight:600}button.primary{background:#175c4d;color:white;border-color:#175c4d}button:disabled{opacity:.45;cursor:not-allowed}label{display:block;margin:8px 0;font-weight:600}textarea{width:100%;box-sizing:border-box;min-height:76px}section,article{background:white;padding:18px;margin:14px 0;border:1px solid #d6deda;border-radius:8px}.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}.row select{min-width:220px;max-width:100%}.text{white-space:pre-wrap;line-height:1.5;overflow-wrap:anywhere}.small{font-size:.86rem;color:#526661}.selected{background:#e3f3eb;border-color:#20896c}.irrelevant{background:#f0f1f2;border-color:#879298}.uncertain{background:#fff4d0;border-color:#9b791c}.status{min-height:24px;font-weight:600}input[type=checkbox]{width:18px;height:18px} .wide{width:min(100%,600px)}
</style>
<header><h1>GÜLDİA — Pasaj değerlendirme</h1><div class="row"><select id="question"></select><button id="prev">Önceki</button><button id="next">Sonraki</button><span id="progress" class="small"></span></div><div class="row" style="margin-top:8px"><button id="topSave" class="primary">Taslağı kaydet</button><button id="topApprove">Uzman onayıyla kaydet</button><span id="topStatus" class="status" role="status" aria-live="polite">Yükleniyor…</span></div></header>
<main><section><h2 id="tr"></h2><p id="en" class="small"></p><div id="passageProgress" class="small"></div><label>Değerlendiren uzman <input id="reviewer" placeholder="Ad / değerlendiren kodu"></label><p>Pasajın bir bilimsel iddiayı doğrudan destekleyip desteklemediğini değerlendir. Soru seçenekleri tek başına doğru bilgi sayılmaz. Kaynak adayları sıralamadan bağımsız karışık gösterilir.</p></section>
<section><h2>Getirilen adaylar</h2><label><input type="checkbox" id="onlyUncertain"> Yalnızca kararsız / etiketsiz adayları göster</label><div id="cards"></div></section>
<section><h2>Aktif corpus içinde ek kanıt ara</h2><div class="row"><input id="term" class="wide" placeholder="İngilizce sözcük veya terimler (| ile VE)"><button id="search">Ara</button></div><p id="searchInfo" class="small"></p><div id="hits"></div><div id="extra"></div></section>
<section><h2>Soru değerlendirmesi</h2><label>Derlem kapsamında cevaplanabilirlik <select id="answer"><option value="">Henüz kararsız</option><option value="yes">Cevaplanabilir</option><option value="no">Cevaplanamaz</option></select></label>
<label>Beklenen bilimsel iddialar (her satıra bir iddia)</label><textarea id="claims"></textarea><label>ASR anahtar terimleri (Türkçe soruda aynen geçen terimler, her satıra bir)</label><textarea id="terms"></textarea>
<label>Ek arama kaydı ve gerekçe</label><textarea id="note" placeholder="Aranan terimler, ek kanıtlar veya kapsam dışı kararın gerekçesi"></textarea><label><input type="checkbox" id="checked"> Aday havuzu dışında da kanıt aradım; sonucu kontrol ettim.</label>
<div class="row"><button id="save">Taslağı kaydet</button><button class="primary" id="approve">Uzman onayıyla kaydet</button><button id="export">Tümü onaylandığında gold JSONL oluştur</button></div><p id="status" class="status" role="status"></p></section></main>
<script>
const TOKEN="__TOKEN__", $=id=>document.getElementById(id);
let overview=[], qid=null, labels={}, shown={}, saved={}, dirty=false;
async function api(path, payload){
 const opts=payload===undefined?{cache:'no-store'}:{method:'POST',cache:'no-store',headers:{'Content-Type':'application/json','X-Review-Token':TOKEN},body:JSON.stringify(payload)};
 let r;try{r=await fetch(path,opts)}catch(e){throw Error('Yerel sunucuya erişilemiyor. Terminali kontrol edip sayfayı yenile.')}
 const raw=await r.text();let j;try{j=JSON.parse(raw)}catch(e){throw Error('Sunucu geçerli yanıt vermedi (HTTP '+r.status+'). Terminali kontrol et.')}
 if(!r.ok){if(r.status===403)throw Error('Oturum geçersiz veya sunucu yeniden başlatılmış. Ctrl+F5 ile sayfayı yenile.');throw Error(j.error||'İşlem başarısız (HTTP '+r.status+')')}
 return j;
}
function status(t,error=false){for(const id of ['status','topStatus']){const el=$(id);el.textContent=t;el.style.color=error?'#a22626':'#175c4d'}}
function busy(on){document.querySelectorAll('button,input,select,textarea').forEach(el=>el.disabled=on)}
function lines(id){return $(id).value.split(/\n/).map(s=>s.trim()).filter(Boolean)}
function makeCard(c,parent){if(shown[c.id]?.includes(parent))return; (shown[c.id]??=[]).push(parent);
 const a=document.createElement('article'), meta=document.createElement('div'), txt=document.createElement('p'), row=document.createElement('div');meta.className='small';meta.textContent=c.source+' · PDF '+c.page+' · '+c.id.slice(0,12);txt.className='text';txt.textContent=c.text;row.className='row';
 const choices=[['relevant','Destekliyor','selected'],['irrelevant','İlgisiz / desteklemiyor','irrelevant'],['uncertain','Kararsız','uncertain']];
 function paint(){for(const b of row.children)b.className=labels[c.id]===b.dataset.value?b.dataset.cls:''}
 for(const [val,name,cls] of choices){const b=document.createElement('button');b.textContent=name;b.dataset.value=val;b.dataset.cls=cls;b.onclick=()=>{labels[c.id]=val;dirty=true;document.querySelectorAll('article[data-cid="'+c.id+'"]').forEach(el=>{for(const bb of el.querySelectorAll('button'))bb.className=labels[c.id]===bb.dataset.value?bb.dataset.cls:''});updateCount()};row.append(b)}
 a.dataset.cid=c.id;a.append(meta,txt,row);parent.append(a);paint()
}
function updateCount(){const all=[...new Set(Object.keys(shown))], c=Object.values(labels);$('passageProgress').textContent=c.filter(x=>x==='relevant').length+' destekliyor · '+c.filter(x=>x==='irrelevant').length+' ilgisiz · '+c.filter(x=>x==='uncertain').length+' kararsız · '+all.length+' aday/ek pasaj';document.querySelectorAll('#cards article[data-cid]').forEach(el=>{el.hidden=$('onlyUncertain').checked&&['relevant','irrelevant'].includes(labels[el.dataset.cid])})}
async function refresh(){overview=await api('/api/list');const old=$('question').value;$('question').replaceChildren(...overview.map(r=>{let o=document.createElement('option');o.value=r.id;o.textContent=(r.done?'✓ ':'')+r.id+' — '+r.question_tr;return o}));if(overview.some(r=>r.id===old))$('question').value=old;$('progress').textContent=overview.filter(x=>x.done).length+' / '+overview.length+' uzman onayı'}
async function openQ(id){if(dirty&&!confirm('Kaydedilmemiş düzenlemeler var. Yine de geçilsin mi?')){$('question').value=qid;return}let d=await api('/api/question?id='+encodeURIComponent(id));qid=id;dirty=false;shown={};saved=d.review||{};labels={...(saved.labels||{})};$('question').value=id;$('tr').textContent=d.question.question_tr;$('en').textContent=d.question.question_en;$('reviewer').value=saved.reviewer||$('reviewer').value;$('answer').value=saved.answerable===true?'yes':saved.answerable===false?'no':'';$('claims').value=(saved.expected_claims||[]).join('\n');$('terms').value=(saved.key_terms||[]).join('\n');$('note').value=saved.search_note||'';$('checked').checked=!!saved.search_checked;for(let box of ['cards','hits','extra'])$(box).replaceChildren();$('searchInfo').textContent='';d.candidates.forEach(c=>makeCard(c,$('cards')));d.extra.forEach(c=>makeCard(c,$('extra')));updateCount();status(saved.approved?'Uzman onayı mevcut':'');}
async function save(approved){
 if(!qid){status('Önce bir soru yüklenmeli.',true);return}
 if(approved){
  const problems=[];
  if(!$('reviewer').value.trim())problems.push('uzman adı');
  if(!$('answer').value)problems.push('cevaplanabilirlik kararı');
  if(Object.values(labels).includes('uncertain'))problems.push('kararsız pasajların çözülmesi');
  if(!$('checked').checked||!$('note').value.trim())problems.push('gerçek ek corpus araması ve notu');
  if($('answer').value==='yes'&&!lines('claims').length)problems.push('beklenen bilimsel iddialar');
  if(problems.length){status('Uzman onayı için eksik: '+problems.join(', ')+'. Taslak kaydedebilirsin.',true);return}
 }
 busy(true);status('Kaydediliyor…');
 try{
  const answer=$('answer').value;
  const result=await api('/api/save',{id:qid,reviewer:$('reviewer').value,answerable:answer===''?null:answer==='yes',labels,expected_claims:lines('claims'),key_terms:lines('terms'),search_note:$('note').value,search_checked:$('checked').checked,approved});
  saved=result;dirty=false;
  status(result.approved?'Uzman onayı kaydedildi.':'Taslak kaydedildi; uzman onayı bekliyor.');
  try{await refresh();$('question').value=qid;}catch(e){status('Kayıt tamamlandı; soru listesi yenilenemedi: '+e.message,true)}
 }catch(e){status('Kaydedilemedi: '+e.message,true)}finally{busy(false)}
}
 $('onlyUncertain').onchange=updateCount;
for(const id of ['reviewer','answer','claims','terms','note','checked']){$(id).oninput=()=>dirty=true}
$('question').onchange=()=>openQ($('question').value).catch(e=>status(e.message));
for(const [key,delta] of [['prev',-1],['next',1]])$(key).onclick=()=>{let i=overview.findIndex(r=>r.id===qid)+delta;if(overview[i])openQ(overview[i].id).catch(e=>status(e.message))};
$('search').onclick=async()=>{try{const d=await api('/api/search?term='+encodeURIComponent($('term').value));for(const k of Object.keys(shown)){shown[k]=shown[k].filter(el=>el!==$('hits'));if(!shown[k].length)delete shown[k]}$('hits').replaceChildren();$('searchInfo').textContent=d.total+' eşleşme; en fazla ilk 50 gösteriliyor. Gerekirse aramayı daralt.';d.results.forEach(c=>makeCard(c,$('hits')));updateCount()}catch(e){$('searchInfo').textContent=e.message}};
$('save').onclick=()=>save(false);$('approve').onclick=()=>save(true);$('topSave').onclick=()=>save(false);$('topApprove').onclick=()=>save(true);
$('export').onclick=async()=>{try{if(dirty)throw Error('Önce mevcut düzenlemeleri kaydet');let d=await api('/api/export',{});status('Kaydedildi: '+d.path)}catch(e){status(e.message)}};
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue=''}});
refresh().then(()=>openQ(overview[0].id)).catch(e=>status(e.message));
</script></html>"""


def serve(review, port):
    token = secrets.token_urlsafe(24)
    class Handler(BaseHTTPRequestHandler):
        def send(self, body, code=200, mime="application/json; charset=utf-8"):
            content = (json.dumps(body, ensure_ascii=False) if mime.startswith("application/json") else body).encode()
            self.send_response(code)
            self.send_header("Content-Type", mime)
            self.send_header("Content-Length", str(len(content)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(content)
        def valid_host(self):
            return self.headers.get("Host") in {f"127.0.0.1:{port}", f"localhost:{port}"}
        def do_GET(self):
            if not self.valid_host():
                self.send({"error": "Local host required"}, 403)
                return
            try:
                p = urlsplit(self.path)
                q = parse_qs(p.query)
                if p.path == "/":
                    self.send(HTML.replace("__TOKEN__", token), mime="text/html; charset=utf-8")
                elif p.path == "/api/list":
                    self.send(review.overview())
                elif p.path == "/api/question":
                    self.send(review.question(q["id"][0]))
                elif p.path == "/api/search":
                    self.send(review.search(q["term"][0]))
                else:
                    self.send({"error": "Not found"}, 404)
            except (ValueError, KeyError) as e:
                self.send({"error": str(e)}, 400)
        def do_POST(self):
            if not self.valid_host():
                self.send({"error": "Local host required"}, 403)
                return
            try:
                if self.headers.get("X-Review-Token") != token or self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
                    self.send({"error": "Unauthorized request"}, 403)
                    return
                length = int(self.headers.get("Content-Length", 0))
                v.need(0 < length <= 2_000_000, "Invalid request size")
                data = json.loads(self.rfile.read(length))
                if self.path == "/api/save":
                    self.send(review.save(data["id"], data))
                elif self.path == "/api/export":
                    self.send({"path": review.export()})
                else:
                    self.send({"error": "Not found"}, 404)
            except (ValueError, KeyError, TypeError, FileExistsError) as e:
                self.send({"error": str(e)}, 400)
            except OSError as e:
                self.send({"error": f"Yerel dosya yazılamadı: {e}"}, 500)
        def log_message(self, fmt, *args):
            # Do not log corpus search terms or reviewer content.
            return
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"LOCAL REVIEW: http://127.0.0.1:{port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--questions", type=Path, default=OUT / "dev_questions_v2.jsonl")
    p.add_argument("--candidates", type=Path, default=OUT / "dev_candidates_v2.json")
    p.add_argument("--state", type=Path, default=OUT / "dev_review_v2.json")
    p.add_argument("--export", type=Path, default=OUT / "dev_gold_v2.jsonl")
    p.add_argument("--port", type=int, default=7879)
    a = p.parse_args()
    paths = [a.questions, a.candidates, a.state, a.export]
    v.need(all(x.resolve().is_relative_to(OUT.resolve()) for x in paths)
           and len(set(x.resolve() for x in paths)) == 4, "Paths must be distinct and local")
    raw = v.load(a.candidates)
    v.need(raw["pilot_ids_sha256"] == v.sha(v.PILOT / "chunk_ids.json"), "Pilot index changed")
    review = Review(*paths, load_active())
    print(f"DEV QUESTIONS: {len(review.questions)} | CANDIDATE OCCURRENCES: {sum(map(len, review.pools.values()))}", flush=True)
    serve(review, a.port)


if __name__ == "__main__":
    main()
