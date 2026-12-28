# GÜLDİA — makale araştırma doğrulaması (28 Aralık 2026)

## Kararım
NLP-08.9.15 aşamasındaki çalışan kodumu değiştirmeden AS1–AS4 için bağımsız araştırma hattımı oluşturdum. Ana uygulamaya otomatik ASR füzyonu, yeni ses kesme eşiği, yeni RAG modeli veya yeni öğrenci erişimi eklemedim. Ayrı araştırma dalında çalışıyorum. Tüm gerçek sonuçlar yerel `results/paper_validation/` altında kalacak; veri, ses, corpus metinleri, API anahtarları ve ham loglar GitHub'a gönderilmeyecek.

## Araştırma sorularım ve ölçütlerim
| Soru | Birincil değerlendirme | Kaydedilecek sınırlılık |
|---|---|---|
| AS1 | WER/CER, biyolojik terim koruma; aynı girdide Türkçe exact-cosine gold Recall@10 | Füzyonun yalnızca seçilmiş çıktısında WER, aynı alt kümedeki iki ASR ile kıyaslanır; seçim kapsamı ayrıca raporlanır. |
| AS2 | Türkçe/İngilizce/çift dilli sorgu × exact cosine/HNSW | Gold Recall@k, ANN top-k örtüşmesinden farklıdır. Derlemin tamamının uzman etiketlemesi yoksa Recall yalnızca bilinen ilgili pasajları kapsar. |
| AS3 | Yazılı/ASR × RAG açık/kapalı koşullarında bilimsel doğruluk, kaynak sadakati, kaynak dışı çekilme | RAG kapalı sadece izole araştırma koşulu; canlı öğrenci sistemine açılmaz. |
| AS4 | İlk ses ve uçtan uca gecikme p50/p95, başarısız tur oranı, örneklenen VRAM | Bulut/ağ dahil; kararlı servis gecikmesi TTFA değildir. |

## 1. Ön kontrol ve taslak veri kümesi
Depo kökünde çalıştırırım:
```bash
python3 experiments/paper_validation.py preflight
python3 experiments/test_paper_validation.py
python3 experiments/paper_benchmark_questions.py
```
100 olağan Türkçe/İngilizce çift soru (5 konu × 20) ve 20 kapsam adayı oluştururum. 10 kapsam adayı yapay tanımlayıcı, 10 aday uzmanlık sorusudur; bilinçli olarak cevapsız olduklarını iddia etmem. Önerilen bölme 25 dev/95 test (olağan 20/80, kapsam 5/15). Tüm soruların `approved=false`, `answerable=null`, boş gold listesi ile çıktığını kontrol ederim. Eski altı pilot soru ve mevcut test cümlelerine benzer maddeleri test ayarlarında tekrar kullanmam; örtüşmeleri geliştirme kümesine taşır veya yeni soruyla değiştiririm, nihai bölmeyi aday arama başlamadan kaydederim. 100 soruluk taslak doğrulanmış benchmark değildir.

## 2. LOG-095 pasaj denetimi
Kendi önceki canlı logumu yerelde bulduğumda:
```bash
find logs -path '*rag_app_20261218_020453*' -type f
# Aşağıdaki gerçek dosya yolunu seçerim; örnek yer tutucudur:
python3 experiments/paper_validation.py pilot-audit --log GERCEK_LOG_DOSYASI --output results/paper_validation/pilot_audit.json
```
Çıktı yalnızca kayıtlı RAG chunk ID'lerinden aktif pilot corpus metnini ve sayfa/offset bilgisini getirir; `UNASSIGNED_RESPONSE` işaretini korur. Kesilmiş turları ve RAG çağrılarının yanıtla eşleşmesini kendim doğrulamadan iddia etiketlemem. Her iddiayı desteklenen/çelişen/yetersiz kanıt olarak ayrı değerlendiririm.

## 3. AS2 — retrieval aday havuzu
Mevcut pilot indeks ve model arşivi, izin manifesti ve 6793 vektör kullanılır. Kod modelin çevrimdışı yerel yüklemesini gerektirir. Aynı anda çalışan ağır süreçleri önceden kontrol ederim; bu betik hiçbir servisi otomatik kapatmaz. Ayrı GPU oturumunda:
```bash
.venv-rag/bin/python experiments/paper_validation.py candidates --output results/paper_validation/candidates_v1.json
```
Altı koşul (TR/EN/çift dilli × exact/HNSW), top-20 aday, embedding ve arama süreleri çıkar. BGE-M3 iki dilin sorgu embeddinglerini ayrı üretir ve çift dilli strateji eşit ağırlıklı ortalama birim vektörü kullanır. HNSW aynı 6793 ID'li pilot indeksle sınırlanır; 18891 kayıtlı arşivin geri kalanı arama kapsamı değildir. Adayların tümü etiketli gold sayılmaz.

`draft_questions.jsonl` dosyasının bir kopyasını `gold_questions.jsonl` olarak oluşturup ifadeleri, konu ve çeviri eşdeğerliğini, dev/test ayrımını, `answerable`, `gold_ids`, `expected_claims`, `key_terms`, `reviewer`, `approved` alanlarını doğrularım. Candidate pool dışında da corpus kanıtı ararım. Test sonuçlarını görmeden ayar seçimini dev setinde yaparım. Soru metni veya bölme değişirse yeni draft ve yeni retrieval çalıştırması oluştururum. Sonra:
```bash
python3 experiments/paper_validation.py retrieval-score --gold results/paper_validation/gold_questions.jsonl --candidates results/paper_validation/candidates_v1.json --output results/paper_validation/as2_score.json
```
Gold Recall, Precision, HitRate ve MRR k=1,3,5,10; ANN örtüşmesi ayrı çıkar. Girdi dosyalarının SHA-256 özdeşliği kontrol edilir.

## 4. AS1 — konuşma tanıma
Önceki `experiments/asr_dataset_recorder.py`, holdout ve fusion betiklerini korudum. Gerçek insan doğrulamalı referans transkript ve aynı WAV içeriğine karşılık gelen Gemini transkriptini eşleştiririm. Gemini girdisinin gerçekten aynı ses olduğunu yerel PCM/sunum kaydından kontrol etmeden `same_audio_verified=true` kullanmam. WAV ve SHA-256, ses kaydı ve çıktı ilişkisinin izlenebilirliğinde kullanılır; tek başına iki motorun aynı ses aldığının ispatı değildir.
JSONL satır şeması (boş alanları gerçek ölçümle doldururum):
```json
{"utterance_id":"", "question_id":"", "split":"test", "audio_path":"", "audio_sha256":"", "gemini_audio_sha256":"", "reference":"", "reference_verified":false, "same_audio_verified":false, "gemini":"", "key_terms":[]}
```
Yerel ASR servisi 7866 hazır olduğunda:
```bash
python3 experiments/paper_validation.py whisper-capture --input results/paper_validation/asr_input.jsonl --output results/paper_validation/asr_records.jsonl
python3 experiments/paper_validation.py asr-score --input results/paper_validation/asr_records.jsonl --output results/paper_validation/as1_score.json
.venv-rag/bin/python experiments/paper_validation.py asr-retrieval-score --input results/paper_validation/asr_records.jsonl --gold results/paper_validation/gold_questions.jsonl --output results/paper_validation/as1_retrieval_score.json
```
Son komutu GPU izolasyonunda çalıştırırım. Yalnız araştırmacı/gönüllü yetişkin kayıtlarını izin ve etik gereklilikleri değerlendirerek kullanırım. Kişisel ses kayıtları, kaynak metinleri ve sonuçları depoya eklemem.
 
## 5. AS3 — yanıt ve claim düzeyinde değerlendirme
Aynı üretici model, yapılandırma, soru/ASR metni ve kontekst bütçesini sabit tutarak dört koşulu offline araştırma modunda uygularım. Mevcut RAG kapalı legacy akışın bilgi tabanı kullanabilmesi nedeniyle bunu doğrudan saf no-RAG baseline olarak kabul etmem. İzole üretici çağrısında harici bağlamı kaldırarak RAG-kapalı koşulu tanımlarım. Bu üretici koşullarını burada çalıştırmadım; mevcut öğrenci uygulamasını değiştirmedim. Her koşulda aynı soru kimliklerini toplarım. Uzman etiketleri ve kaynak kontrolü yapılmadan hiçbir bilimsel doğruluk yüzdesi üretmem. İki bağımsız değerlendirici ve uzlaşıdan önce uyum kaydı önerilir.
```json
{"question_id":"", "split":"test", "input_type":"written", "rag":true, "answerable":true, "response":"", "retrieved_ids":[], "reviewed":false, "reviewer":"", "abstained":false, "scientifically_correct":false, "claims":[{"claim":"", "label":"insufficient", "evidence_ids":[]}]}
```
```bash
python3 experiments/paper_validation.py claim-score --input results/paper_validation/claim_records.jsonl --output results/paper_validation/as3_score.json
```
Destek/çelişki etiketi gerçek getirilen ID'ye bağlanır; eksik koşullar varsa `fully_paired=false` uyarısı alırım. RAG kapalı için kaynak sadakati hesaplanmaz.

## 6. AS4 — zaman ve kaynak
Mevcut `rag_concurrency_check.py` tek seferlik kontrol betiğimdir. Bunu ayrı tekrarlı deneylerde kullanıp koşul, model, ağ, saat, ses kayıt uzunluğu ve yapılandırmayı kaydederim. Gerçek TTFA için aynı istemci saatiyle kullanıcı konuşması bitimi ve ilk işitilebilir yanıt sesinin başlangıcı; end-to-end için konuşma bitimi ve son sesin oynatılması gerekir. RAG HTTP süresine TTFA demem. Sabit servis ayarlarıyla başarısız turları da kaydederim; eksik ölçümü sıfır yapmam.
```json
{"split":"test","condition":"fixed_config","run_id":"", "success":false,"first_audio_ms":null,"end_to_end_ms":null,"asr_ms":null,"retrieval_ms":null,"vc_ms":null,"sampled_peak_gpu_mib":null}
```
```bash
python3 experiments/paper_validation.py performance-score --input results/paper_validation/performance_records.jsonl --output results/paper_validation/as4_score.json
```
p50/p95 nearest-rank; N, başarı oranı, değişken başına eksik ölçüm sayısı için n raporlanır. Bu aşamada canlı ilk ses kayıt otomasyonu veya bulut üretici bağlantısı eklemedim. Test sorularında koşullar eşleştirildikten sonra güven aralığı/istatistik analizi ayrıca yapılacaktır.

## Burada tekrarladığım kontroller
- 63 mevcut Python kaynağı AST, 6 Bash betiği syntax: başarılı.
- 12 mevcut bağımsız modülde 150/150 gömülü örnek başarılı; sesin gerçek tanıma doğruluğu değildir.
- Gerçek lexicon ve scientific_claims JSON dosyaları public checkout'ta bulunmadığından eski iki benchmark ve kısa yanıt değerlendirmesi çalışmadı; input validator varsayılan lexicon yokken fail-closed davrandı. Geçici küçük test lexiconuyla validator 13/13 ve 27/27 fusion sınıf kararı sentetik denetimde geçti. Bu veri yalnızca test belleğinde kullanıldı, üretim lexiconu değildir.
- Yeni 14 unittest sentetik kayıtlarla başarılı. Gerçek CUDA/Chroma, gerçek WAV ve Gemini, uzman etiketi, uçtan uca performans burada ölçülmedi. Kaydedilen sonuçlar araştırma altyapısı doğrulamasıdır.
