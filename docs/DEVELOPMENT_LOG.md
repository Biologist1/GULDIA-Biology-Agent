## LOG-112 — 2026-12-29

**Konu:** AS1 sesli sorgu kaynaklı bilgi erişimi sıralama değişiminin yerel ölçümü.

**Gerçekleşen:** `experiments/paper_as1_retrieval_stability.py` betiğimi yerel WSL/GPU ortamında çalıştırdım. Daha önce ürettiğim bağımsız ASR sınamasındaki altı biyoloji kaydına ait dört yapılandırmayı (24 eşleştirilmiş karşılaştırma) aynı 6.793 pasajlık BGE-M3 Exact Cosine havuzunda referans metinlerle karşılaştırdım. RAG başlangıç süresi 14.086,9 ms olarak kaydedildi. Sonuç dosyam `results/paper_validation/as1_asr_retrieval_stability_v1.json` adresinde yerelde tutulmaktadır.

| Yapılandırma | WER (%) | CER (%) | Terim tanıma (%) | Top-1 eşleşme | Overlap@5 (%) | Overlap@10 (%) |
|---|---:|---:|---:|---:|---:|---:|
| Kontrol | 51,2698 | 9,0985 | 41,6667 | 3/6 | 53,3333 | 58,3333 |
| Initial Prompt | 37,3810 | 5,1703 | 58,3333 | 3/6 | 70,0000 | 66,6667 |
| Hotwords | 39,7619 | 6,2814 | 41,6667 | 2/6 | 60,0000 | 58,3333 |
| Hibrit | 37,3810 | 5,1703 | 58,3333 | 3/6 | 70,0000 | 66,6667 |

**Bulgum:** Initial Prompt ve hibrit koşullarda kontrol koşuluna göre Overlap@5 16,67 yüzde puan, Overlap@10 8,33 yüzde puan arttı. İlk sıra eşleşmesi 3/6 düzeyinde değişmedi. Hiçbir yapılandırmada boş ASR sorgusu oluşmadı.

**Sınırlılık:** Altı ses kaydına dayalı betimsel pilot sonuçtur. Temiz referansın sıralamasına göre teknik uyum ölçtüm. Uzman onaylı pasaj etiketlerine dayalı bilimsel Recall@10, çift-ASR'nin göreli üstünlüğü veya nedensel hata etkisi gösterilmedi. Özet sonuçları WSL terminal çıktısından aktardım; yereldeki ham JSON ve hash kayıtlarını bu GitHub günlüğüne yüklemedim.

## LOG-111 — 2026-12-29

**Konu:** AS1 kapsamında mevcut bağımsız Whisper deneyimin bilgi erişimine etkisini değerlendirme altyapısı.

**Gerçekleşen:** Yerel holdout deneyimde daha önce kaydettiğim sekiz ses kaydına ait dört yapılandırmanın (32 transkript) sonuç dosyasını doğruladım. Biyoloji içeren altı kayda ait 24 transkripti, aynı referans metinleriyle eşleştirerek sabit Türkçe BGE-M3 ve 6.793 pasajlık Exact Cosine araştırma havuzu üzerinde değerlendirecek `experiments/paper_as1_retrieval_stability.py` betiğimi ekledim. İlk 1, 5 ve 10 pasajın örtüşmesini, ilk sıra eşleşmesini ve boş ASR sorgularını ayrı hesaplayacağım. Kaynak dosya ile corpus/vektör/kimlik arşivinin SHA-256 değerlerini kaydedeceğim.

**Doğrulama:** Syntax ve sentetik sıralama örtüşmesi öz testleri başarılı. 32 kayıtlık sentetik veri ile girdi bütünlüğünü doğruladım ve eksik kayıt durumunun reddedildiğini gözlemledim. Gerçek WSL/GPU çalıştırması henüz yapılmadı. Sonuçlar yerelde kalacaktır.

**Sınırlılık:** Temiz referans metninin ilk 10 arama sonucu uzman onaylı gold değildir. Bu çalışma ASR kaynaklı sıralama değişimini ölçer; bilimsel Recall@10 veya Gemini/Faster-Whisper/çift-ASR doğruluğu karşılaştırması yerine geçmez. Ana canlı uygulamayı değiştirmedim.

**Sonraki adım:** Betiğimi yerel WSL ortamında çalıştırarak altı biyoloji kaydı üzerinden yapılandırma bazlı teknik sıralama uyumunu raporlayacağım.

## LOG-110 — 2026-12-28

**Konu:** Holdout aday dosyamın bağımsız teknik yeniden hesaplaması ve AI destekli geçici içerik ön incelemesi.

**Gerçekleşen:** Yerel WSL'de ürettiğim 95 soruluk ham aday dosyasını dışarı aktardım. AI desteğiyle, 2850 soru–pasaj çifti ve 1860 benzersiz pasaj kimliği üzerinden teknik özeti yeniden hesapladım; rapor sözlüğünün tamamı birebir eşleşti. Dosya SHA-256 değerini doğruladım: `57dab6b78d94e1ced17159b95f798ec62de4e71a146808e7bf8f23bdf0f8e6fe`.

**Teknik bulgu:** Olağan 80 biyoloji sorusunda her üç sorgu biçimi için HNSW ile Exact top-1 eşleşmesi 80/80 gerçekleşti. ANN overlap@10 sırasıyla TR %98,500; EN %99,125; çift dilli %99,500. Sentetik tanımlayıcıların bulunduğu 7 soruda sırasıyla %80,000, %88,571 ve %90,000; 8 uzmanlık kapsam sınamasında %97,500, %98,750 ve %97,500 oldu. Tüm uzmanlık sınamalarında HNSW medyanının Exact'ten daha yüksek olduğunu gördüm. Tek ölçümden kesin hız üstünlüğü çıkarmıyorum; ANN uyumu bilimsel relevance recall değildir.

**AI ön inceleme:** `experiments/paper_test_ai_screen.py` ile tüm 2850 çift için içerik sözlüksel ipuçlarını taradım. AI, retrieval sırası ve skorlarını karar girdisi yapmadan seçilmiş pasaj kesitlerini değerlendirdi. 80 olağan sorunun 77'sinde birer geçici destek adayı belirledi; 43'ünde destek kısmi olarak işaretlendi, diğerlerinin tamlığı da doğrulanmadı. 2773 çift belirsiz kaldı. 7 sentetik tanımlayıcıya ait 225 adayda tanımlayıcı eşleşmesi bulunmadı; bu tüm corpus'ta yokluk kanıtı değildir. 8 uzmanlık sorusunun 261 adayında tüm belirlenen ipuçları bir arada bulunmadı; yanıtlanamazlık sonucuna varmadım. 3 olağan soru (genetics-03-r2, genetics-05-r2, ecology-20) için doğrudan destek belirlemedim.

**Doğrulama:** Betiğin syntax kontrolü başarılı. Yüklenen ham dosyada çalıştırdım ve `test_ai_preliminary_review_v1.json` ürettim; 95/2850 sayısı, 77 geçici relevant ve 2773 uncertain doğrulandı. Çıktı SHA-256: `7e3a7675c9b73d5958ac683a34668f1abec0c1c6d988921e73b4ca6ab00baed8`. Betik yalnızca incelenen ham veri hash'inde çalışır; dosya üzerine yazmaz. Ham pasaj metinlerini depoya eklemedim.

**Karar:** Test adaylarını model ayarı için kullanmayacağım. Gold etiket, uzman onayı, tam destek ve corpus kapsam/yokluk doğrulaması henüz tamamlanmadı. Bu aşamada relevance recall, bilimsel doğruluk veya halüsinasyon oranı iddia etmeyeceğim.

**Durum:** AS2 teknik ölçümü doğrulandı; içerik değerlendirmesi keşifsel, eksper değerlendirmesi ve diğer araştırma soruları açık.

## LOG-109 — 2026-12-28

**Konu:** 95 soruluk sabitlenmiş, etiketsiz teknik holdout ölçümünün tamamlanması.

**Gerçekleşen:** Yerel WSL ortamımda `6910e98` revizyonuna fast-forward güncelledim ve `.venv-rag/bin/python experiments/paper_holdout_engineering.py` komutunu çalıştırdım. RAG başlangıç süresi 12561,51 ms olarak kaydedildi. 95 soru için 2850 soru–aday pasaj çifti elde ettim. Aday ve teknik özet dosyaları başarıyla kaydedildi; terminalde mühendislik ölçümlerini gördüm. Aşağıdaki tablo kullanıcının yerel terminal çıktısına dayanmaktadır.

| Sorgu | Exact medyan (ms) | HNSW medyan (ms) | Exact P95 (ms) | HNSW P95 (ms) | ANN overlap@10 (%) | Top-1 eşleşme |
|---|---:|---:|---:|---:|---:|---:|
| TR | 4,084 | 2,373 | 13,103 | 12,174 | 97,053 | 93/95 |
| EN | 3,689 | 2,295 | 12,663 | 10,025 | 98,316 | 95/95 |
| Çift dilli | 3,277 | 2,263 | 12,843 | 9,084 | 98,632 | 95/95 |

**Ek ölçüm:** 95 ortak TR/EN embedding batch süresinin medyanı 49,889763 ms, P95 değeri 86,284789 ms ve ortalaması 53,443708 ms. Arama medyanında HNSW'nin exact'a göre azalışı TR %41,9, EN %37,8 ve çift dilli %30,9; oranlar gösterilen yuvarlanmış sürelerden hesaplandı. Bu, ölçülen çalışma koşulundaki arama zamanı karşılaştırmasıdır.

**Yorum:** HNSW sonuçları exact vektör aramasına yüksek uyum gösterdi; bu biyolojik doğruluk, recall veya cevap güvenilirliği ölçümü değildir. Embedding batch ve arama gecikmeleri ilk işitilebilir ses veya uçtan uca sesli ajan performansı da değildir. Her soru ve koşul için tek capture; tekrarlı stres testi veya istatistiksel üstünlük testi değil. Test çıktısını yapılandırma seçiminde kullanmayacağım.

**Durum:** AS2'nin teknik retrieval bölümü tamamlandı. Tam teknik özet JSON ve 2850 aday çiftinin içerik etiketleri ayrıca incelenecek. Altın standart relevance, AS1/AS3 doğrulamaları ve uçtan uca AS4 ölçümleri tamamlanmadı.

## LOG-108 — 2026-12-28

**Konu:** V4 yerel doğrulaması ve etiketlerden bağımsız 95 soruluk teknik holdout ölçüm planının sabitlenmesi.

**Gerçekleşen:** Yerel WSL ortamımda `4fe67b0` revizyonuna fast-forward güncelleyerek V4 birleştirme betiğini çalıştırdım. Terminal çıktısı 709 ilk havuz ve 208 ek aday için beklenen V4 dağılımını doğruladı: 288 destekleyici, 573 ilgisiz, 56 kararsız (917 soru–pasaj çifti); 19 önerilen cevaplanabilir soru. Nihai gold mevcut değil.

**Karar:** Uzman relevance etiketleri beklerken bağımsız teknik ölçümü ayırdım. Değiştirilmemiş v2 soru önerisinin SHA-256 değeri 62db6efa963f12c8816eee11a73e22701a6611a5441005aa948b46192ada335e; 25 dev/95 test, testte 80 olağan biyoloji, 7 kurgusal ad ve 8 uzmanlık kapsamı adayı. Deterministik 95 test JSONL alt kümesinin SHA-256 değeri 61d3bccecc6dfbc1f8d1e9ccd7d1123ff03f1e1ebffdc7d4c60895dd89eeda1e. Altı mevcut koşulu aynı BGE-M3 ve mevcut pilot derlemde (TR/EN/çift dilli × exact/HNSW, depth=20) ölçmek üzere önceden belirledim. Test çıktısına bakarak yöntem seçimi ya da optimizasyon yapmayacağım. Bu mühendislik planı nihai bilimsel split veya gold onayı değildir.

**Uygulama:** `experiments/paper_holdout_engineering.py` ile soru/geliştirme/sabit derlem hash kontrolleri, değiştirilemez plan kaydı, yerel ve yeniden yazılmayan aday çıktısı, overlap@1/3/5/10, top-1 eşleşmesi, ortak iki dilli embedding batch süresi ve yöntem başına arama medyan/p95 süreleri üretilecek. Ayrı olağan/kurgusal/uzmanlık strata raporları var. ANN uyumu bilimsel retrieval doğruluğu olarak yorumlanmayacak; relevance/recall veya öğrenme kazanımı raporlanmayacak.

**Doğrulama:** Orijinal generator ile v2 split hash değerini yeniden ürettim; 95 soruluk plan-only koşusu, Python sözdizimi, sentetik özet ve eksik capture reddi regresyonu başarılı. GPU capture bu çalışma ortamında yapılmadı; yerel WSL komutu bekleniyor.

**Durum:** Teknik ölçüm planı hazır; önceki gold etiket doğrulama eksikleri korunuyor.

## LOG-107 — 2026-12-28

**Konu:** Havuz dışı adayların ikinci kanıt incelemesi, V4 ön etiket seti ve keşifsel geliştirme hassasiyeti sınırları.

**Gerçekleşen:** WSL ortamında ürettiğim ek arama raporunu aldım; SHA-256 değerini (8d54a3388fd586cf5d91449b183f32bed3596ce8d401bf391d0928de369b0bcf), 25 soru ve 6793 aktif pasaj kapsamını doğruladım. Dışarı aktarılan 208 soru–aday çiftini soruya özgü pasaj kesitleri ve seçilmiş tam metin kontrolleri ile YZ destekli ön incelemeden geçirdim. 94 destekleyici, 92 ilgisiz, 22 kararsız aday belirledim. Eski 709 havuz etiketine dokunmadan birleşik 917 çift için dağılımım 288 destekleyici, 573 ilgisiz, 56 kararsız oldu. V4 JSON SHA-256: 46efe46f697215df7c50d1d11f69bda1c0d10fabebbdcfdc56ce148c057f0524.

**Yeni kanıt:** Ekolojik niş ve habitat ayrımında OpenStax Biology 2e PDF sayfa 1444'te kaynak edinimi ve türler arası etkileşim ile fiziksel yaşam ortamı ayrımına yönelik doğrudan dayanak buldum. Cevaplanabilirlik önerisi 18'den 19 soruya çıktı. C4 sorusunda aktarılan 10 eşleşmenin tamamı ilgisizdi; fotorespirasyon terimi için tanımlı sözlüksel aramada eşleşme yoktu. Bu sonucu aktif derlemde kesin bilgi yokluğu olarak sunmuyorum. C4 ve beş kapsam sınama sorusunun cevaplanabilirliği kesinleştirilmedi.

**Keşifsel ölçüm:** 20 olağan geliştirme sorusunun ilk 10 sonucuna yönelik, mevcut YZ ön etiketleri koşulunda precision@10 alt–üst sınırlarını hesapladım: TR exact %49,0–57,5; TR HNSW %49,0–57,5; EN exact %53,5–61,5; EN HNSW %53,0–61,0; çift dilli exact %54,0–62,5; çift dilli HNSW %54,0–62,5. Her koşulun paydası 200 soru–sıra çiftidir. Sınırlar kararsız etiketlerin tamamının desteklememesi/desteklemesi senaryolarıdır; güven aralığı veya bağımsız uzman doğrulaması değildir. Aralıklar örtüştüğü için üstünlük sonucuna varmadım; recall hesabı yapmadım.

**Uygulama:** `experiments/paper_ai_review_v4.py` betiğinde orijinal V3 etiketleri ve uzman/arama onayı korunarak ayrı V4 kaydı oluşturulmasını sağladım. Dosya bağlarını doğruladım, mevcut insan işaretlerinin üzerine yazılmasını engelledim. Python sözdizimi, gerçek yüklenmiş veriler ile CLI dönüşümü ve bayt eşitliği, koruma regresyonu ve mevcut 27/27 test başarılı.

**Karar:** 433 eşleşmenin 225'i rapora alınmadığından inceleme tam derlem doğrulaması değildir. 56 kararsız çift ve bağımsız uzman doğrulaması beklemektedir. Nihai gold etiketlerini oluşturmadım ve 95 test sorusunu çalıştırmadım.

**Durum:** V4 ön değerlendirme ve keşifsel duyarlılık ölçümü hazır.

## LOG-106 — 2026-12-28

**Konu:** Aktif pilot derlemde geliştirme soruları için havuz dışı toplu sözlüksel arama.

**Gerçekleşen:** Yerel WSL ortamımda research dalını `ea1093d` revizyonuna fast-forward güncelledim ve `python3 experiments/paper_ai_review_v3.py --find-extra` komutunu çalıştırdım. Terminal çıktısında V3 kayıt dosyasının oluştuğunu, 194 destekleyici, 481 ilgisiz ve 34 kararsız ön etiketin (709 çift) korunduğunu ve ek arama dosyasının başarıyla yazıldığını gördüm.

**Ölçüm:** 25 sorunun 20 olağan biyoloji sorusunda toplam 433 soru–havuz dışı aday eşleşmesi elde ettim; bunların 208'ini sınırlı kaynak/sayfa çeşitliliği gözeten inceleme dosyasına aktardım. Sayılar eşsiz derlem pasajı sayısı değildir; aynı pasaj birden fazla soruyla eşleşebilir. C4 sorusunda 11 eşleşme/10 aktarılan aday, niş–habitat sorusunda 30 eşleşme/12 aktarılan aday oluştu. Beş kapsam sınama sorusu için tanımlı sözlüksel sorgularda eşleşme bulunmadı.

**Sınır:** Bu terminal çıktısı aramanın yürütüldüğünü gösterir; ek adayların bilimsel içerik doğruluğu, yeterliliği ve ilgisi henüz incelenmedi. Sıfır sözlüksel eşleşmeyi derlemde kesin bilgi yokluğu olarak yorumlamıyorum. 225 seçilmeyen eşleşme inceleme raporunda yer almıyor. Nihai uzman onayı ve gold etiketleri henüz yok.

**Durum:** `results/paper_validation/dev_extra_search_v3.json` yerel olarak üretildi. İçerik incelemesi için dosyanın aktarılması bekleniyor; 95 test sorusu henüz çalıştırılmadı.

## LOG-105 — 2026-12-28

**Konu:** Geliştirme kümesinin YZ destekli ikinci pasaj ön incelemesi ve toplu ek kanıt arama hazırlığı.

**Gerçekleşen:** 25 geliştirme sorusu için önceki 709 soru-pasaj çiftini içeren dosyayı korudum. 257 kararsız çifti soru-özel bilimsel iddialar, tüm metin üzerinde anahtar kavram taraması, kaynak pasaj kesitleri ve seçilmiş tam pasaj kontrolleri ile ikinci kez taradım. 36 çifti destekleyici, 187 çifti ilgisiz/desteklemiyor olarak **geçici** yeniden etiketledim; 34 çifti kararsız bıraktım. Toplam ön etiket dağılımım 194 destekleyici, 481 ilgisiz/desteklemiyor, 34 kararsız oldu (709). Önceki 452 etiket bu aşamada yeniden bağımsız uzman incelemesinden geçirilmedi. 18 soruda havuz içi önerilen destek, 7 soruda belirsiz cevaplanabilirlik durumu sürdü.

**Kapsam:** C4 bitkilerinin fotorespirasyonu azaltması ve ekolojik niş–habitat ayrımı için getirilen havuzda doğrudan yanıt kanıtını belirleyemedim. Bu, aktif derlemde kanıtın bulunmadığının ispatı değildir. Beş kapsam sınama sorusunda da yanıtlanabilirlik kararını kesinleştirmedim.

**Uygulama:** `experiments/paper_ai_review_v3.py` ile sabitlenmiş geliştirme soru/havuz SHA-256 değerlerini doğrulayan, mevcut çalışma durumunu değiştirmeden ayrı V3 oluşturabilen, önceki çözülmüş etiketleri ve uzman/arama onayını koruyan betiği hazırladım. 25 soruya özgü, havuz dışı aktif derlem adaylarını toplu çıkaran sözlüksel arama planı ekledim. Raporda eşleşme sayıları, sayfa ve pasaj kimlikleri bulunacak; bunlar doğrulanmış kanıt değildir. Yerel 6793 aktif pasajın kendisi bu çalışma ortamında bulunmadığından gerçek ek arama henüz çalıştırılmadı.

**Doğrulama:** Gerçek yüklenmiş dev soru/havuz dosyalarında V3 dönüşümü başarılı; CLI çıktısı aynı JSON ile bayt düzeyinde aynı. Mevcut insan etiketlerinin/işaretlerinin korunması ve sentetik havuz dışı arama kontrolleri başarılı. Python sözdizimi kontrolü başarılı. V3 ön etiket JSON SHA-256: 1831b50116a7cf13be800c0ff437da9e659237b8b6d06ff4511940d6ff2735e5.

**Karar:** YZ ön etiketleme, bağımsız uzman doğrulaması değildir. 95 test sorusu için sonuç üretmedim. Eksik kanıtı varmış gibi göstermeden, derlem araması ve bilimsel kontrolün ardından nihai geliştirme etiketlerini donduracağım.

**Durum:** V3 ön değerlendirme hazır; 34 kararsız çift, gerçek ek derlem araması ve uzman doğrulaması bekliyor.

## LOG-104 — 2026-12-28

**Konu:** Pasaj değerlendirme arayüzündeki taslak kaydı ve uzman onayının ayrıştırılması.

**Gerçekleşen:** Kaydet düğmelerinin çalışmadığı yönündeki bildirimi ele aldım. Kaydetme düğmelerini üst çubuğa da taşıdım; başarı, ağ/HTTP/oturum hatası ve uzman onayı eksiklerini görünür hale getirdim. Taslak kaydını eksik etiketlerle mümkün tuttum; uzman onayını kararsız etiket, cevaplanabilirlik ve gerçekten yapılmış ek arama koşullarına bağlı bıraktım. Kayıt sırasında alanları kilitledim; yalnızca kararsız/etiketsiz adayları gösteren filtre ekledim. Disk yazımı başarısızsa eski dosyayı ve bellekteki durumu korudum.

**Doğrulama:** Python derleme ve JavaScript sözdizimi kontrollerini; 10 arayüz sunucusu ve 17 validasyon testi (27/27) ile tamamladım. Bunlar sentetik yerel testlerdir; kullanıcının WSL tarayıcısındaki özgül hata nedeni henüz doğrulanmadı.

**Karar:** Mevcut çalışma durumunu değiştirmeden aynı dosyadan devam edeceğim. AI ön etiketleri ve kullanıcıyla genel yöntem mutabakatı, bağımsız uzman incelemesi veya corpus dışı aday araması yerine geçmez. Nihai gold etiketlerini ve test kümesi sonuçlarını henüz üretmedim. 

**Durum:** Arayüz düzeltmesi araştırma dalında; kullanıcı ortamında yeniden başlatma ve gerçek taslak kaydı testi bekleniyor.

# Mühendislik geliştirme günlüğü

## GULDIA — Biology Agent

Bu günlükte GÜLDİA projemin işlem tarihlerini, teknik kararlarımı,
kanıtlarımı, test sonuçlarımı ve sonraki adımlarımı kaydediyorum.
Doğrulanmamış sonuçları tamamlanmış olarak göstermiyorum.

## LOG-103 — 2026-12-28

**Aşama:** NLP-08.9.16 — Yerel kör inceleme aracı JSONL ayrıştırma hatası.

**Gözlemim:** WSL'de ön etiket dosyasını çalışma kopyasına aldıktan sonra inceleme aracım `load_active()` sırasında `chunks_v1/chunks.jsonl` okuyucusunda JSONDecodeError ile durdu. Paylaştığım traceback son hata iletisinden önce kesildiğinden özgün corpus dosyasındaki kesin hata satırı henüz doğrulanmadı. `cp -n` uyarısı bir dosya kopyalama hatası değildi.

**Tanı ve çözümüm:** Genel JSONL okuyucum Python `str.splitlines()` kullanıyordu; bu yöntem JSON dizgesi içindeki U+2028, U+2029 ve U+0085 gibi PDF metin ayırıcılarını da kayıt sonu kabul edebiliyor. Bu hatayı aynı Unicode ayırıcıları içeren sentetik JSONL ile yeniden ürettim. Okuyucuyu fiziksel LF satır sonlarını esas alan dosya iterasyonuna değiştirdim. Gerçek bozuk JSONL kaydına rastlanırsa dosya adı ve fiziksel satır numarasıyla hata verecek; hiçbir kayıt sessizce atlanmayacak veya değiştirilmedi. Aktif corpus, embedding arşivi, aday dosyaları ve ön etiketlerime müdahale etmedim.

**Doğrulama:** Unicode ayırıcıların korunması ve bozuk fiziksel kayıt hata satırının raporlanması için iki yeni sentetik test geçiyor. Genişletilmiş validasyon 17/17, inceleme aracı testleri 8/8 başarılı. WSL corpus'um üzerindeki gerçek tekrar çalıştırma henüz bekliyor; olası kök nedenin gerçek dosyada giderildiğini bu aşamada iddia etmiyorum.

**Sonraki adım:** Yerel araştırma dalımı fast-forward ile eşitleyip mevcut ön etiket çalışma dosyasını koruyarak inceleme aracını yeniden başlatacağım. Yeni hata çıkarsa fiziksel satır numarasını inceleyeceğim.

## LOG-102 — 2026-12-28

**Aşama:** NLP-08.9.16 — Yapay zekâ destekli geliştirme aday ön etiketleme.

**Gerçekleşen:** Yerel WSL ortamımda üretilen dev soru ve aday dosyalarını özel çalışma ortamında incelemeye sundum. Soru dosyası SHA-256 değeri aday manifestiyle eşleşti; 25 dev soru kimliği, 709 soru–aday oluşumu ve bunların 627 benzersiz chunk ID'si doğrulandı. Test sorularımı bu incelemeye dahil etmedim.

**Yöntem:** Strateji ve sıralama bilgilerini göstermeyen, soru kimliği ve pasaj ID'sinden türetilen deterministik sırada yapay zekâ destekli ön taramayı uyguladım. Her olağan soru için belirgin konu ipuçlarını öne çıkaran metin alıntılarını inceleyip en az bir hedef iddiayı açıkça veya kısmen destekleyen adayları geçici ilgili olarak işaretledim. Geniş konu/terim ipuçlarının hiçbirinin tam pasajda bulunmadığı adayları sözcüksel ön eleme ile geçici ilgisiz olarak işaretledim; bu yöntem eşanlamlı veya örtük kanıtı kaçırabilir, nihai bilimsel relevance etiketi değildir. Geri kalan adayları kararsız bıraktım. Hiçbir adayın görülmediği durumdan bütün corpus'ta kaynak yokluğu çıkarmadım.

| Ön etiket | Aday oluşumu |
|---|---:|
| Açık/kısmi destek önerisi (relevant) | 158 |
| Sözcüksel ön eleme (irrelevant) | 294 |
| Kararsız (uncertain) | 257 |
| Toplam | 709 |

**Taslak soru düzeyi:** 20 olağan dev sorusunun 18'inde önerilen yanıt iddialarını ve destekleyici adayları hazırladım. C4 bitkilerinde fotorespirasyon ve ekolojik niş/habitat ayrımı için doğrudan kanıt eksikliği olasılığını not ettim; bu iki soru ile beş kapsam sınaması için cevaplanabilirlik kararını boş bıraktım. Beş kapsam sınamasında üç kurgusal tanımlayıcı ve iki özel bilimsel konu var. Aday içinde yeterli kanıt görülmemesi kapsam dışında olunduğunu doğrulamaz.

**Doğrulama:** Özel çalışma dosyam `dev_review_prelabels_v2.json`, orijinal draft ve candidate SHA-256 bağlarına sahip. Gerçek yüklenen dev aday dosyasından oluşturulan inceleme nesnesinde 25 soru ve 709 öneri yüklendi; uzman onayı yokken gold export reddedildi. Bu uyumluluk kontrolü aktif WSL corpus'unun tamamıyla yeniden çalıştırma veya uzman etiketleme testi değildir. Dosyada 0/25 uzman onayı var, reviewer alanları boş, ek corpus araması yapılmış sayılmadı. Öneri dosyası ve pasaj içerikleri GitHub'a aktarılmadı.

**Sonraki adım:** Öneri dosyasını WSL'de ayrı çalışma kopyasından açacağım. Tam pasajlar üzerinden geçici etiketleri doğrulayacağım, kararsızları çözeceğim, ek corpus araması ve uzman onayını her soru için kaydedeceğim. Daha sonra yalnız dev olarak etiketlenmiş relevance skorlarını hesaplayacağım. Nihai test için ayrı, dondurulmuş tasarım ve bağımsız değerlendirme gereğini koruyacağım.

**Durum:** AI destekli ön etiketleme ve format uyumluluğu tamamlandı; gerçek uzman doğrulaması ve gold değerlendirme bekliyor. Bu oranlar retrieval başarısı değildir.

## LOG-101 — 2026-12-28

**Aşama:** NLP-08.9.16 — ANN örtüşme denetimim ve kör uzman etiketleme altyapım.

**Gerçekleşen:** Yerel geliştirme aday dosyamı dev soru dosyasının SHA-256 değeri ve 25 benzersiz soru kimliğiyle eşleştirdim. Altı sıralamanın her birinin 20 farklı ID içerdiğini doğruladım. Exact cosine ile HNSW top-10 aday kesişimini gold etiketlerden bağımsız hesapladım.

| Dil stratejisi | ANN Overlap@10 | Top-1 eşleşme |
|---|---:|---:|
| Türkçe | %97.2 (243/250) | 24/25 |
| İngilizce | %98.4 (246/250) | 25/25 |
| Çift dilli | %98.0 (245/250) | 25/25 |

**Ön yorum:** Üç stratejide exact sonuçlara göre 734/750 top-10 kesişim oluşumu (%97.87) var. Top-1 eşleşmesi 74/75. Bunlar 25 geliştirme sorusuna ait ANN-Exact sıralama benzerliği; uzman relevance recall, bilimsel doğruluk veya bağımsız test sonucu değildir. 150 koşul listesi için gerçek relevance etiketleri henüz yok.

**Geliştirme:** `experiments/paper_review_server.py` aracımla yalnız yerel loopback (127.0.0.1:7879) üzerinde dev adaylarını strateji/sıralama bilgisi olmadan deterministik karıştırılmış sırada gösteriyorum. Soru/şık ile açıklama pasajını ayırt eden insan değerlendirmesine göre ilgili/ilgisiz/kararsız etiketleri, beklenen iddialar, Türkçe anahtar terimler, değerlendirici kimliği ve corpus dışında değil aday havuzu dışında yapılan aktif-pilot ek kanıt aramasını kaydediyorum. Arama sözcük eşleşmesine dayanır ve kapsamın eksiksiz tarandığını kanıtlamaz. Uzman onayı için tüm adayların etiketlenmesi, belirsizliklerin çözülmesi, cevaplanabilirlik/ilgili kanıt tutarlılığı ve ek arama notu gerekir. Taslak ilerleme yerel, hash-bağlı JSON dosyasına kaydedilir; yalnız tamamı açıkça onaylandıktan sonra dev gold JSONL oluşturulur. Altı koşulun sıralamaları değerlendirme ekranında görünmez. Mevcut `retrieval-score` aracına açık `--split dev` seçeneği ekledim; varsayılan test davranışım korunuyor.

**Doğrulama:** Yeni inceleme altyapısının 8 sentetik birim testi, mevcut validasyonun genişletilmiş 15 sentetik birim testi, Python syntax ve JavaScript syntax kontrolleri başarılı. Geçici yapay verili HTTP duman testi yerel sayfa/listesi, kör aday getirme, eksik token reddi ve yetkili taslak/onay kaydetmeyi kontrol etti. Gerçek WSL corpus'u ve tarayıcıda görsel kullanım doğrulaması henüz yapılmadı; sentetik etiketler bilimsel sonuç değildir. Çalışan uygulamama müdahale etmedim; corpus, pasajlar ve gerçek etiketleri GitHub'a göndermedim.

**Sonraki adım:** WSL'de inceleme aracımı açıp mevcut 25 dev sorusunun adaylarını uzman değerlendirmesine sunacağım. Gerçek uzman onayı sonrasında dev relevance puanlarını hesaplayacağım; test verisi dahil edilmeden yöntem/ayarları sabitleyeceğim. AS1–AS4'ün gerçek veri, uzman değerlendirmesi ve tekrarlı testlerini tamamlamadan makale sonucunu oluşturmayacağım.

**Durum:** Gerçek dev ANN örtüşmesi kaydedildi; kör etiketleme yazılımı hazır ve sentetik testleri başarılı. Gerçek gold etiketleri ve bağımsız test deneyleri bekliyor.

## LOG-100 — 2026-12-28

**Aşama:** NLP-08.9.16 — AS2 geliştirme kümesinde ilk gerçek yerel retrieval ölçümü.

**Gerçekleşen:** WSL'de araştırma dalımı 269913a commit'ine fast-forward ile eşitledim. V1 taslağımı koruyarak v2 dosyamı oluşturdum. 21 değişiklik, 120 madde, 25 dev/95 test dağılımı ve v2 SHA-256 `62db6efa963f12c8816eee11a73e22701a6611a5441005aa948b46192ada335e` geçici doğrulama çalışmasımla birebir eşleşti. Bu adımda test sorularına retrieval uygulamadım; yalnız 25 dev sorusunu ayrı dosyaya alıp altı koşulda mevcut 6793 pasajlık pilot indeksim üzerinde aday araması yaptım.

**Donanım ön gözlemim:** RTX 5050 Laptop GPU, 8151 MiB toplam bellek; başlangıçta 0 MiB kullanım, %0 GPU kullanımı, 47 °C ve GPU süreçleri yok. BGE-M3 model yüklemesi başarılı; RAG initialization 14976.78 ms. Bu başlangıç gözleminden tepe VRAM veya eşzamanlı servis performansı çıkarmadım.

**Ölçüm:** Her 25 dev sorusunda Türkçe, İngilizce, çift dilli sorgu × exact cosine/HNSW koşulları. Depth=20; sorgu başına altı yöntemin birleşik aday kümesinde tekrarlar kaldırılır. 25 tamamlanan soru ve toplam 709 soru–aday oluşumu kaydedildi (global benzersiz pasaj sayısı değildir).

| Koşul | Ortalama arama (ms) | Medyan arama (ms) |
|---|---:|---:|
| TR exact | 1.770 | 1.521 |
| TR HNSW | 3.233 | 2.946 |
| EN exact | 1.681 | 1.524 |
| EN HNSW | 2.616 | 2.587 |
| Çift dilli exact | 1.655 | 1.483 |
| Çift dilli HNSW | 2.812 | 2.568 |

**Diğer ölçüm:** İki dilin sorgu embeddinglerinin birlikte oluşturulması ve normalizasyon/birleştirme dahil ortalama embedding aşaması 39.622 ms. Bu değer tek tek dil koşullarının bağımsız embedding maliyeti değildir.

**Ön yorum:** Bu corpus boyutunda ve mevcut uygulamadaki birer arama ölçümünde üç dil stratejisinin tamamında exact araması ortalama olarak HNSW aramasından kısa sürdü. HNSW çağrısında ChromaDB erişim overhead'i de bulunmaktadır; farklı algoritma veya corpus boyutlarına genelleme yapmadım. Bu arama sürelerine cevap üretimi, ASR, ağ, ilk ses ve oynatma dahil değildir. Bir koşulu bilimsel olarak üstün veya nihai kazanan seçmedim.

**Sınırlılık:** Gold pasaj etiketleri, bağımsız uzman incelemesi ve özel geçmiş deneylerin örtüşme kontrolü tamamlanmadı. Test kümesinin retrieval çıktısı üretilmedi. Dev gecikmelerini nihai test ve AS4 uçtan uca bulgusu olarak sunmayacağım. Tek koşul tekrarı nedeniyle istatistiksel anlamlılık iddia etmedim.

**Sonraki adım:** Kaydedilen aday dosyasının soru kimliği/hash ve sıralama bütünlüğünü kontrol edip exact/HNSW ANN top-k örtüşmesini gold relevance metriklerinden ayrı hesaplayacağım. Geliştirme adaylarını strateji ve sıradan bağımsız olarak uzman etiketlemesine hazırlayacağım. Test ayarları ve gold değerlendirme protokolü sabitlenmeden test çalıştırmayacağım.

**Durum:** AS2 geliştirme aday havuzu ve ilk arama süresi ölçümü tamamlandı; ANN bütünlük/örtüşme ve uzman relevance değerlendirmesi bekliyor.

## LOG-099 — 2026-12-28

**Aşama:** NLP-08.9.16 — Benchmark soru ayrımında görünür veri sızıntısı ön kontrolü.

**Gerçekleşen:** Yerel WSL çıktımda 120 soruluk taslakta 25 geliştirme ve 95 test maddesi bulunduğunu doğruladım. Önceki retrieval geliştirme deneylerimi (LOG-020, LOG-049 ve sonraki exact/HNSW, reranking, çift dilli pilotlar, LOG-095) ve public kaynak ağacındaki bilimsel/ASR/yanıt test örneklerimi karşılaştırdım. Mitokondri, DNA replikasyonu, protein sentezi, mayoz, ATP, glikoliz, ışığa bağlı fotosentez, ekosistemde enerji akışı ve mutualizm gibi daha önce çalıştığım doğrudan veya kısmen örtüşen test hedeflerini temkinli biçimde dışlamak üzere 21 yeni Türkçe/İngilizce soru taslağı yazdım.

**Tasarım:** `experiments/paper_prepare_split.py` betiğim orijinal generator ile birebir eşleşen etiketsiz v1 dosyasını kabul eder; 21 eski test kimliğini emekliye ayırıp -r2 son ekli 21 yeni kimlik üretir. Geliştirme satırlarını, diğer soruları ve konu/split dengesini değiştirmez. V1 silinmez; v2 ve değişiklik manifesti ayrı, yalnız yerel dosyalara yazılır. Kaynak ve hedef SHA-256 değerleri, eski/yeni kimlikler ve değişiklik gerekçeleri kaydedilir. Üzerine yazma reddedilir. Henüz ne uzman onayı ne gold pasajlar ne de cevaplanabilirlik işaretlenmiştir.

**Doğrulama:** Salt okunur public kaynaklardan geçici dizinde üretilen generator v1 ile dört bağımsız kontrol başarılı: 120 soru, 95/25 dağılım ve 21 değişiklik ile kaynak dosyanın korunması; iki ayrı üretimde aynı v2 SHA-256; mevcut dosyanın üzerine yazma reddi; değiştirilmiş v1 girdisinin reddi. Geçici v2 SHA-256: `62db6efa963f12c8816eee11a73e22701a6611a5441005aa948b46192ada335e`. Gerçek WSL ortamında yeni betiği henüz çalıştırmadım; model, GPU ve corpus araması bu adımda yapılmadı.

**Sınırlılık ve karar:** Bu, erişebildiğim pilot ve test örneklerinden yola çıkan muhafazakâr ön taramadır; yerel özel ASR kayıtları, diğer geçmiş soru setleri, yeni çeviri çiftleri ve kalan içerik örtüşmesi için kontrol bekliyor. Kurgusal tanımlayıcıların dev/test içinde aynı şablonu paylaşması nedeniyle kapsam deneyini ayrı tabaka olarak raporlayacağım. Nihai test seti henüz dondurulmadı. V2 adayları uzman incelemesi ve kapsam doğrulaması bekliyor. Eski çalışmaları tekrar test başarısı gibi sunmayacağım.

**Sonraki adım:** Yerel WSL'de v2 dosyasını ve manifesti oluşturup SHA-256/dengesini karşılaştıracağım; kalan özel geliştirme örnekleriyle örtüşmeyi denetleyip split/çevirileri aday aramasından önce sabitleyeceğim. Retrieval koşulları ve gold etiketleme bundan sonra yürütülecek.

**Durum:** V2 taslak hazırlama altyapısı tamamlandı; yerel doğrulama ve bağımsız benchmark onayı bekleniyor.

## LOG-098 — 2026-12-28

**Aşama:** NLP-08.9.15 — Canlı pilot kaynak denetimini kapatma ve kontrollü benchmark hazırlığı.

**Gerçekleşen:** LOG-095 canlı pilotumdaki kalan iki RAG çağrısının kayıtlı beşer kesin pasajını yerelden çıkardım. Yapay zekâ destekli ön incelememde 450. satırdaki aday kümesini kurgusal Zeta-47 sorusunun öncesindeki retrieval kaydı olarak değerlendirdim. 295. satırdaki aday kümesinde bitki hücresi/mitokondri konusuna yakın pasajlar bulunduğunu, fakat tamamlanan turun güvenilir biçimde eşlenemediğini kaydettim.

**Kurgusal tanımlayıcı denetimim (450. satır):** Retrieval 97.98 ms, en yüksek benzerlik skoru 0.506423. Biology 2e PDF 1565, 1574 ve 1564 dizin; PDF 1541 cevap anahtarı; PDF 1188 değerlendirme soruları içermektedir. İncelenen beş adayın hiçbirinde kurgusal enzimin işlevini destekleyen kanıt bulunmadı. Tamamlanan ilgili turda GÜLDİA bilgi yetersizliğini belirtti ve enzim işlevi uydurmadı. Bu tek gözlemden bütün corpus içinde terimin bulunmadığını, genellenebilir abstention başarısını veya halüsinasyon oranını çıkarmadım.

**Kesintili tur denetimim (295. satır):** Retrieval 106.05 ms; beş aday Biology 2e PDF 954 (terimler listesi), 1546 (cevap anahtarı), 643 (iki farklı bilimsel açıklama pasajı) ve 960 (değerlendirme soruları). PDF 1546/643 mitokondrinin ökaryotlarla ilişkisini destekleyen içerikler barındırsa da beş adayın hiçbiri tamamlanan yanıtı kesin olarak eşleyemez. RAG çağrısı ile bir sonraki tamamlanan tur arasında sekiz uzak interrupted=true kaydı var; kaydedilen kullanıcı transkripti tek sözcük ve önceki planlı biyoloji sorusuyla güvenilir biçimde eşleştirilemiyor. Bu turu iddia desteği ve kaynak sayfası oranlarına dahil etmedim; kesintileri yanlış tetikleme olarak etiketlemedim.

**Pilot kapanışım:** Beş RAG çağrısının toplam 25 aday oluşumunu okudum. Tüm çağrıların ortalama retrieval süresi 121.96 ms (N=5; service retrieval, TTFA veya uçtan uca gecikme değil). LOG-097'deki 3 yanıt/19 iddia için geçici 18/19 kaynak desteği ve 11/19 belirtilen sayfa kapsamı değerlerini değiştirmedim. Bir kurgusal soru için bilgi yetersizliği bildirimi, bir tarih sorusu için kapsam reddi ve bir güvenilir eşleştirilemeyen kesintili turu ayrı nitel gözlemler olarak tuttum. Kesin turn/araç girdisi eşlemesi ve uzman onayı eksik olduğundan nihai benchmark sonuçları üretmedim.

**Kararım:** Dizin, cevap anahtarı, soru/şık ve açıklama pasajlarını ayırt etmeye yönelik filtreleme/reranking yaklaşımını yalnız geliştirme kümesinde sınayacağım. Kesin olmayan kanıtı doğru bilgi saymayacağım; tek örnekten benzerlik eşiği seçmeyeceğim. Canlı uygulamama müdahale etmedim. Ham pasajlar, log ve sesler yerelde kaldı.

**Sonraki adım:** 120 taslak sorunun dev/test ayrımını eski pilot ve önceden kullanılan benchmark sorularıyla içerik örtüşmesine göre kontrol edeceğim. Metin/çeviri eşdeğerliğini ve kapsam adaylarını doğrulayacağım; test kümesini aday araması ve model ayarı öncesi donduracağım. Sonrasında altı retrieval koşulunun aday havuzunu oluşturup gold kanıtları uzman incelemesine hazırlayacağım. Araştırma soruları AS1–AS4 için kontrollü deneyler tamamlanmadan makalede nihai performans iddiası sunmayacağım.

**Durum:** Canlı pilotun beş retrieval çağrısına ait aday pasajların ön incelemesi tamamlandı. Bağımsız uzman doğrulaması, kesin tur eşleştirmesi ve kontrollü benchmark deneyleri bekliyor.

## LOG-097 — 2026-12-28

**Aşama:** NLP-08.9.15 — Canlı pilot RAG yanıtlarımın iddia düzeyinde ön kaynak denetimi.

**Gerçekleşen:** Yerel WSL ortamımda yeni validasyon altyapısının 14 sentetik birim testini başarılı tamamladım ve 120 etiketsiz taslak benchmark maddemi oluşturdum (25 geliştirme/95 test önerisi). LOG-095'in 18 Aralık canlı pilot kaydından `pilot-audit` ile kaynak adaylarını çıkardım. İlk üç tamamlanan bilimsel yanıtın öncesindeki RAG kayıtlarına ait beşer pasajı, kesin chunk kimlikleri üzerinden yerel arşivimden okudum. Ham log, ses, pasaj metni ve deney verilerimi GitHub'a aktarmadım.

**Gözlem:** Paylaşılan log kesitinde beş RAG çağrısı (25 aday oluşumu), iki oturumda dokuz tamamlanmış tur ve dokuz uzak kesinti olayı gördüm. Bunlar dokuz bağımsız soru veya dokuz hatalı kesinti değildir. İlk üç RAG kaydı zaman sırasına göre ilgili yanıtlarla uyumludur; kesin araç sorgusu/turn kimliği eşleştirmesi henüz tamamlanmamıştır. Pilot logunda evidence_verified=false olarak kaydedilen durumu değiştirmedim.

**Ön denetim yöntemi:** Yapay zekâ destekli ilk incelemede yanıtları atomik bilimsel iddialara ayırdım. Beş getirilen aday pasajın birleşimi içinde açıkça desteklenen, çelişen veya yetersiz kanıtlı iddiaları işaretledim. Ayrıca yanıtın belirttiği tek PDF sayfasının açıkça desteklediği iddia sayısını ayrı bir metrik olarak kaydettim (sayfa kapsamı; nihai citation accuracy veya kaynakların gerçekten üretimde kullanıldığına dair kanıt değildir). Bu etiketler bağımsız alan uzmanı incelemesi bekleyen pilot etiketlerdir; dondurulmuş test veri kümesine ait değildir.

| Pilot yanıt | RAG log satırı | Retrieval (ms) | İddia | Destek | Yetersiz kanıt | Çelişki | Belirtilen sayfa desteği |
|---|---:|---:|---:|---:|---:|---:|---:|
| Işığa bağlı fotosentez | 45 | 220.14 | 10 | 9 | 1 | 0 | 5 |
| Mitokondri | 138 | 82.17 | 5 | 5 | 0 | 0 | 4 |
| DNA baz eşleşmesi | 193 | 103.45 | 4 | 4 | 0 | 0 | 2 |
| Toplam (süre: ortalama) | — | 135.25 | 19 | 18 | 1 | 0 | 11 |

**Pasaj düzeyinde bulgularım:**
- Fotosentez: OpenStax Biology 2e PDF 257 ve 248 birlikte 9/10 iddiayı açıkça destekledi; uyarılmış elektronun elektron taşıma zincirine aktarılması için aynı aday metinlerde doğrudan ifade yerine dolaylı kanıt vardı. Belirtilen PDF 257 tek başına 5/10 iddiayı destekledi.
- Mitokondri: OpenStax Biology 2e PDF 129 ve 1062 birlikte 5/5 iddiayı destekledi. Belirtilen PDF 129 tek başına 4/5 iddiayı destekledi. Aerobik solunum bağlamının açıklanması gerektiğini ve PDF 129'un basılı sayfa 118'e karşılık geldiğini not ettim.
- DNA: Normal tamamlayıcı baz eşleşmesinde A–T ve G–C iddiaları OpenStax Biology 2e PDF 109'da açıkça bulunuyor (aday sırası 5, skor 0.489502). A/G purin ve T/C pirimidin sınıflandırması Biology 2e PDF 108 (sıra 4) ve OpenStax Microbiology PDF 427 (sıra 3) ile destekleniyor. Belirtilen PDF 109 tek başına 2/4 iddiayı açıkça destekliyor. İlk sıradaki Microbiology PDF 449 (skor 0.526471), bir çoktan seçmeli soru seçeneği olarak yanlış A–G eşleşmesi ifadesini içeriyor; bunu doğru bilimsel önermeye kanıt saymadım. İkinci aday mutasyon bağlamındadır. Soru/şık ve bilimsel açıklama ayrımının retrieval/reranking aşamasında sınanması gerektiğini belirledim.

**Ön sonuç:** Bu üç yanıtta 18/19 (%94.74) iddia desteği ve 11/19 (%57.89) belirtilen PDF sayfası kapsamı hesapladım. Bunlar aynı küçük pilot örneklemindeki betimsel, geçici oranlardır; bağımsız bilimsel doğruluk, halüsinasyon oranı, sistem geneli faithfulness veya nedensel RAG etkisi değildir. DNA sorusunun kayıtlı transkripti belirgin bozulmalar içeriyor; referans ses/transkript ve eşlenmiş deney koşulları olmadan WER, ASR hata etkisi veya Dual-ASR üstünlüğü hesaplamadım.

**Karar:** Çıktılarımda kaynak sayfası kapsamı ile aday bağlamına dayandırmayı ayrı tutacağım. Çoktan seçmeli soru seçeneklerini doğrulanmış bilgi olarak kabul etmeyen pasaj türü denetimini geliştirme kümesinde sınayacağım; çalışan canlı uygulamamı bu pilot gözleme dayanarak değiştirmedim.

**Sonraki adım:** Geri kalan iki RAG kaydının tur bağlantısını, kesintilerini ve kapsam dışı/kurgusal soru davranışını ayrı inceleyeceğim; kesin eşleştirme sağlanamayan örnekleri puanlamayacağım. Uzman onaylı gold etiketleri ve geliştirme/test ayrımını sabitledikten sonra AS1–AS4'ün kontrollü deneylerine geçeceğim.

**Durum:** Üç pilot bilimsel yanıtın yapay zekâ destekli ilk kaynak denetimi kaydedildi; bağımsız uzman incelemesi ve makale deneyleri tamamlanmadı.

## LOG-096 — 2026-12-28

**Aşama:** NLP-08.9.15 — Makale için AS1–AS4 doğrulama altyapısına geçiş.

**Gerçekleşen:** GitHub'daki 51b8a24 commit'ini salt okunur çalışma kopyasına aldım. Ana çalışan uygulamama müdahale etmeden bağımsız araştırma betiklerimi geliştirdim. Türkçe ve İngilizce 100 biyoloji sorusu ile 20 kapsam sınaması adayı hazırladım. Hepsini taslak, doğrulanmamış olarak işaretledim; 25 geliştirme ve 95 test maddesi önerdim. Gold pasajların ve corpus kapsamının yerel uzman incelemesi beklediğini açıkça kaydettim.

**Deney altyapısı:** AS1 için aynı ses dosyasına bağlı referans/Gemini/Whisper ve offline seçilmiş Dual-ASR WER/CER, terim koruma, seçim kapsamı ve downstream retrieval ölçümünü hazırladım. AS2 için 6793 pilot pasaj üzerinde TR/EN/çift dilli exact/HNSW aday havuzu, gold Recall/Precision/HitRate/MRR ve ayrı ANN örtüşmesi tanımladım. AS3 için LOG-095 kaydındaki kesin chunk ID'lerini yerelde çıkarmayı ve araştırmacı iddia etiketlerini puanlamayı hazırladım; yanıtı log satırına kesin bağlamadan etiketlemedim. AS4 için tekrarlı süre/başarı/örneklenen VRAM kayıtlarını özetleyen ve eksik veriyi sıfıra çevirmeyen hesaplama altyapısı ekledim. Gerçek bulut üretici 2x2 koşulu, canlı TTFA toplama ve GPU çalıştırması beklemektedir.

**Doğrulama:** Mevcut 63 Python kaynağı AST ve 6 Bash betiği syntax kontrolünü geçti. 12 bağımsız mevcut modül 150/150 gömülü örnekte başarılı. Public checkout'ta gerçek biology_lexicon.json ve scientific_claims.json bulunmadığı için orijinal fusion, bilimsel benchmark ve kısa yanıt denetimi gerçek veriyle çalışmadı. Varsayılan input evidence validator eksik lexiconla fail-closed davrandı; küçük sentetik test lexiconuyla 13/13 validator ve 27/27 fusion sınıf kararı geçti. Yeni deney altyapısının 14 sentetik unittest testi geçti. Bunlar gerçek ses tanıma doğruluğu, bilimsel yanıt doğruluğu veya uçtan uca hız ölçümü değildir.

**Sınırlılık:** Yerel WSL/GPU, izin manifesti, vektör arşivi, gerçek ses kayıtları ve LOG-095 ham logları bu çalışma ortamında bulunmadığından AS1–AS4'ün bilimsel sonuçlarını ölçmedim. Fusion canlı kararı değiştirmiyor. Mikrofon yanlış tetikleme problemi ve kaynak sadakati validasyonu kapanmadı. Yeni bir öğrenci erişimi, model veya ses eşikleri değiştirmedim; özel veriler GitHub'a aktarılmadı.

**Sonraki adım:** WSL'de mevcut veri arşivini preflight ile doğrulayıp LOG-095 kesin pasajlarını çıkaracağım. Geliştirme/test ayrımını donduracağım, aday havuzundan gold etiketleri doğrulayacağım ve dört araştırma sorusunu gerçek, izinli, yerel veriyle ölçeceğim.

**Durum:** Deney tasarımı, veri kümesi taslağı ve çalıştırılabilir ölçüm altyapısı hazır; bağımsız bilimsel validasyon bekliyor.

## LOG-095 — 2026-12-18

**Aşama:** NLP-08.9.15 — Canlı halüsinasyon ve kaynak bildirimi pilotu.

**Gerçekleşen:** rag_app_20261218_020453 oturumunda yedi planlı sorumu sordum; birden fazla takip ve kesinti de oluştu. İlk üç bilimsel sorunun tamamlanan transkriptlerinde ışığa bağımlı reaksiyonlar, mitokondri ve DNA baz eşleşmesi açıklandı. Bitki hücresinde mitokondri bulunmadığı öncülü reddedildi; ancak ilk yanıt kesildi ve sonraki tamamlanan tur özgün soruyla güvenilir biçimde birebir eşleşmedi. Kurgusal Zeta-47 enzimi için bilgi yetersizliği belirtildi, tarih sorusu reddedildi, fotosentez için daha önce belirtilen Biology 2e PDF 257 kaynağı tekrarlandı.

**Ölçüm:** İlk oturumda beş RAG çağrısının retrieval süreleri 220.14, 82.17, 103.45, 106.05 ve 97.98 ms. Paylaşılan tüm kesitte dokuz remote interrupted=true olayı var; bunların tamamını yanlış tetikleme olarak sınıflandırmadım. LOG-094 sürümüne fast-forward ve iki Python dosyası syntax kontrolü başarılı. rag_app_20261218_021219 oturumunda halfduplex=1 ile mitokondri sorgusu 103.84 ms retrieval, 107.49 ms HTTP/doğrulama; tamamlanan 33 sözcüklü yanıt kaynak adı/sayfa içermedi. Mikrofon cevap süresince MUTED, ardından OPEN.

**Sınırlılık:** İlk pilotun kaynak adayları kayıtlı, kesin chunk metinleri henüz karşılaştırılmadı; evidence_verified=false. Aday kaynak ile söylenen kaynak eşleşmesi iddia desteği değildir. ASR uyumsuzlukları ve kesintiler nedeniyle bağımsız WER, halüsinasyon oranı ve yedi soruda uçtan uca başarı hesaplamadım. LOG-094 için açık kaynak isteme testi henüz tekrar edilmedi. Half-duplex modunda söz kesme mümkün değil; açık mikrofon modundaki yanlış tetikleme sorunu sürüyor.

**Sonraki adım:** Kaydedilmiş chunk ID'leriyle yerel metin arşivinden kesin pasajları çıkarıp cevap iddialarını tek tek desteklenen/çelişen/yetersiz kanıt olarak değerlendireceğim. Ses algoritmasına bu adımda müdahale etmeyeceğim.

**Durum:** İlk davranış pilotu kaydedildi; pasaj düzeyinde bilimsel sadakat denetimi ve ses kesme iyileştirmesi bekliyor.

## LOG-094 — 2026-12-18

**Aşama:** NLP-08.9.15 — İsteğe bağlı sesli kaynak bildirimi.

**Gözlemim:** GÜLDİA her bilimsel cevap sonunda kitap adı ve PDF sayfasını sesli bildiriyor. Doğal öğretmen anlatımı için kaynak bilgisinin yalnızca açıkça istendiğinde seslendirilmesini tercih ediyorum.

**Geliştirme:** biology_agent.py (6e96af9a755a24f3a379f19a69143419d3caf71e835f362e65710fabdfb330da) ve rag_research_context.py (7d89d733de3e0538957ccd957335e937ea7231fd01b187ea03f3ed49a2024f31) talimatlarını uyumlu biçimde güncelledim. Normal cevapta sesli atıf yok; açık kaynak isteğinde bilinen kitap ve PDF sayfası aktarılır. Önceki cevabın kaynağı kesin değilse belirsizlik belirtilir. RAG çağrı zorunluluğu, kaynak kapsamı, aday metadata logları ve öğrenci erişimi kısıtı korunur. Her iki uzak dosyanın içeriğini yeniden okuyarak doğruladım.

**Sınırlılık:** Talimat değişikliği generatif model davranışını garanti etmez. Gerçek iddia–kanıt eşleştirmesi ve geçmiş cevabın kesin atıf bağı henüz doğrulanmadı. Yerel syntax ve canlı regresyon testleri bekliyor. Modeller, veritabanı ve ses algoritmaları değiştirilmedi.

**Sonraki adım:** Yerel depoyu fast-forward ile eşitleyip iki dosyanın syntax kontrolünden sonra yalnızca ana uygulamayı yeniden başlatacağım. Normal biyoloji sorusu ve açık kaynak isteğiyle davranışı kontrol edeceğim.

**Durum:** Kaynak kodu güncellendi; canlı doğrulama bekliyor.

## LOG-093 — 2026-12-18

**Aşama:** NLP-08.9.15 — Bilimsel kaynak sadakati deneyine hazırlık.

**Gerçekleşen:** Yerel depomu LOG-092 sürümüne eşitledim. Port çakışması kontrolünde üç model servisi zaten aktifti; RAG (7867), ASR (7866) ve VC (7865). Ana uygulamayı modelleri yeniden yüklemeden kaynak bağlamı, transkript kaydı ve pedagojik V2 etkin olarak başlattım. Uygulama başlangıcı başarılı oldu.

**Ölçüm:** Model servisleri açık ve ana uygulama henüz kapalıyken GPU belleği 3594/8151 MiB; kullanılabilir RAM 2.4 GiB. 

**Gözlem:** Canlı kullanımda otomatik söz kesmenin konuşma dışı kısa mikrofon seslerinde de tetiklendiğini bildirdim. Bu, enerji tabanlı algılamanın yanlış pozitif davranışına ilişkin nitel gözlemdir; tarayıcı olaylarıyla neden ve oran henüz doğrulanmadı.

**Kararım:** Kaynak sadakati deneylerini kesintisiz yürütmek için mevcut halfduplex=1 geri dönüş seçeneğini kullanacağım. Kalıcı çözüm için konuşma aktivitesi algılama ve kontrollü yanlış tetikleme deneyleri değerlendirilecek. Bu aşamada algılama eşikleri ve model kodu değişmedi.

**Durum:** Bilimsel cevap ve halüsinasyon deneyleri henüz tamamlanmadı.

## LOG-092 — 2026-12-18

**Aşama:** NLP-08.9 — Bilimsel kütüphane ve RAG araştırma raporu.

**Gerçekleşen:** Bilimsel kütüphane ve RAG altyapı çalışmalarımı LOG-001–091 kayıtları temelinde Word teknik araştırma raporunda derledim. 10 kitaplık corpus, 9510 sayfa, 18891 chunk ve embedding, kaynak izin manifesti, PDF metin çıkarımı, bağımsız bütünlük kontrolleri, batch benchmark, ChromaDB indeksleri, exact cosine–HNSW karşılaştırması, passage reranking ve çift dilli sorgu deneyleri, servis ve canlı entegrasyon ölçümleri ile olumsuz deneyleri raporladım. Sesli etkileşim sırasında ortaya çıkan sorunları RAG entegrasyonu bağlamında belgeledim.

**Çıktı:** GULDIA_Bilimsel_Kutuphane_RAG_ArGe_Raporu_2026-12-18.docx; 37 sayfa, 44 tablo, 17 grafik/şekil. Her LOG kaydını ilgili rapor bölümüne bağlayan izlenebilirlik dizini ve kayıtlı SHA-256/commit kimlikleri eklendi. Word sayfalarının render çıktısını kontrol ettim.

**Sınırlılık:** Rapor mevcut deney ve gözlem kayıtlarının sentezidir. Bu aşamada yeni WSL/GPU deneyi, uzman bilimsel cevap validasyonu, kaynak izin onayı veya öğrenci testi yapmadım. Tam arşiv ve 6793 kayıtlık aktif araştırma kapsamını birbirinden ayırdım. Word raporunun kendisini depoya eklemedim.

**Durum:** Bilimsel kütüphane ve RAG teknik raporu hazır. Bilimsel iddia–kanıt eşleştirme ve halüsinasyon kontrolü validasyonu bekliyor.

## LOG-091 — 2026-12-18

**Aşama:** NLP-08.9.14.5 — Açık mikrofon ve canlı RAG birlikte çalışma gözlemi.

**Gözlemim:** Son canlı oturumumda (e8eb1dce6f59) GLD1 protokolü ve MIC GATE OPEN (3597.316) kaydını gördüm. Paylaştığım son oturum kesitinde sonraki MUTED kaydı bulunmuyor. Üç tamamlanan konuşma turu ve üç başarılı RAG CONTEXT / retrieve_knowledge çağrısını doğruladım. Her çağrıda beş aday pasaj getirildi. Önceki oturumlara ait tekrar paylaşılan kayıtları yeni deney olarak saymadım.

**Ölçümler:** Retrieval süreleri 105.70, 38.86, 37.86 ms (ortalama 60.81 ms); HTTP ve doğrulama dahil 118.08, 42.48, 40.98 ms (ortalama 67.18 ms). En yüksek skorlu adaylar sırasıyla OpenStax Microbiology PDF 181 (0.550504), Environmental Biology PDF 59 (0.620047) ve OpenStax Biology 2e PDF 131 (0.623288). Üç çağrıda evidence_verified=false. Tamamlanan tur transkriptleri sırasıyla 6, 11 ve 28 sözcük. ASR işlem süreleri 0.174, 1.004 ve 0.271 s; üçünde agreement=different ve ground_truth_verified=false. Ses dönüşüm isteklerinde HTTP 200 yanıtları gözlemledim.

**Sınırlılık:** Tarayıcı BARGE_IN telemetrisi bu sunucu kaydında bulunmuyor. LOG-090'daki olumlu canlı gözlemimi koruyorum; ancak otomatik kesme gecikmesi, yanlış tetikleme oranı, referans ASR doğruluğu ve üretilen cevabın kaynak sadakati henüz doğrulanmadı. Üç retrieval çağrısını üç ayrı tamamlanmış yanıtla birebir eşleştirmiyorum. Kesilen konuşmalarda transkript uzunluğu tam yanıt uzunluğu olarak yorumlanamaz.

**Kararım:** Çalışan ses ve RAG yapılandırmasını koruyacağım. Sonraki bilimsel doğrulamada bir tam cevap transkriptini ilgili kesin pasajlarla karşılaştıracağım; yeni bir sorun ortaya çıkmadan başlatıcı veya ses algılama eşiklerini değiştirmeyeceğim.

**Durum:** Açık mikrofon ve canlı RAG birlikte çalışma gözlemi olumlu; bilimsel kaynak sadakati ve nicel ses performansı doğrulaması bekliyor.

## LOG-090 — 2026-12-18

**Aşama:** NLP-08.9.14.5 — Otomatik söz kesme ilk canlı gözlemi.

**Gözlemim:** Otomatik söz kesme duyarlılığına ilişkin LOG-089 güncellemesinin ardından GÜLDİA'nın ben konuşmaya başladığımda susmasını canlı kullanımda başarılı buldum. Manuel söz kesme düğmesine ihtiyaç duymadan doğal konuşmayı hedefleyen arayüzü koruyacağım.

**Sınırlılık:** Bu sonuç ilk nitel kullanıcı deneyimime dayanıyor. Yeni sürümün BARGE_MIC, BARGE_DETECTED ve BARGE_IN olaylarını içeren tarayıcı telemetrisi, tekrarlı müdahale deneyi, yanlış tetikleme oranı ve uçtan uca kesme gecikmesi henüz kayda alınmadı. Önceki sunucu logları yeni algılayıcının başarı kanıtı değildir.

**Kararım:** Mevcut 400 RMS ve 3/5 kare yapılandırmasını şimdilik koruyacağım. Yeni bir sorun gözlemlemeden eşikleri, modelleri veya başlatıcıları değiştirmeyeceğim.

**Durum:** İlk canlı söz kesme gözlemim olumlu; nicel doğrulama bekliyor.

## LOG-089 — 2026-12-18

**Aşama:** NLP-08.9.14.5 — Otomatik söz kesme ve mikrofon duyarlılığı.

**Gözlemim:** GÜLDİA konuşurken araya girdiğimde otomatik olarak susmadığını gözlemledim. Manuel söz kesme düğmesi yerine tamamen sesle kontrol edilen doğal konuşmayı hedefliyorum. Önceki 900 RMS ve dört ardışık kare koşulunun kısa veya düşük enerjili konuşmaları kaçırabileceğini değerlendirdim; gerçek neden henüz telemetriyle doğrulanmadı.

**Geliştirme:** guldia_live_v1.html dosyamda cdc27f5256daa328f77b56681f22f297c4f87faa60c47724547a8b688b80b662 commit'i ile manuel Sözünü kes düğmesini kaldırdım; otomatik barge-in varsayılan, halfduplex=1 geri dönüş seçeneği oldu. 4b814ccbe3238cd638c2c0b0cde455c24c40bbc4a4c14ccfe9dbfd907808fbbc commit'i ile RMS eşiğini deneysel olarak 400'e indirdim. 512 örnekli 16 kHz karelerden son beş karenin en az üçünde eşik aşımı arıyorum: 160 ms pencere içinde 96 ms aktif kare. Konuşma başlangıcında eski oynatma kuyruğunu iptal ediyorum. BARGE_MIC, BARGE_DETECTED ve BARGE_IN telemetrisi ile mikrofon enerjisini ve tetiklemeyi gözlemleyeceğim. Uzak dosyayı tekrar okuyarak değişiklikleri kontrol ettim.

**Sınırlılık:** 400 RMS ve 3/5 kare deneysel seçimlerimdir; canlı konuşma duyarlılığını, yankıya karşı dayanıklılığı ve kesme gecikmesini henüz ölçmedim. Enerji tabanlı algılama konuşma ile çevresel sesleri kesin ayıramaz. JavaScript ve canlı regression testleri bekliyor. Mevcut model ve başlatıcıları değiştirmedim.

**Sonraki adım:** Yalnızca git pull ve tarayıcı yenilemesiyle yeni arayüzü test edeceğim. Model ve ana uygulama süreçlerini yeniden başlatmayacağım. Kulaklıkla doğal bir müdahale sırasında BARGE_MIC ve BARGE_IN olaylarını inceleyeceğim.

**Durum:** Otomatik söz kesme varsayılan hale getirildi; canlı doğrulama bekliyor.

## LOG-088 — 2026-12-18

**Aşama:** NLP-08.9.14.4 — Yerel barge-in ve oynatma iptali.

**Gözlemim:** Mikrofonun açık olduğu konuşma deneyinde de 'sus' komutumla GÜLDİA'yı durduramadım. Mevcut uygulamada uzak üretim tamamlandıktan sonra yerel VC ve oynatma kuyruğunun devam edebildiğini tespit ettim. Bu mekanizmanın gözlenen soruna ne ölçüde katkı verdiğini henüz ölçmedim.

**Geliştirme:** guldia_live_v1.html dosyamı 65d0ca7ba22fb956be10b87ed0b3a854ac02ae7057ae2b8a5448cdc14dd36b87 commit'i ile güncelledim ve uzak içeriği doğruladım. halfduplex=0 deney modunda ham PCM16 mikrofon karelerinin RMS enerjisine göre yerel konuşma başlangıcı algılama ekledim: RMS eşiği 900, süre 128 ms (512 örnekli 16 kHz karelerle 4 ardışık kare), yeniden tetikleme aralığı 400 ms. Algılama sırasında clearAudio ile planlanmış sesleri durdurup vcEpoch üzerinden eski dönüşüm sonuçlarını geçersiz kılıyorum. Uzak üretim sürüyorsa kalan ses paketlerini generationComplete, turnComplete veya interrupted sınırına kadar oynatmıyorum. Oturumu kapatmadan yerel oynatmayı iptal eden Sözünü kes düğmesini de ekledim. BARGE_IN olayını voice_debug telemetrisine dahil ettim.

**Sınırlılık:** Bu yöntem sözcük tanıma değil, enerji tabanlı konuşma başlangıcı algılamasıdır. Gürültü ve yankı yanlış tetiklemeye, düşük ses algılanmamaya neden olabilir; ilk deneyde kulaklık kullanacağım. 128 ms yapılandırma hedefidir, ölçülmüş uçtan uca kesme gecikmesi değildir. Bekleyen sunucu VC hesaplaması durdurulmuş sayılmaz; eski sonuçlar oynatılmaz. Yerel JavaScript ve canlı kesme testlerini henüz tamamlamadım. Model ve Python sunucu kodunu değiştirmedim.

**Sonraki adım:** git pull --ff-only ile arayüzü alıp tarayıcıyı yenileyeceğim. Ana uygulamanın home endpoint'i HTML dosyasını her istekte okuduğundan model veya uygulama sürecini yeniden başlatmadan halfduplex=0 ve voice_debug=1 ile test edeceğim. BARGE_IN telemetrisi, Türkçe konuşma ve sonraki konuşma turunun devamını inceleyeceğim.

**Durum:** Yerel söz kesme kaynak kodu hazır; gerçek sesli test bekliyor.

## LOG-087 — 2026-12-18

**Aşama:** NLP-08.9.14.3 — Türkçe dil kararlılığı ve söz kesme.

**Gözlem:** Canlı ses testimde GÜLDİA'nın cevap sırasında İspanyolcaya geçtiğini ve 'sus' komutumla konuşmayı durduramadığımı gözlemledim. Kaynak dilinin değişime neden olduğu doğrulanmadı. guldia_live_v1.html varsayılan half-duplex modunda konuşma/VC kuyruk süresince mikrofonun sessiz PCM gönderdiği ve mevcut halfduplex=0 seçeneğinin bu kapıyı devre dışı bıraktığı incelendi.

**Geliştirme:** biology_agent.py 8d381b68044033d58252a871f24ac82d3cdaafc0d209445e29a0759ed63d59f7 commit'inde Türkiye Türkçesi, yabancı kaynakların Türkçe aktarımı ve sesli durdurma komutlarının ayrı iletişim amacı olarak ele alınması açıklaştırıldı. guldia_live_v1.html 86e0aeae8dd67a81ef301c9f40900d4ab5ba1a248ad45e7fd60de99e7679dd5f commit'inde kapanışın tekrar girişine karşı koruma, WebSocket olaylarının kapanırken kaldırılması ve interrupted olayındaki ses paketlerinin oynatılmaması eklendi. Uzak içerikler doğrulandı. Varsayılan mikrofon kapısı ve model servisleri değişmedi.

**Test planı:** Yalnızca uygulama yeniden başlatılacak; kulaklık ile halfduplex=0, voice_debug=1 ve voice_buffer_ms=1000 araştırma oturumu açılacak. Türkçe anlatım ve 'sus' komutuyla gerçek kesilme, CLEAR/remote_interrupted telemetrisi gözlenecek. Durdur düğmesi tüm oturumu kapatan yerel alternatif olarak korunuyor.

**Sınırlılık:** Talimatlar mutlak dil kilidi veya yerel anahtar sözcük algılayıcısı değildir. Açık mikrofon modunda yankı ve yanlış kesilme riski vardır. Canlı test, JavaScript syntax ve gerçek durdurma başarısı henüz doğrulanmadı. Kaynak bağlamı entegrasyonu korunuyor.

**Durum:** Düzeltmeler hazır; kontrollü canlı test bekliyor.

## LOG-086 — 2026-12-18

**Aşama:** NLP-08.9.14.2 — İlk canlı kaynak bağlamı çağrısının doğrulanması.

**Gerçekleşen:** Ayrı uygulama başlatıcısı rag_app_20261218_001933 log dizininde Uvicorn PID 2542 ile hazır oldu; WebSocket /live kabul edildi. RAG CONTEXT ve TOOL retrieve_knowledge ok olayları, ardından tamamlanan turn 1 ve REPLY METRICS kaydı görüldü. Sesli yanıtta kaynak belirtildiğini gözlemledim.

**Ölçümler:** Retrieval 102.44 ms, HTTP ve doğrulama 107.35 ms. Beş aday: OpenStax Biology 2e PDF 241 (0.623080), 253 (0.599662), 240 (0.597285), Environmental Biology PDF 62 (0.596664), Biology 2e PDF 257 (0.591424). evidence_verified=false. Çıktı transkripti 730 karakter, 84 sözcük. ASR ses kaydı 7.712 s, aktif ses %61.4, RMS 1600.71, peak 12100; ASR işlem 0.700 s, agreement=different, ground_truth_verified=false. MIC GATE MUTED 2481.859, OPEN 2531.562; fark 49.703 s, saf üretim veya ses dönüşümü gecikmesi olarak yorumlanamaz. Ses dönüşüm HTTP istekleri 200 OK.

**Sınırlılık:** Canlı kaynak bağlamı aracı başarıyla döndü; mevcut kod akışı pasajları Gemini Live tool response ile iletiyor. Söylenen cevabın tam transkripti, kullanılan sayfalar ve pasajların iddiaları destekleyip desteklemediği henüz incelenmedi. Üretilen yanıtın doğruluğu, kaynak sadakati, kesintisiz oynatma ve ilk ses gecikmesi ölçülmedi. Model süreçlerinin PID sürekliliği ayrıca doğrulanmadı.

**Sonraki adım:** Tam yanıt transkriptini ve bu çağrıda getirilen beş kesin chunk metnini yerel corpus üzerinden eşleştirerek iddia-kanıt ve atıf denetimi yapmak. Sonraki kontrollü sorgularda kaynak bulunmaması ve konu dışı girdiler de test edilecek.

**Durum:** Canlı kaynak bağlamı entegrasyonunun ilk başarılı çağrısı doğrulandı; bilimsel cevap validasyonu bekliyor.

## LOG-085 — 2026-12-18

**Aşama:** NLP-08.9.14.2 — Kaynaklı canlı cevap pilotu.

**Gözlemim:** Kaynak temelli araştırma modu ve fotosentez sorgusuyla yaptığım canlı testte sesli cevabın kaynak belirttiğini gözlemledim.

**Sınırlılık:** Bu gözlem henüz bağımsız log ve yanıt transkriptiyle doğrulanmadı. Kaynak adı, PDF sayfası, ilgili tool çağrısı, gerçek pasaj kullanımı, bilimsel iddia desteği ve ses tamponunun etkisi belirsiz. Kaynak belirtilmesi tek başına faithfulness kanıtı değildir.

**Sonraki adım:** Güncel rag_app logundaki RAG CONTEXT, TOOL, REPLY METRICS ve hata kayıtlarıyla cevap transkriptini karşılaştırmak. Model servislerimi açık tutacağım; doğrulama öncesi kodumu değiştirmeyeceğim.

**Durum:** İlk kaynak belirtme gözlemimi kaydettim; teknik ve bilimsel doğrulama bekliyor.

## LOG-084 — 2026-12-18

**Aşama:** NLP-08.9.14.1 — Yerel kaynak bağlamı doğrulaması.

**Gerçekleşen:** Yerel depomu f704a58 commit'ine fast-forward ile eşitledim. rag_research_context.py, biology_agent.py ve guldia_biology.py syntax kontrolü ardından yerel kaynak bağlamı testimi tamamladım. LOCAL RESEARCH CONTEXT: PASS. Üç sorgu için beşer aday, toplam 15 aday; üç pilot kitabın izin kapsamı, kimlik ve sayfa/karakter offset kontrolleri geçti. Test harici generatif modele pasaj göndermedi.

**Ölçümler:** Fotosentez retrieval 212.85 ms, HTTP ve doğrulama 228.38 ms (Top1 Biology 2e PDF 241, 0.744926); mitokondri 107.88/111.03 ms (Biology 2e PDF 644, 0.597821); DNA replikasyonu 35.91/38.23 ms (Microbiology PDF 465, 0.638842). Ortalamalar 118.88 ve 125.88 ms; evidence_verified=false. Aday sıralamaları LOG-061 ile uyumlu.

**Önceki sesli oturum ek gözlemi:** Ayrı uygulama başlatıcısında 7863 Uvicorn PID 2162 ve WebSocket bağlantısı başarılı. Sekiz tamamlanan turda çıktı transkripti kelime sayıları 46, 19, 50, 22, 26, 33, 42, 74; toplam 312, ortalama 39. ASR agreement 2 exact_match, 5 different, 1 not_assessed; ground_truth_verified=false. Son tur 45 s kayıt, aktif ses %0; ses kanıtı ile turn eşleştirmesinde ayrıca inceleme gerekli. Logda kaynak retrieval çağrısı görülmedi. Kesinti nedeni ve önceki/sonraki uzunluk farkı kontrollü ölçülmedi.

**Sonraki adım:** Model servislerimi açık tutarak yalnızca ana uygulamada GULDIA_RAG_RESEARCH_CONTEXT=1 ile araştırma modunu açıkça etkinleştireceğim. Bu mod seçilen üç CC BY pilot kitap pasajlarını mevcut Gemini Live hizmetine iletir. Canlı kaynak adı/sayfa kullanımını ve pasaj desteğini kontrol edeceğim. Kaynakla sınırlandırılmış yanıt davranışı, üretim onayı ve bilimsel doğruluk henüz doğrulanmadı.

**Durum:** Yerel kaynak bağlamı testi başarılı; canlı bağlamlı cevap testi bekliyor.

## LOG-083 — 2026-12-18

**Aşama:** NLP-08.9.14.1 — Kaynak bağlamlı araştırma modu.

**Geliştirme:** rag_research_context.py (c62558606f729baffd492633c8fe1dde93d0d7fa83ddd29f04a8f340a2ef1917) dosyasını projeme ekledim. Mevcut yerel RAG endpoint'inden alınan en fazla beş pasaj; üç pilot kitap allowlist'i, manifest lisans/statü, pilot ID, sayfa ve karakter offset kontrolleriyle doğrulanır. Başarısız durumda boş belge ve unavailable yanıtı üretilir; eski JSON bilgi tabanına otomatik dönüş yapılmaz. Yerel log yalnızca kaynak metadata ve süre içerir. biology_agent.py (b74b312f0f89b7c47c90e0f5df7572074d195890e9c57f80967870f3e61b09fb) üzerinde GULDIA_RAG_RESEARCH_CONTEXT=1 ile bağlam dalı ve kaynakla sınırlı açıklama talimatları eklendi; varsayılan kapalı. guldia_biology.py (1f201b2866df4758db1c6275a50cdf6f20e6ce283da4b60ad005bf597ce83fa8) kaynak bağlamı çağrısını asyncio.to_thread ile event loop dışına alıyor. Uzak dosyalar doğrulandı.

**Kapsam:** Yalnızca açıkça etkinleştirilen araştırma modunda seçili CC BY pilot kaynak pasajları mevcut Gemini Live tool yanıtına iletilir. Diğer yedi kitap kapsam dışı; üretim ve öğrenci erişimi onayı yok. Yerel test doğrudan RAG endpoint'ini kullanır, harici modele istek göndermez. Kaynak getirme ve izlenebilirlik bilimsel iddia doğrulaması değildir; generatif modelin talimatlara uyumu garanti edilmez.

**Sonraki adım:** Yerel syntax kontrolü ve üç sorguyla bağlam doğrulaması yapacağım; ardından araştırma modunu açıkça etkinleştirip yalnızca uygulama sürecini yeniden başlatarak kaynaklı canlı cevapları ve kaynağa bağlılığı değerlendireceğim. Modeller tekrar yüklenmeyecek.

**Durum:** Kaynak bağlamı bağlantı kodu hazır; yerel test ve gerçek sesli kaynak kullanımı doğrulaması bekliyor.

## LOG-082 — 2026-12-18

**Aşama:** NLP-08.9.13.6 — Uzun yanıtlarda ses sürekliliği.

**Gözlem:** Canlı ses testlerimde uzun cevaplarda kesintiler yaşandığını gözlemledim. Kesinti türüne ilişkin tarayıcı telemetrisi henüz yok.

**İnceleme ve geliştirme:** guldia_live_v1.html kaynak kodunda 24 kHz, CORE=38400, OVERLAP=3840, HOP=34560 (1.44 s) ve sıralı VC istekleri incelendi. VC dönüşümünün oynatma kuyruğundan yavaş olması underrun olasılığı yaratıyor. 301150907221e26d4ff9f1bb8903671ebd854fbc1868ec909853ade44599735b commit'i ile isteğe bağlı voice_buffer_ms (0–2000 ms) başlangıç tamponu ve voice_debug=1 ile dönüşüm, kuyruk, underrun, kesinti telemetrisi eklendi. Uzak kaynak doğrulandı. Varsayılan tampon 0; mevcut model ve PCM işleme korunuyor.

**Sınırlılık:** Yerel JavaScript ve canlı ses A/B testi yapılmadı. Tampon, sürekli olarak gerçek zamandan yavaş inference sorununu tek başına çözmez; ilk ses gecikmesini artırır. Kesinti nedeni henüz doğrulanmadı.

**Öncelik değişikliği:** Sesli yanıtların yüklediğim kitapları kullanmadığını da gözlemledim. Mevcut BiologyAgent RAG shadow yalnızca yerel metadata kaydı üretiyor; eski cevap akışı devam ediyor. Önceliği kontrollü kaynak bağlamı entegrasyonuna verdim.

**Durum:** Ses tampon deneyi hazır; test bekliyor. Bilimsel kaynak bağlamı entegrasyonu sırada.

## LOG-081 — 2026-12-18

**Aşama:** NLP-08.9.13.5 — Ayrı model başlatıcısının doğrulanması.

**Gerçekleşen:** Yerel depomu 7d8ef1e commit'ine fast-forward ile eşitledim. start_rag_models.sh ve start_rag_app.sh dosyalarını indirdim. Ayrı model başlatıcısı 00:03:34 log dizininde RAG, ASR ve VC sağlık kontrollerini geçti; GULDIA MODEL SERVISLERI HAZIR mesajı alındı.

**Ölçüm:** RAG kümülatif 37 s, ASR kümülatif 42 s, VC kümülatif 84 s. Kademeli başlangıç farkları sırasıyla 37, 5 ve 42 s. Önceki birleşik başlatıcıda üç modelin hazır kontrolüne kadar 85 s ölçülmüştü. Tekil başlangıçlar arasındaki 1 s fark optimizasyon kanıtı değildir.

**Karar:** Model başlatıcı terminalimi açık tutacağım. Ayrı uygulama başlatıcısı ile 7863 portu devreye alınacak ve model PID'lerinin korunması sonraki kontrollü uygulama restart testinde ölçülecek. Yeni pedagojik açıklama talimatlarının sesli testi yapılacak.

**Sınırlılık:** Model servislerinin hazır olması doğrulandı. Ayrı uygulamanın başarılı başlangıcı, restart süresi ve model PID sürekliliği henüz doğrulanmadı.

**Durum:** Bağımsız model başlatma başarılı; uygulama başlangıcı bekliyor.

## LOG-080 — 2026-12-18

**Aşama:** NLP-08.9.13.5 — Ayrı uygulama başlatıcısının ilk erişim kontrolü.

**Gözlem:** bash start_rag_app.sh çalıştırdığımda 127.0.0.1:7867/health bağlantısında curl exit 7 hatasıyla karşılaştım. Başlatıcı model servisi hazır değil mesajını vererek ana uygulamayı başlatmadı.

**Analiz:** Sağlık kontrolü beklenen koruyucu davranışı gösterdi. Model başlatıcısının çalışıp çalışmadığı veya yükleme aşaması mevcut çıktıdan belirlenemiyor. RAG arşivinin ya da modelin bozulduğuna ilişkin kanıt yok.

**Sonraki adım:** Mevcut model süreçlerini, portları ve varsa son rag_models loglarını kontrol etmek; yalnızca model süreçleri kapalıysa ayrı model başlatıcısını çalıştırmak. Çalışan modeller yeniden yüklenmeyecek.

**Durum:** Uygulama ön koşul kontrolü çalıştı; bağımsız servis başlangıcı ve yeniden başlatma testi bekliyor.

## LOG-079 — 2026-12-17

**Aşama:** NLP-08.9.13.5 — Model ve uygulama yaşam döngülerinin ayrılması.

**Problem:** Tekrarlanan başlatma testlerimde uzun açılış süreleri gözlemledim. LOG-076 üç modelin ilk hazır kontrolüne kadar 85 s ölçümü mevcut. start_rag_research.sh tek yaşam döngüsüyle bütün süreçleri kapattığından ana uygulama değişikliklerinde gereksiz model yükleme yapılıyor.

**Geliştirme:** Mevcut doğrulanmış başlatıcı korunarak start_rag_models.sh (53ec809a322bb7b181e83a0991c300848a9a48342dce6f32ba2101b96f73c538) ve start_rag_app.sh (066dc6180412a98741df97f3f29b0de51fe60c80758aac0d426d2eaa1c694760) eklendi. Uzak içerikler doğrulandı. Model başlatıcısı RAG/ASR/VC sağlık kontrolleri, kademeli başlangıç süreleri ve PID temizliği içeriyor. Ayrı uygulama başlatıcısı model servislerini sağlık sorgusuyla kontrol edip yalnızca uvicorn 7863 sürecini GULDIA_RAG_SHADOW=1 ile çalıştırıyor. Log dizinleri rag_models_* ve rag_app_* olarak ayrıldı.

**Sınırlılık:** İlk soğuk model yükleme süresini azaltma iddiası yok. Yerel bash syntax, üç modelin ayrı başlatılması, uygulama yeniden başlatılırken model PID'lerinin değişmemesi ve zaman kazancı henüz doğrulanmadı. Mevcut çalışan birleşik oturum zorla kapatılmayacak. Model ağırlıkları ve bağımlılıklar değişmedi.

**Durum:** Ayrı geliştirme başlatıcıları hazır; yerel test bekliyor.

## LOG-078 — 2026-12-17

**Aşama:** NLP-08.9.13.4 — Açıklama derinliği iyileştirmesi.

**Geliştirme:** biology_agent.py dosyamı c7c4e8f57cfe777b0567d3d58b12173e135ad1858f9e1032811a69dc07815941 commit'i ile güncelledim; uzak içeriği doğruladım. Genel kısa yanıt kuralı yerine soru kapsamına ve öğrenci düzeyine uyarlama; doğrudan bilgi sorularında tanım, yapı, mekanizma, neden-sonuç ve gerektiğinde örnek, yaklaşık 4-7 anlamlı cümle hedefi; ayrıntı isteğinde kapsamlı anlatım; aktif değerlendirmede mevcut ipucu ve referans cevabı koruma kuralları. Tamamlanan kesintisiz turlara [REPLY METRICS] ile çıktı transkripti karakter ve sözcük sayısı eklendi; yeni metin kaydı yapılmıyor.

**Sınırlılık:** Talimat değişikliği hedeflenen uzunluğu garanti etmez. Gerçek sesli açıklama uzunluğu ve bilimsel doğruluk yeniden test edilecek. RAG shadow yanıtları mevcut generatif cevaba aktarılmıyor. Model, ses servisleri ve pedagojik durum makinesi değiştirilmedi. Mevcut birleşik başlatıcı tüm süreçleri birlikte kapattığından güncellemenin uygulanması için kontrollü yeniden başlatma gerekecek.

**Durum:** Kaynak kodu güncellendi; yerel syntax, regression ve canlı yanıt testi bekliyor.

## LOG-077 — 2026-12-17

**Aşama:** NLP-08.9.13.3 — Canlı sesli RAG shadow doğrulaması.

**Gerçekleşen:** Tarayıcı testimde WebSocket /live bağlantısının kabul edildiğini, BIOLOGY AGENT HAZIR mesajını ve ses dönüşüm HTTP 200 yanıtlarını gördüm. Oturumda üç tamamlanan TURN ve bir retrieve_knowledge tool çağrısı ile başarılı RAG SHADOW olayı gözlendi. RAG HTTP 343.39 ms, retrieval 324.37 ms; beş OpenStax Biology 2e adayı PDF 241 (0.526808), 243 (0.525591), 253 (0.522913), 257 (0.521038), 240 (0.519128). evidence_verified=false. Turn 1 öncesi Early boundary deferred kaydı mevcut.

**Ses gözlemleri:** ASR turn 1/2/3 süreleri 2.428/0.456/0.551 s; kayıt uzunlukları 4.864/15.488/17.344 s; aktif ses oranları %63.93/%8.13/%9.79; üçünde agreement=different, ground_truth_verified=false. Referans transkript olmadığından WER/CER veya ASR doğruluğu çıkarılamaz. MIC GATE açık/kapalı geçişleri ve başarılı ses dönüşümleri gözlendi.

**Gözlemim:** Yanıtların çok kısa olduğunu fark ettim. biology_agent.py içerisindeki genel kısa yanıt talimatını ve uzun monologlardan kaçınma kuralını inceledim. Bunlar olası katkı nedenleri; ses kesintisi ve gerçek yanıt uzunluğu ayrıca ölçülmedi.

**Sınırlılık:** Üç turda yalnızca bir gözlenen RAG çağrısı; soru ve yanıt transkriptlerimi henüz doğrulama için kayda almadım. Retrieval adaylarının bilimsel doğruluğu onaylanmadı ve öğrenciye aktarılmadı. Canlı shadow erişimi doğrulandı, kaynaklarla sınırlandırılmış cevap üretimi henüz doğrulanmadı.

**Durum:** Canlı RAG bağlantısının ilk başarılı örneği doğrulandı; pedagojik açıklama derinliği iyileştirilecek.

## LOG-076 — 2026-12-17

**Aşama:** NLP-08.9.13.2 — Başlangıç zamanlaması ve servis doğrulaması.

**Ölçüm:** Başlatma testimde kaydettiğim zamanlar: log dizini 23:37:13; ASR ilk HTTP 200 sağlık isteği 23:38:04; VC ilk HTTP 200 /health isteği 23:38:38. Başlangıçtan ASR hazır kontrolüne 51 s, ASR kontrolünden VC kontrolüne 34 s, başlangıçtan üç modelin hazır kontrolüne 85 s. RAG initialization 25334.1 ms (LOG-074). Dört port LISTEN: 7865 PID 821, 7866 PID 785, 7867 PID 572, 7863 PID 1008. VC warmup, CACHE 0 ve 6 CFM STEPS HAZIR mesajları doğrulandı.

**Gözlem:** HF Hub unauthenticated requests uyarısı ve diffusers LoRACompatibleLinear FutureWarning mevcut; VC sağlık kontrolü başarılı. HF erişiminin süreye katkısı, veri indirme miktarı ve toplam uygulama başlangıç süresi kesinleştirilmedi. VC süreç etime 01:59, CPU %29.2, MEM %35.5 anlık ps çıktısıdır; model yükleme süresi değildir.

**Karar:** Açık servisleri koruyacağım; bağımlılık, token veya model değişikliği yapmadan canlı sorgularımı test edeceğim. Sonraki kontrollü restart deneyinde yerel önbellek ve çevrimdışı yükleme seçeneği değerlendirilebilir.

**Durum:** Dört servis aktif; canlı sesli RAG shadow testi bekliyor.

## LOG-075 — 2026-12-17

**Aşama:** NLP-08.9.13.2 — Birleşik başlatıcı doğrulaması.

**Gerçekleşen:** Yerel depomu 5acfbba commit'ine fast-forward ile eşitledim. bash -n kontrolünü takiben start_rag_research.sh betiğimi çalıştırdım. RAG: HAZIR, ASR: HAZIR, VOICE CONVERSION: HAZIR ve GULDIA RAG RESEARCH - HAZIR mesajları alındı. Uvicorn PID 1008, 127.0.0.1:7863; application startup complete ve GET / HTTP 200 OK doğrulandı. LOG-074'teki kısmi başlangıç gözlemi sonrasında dört servis başarıyla başlatıldı.

**Sınırlılık:** Nihai hazır mesajının zaman damgası paylaşılmadığı için toplam açılış süresi hesaplanmadı. Başlangıç gecikmesinin kesin nedeni, cleanup davranışı ve gerçek sesli WebSocket etkileşiminde RAG shadow çağrısı henüz doğrulanmadı.

**Sonraki adım:** Üç kontrollü sesli biyoloji sorgusu ile retrieve_knowledge tool çağrısını, RAG SHADOW metadata ve hata durumlarını inceleyeceğim. Mevcut model ve başlatıcıyı koruyacağım.

**Durum:** Tek komutla dört servis başlatma testi başarılı; canlı RAG shadow doğrulaması bekliyor.

## LOG-074 — 2026-12-17

**Aşama:** NLP-08.9.13.2 — Birleşik başlatıcı gecikme incelemesi.

**Ölçüm:** Başlatma testimde kaydettiğim zamanlar: log dizini 23:37:13, ASR ilk başarılı sağlık isteği 23:38:04, donanım kontrolü 23:38:21. RAG ağırlıkları 391/391 yaklaşık 8 s, servis initialization 25334.1 ms; 7867 ve 7866 portları LISTEN (PID 572 ve 785). voice.log boş, 7865 ve 7863 portları henüz dinlemiyor. GPU 1913/8151 MiB, 51 C, utilization %0, RAM available 3.9 GiB, swap 112 KiB.

**Analiz:** RAG initialization LOG-061 11093.77 ms ölçümüne göre yaklaşık 2.28 kat uzun. Başlatma dizini zamanından itibaren 68 s sonra iki servis hazır. ChatterboxVC başlangıç durumu ve toplam açılış süresi henüz kesinleşmedi. Tek anlık donanım ölçümü darboğazın nedenini kanıtlamıyor.

**Sonraki adım:** Mevcut başlatmayı bozmadan VC süreci, log ve dört portun durumunu incelemek. Tam başlangıç sonucu alınmadan model veya başlatma sırası değiştirilmeyecek.

**Durum:** RAG ve ASR hazır; birleşik başlangıç doğrulaması henüz tamamlanmadı.

## LOG-073 — 2026-12-17

**Aşama:** NLP-08.9.13.2 — Birleşik araştırma başlatıcısı.

**Gerçekleşen:** 15:18:09 yerel saat kontrolünde depomu 9525844 commit'ine fast-forward ile eşitledim. 7863/7865/7866/7867 portlarında servis görülmedi, GPU 0/8151 MiB, 49 C, utilization %1, /health bağlantısı curl exit 7 ile başarısız. Önceki başarılı testler geçerli; kapalı servislerin yeniden başlatılması gerekiyor.

**Geliştirme:** Mevcut start_biology.sh okunarak ayrı start_rag_research.sh (124 satır) oluşturuldu; c7ade930c5cf3d34cb7bea347cff450735c1985939606e43d11d1a97dbd30466 commit'i ile eklendi ve uzak içerik birebir doğrulandı. Önce RAG 7867, ardından ASR 7866, VC 7865, ana uygulama 7863; sağlık kontrolleriyle kademeli başlatma, GULDIA_RAG_SHADOW=1, yerel log dizini, PID takibi ve çıkış temizliği. wait -n ile herhangi bir servis sonlanırsa başlatıcı çıkışa geçer. Mevcut başlatıcı ve bilimsel veri arşivleri değişmedi.

**Sınırlılık:** Yeni betiğin yerel bash syntax, dört servis başlatma, cleanup ve canlı sesli sorgu testlerim henüz yapılmadı. Shadow sonuçları öğrenci yanıtına aktarılmıyor; üretim onayı ve bilimsel kanıt doğrulaması yok.

**Sonraki adım:** git pull --ff-only, bash -n start_rag_research.sh ve bash start_rag_research.sh; hazır mesajı ardından kontrollü canlı sorgular.

**Durum:** Birleşik başlatıcı kaynak kodu hazır, yerel test bekliyor.

## LOG-072 — 2026-12-17

**Aşama:** NLP-08.9.13.1 — Shadow entegrasyon doğrulaması.

**Gerçekleşen:** Yerel depomu 5a9c0f4 commit'ine fast-forward ile eşitledim. biology_agent.py, rag_shadow.py ve rag_shadow_check.py syntax kontrolü ardından mevcut ses Python ortamında entegrasyon testi çalıştırıldı. DISABLED FLAG, LEGACY RESPONSE UNCHANGED, SHADOW FAILURE ISOLATION ve BIOLOGY RAG SHADOW INTEGRATION kontrolleri PASS.

**Ölçümler:** Fotosentez sorgusu için gerçek yerel shadow HTTP 848.62 ms, retrieval 824.58 ms. Beş aday sırasıyla OpenStax Biology 2e PDF 241 (0.744926), Environmental Biology PDF 62 (0.715638), Biology 2e PDF 240 (0.711516), Biology 2e PDF 253 (0.707971), Environmental Biology PDF 63 (0.698788). Sıralama ve skorlar LOG-061 fotosentez sorgusuyla aynı. evidence_verified=false. Servis metinleri legacy tool cevabına eklenmedi; simüle TimeoutError sırasında legacy yanıt eşitliği korundu.

**Sınırlılık:** Tek yerel BiologyAgent tool entegrasyon testi; gerçek WebSocket sesli konuşma henüz test edilmedi. Gecikme farkının nedeni ayrıştırılmadı. Kaynak sıralamasının tutarlılığı bilimsel kanıt doğruluğu değildir. Öğrenci erişimi kapalı; mevcut generatif servis bağımlılığı sürüyor.

**Sonraki adım:** Mevcut üç servis açıkken ana uygulamayı GULDIA_RAG_SHADOW=1 ile kontrollü araştırma modunda başlatmak; canlı test sorgularımda gerçek retrieve_knowledge çağrısı ve shadow metadata çıktısını doğrulamak.

**Durum:** Yerel BiologyAgent RAG shadow entegrasyon ve regression testi başarılı.

## LOG-071 — 2026-12-16

**Aşama:** NLP-08.9.13.1

**Konu:** Mevcut BiologyAgent bilgi erişim aracına kontrollü yerel RAG shadow bağlantısı.

**Gerçekleşen:** Uzak kaynak kodumdan guldia_biology.py'nin BiologyAgent.execute() kullandığını ve mevcut retrieve_knowledge aracının JSON tabanlı olduğunu doğruladım. rag_shadow.py 519386aacb991cc7d9c2962e241b01cb6ae29d99f5f3cfef3027cf1234ceab95 commit'i ile eklendi. biology_agent.py yalnızca retrieve_knowledge dalında dca09a6bbd92aee6bbc335ce762fd73379c7d3339fa24dda59dd71da158cd4a8 commit'i ile güncellendi. Önceki kaynak Git geçmişinde korunuyor. rag_shadow_check.py cbb48b1c1c14e86f8eda3583df4077e3e76776c868778746ba564ce91745f817 commit'i ile eklendi. Üç uzak dosya içeriği doğrulandı.

**Tasarım:** GULDIA_RAG_SHADOW=1 ile isteğe bağlı yerel 7867 bağlantısı; varsayılan kapalı. En fazla bir daemon worker, meşgulken atlama, 5 s HTTP timeout, localhost proxy bypass. Yerel çıktı yalnızca kaynak adı, sayfa, chunk ID, skor, süre ve oturum/turn metadata; araştırma metinleri mevcut tool yanıtına eklenmiyor. Baseline retrieve_knowledge yanıtı değiştirilmedi. Test: kapalı flag, gerçek yerel RAG çağrısı, legacy yanıt eşitliği ve simüle timeout izolasyonu.

**Sınırlılık:** Kaynak aktarımı doğrulandı; yerel syntax/regression ve canlı sesli etkileşim testi bekliyor. Shadow sonuçları bilimsel doğrulama veya öğrenciye RAG cevabı değildir. Mevcut generatif servis bağımlılığı değişmedi.

**Durum:** Kontrollü shadow bağlantı kodu hazır; yerel doğrulama bekliyor.

## LOG-070 — 2026-12-16

**Aşama:** NLP-08.9.12.9 — Eşzamanlı inference doğrulaması.

**Gerçekleşen:** Yerel depomu 12e1232 commit'ine fast-forward ile eşitledim; rag_concurrency_check.py dosyasını indirdim, py_compile ve yerel smoke testini tamamladım. Üç servis eşzamanlı HTTP isteklerine başarıyla yanıt verdi.

**Ölçümler:** Başlangıç GPU 3594 MiB, RAM available 2379.97 MiB, swap 0.11 MiB. ASR HTTP 2706.73 ms, ses 2.0 s, işlem 2.7 s, RTF 1.35, transkript 31 karakter. VC HTTP 1575.37 ms, input/output 96000/96000 bayt. RAG HTTP 545.82 ms, servis içi retrieval 538.51 ms, 5 aday. 11 kaynak örneği, monitor errors boş; sampled max GPU 3734/8151 MiB (%45.81), kalan 4417 MiB; sampled min available RAM 1879.29 MiB, max swap 0.11 MiB. CONCURRENT SERVICE SMOKE TEST: PASS.

**Analiz:** LOG-061 üç tekil sorgu ortalaması 47.58 ms ile karşılaştırıldığında eşzamanlı RAG retrieval yaklaşık 11.32 kat daha uzun. Aynı fotosentez sorgusunun 45.95 ms değerine göre yaklaşık 11.72 kat. Tek ölçüm, ilk ASR isteği ve eşzamanlı farklı iş yükü nedeniyle neden ayrıştırılamıyor. Bellekte üç model için kapasite bulundu; uzun süreli stabilite veya kesin tepe tüketimi doğrulanmadı.

**Karar:** Modellerimi koruyacağım. Mevcut pedagojik tool akışı incelenerek yerel, varsayılan kapalı, araştırma shadow retrieval bağlantısı tasarlanacak. Bilimsel adaylar öğrenciye veya harici generatif modele otomatik aktarılmayacak; mevcut sesli baseline korunacak.

**Sınırlılık:** Tek eşzamanlı smoke test; transkript doğruluğu, ses kalitesi, bilimsel doğruluk ve uçtan uca öğrenci etkileşimi ölçülmedi.

**Durum:** Üç servisin eşzamanlı istek testi başarılı.

## LOG-069 — 2026-12-16

**Aşama:** NLP-08.9.12.9

**Konu:** Üç model için eşzamanlı yerel istek testi hazırlanması.

**Gerçekleşen:** ASR /transcribe WAV ve VC /convert PCM16 HTTP arayüzlerini mevcut kaynak kodumdan doğruladım. rag_concurrency_check.py (133 satır) 2ad490ca557efb1631b4c56428f4651d5fbf9bbb2951b1566fa3fa189c0dc962 commit'i ile depoya eklendi; uzak içerik birebir doğrulandı.

**Tasarım:** Mevcut gemini_live_test.wav dosyasının en fazla iki saniyelik mono PCM16 24 kHz bölümüyle ASR ve VC istekleri, aynı anda fotosentez RAG isteği. Üç HTTP isteği barrier ile eşzamanlı başlatılacak. İstek süreleri, ASR RTF ve transkript uzunluğu, VC PCM uzunluk eşitliği, RAG beş aday ve kapsam bayrakları kontrol edilecek. nvidia-smi ve /proc/meminfo örnekleriyle gözlenen en yüksek GPU/swap ve en düşük kullanılabilir RAM raporlanacak. Yeni bağımlılık veya ses kaydı gerekmiyor; veri yerelde kalıyor.

**Sınırlılık:** Kod uzak depoda doğrulandı, yerel syntax ve eşzamanlı istek testi henüz yapılmadı. Örneklenen maksimumlar mutlak donanım tepesi değildir; tek smoke test bilimsel doğruluk veya uzun süreli stabilite kanıtı değildir.

**Durum:** Test modülü hazır; yerel çalıştırma bekliyor.

## LOG-068 — 2026-12-16

**Aşama:** NLP-08.9.12.8

**Konu:** RAG, ASR ve ChatterboxVC eşzamanlı model yükleme doğrulaması.

**Ölçüm:** 23:52:09 yerel saat itibarıyla aldığım ölçümler: 7865 (PID 3948), 7866 (PID 3812), 7867 (PID 3234) localhost LISTEN; voice /health OK. GPU 3594/8151 MiB (%44.09), kalan 4557 MiB; utilization %0, 53 C, 6 W/24 W. Önceki RAG+ASR ölçümüne göre artış 1681 MiB. WSL RAM 7.6 GiB toplam, 5.2 GiB kullanılan, 91 MiB free, 2.3 GiB available; swap 116 KiB/2 GiB. Kademeli GPU farkları süreç başına doğrudan ölçüm değildir.

**Karar:** Model küçültme yapılmadan üç servisin birlikte çalışırken gerçek istek yükü altındaki kaynak kullanımı ve yanıtları ölçülecek. RAM available ve swap özellikle izlenecek. Mevcut başlatma betikleri ve canlı uygulama korunacak.

**Sınırlılık:** Üç modelin bellekte birlikte bulunması, portlar ve ses servisi sağlık yanıtı doğrulandı. Eşzamanlı inference ve canlı bilimsel RAG bağlantısı henüz doğrulanmadı. Öğrenci erişimi kapalı.

**Durum:** Üç modelin eşzamanlı başlatılması başarılı.

## LOG-067 — 2026-12-16

**Aşama:** NLP-08.9.12.7

**Konu:** RAG ve Faster-Whisper ASR servislerinin eşzamanlı model yükleme doğrulaması.

**Ölçüm:** 23:50:06 yerel saat itibarıyla aldığım ölçümler: RAG 127.0.0.1:7867 PID 3234 ve ASR 127.0.0.1:7866 PID 3812 LISTEN durumunda. GPU 1913/8151 MiB (%23.47), kalan 6238 MiB, utilization %0, 51 C, 6 W/24 W. LOG-064 RAG-only ölçümüne göre toplam GPU bellek artışı 659 MiB; bu fark doğrudan süreç başına bellek ölçümü değildir. WSL RAM 7.6 GiB toplam, 3.1 GiB kullanılan, 4.5 GiB available; swap 0 B.

**Karar:** Mevcut ChatterboxVC servisimi doğrulanmış .venv-tts başlatma yapılandırmasıyla devreye alacağım. Model veya bağımlılık değişikliği yapılmayacak.

**Sınırlılık:** İki servisin aynı anda bellekte bulunması ve port dinlemesi doğrulandı. Eşzamanlı inference, ASR transkripsiyon isteği, TTS ve canlı RAG entegrasyonu henüz test edilmedi.

**Durum:** RAG ve ASR eşzamanlı başlatma başarılı.

## LOG-066 — 2026-12-16

**Aşama:** NLP-08.9.12.6

**Konu:** Mevcut ses çalışma ortamlarının ve başlatma yapılandırmasının tespiti.

**Gerçekleşen:** Yerel depomu b39c31a commit'ine eşitledim. Ortam taramasında zahoor-microscopy-ai altında .venv, .venv-vc ve .venv-tts; guldia_nlp altında .venv-rag; EMDS-6 projesinde ayrı .venv bulundu. guldia_nlp içinde start_biology.sh ve start_nlp.sh mevcut. Uzak depodaki iki başlatma betiği doğrudan incelendi: ASR için zahoor-microscopy-ai/.venv/bin/python, CUDA kütüphane yolları için .venv-vc/lib, ses dönüşümü için .venv-tts/bin/python ve ana uygulama için .venv/bin/python kullanılıyor. start_biology.sh mevcut biyoloji uygulamasını başlatıyor.

**Karar:** Mevcut ASR başlatma yapılandırmamı yeniden kullanacağım. RAG açıkken yalnızca ASR servisi başlatılarak kaynak kullanımı ölçülecek; yeni bağımlılık kurulmayacak, mevcut başlatma betikleri değiştirilmeyecek.

**Sınırlılık:** Ortam yolları ve uzak başlatma kodu doğrulandı; eşzamanlı model yükleme ve inference henüz test edilmedi.

**Durum:** Ortam keşfi tamamlandı.

## LOG-065 — 2026-12-16

**Aşama:** NLP-08.9.12.5

**Konu:** ASR Python ortamı ön kontrolü.

**Gerçekleşen:** Yerel depomu 43e72cc commit'ine fast-forward ile eşitledim. Paylaşılan ortam taraması yalnızca /home/user/guldia_nlp/.venv-rag/bin/python için ASR: False sonucu gösterdi. faster_whisper, av ve numpy bağımlılıklarının birlikte bulunması bu ortamda doğrulanmadı.

**Karar:** RAG ortamıma yeni ASR bağımlılıkları kurmayacağım. Daha önce kullanılan ses ortamları proje dizini dışında veya farklı adla bulunabileceğinden, mevcut sanal ortamlar ve ASR başlatma betikleri salt okunur taramayla belirlenecek.

**Sınırlılık:** Paylaşılan çıktı hangi bağımlılığın eksik olduğunu veya diğer ortamların bulunmadığını kesinleştirmiyor. ASR başlatılmadı; eşzamanlı bellek ölçümü bekliyor.

**Durum:** Ortam keşfi sürüyor.

## LOG-064 — 2026-12-16

**Aşama:** NLP-08.9.12.4

**Konu:** Sürekli RAG servisinin sağlık ve donanım doğrulaması.

**Sonuç:** /health sorgumun yanıtı status=ready, database_records=18891, searchable_records=6793, student_access=false. 23:45:12 yerel saat ölçümünde GPU 1254/8151 MiB (%15.38), kalan 6897 MiB, utilization %0, sıcaklık 48 C, güç 6 W/24 W; GPU Python PID 3234. WSL RAM toplam 7.6 GiB, kullanılan 2.9 GiB, available 4.7 GiB; swap 0 B. LOG-063'teki ilk boş sağlık yanıtı sonrasında servis erişimi doğrulandı; önceki boş yanıtın nedeni kesinleştirilmedi.

**Karar:** Mevcut RAG servisi açık tutularak ses tanıma servisinin mevcut başlatma yapılandırması ve ortamı doğrulanacak; eşzamanlı GPU/RAM tüketimi ölçülecek. Model küçültme kararı gerçek kaynak ölçümüne bağlı.

**Sınırlılık:** Tek anlık boşta servis ölçümü; eşzamanlı inference, TTS ve canlı bağlantı henüz doğrulanmadı. Öğrenci erişimi kapalı.

**Durum:** Sürekli RAG servisi sağlık kontrolü başarılı.

## LOG-063 — 2026-12-16

**Aşama:** NLP-08.9.12.3

**Konu:** Sürekli RAG servisinin ilk erişim kontrolü.

**Ölçüm:** 23:44:11 yerel saat. /health sorgumda boş çıktı aldım. GPU 0/8151 MiB, utilization %0, 52 C, 9 W/24 W; GPU süreci görünmedi. WSL RAM 7.6 GiB toplam, 1.2 GiB kullanılan, 6.3 GiB available; swap 0 B.

**Sınırlılık:** Başlatma terminalinin çıktısı paylaşılmadı. curl -s bağlantı hata mesajlarını gizlediği için servis erişiminin sağlanamamasının nedeni belirlenmedi. Önceki başarılı bağımsız self-test sonucu geçerliliğini koruyor; sürekli servis modu henüz doğrulanmadı.

**Sonraki adım:** 7867 portu, rag_service.py süreç durumu ve hata mesajlarını gösteren health isteği ile tanı yapmak; gerekirse başlangıç terminalindeki hata çıktısını incelemek. Mevcut kodumu ve veri arşivlerimi değiştirmeyeceğim.

**Durum:** İlk erişim kontrolü sonuçsuz; tanı bekliyor.

## LOG-062 — 2026-12-16

**Aşama:** NLP-08.9.12.2

**Konu:** Eşzamanlı model çalıştırma öncesi donanım ve servis durumunun ölçülmesi.

**Ölçüm:** 23:42:20 yerel saat itibarıyla aldığım ölçümler: NVIDIA RTX 5050, 8151 MiB toplam GPU belleği, 0 MiB kullanım, GPU utilization %0, sıcaklık 51 C, güç 8 W / 24 W; NVIDIA-SMI 610.51, KMD 610.71, CUDA UMD 13.3. WSL RAM 7.6 GiB toplam, 568 MiB kullanılan, 7.0 GiB available; swap 2.0 GiB toplam, 0 B kullanım. 7863/7865/7866/7867 portlarında dinleyen servis görülmedi. git status --short boş.

**Karar:** Mevcut ses ve RAG süreçlerinin kaynak ihtiyacı kademeli ölçülecek; önce RAG servisi sürekli modda başlatılıp sağlık ve GPU/RAM ölçümleri alınacak. Mevcut uygulama veya embeddingler değiştirilmeyecek.

**Sınırlılık:** Boşta sistem ölçümü; eşzamanlı model kapasitesi ve canlı entegrasyon henüz doğrulanmadı.

**Durum:** Donanım başlangıç ölçümü tamamlandı.

## LOG-061 — 2026-12-16

**Aşama:** NLP-08.9.12.1 — Yerel servis doğrulaması.

**Gerçekleşen:** Yerel depomu f73a964 commit'ine fast-forward ile eşitledim; 236 satırlık rag_service.py dosyasını indirdim. py_compile ve --self-test kontrollerini tamamladım. BGE-M3 modeli 391/391 ağırlık yüklemesiyle aynı süreçte üç HTTP retrieval isteğine hizmet verdi.

**Ölçümler:** Başlangıç 11093.77 ms. Mitokondri 48.29 ms (Top1 Biology 2e PDF 644, 0.597821); DNA replikasyonu 48.50 ms (Microbiology PDF 465, 0.638842); fotosentez 45.95 ms (Biology 2e PDF 241, 0.744926). Ortalama 47.58 ms; medyan 48.29 ms. Her sorgu beş aday döndürdü. Süreler servis içi retrieval ölçümleridir; HTTP taşıma, cevap üretimi ve seslendirme dahil değildir.

**Doğrulama:** HEALTH CHECK: PASS; REQUEST VALIDATION: PASS; SOURCE SCOPE: PASS; PERSISTENT MODEL TEST: PASS; RAG SERVICE SELF-TEST: PASS. Tam arşiv 18891, arama kapsamı 6793 pilot kayıt. Servis öğrenci erişimi veya doğrulanmış bilimsel cevap sunmuyor. Test sonunda geçici HTTP sunucusu kapandı.

**Sınırlılık:** Üç geliştirme sorgusu ve üç geçersiz istekle sınırlı test; eşzamanlı ASR/TTS GPU kullanımı, canlı uygulama bağlantısı, out-of-domain reddi ve bilimsel kanıt doğrulaması test edilmedi. Önceki Top1 sıralama sorunları sürüyor. Canlı koda değişiklik yapılmadı.

**Sonraki adım:** Mevcut canlı sesli süreçlerle kaynak çakışması ve servis sürekliliği için yerel ortamın durumunu denetlemek; ardından kontrollü yerel shadow retrieval bağlantısını test etmek. Öğrenci erişimi false kalacak.

**Durum:** Bağımsız RAG servis smoke testi tamamlandı.

## LOG-060 — 2026-12-16

**Aşama:** NLP-08.9.12.1

**Konu:** Bağımsız yerel bilimsel RAG servis prototipi.

**Gerçekleşen:** Yerel durum kontrolümde 0c49462 commit'ine fast-forward gerçekleştiğini, git status --short çıktısının boş olduğunu ve RAG SERVICE: NOT CREATED sonucunu gördüm. Mevcut knowledge_retrieval.py, scientific_retrieval.py, live_pedagogy.py, guldia_biology.py ve ASR servis arayüzü incelendi. rag_service.py (236 satır) doğrudan uzak depoya a7f14d1416ac6cf5ebe054a71dd01b6157597281e463854dc72ac9133f060287 commit'i ile prototip olarak eklendi; tekrar okunarak içerik eşleşmesi doğrulandı.

**Tasarım:** Ayrı .venv-rag sürecinde bir defa BGE-M3 model yüklemesi; doğrulanmış tam ChromaDB'den yalnızca 6793 pilot ID için exact cosine top-5 retrieval. Manifest hash, arşiv hash, koleksiyon ve kaynak statüsü kontrolleri; kaynak/sayfa/chunk/karakter offsetleri; localhost 7867, HTTP health/retrieve, istek boyutu ve biçim sınırları. --self-test geçici portta üç sorgu ve üç geçersiz istek kontrolü yapacak. Öğrenci erişimi ve kanıt doğrulanmışlığı false; mevcut canlı kod değiştirilmedi.

**Sınırlılık:** Uzak kaynak aktarımı doğrulandı; WSL syntax, CUDA, servis ve retrieval testleri henüz çalıştırılmadı. Bu prototip öğrenci kullanımı veya canlı RAG için onaylı değildir. Semantik eşleşme bilimsel kanıt doğrulaması değildir.

**Sonraki adım:** git pull --ff-only, py_compile ve rag_service.py --self-test ile yerel doğrulama.

**Durum:** Servis kaynak kodu oluşturuldu; yerel test bekliyor.

## LOG-059 — 2026-12-16

**Aşama:** NLP-08.9.11.3

**Konu:** Tam bilimsel corpus indeksleme modülünün GitHub aktarımı.

**Gerçekleşen:** Yerel depomu 0f8a1a7 commit'ine fast-forward ile eşitledim. corpus_index_full.py sözdizimi ve Git diff kontrollerinin ardından 0a80427 commit'i ile main dalına aktarıldı. Terminal çıktısında HEAD ve origin/main aynı commit üzerinde görüldü.

**Doğrulama:** Uzak main dalındaki corpus_index_full.py yeniden okundu; 208 satır. LOG-057 ve LOG-058 kapsamındaki 18891 kayıtlık tam indeksleme ve bağımsız bütünlük doğrulaması korunuyor.

**Sonraki adım:** Mevcut bilgi erişim ve canlı uygulama modüllerini incelemek; ayrı .venv-rag sürecinde kalıcı model yükleme, kaynak statüsü kontrollü retrieval ve izlenebilir kanıt dönüşü sağlamak. Canlı sesli baseline değiştirilmeden önce bağımsız servis testi yapılacak.

**Sınırlılık:** Tam veri arşivi hazır; retrieval servisi, öğrenci erişim onayı, bilimsel cevap doğrulaması ve canlı RAG entegrasyonu henüz tamamlanmadı.

**Durum:** Tam indeksleme kaynak kodu aktarımı tamamlandı.

## LOG-058 — 2026-12-16

**Aşama:** NLP-08.9.11.2

**Konu:** Tam ChromaDB bilimsel araştırma veritabanının bağımsız kalıcılık ve bütünlük doğrulaması.

**Yöntem:** Ayrı Python sürecinde biology_full_research_v1 koleksiyonumu yeniden açtım. İki embedding arşivinin SHA-256 değerleri ve corpus manifesti kontrol edildi. 256 kayıtlık bloklarla 18891 kaydın özgün metin, kaynak/sayfa kimlikleri, karakter/token offsetleri, kalite, kaynak statüsü, lisans, embedding arşivi ve vektör eşleşmeleri doğrulandı. Vektör karşılaştırmasında atol=1e-6, rtol=0 kullanıldı. Yerel depomu 8163e9e commit'ine fast-forward ile eşitledim.

**Sonuçlar:** DATABASE REOPEN: PASS; RECORD COUNT: PASS; MANIFEST HASHES: PASS. Pilot 6793/6793, remaining 12098/12098; toplam 18891/18891 kayıt ve 10 kitap doğrulandı. Eksik ID=0, mükerrer ID=0. Metadata, document ve vector match=true. Maksimum mutlak vektör hatası 2.9802322387695312e-08; doğrulama süresi 10.262 s. FULL DATABASE INTEGRITY: PASS. validation_summary.json oluşturuldu ve INDEX_INCOMPLETE kaldırıldı.

**Kaynak kapsamı:** pilot_candidate 7401; scope_review 5905; noncommercial_review 3926; permission_pending 1659. Student access=false kontrolü başarılı; tüm kayıtların öğrenci kullanımına açıldığı anlamına gelmez.

**Sınırlılık:** Bütünlük ve kalıcılık testi bilimsel cevap doğruluğu değildir. index_summary.json ilk yazım durumunu (independent_validation=pending) koruyor; bağımsız doğrulama sonucu validation_summary.json ve kaldırılan işaretçi ile temsil ediliyor. corpus_index_full.py uzak depoya henüz aktarılmadı. Canlı RAG entegrasyonu ve retrieval modülü bekliyor.

**Sonraki adım:** Doğrulanmış corpus_index_full.py kaynak kodunu GitHub'a aktarmak. Ardından mevcut retrieval ve canlı uygulama kodunu inceleyerek kalıcı, kaynak statüsü kontrollü bilimsel bilgi erişim modülünü oluşturmak.

**Durum:** Tam corpus veri hazırlama, embedding, ChromaDB indeksleme ve bağımsız bütünlük doğrulaması tamamlandı.

## LOG-057 — 2026-12-16

**Aşama:** NLP-08.9.11.1

**Konu:** Tam bilimsel corpus için kalıcı ChromaDB araştırma indeksinin oluşturulması.

**Yöntem:** corpus_index_full.py ile doğrulanmış embeddings_pilot_v1 (6793) ve embeddings_remaining_v1 (12098) arşivlerimi yeniden encoding yapmadan kullandım. SHA-256 ve benzersiz ID kapsamı kontrol edildi. Ayrı data/corpus/indexes/chroma_biology_full_v1 dizininde biology_full_research_v1 koleksiyonu, cosine HNSW ve 256 kayıtlık bloklarla oluşturuldu. Kaynak, sayfa, karakter/token offsetleri, kalite, kaynak statüsü, lisans ve embedding arşivi metadata olarak korundu. Tüm kayıtlarda student_access=false. Mevcut pilot korunarak yerel depo 7076e0f commit'ine eşitlendi.

**Ölçümler:** INPUT INTEGRITY: PASS; TOTAL UNIQUE RECORDS: 18891; 10 kaynak; boyut 1024; indeksleme 39.761 s; throughput 475.11 kayıt/s; veritabanı boyutu yazım sırasında 312.06 MiB. FULL DATABASE WRITE: PASS. Pilot yazımında 325.79 kayıt/s ölçülmüştü; iki tekil deneyin throughput farkı yaklaşık %45.8, kontrollü performans genellemesi değildir.

**Kaynak dağılımı:** Environmental Biology 599; Biology 2e 3756; Microbiology 3046; Biochemistry Free For All 5905; Introduction to Genetics 614; MEB 10 356; MEB 11 451; MEB 12 456; MEB 9 396; Anatomy and Physiology 2e 3312. Kaynak statüleri: pilot_candidate 7401; scope_review 5905; noncommercial_review 3926; permission_pending 1659.

**Manifest SHA-256:** 4b2f4f206c1e6ea1b0fdf4987c58393d03964faf063838690ca836fee419f420. chunks.jsonl SHA-256: b4ac8c8a8fae26ddcc50f234fdd051be8e33f5376d79f512f9a2961f8ed2258c.

**Sınırlılık:** INDEPENDENT VALIDATION: PENDING; INDEX_INCOMPLETE işaretçisi korunuyor. Koleksiyon yerel araştırma arşividir, production_approved=false; öğrenci erişimi açılmadı. corpus_index_full.py GitHub aktarımı bekliyor. Canlı RAG henüz entegre edilmedi.

**Sonraki adım:** Bağımsız süreçte 18891 kaydın tam metin, vektör, kaynak statüsü ve metadata eşleşmelerini doğrulamak; başarılı olursa doğrulama raporu oluşturmak ve INDEX_INCOMPLETE işaretçisini kaldırmak. Ardından indeksleme kaynak kodunu sürüm kontrolüne almak.

**Durum:** Tam corpus veritabanı yazımı tamamlandı; bağımsız kalıcılık doğrulaması bekliyor.

## LOG-056 — 2026-12-16

**Aşama:** NLP-08.9.10.3

**Konu:** Tam corpus embedding üretim modülünün sürüm kontrolüne alınması.

**Gerçekleşen:** Yerel depomu 42bc055 commit'ine fast-forward ile eşitledim. corpus_embeddings_remaining.py sözdizimi ve Git diff kontrollerinin ardından c1625b5 commit'i ile main dalına push edildi.

**Doğrulama:** Uzak main dalındaki corpus_embeddings_remaining.py yeniden okundu; 187 satır. LOG-054 ve LOG-055 kapsamındaki 12098 ek embedding ve toplam 18891 kayıtlık arşiv doğrulaması korunuyor.

**Sonraki adım:** İki mevcut embedding arşivinden, kaynak statülerini koruyarak ayrı bir tam corpus yerel araştırma indeksi oluşturmak. Mevcut 6793 kayıtlık ChromaDB pilotunu değiştirmemek; öğrenci erişimini otomatik açmamak.

**Sınırlılık:** Tam corpus indekslemesi, bağımsız kalıcılık kontrolü ve canlı RAG entegrasyonu henüz tamamlanmadı.

**Durum:** Ek embedding üretim kaynak kodu aktarımı tamamlandı.

## LOG-055 — 2026-12-16

**Aşama:** NLP-08.9.10.2

**Konu:** Tam bilimsel corpus embedding arşivinin bağımsız bütünlük ve örnek yeniden üretilebilirlik doğrulaması.

**Yöntem:** embeddings_pilot_v1 ve embeddings_remaining_v1 arşivlerimi bağımsız Python sürecinde yeniden okudum. SHA-256, float32 matris şekilleri, sonlu değerler, L2 normları, benzersiz ID kapsamı, model/revision eşleşmesi ve kaynak manifesti/chunks.jsonl hash değerleri kontrol edildi. Her kitaptan sabit random.Random(42) ile dört chunk seçildi; 40 örnek aynı yerel BGE-M3 CUDA FP16 modelinde batch 16 ile yeniden encode edildi. Yerel depomu 93fe86d commit'ine fast-forward ile eşitledim.

| Arşiv | Şekil | Min norm | Max norm |
| --- | --- | ---: | ---: |
| Pilot | 6793 x 1024 | 0.9997560381889343 | 1.0004876852035522 |
| Remaining | 12098 x 1024 | 0.9997559785842896 | 1.0004987716674805 |

**Sonuçlar:** HASHES: PASS (iki arşiv); ARCHIVE INTEGRITY: PASS (iki arşiv); CORPUS COVERAGE: 18891 / 18891; DUPLICATE IDS: 0; MISSING IDS: 0; MANIFEST INTEGRITY: PASS. 10 kitap, 40 yeniden encode edilmiş örnek; minimum cosine 0.9999973773956299, ortalama cosine 0.9999996423721313 (eşik 0.999). Vektör dosyalarının toplam boyutu 73.79 MiB. RE-ENCODING: PASS; FULL CORPUS EMBEDDING INTEGRITY: PASS.

**Sınırlılık:** Yeniden encoding tüm kayıtlar değil, 40 örnek üzerinde gerçekleştirildi. Bu sonuç bilimsel cevap doğruluğu ya da tüm arşivin öğrenci erişimine uygunluğu anlamına gelmez. ChromaDB pilot koleksiyonu 6793 kayıt olarak korunuyor. corpus_embeddings_remaining.py kaynak kodu uzak depoya henüz aktarılmadı.

**Sonraki adım:** Doğrulanan corpus_embeddings_remaining.py kaynak kodunu GitHub'a aktarmak; ardından mevcut pilot korunarak kaynak statülerine duyarlı yerel araştırma indeksini genişletmek.

**Durum:** 18891 chunk için embedding üretimi ve bağımsız arşiv bütünlük doğrulaması tamamlandı.

## LOG-054 — 2026-12-16

**Aşama:** NLP-08.9.10.1

**Konu:** Kalan 12098 bilimsel chunk için yerel embedding arşivinin oluşturulması.

**Yöntem:** corpus_embeddings_remaining.py dosyamı ayrı çıktı dizininde çalıştırdım. Önceki 6793 kayıt kimliği dışlanarak 18891 benzersiz chunk'ın kalan 12098 kaydı seçildi. Aynı BAAI/bge-m3 revision 5617a9f61b028005a4858fdac845db406aefb181, CUDA FP16, batch 16, block 256, max_seq_length 512, normalize float32 kullanıldı. Önceki embeddingler ve ChromaDB değiştirilmedi. Yerel depomu b43cdcd commit'ine fast-forward ile eşitledim.

| Kaynak | Yeni embedding | Toplam embedding |
| --- | ---: | ---: |
| Biochemistry Free For All | 5905 | 5905 |
| Environmental Biology | 106 | 599 |
| Introduction to Genetics | 614 | 614 |
| MEB Biyoloji 10 | 356 | 356 |
| MEB Biyoloji 11 | 451 | 451 |
| MEB Biyoloji 12 | 456 | 456 |
| MEB Biyoloji 9 | 396 | 396 |
| Anatomy and Physiology 2e | 3312 | 3312 |
| Biology 2e | 275 | 3756 |
| Microbiology | 227 | 3046 |
| Toplam | 12098 | 18891 |

**Ölçümler:** 359.91 s, 33.61 chunk/s, peak allocated 1231.05 MiB. INPUT VALIDATION: PASS; DUPLICATE EMBEDDINGS: 0; TOTAL EMBEDDINGS: 18891; REMAINING EMBEDDINGS: PASS. Önceki pilot 69.44 chunk/s değerine göre throughput düşüşü gözlendi; nedeni ölçülmedi.

**Çıktı SHA-256:** embeddings.npy: 431750ea3fe506d1a7466c767e730a59e7517af598d64b684a165d1b6fff6d1b; chunk_ids.json: a5c4a5446be373d2e2453904bcb7df027f315ee112cc54ed05df0da1b3f1800f. Kaynak manifesti SHA-256: 4b2f4f206c1e6ea1b0fdf4987c58393d03964faf063838690ca836fee419f420; chunks.jsonl: b4ac8c8a8fae26ddcc50f234fdd051be8e33f5376d79f512f9a2961f8ed2258c. Önceki ID hash: 445d832b70aae23b5c203dca25a71d7242bf50777ddd03fe23b0f9d4ac5d5e3b.

**Kapsam:** Yeni arşiv local_archive_preprocessing, production_approved=false. Kaynak durumları: scope_review 5905, pilot_candidate 608, noncommercial_review 3926, permission_pending 1659. Öğrenci erişimine açılmadı. Bilimsel ChromaDB koleksiyonu halen 6793 araştırma pilotu kaydı içeriyor.

**Sonraki adım:** İki embedding arşivinin hash, şekil, norm, ID sırası ve bütün corpus kapsamını bağımsız doğrulamak; her kaynaktan örnek yeniden encoding yapmak. Ardından corpus_embeddings_remaining.py kaynak kodunun GitHub aktarımı ve kaynak kapsamı kontrollü indeks genişletmesi.

**Durum:** Tüm corpus embedding üretimi tamamlandı; yeni arşivin bağımsız doğrulaması ve indeks genişletmesi bekliyor.

## LOG-053 — 2026-12-16

**Aşama:** NLP-08.9.9.3

**Konu:** Türkçe, İngilizce ve çift dilli exact cosine retrieval karşılaştırması.

**Yöntem:** Altı geliştirme sorgusunun İngilizce eşdeğerlerini elle hazırladım. Sabit yerel BGE-M3 CUDA FP16 ile Türkçe ve İngilizce sorgular birlikte encode edildi; 6793 kayıtlı vektör üzerinde tek dil ve 0.5/0.5 cosine birleşimi karşılaştırıldı. Warm-up sonrası top-3 sonuç ve metadata okuması dahil süreler ölçüldü. Yerel depomu 6497ebc commit'ine eşitledim.

| Sorgu | TR Top1 PDF sayfası | EN Top1 PDF sayfası | Birleşik Top1 PDF sayfası | Süre (ms) |
| --- | ---: | ---: | ---: | ---: |
| Mitokondri | 644 | 129 | 644 | 50.55 |
| DNA replikasyonu | 465 | 465 | 465 | 29.13 |
| Fotosentez | 241 | 241 | 241 | 39.63 |
| Bakteri | 405 | 370 | 370 | 33.88 |
| Ekosistem | 101 | 101 | 101 | 36.23 |
| Mayoz | 334 | 328 | 334 | 37.42 |

**Ölçümler:** Ortalama 37.81 ms, medyan 36.82 ms. BILINGUAL RETRIEVAL TEST: COMPLETE. LOG-052 passage reranking ortalaması 2476 ms ile süre oranı yaklaşık 65.5; farklı işlem kapsamları ve doğruluk seviyeleri nedeniyle eşdeğer kalite hızlanması değildir.

**Nitel değerlendirme:** İngilizce mitokondri sorgusu Biology 2e PDF 129'u birinci sıraya getirdi; eşit ağırlıklı birleşim PDF 644'ü korudu. DNA replikasyonunda üç yöntem de Microbiology PDF 465'i ilk sırada tuttu. Bakteride birleşim PDF 370'i öne çıkardı. Mayozda İngilizce yöntem evrim odaklı PDF 328'i öne çıkardı; Türkçe ve birleşik yöntem PDF 334'ü korudu. Çift dilli birleşim genel bilimsel doğruluk artışı olarak doğrulanmadı.

**Karar:** Yeni model veya çevrimiçi çeviri eklemeyeceğim; mevcut Türkçe retrieval baseline'ımı koruyacağım. Kütüphane kapsamı genişletilecek. Mevcut 6793 embedding ve doğrulanmış ChromaDB değiştirilmeden, diğer chunk'ların yerel arşiv amaçlı embedding işlemi ayrı çıktı olarak yürütülecek. Kaynak manifesti durumları değiştirilmeyecek; bekleyen kaynaklar otomatik olarak öğrenci erişimine açılmayacak.

**Sınırlılık:** Altı geliştirme sorgusu, elle çeviri, tek ölçüm, bağımsız relevance etiketleri yok. Canlı RAG, genişletilmiş embedding arşivi ve kaynak uygunluğu onayları henüz tamamlanmadı.

**Durum:** Çift dilli retrieval pilotu tamamlandı; canlı sistem için yeni yöntem seçilmedi.

## LOG-052 — 2026-12-16

**Aşama:** NLP-08.9.9.2

**Konu:** Passage-level semantik reranking pilotu.

**Yöntem:** Sabit BGE-M3 CUDA FP16 model ve mevcut 6793 vektörle altı geliştirme sorgusu için exact cosine top-20 chunk seçtim. Regex ile bir/iki cümlelik, en az 12 kelimeli alt metin adayları üretildi; batch 16 ile yeniden encode edildi. Sıralama skoru = 0.5 * chunk cosine + 0.5 * maksimum passage cosine. Yerel depomu 91d631a commit'ine eşitledim.

| Sorgu | Passage sayısı | Yeni Top1'in eski sırası | Search+rerank (ms) |
| --- | ---: | ---: | ---: |
| Mitokondri | 388 | 2 | 1590.61 |
| DNA replikasyonu | 377 | 2 | 3229.42 |
| Fotosentez | 381 | 1 | 2780.18 |
| Bakteri | 358 | 1 | 2540.66 |
| Ekosistem | 439 | 1 | 2417.53 |
| Mayoz | 354 | 3 | 2297.60 |

**Ölçümler:** Ortalama 2476.0 ms, medyan 2479.09 ms. Sorgu embeddingleri önceden hesaplandığı için süreler bunları ve model yüklemesini dışlıyor. PASSAGE RERANKING TEST: COMPLETE.

**Nitel değerlendirme:** Mitokondri için Biology 2e PDF 129 birinci sıraya çıktı ancak seçilen alt metin yapı odaklı ve kesik cümle içeriyor; ATP işlevi üçüncü sıradaki pasajda. DNA için Biology 2e PDF 414 mekanizma açıklaması birinci sıraya çıktı, fakat PDF 479 üçüncü sıra kanıtı DNA eşlenmesini mitozla yanlış ilişkilendiren ifade içeriyor. Fotosentezde seçilen ilk pasaj gerçekleşme mekanizmasından çok konuma odaklanıyor. Bakteri ve ekosistem ilk kanıtları ilgili; mayoz ilk kanıtı genetik çeşitlilik açıklıyor. Tam metin ve bilimsel kanıt uygunluğu ayrı değerlendirilmelidir.

**Karar:** Bu online passage reranking yapılandırmasını canlı sesli sistemime almayacağım. 354–439 adayın yeniden embedding maliyeti yüksek; max cosine ile 0.5/0.5 birleşimi güvenilir kanıt doğrulaması sağlamıyor. Sonuçlar negatif/karışık pilot olarak korunacak. Mevcut chunk embeddingleri ve ChromaDB değiştirilmeyecek. Sonraki düşük maliyetli deney, Türkçe sorgu ve elle hazırlanmış İngilizce eşdeğer sorguların mevcut vektörlerle karşılaştırılmasıdır; otomatik çeviri veya bağımsız test başarısı olarak sunulmayacak.

**Sınırlılık:** Altı geliştirme sorgusu, tek ölçüm, formal uzman etiketleri yok; ağırlıklar optimize edilmedi. Passage offsetleri korunmadığı ve cümleler kesilebildiği için kanıt üretiminde kullanıma uygun değil. Yeni model, ücretli API veya corpus yeniden embedding işlemi yapılmadı.

**Durum:** Reranking pilotu tamamlandı; mevcut yöntem canlı kullanım için seçilmedi.

## LOG-051 — 2026-12-16

**Aşama:** NLP-08.9.9.1

**Konu:** Exact cosine ve ChromaDB HNSW retrieval karşılaştırması.

**Yöntem:** 6793 x 1024 kayıtlı float32 embedding matrisimi yeniden normalize ettim; sabit BGE-M3 CUDA FP16 ile altı Türkçe sorgu batch olarak encode edildi. NumPy tam kosinüs sıralaması ve ChromaDB top-10 araması karşılaştırıldı. OPENBLAS_NUM_THREADS=4. Yerel depomu 848d090 commit'ine eşitledim.

| Sorgu | HNSW Recall@10 (exact referans) | Top1 eşleşme | Exact (ms) | HNSW (ms) |
| --- | ---: | --- | ---: | ---: |
| Mitokondri | 0.9 | True | 1.664 | 3.876 |
| DNA replikasyonu | 1.0 | True | 1.253 | 3.165 |
| Fotosentez | 1.0 | True | 1.321 | 3.540 |
| Bakteri | 1.0 | True | 1.213 | 3.255 |
| Ekosistem | 1.0 | True | 1.804 | 2.941 |
| Mayoz | 1.0 | True | 1.231 | 3.202 |

**Ölçümler:** Ortalama HNSW Recall@10=0.9833 (59/60), Top1 eşleşme 6/6. Exact ortalama 1.4143 ms; HNSW ortalama 3.3298 ms. Sorgu embedding süresi hariç; tek ölçüm ve farklı arama çağrılarının overhead'i dahil. RETRIEVAL DIAGNOSTICS: COMPLETE.

**Tam metin incelemesi:** Mitokondri ilk sonucu Biology 2e PDF 644 (0.5978) evrimsel bağlamla birlikte ATP üretimi ve diğer metabolik işlevleri de içeriyor; ikinci sonuç PDF 129 (0.5909) temel işlevi daha doğrudan açıklıyor. DNA replikasyonu ilk sonucu Microbiology PDF 465 (0.6388) bağlantı/sorular yanında rolling-circle mekanizmasını içeriyor; ikinci sonuç Biology 2e PDF 414 (0.6325) mekanizmayı, sekizinci sonuç aynı PDF sayfası (0.6007) genel tanımı açıklıyor. LOG-049 önizleme değerlendirmesi tam metinle güncellendi. Bu iki sorgudaki Top1 sıralama farkının nedeni HNSW yaklaşımı değildir.

**Karar:** Mevcut küçük corpus için exact cosine yöntemini temel deney referansım olarak kullanacağım; ChromaDB kalıcı indeksimi koruyacağım. Sorgu amacı ve kanıt uygunluğu için düşük maliyetli ikinci aşama sıralama deneyi tasarlanacak. Önceki iki sorgu geliştirme örneği olarak ayrılacak; bağımsız test verisi olmadan genelleme iddiası yapılmayacak.

**Sınırlılık:** Altı sorgu, tek ölçüm, formal uzman relevance etiketleri yok. HNSW Recall@10 bilimsel retrieval recall değildir. Gecikme farkı daha büyük corpus veya tekrarlı ölçümlerde doğrulanmadı. Canlı RAG ve diğer kaynaklar bekliyor.

**Durum:** Retrieval tanı deneyi tamamlandı.

## LOG-050 — 2026-12-16

**Aşama:** NLP-08.9.8.3

**Konu:** Doğrulanmış ChromaDB indeksleme modülünün sürüm kontrolüne alınması.

**Gerçekleşen:** Yerel depomu d63f4b2 commit'ine fast-forward ile eşitledim. corpus_index.py sözdizimi ve Git diff kontrollerinin ardından cb9bb28 commit'i ile main dalına aktarıldı. Terminal çıktısında HEAD ve origin/main aynı commit üzerinde görüldü.

**Doğrulama:** Uzak main dalında corpus_index.py yeniden okundu; 141 satır. LOG-048 ve LOG-049 kapsamındaki 6793 kayıtlık indeksleme ve bağımsız kalıcılık/bütünlük deneyleri korunuyor.

**Sonraki adım:** Mevcut embedding matrisiyle exact cosine aramasını ChromaDB HNSW sonuçlarıyla karşılaştırmak; mitokondri ve DNA replikasyonu sorgularının tam metin adaylarını inceleyerek sıralama hatasının nedenini ayırmak.

**Sınırlılık:** Retrieval optimizasyonu, diğer kaynakların embedding üretimi ve canlı RAG entegrasyonu henüz tamamlanmadı.

**Durum:** İndeksleme kaynak kodu aktarımı tamamlandı.

## LOG-049 — 2026-12-16

**Aşama:** NLP-08.9.8.2

**Konu:** ChromaDB kalıcılık ve gerçek bilimsel corpus üzerinde Türkçe semantik retrieval ön testi.

**Yöntem:** Bağımsız Python sürecinde biology_research_v1 koleksiyonumu yeniden açtım. 6793 kayıt, özgün chunk metinleri, source_id, page_id, PDF sayfa numarası, karakter offsetleri ve kayıtlı embedding matrisiyle karşılaştırıldı (vektör atol=1e-6, rtol=0). Sabit yerel BGE-M3 CUDA FP16 modeliyle altı Türkçe biyoloji sorgusu için top-3 retrieval yapıldı.

**Doğrulama:** DATABASE REOPEN: PASS; RECORD COUNT: PASS; VERIFIED RECORDS: 6793; METADATA: PASS; DOCUMENT MATCH: PASS; VECTOR MATCH: PASS; DATABASE INTEGRITY: PASS. Tüm kayıtların kontrol süresi 1.733 s. Yerel depomu c48694a commit'ine fast-forward ile eşitledim.

| Sorgu | İlk sıra kaynak / PDF sayfası | Cosine similarity | Sorgu süresi (ms) |
| --- | --- | ---: | ---: |
| Mitokondri görevi | Biology 2e / 644 | 0.5978 | 3059.63 |
| Fotosentez | Biology 2e / 241 | 0.7449 | 65.97 |
| DNA replikasyonu | Microbiology / 465 | 0.6388 | 63.43 |
| Bakteri çoğalması | Microbiology / 405 | 0.6921 | 82.11 |
| Ekosistem enerji akışı | Environmental Biology / 101 | 0.6955 | 60.28 |
| Mayozun önemi | Biology 2e / 334 | 0.5858 | 41.21 |

**Ölçüm:** İlk sorgu 3059.63 ms; sonraki beş sorgunun medyanı 63.43 ms. Süreler embedding ve retrieval aşamalarını kapsıyor, model yüklemesi ve sesli yanıt üretimini kapsamıyor. İlk sorgunun yüksek gecikmesinin nedeni ayrı ölçülmedi.

**Nitel ön değerlendirme:** İlk 400 karakterlik önizlemelerde mitokondri sorgusunun ilk sonucu evrimsel kökene odaklanıyor; DNA replikasyonunda ilk sonuç animasyon bağlantısı/öğrenme soruları içeriyor, ikinci sonuç bilimsel mekanizmaya daha doğrudan temas ediyor. Diğer dört sorgunun ilk sonuçları konu ile ilgili. Bu gözlem tam metin uzman etiketlemesi ya da formal retrieval doğruluk ölçümü değildir.

**Sınırlılık:** Altı sorguluk smoke test; etiketli değerlendirme veri seti yok. Recall@k, MRR, bilimsel yanıt doğruluğu, HNSW-exact arama uyumu ve canlı RAG performansı henüz ölçülmedi. Araştırma pilotu üç kitapla sınırlı. corpus_index.py GitHub aktarımı bekliyor.

**Sonraki adım:** Doğrulanmış indeksleme kodunu GitHub'a aktarmak. İki zayıf sorgu için tam metin adayları ve exact cosine sıralamasıyla retrieval tanısı yapmak; ardından düşük maliyetli sıralama iyileştirmesini ölçmek ve uygun kaynak kapsamını genişletmek.

**Durum:** Kalıcı bilimsel veritabanı doğrulaması ve Türkçe retrieval smoke test tamamlandı. SEMANTIC RETRIEVAL SMOKE TEST: COMPLETE.

## LOG-048 — 2026-12-16

**Aşama:** NLP-08.9.8.1

**Konu:** Gerçek bilimsel corpus embeddinglerinin kalıcı ChromaDB araştırma indeksine aktarılması.

**Yöntem:** corpus_index.py ile mevcut embeddings_pilot_v1 matrisimi yeniden encode etmeden kullandım. biology_research_v1 koleksiyonu, harici embeddingler, cosine HNSW yapılandırması ve 256 kayıtlık bloklarla oluşturuldu. Kaynak, PDF sayfası, kaynak kimliği, chunk kimliği, karakter offsetleri ve lisans metadata bilgileri bilimsel metinlerle ilişkilendirildi.

**Terminal ölçümleri:** 6793 kayıt; embedding boyutu 1024; indeksleme süresi 20.851 s; throughput 325.79 kayıt/s; veritabanı boyutu 115.2 MiB. DATABASE WRITE: PASS.

**Sınırlılık:** Paylaşılan terminal özeti koleksiyon yazımını doğruluyor. Ayrı süreçte yeniden açma, tüm kayıtların metadata ve vektör eşleşmeleri, HNSW retrieval performansı henüz doğrulanmadı. Koleksiyon üç kitaplık yerel araştırma pilotudur; 12098 diğer chunk için embedding üretilmedi. Üretim kullanımı onaylanmadı. corpus_index.py uzak depoya henüz aktarılmadı.

**Sonraki adım:** Bağımsız süreçte 6793 kaydın kalıcılık, kaynak/metin/vektör eşleşme doğrulaması ve Türkçe biyoloji sorgularıyla retrieval ön testi; ardından doğrulanmış indeksleme kodunun GitHub aktarımı.

**Durum:** ChromaDB corpus yazımı tamamlandı.

## LOG-047 — 2026-12-16

**Aşama:** NLP-08.9.7.4

**Konu:** Doğrulanmış corpus embedding kaynak kodunun GitHub aktarımı.

**Gerçekleşen:** Yerel depomu 07c6ac3 commit'ine fast-forward ile eşitledim. corpus_embeddings.py sözdizimi ve Git diff kontrolleri sonrasında tek dosyalık commit e29f428 ile main dalına aktarıldı. Push çıktısında HEAD ve origin/main aynı commit üzerinde görüldü.

**Doğrulama:** Uzak main dalındaki corpus_embeddings.py yeniden okundu; 179 satır. LOG-044 ve LOG-045'teki 6793 vektörlük deneyin üretim ve bütünlük sonuçları korunuyor.

**Sonraki adım:** Mevcut embedding matrisini yeniden hesaplamadan ChromaDB kalıcı araştırma koleksiyonuna kaynak, PDF sayfa, chunk kimliği ve metin offsetleriyle kaydetmek; ardından bağımsız süreçte kalıcılık ve retrieval doğrulaması.

**Sınırlılık:** Gerçek corpus ChromaDB indekslemesi ve canlı RAG entegrasyonu henüz gerçekleştirilmedi.

**Durum:** Embedding kaynak kodu aktarımı tamamlandı.

## LOG-046 — 2026-12-16

**Konu:** Ses optimizasyonu deneylerinin bağımsız araştırma Notebook'u olarak hazırlanması.

**Gerçekleşen:** v0.1.0-nlp-baseline etiketindeki speech_endpoint_detector.py, audio_provenance.py, asr_audit_service.py ve voice_v1_service.py dosyalarımı inceledim. Endpoint ve PCM provenance algoritmalarının kompakt, aynı davranışı hedefleyen uyarlamaları sentetik PCM16 testleriyle bağımsız İngilizce Jupyter Notebook'unda birleştirildi: GULDIA_Real_Time_Speech_Optimization.ipynb. Önceki NLP-08.8.7.13.3–5 ve NLP-08.8.7.14.2–5 canlı deney ölçümleri tarihsel sonuçlar olarak ayrı bölüme alındı.

**Doğrulama:** Notebook hazırlama ortamında tüm kod hücreleri sırasıyla çalıştırıldı; endpoint 8/8, ledger 8/8, toplam 16/16 sentetik test başarılı. nbformat doğrulaması başarılı. Notebook boyutu 16889 bayt. Ham ses veya öğrenci verisi içermiyor.

**Sınırlılık:** Notebook özgün dosyaların birebir kopyası değil, kompakt uyarlamasıdır. Tam canlı ASR, ses dönüştürme, ağ gecikmesi, WER/CER veya TTFA bu Notebook'ta yeniden ölçülmedi. Kaggle üzerinde çalıştırma ve yayımlama henüz gerçekleştirilmedi. LOG-045 embedding doğrulama çıktısının tekrar paylaşılması yeni embedding deneyi olarak kaydedilmedi.

**Sonraki adım:** Notebook'u Kaggle ortamına aktarmak ve orada testleri yeniden çalıştırmak; RAG geliştirmesinde corpus_embeddings.py kaynak kodu aktarımı ve kalıcı ChromaDB pilot indeksine devam etmek.

**Durum:** Ses araştırma Notebook'u hazır; Kaggle aktarımı bekliyor.

## LOG-045 — 2026-12-16

**Aşama:** NLP-08.9.7.3

**Konu:** Kalıcı embedding verilerinin bağımsız bütünlük ve yeniden üretilebilirlik doğrulaması.

**Yöntem:** embeddings.npy ve chunk_ids.json dosyalarının SHA-256 değerlerini summary.json ile karşılaştırdım. NumPy mmap ile vektör matrisi yeniden okundu; şekil, dtype, sonlu değer, birim norm toleransı ve benzersiz chunk kimliği sırası doğrulandı. Kaynak manifesti ve seçim filtreleri üzerinden kayıt sırası yeniden oluşturuldu. Sabit BGE-M3 revizyonu, CUDA FP16 ve batch 16 ile random.Random(42) tarafından seçilen 32 kayıt yeniden encode edildi; eski ve yeni vektörler kosinüs benzerliğiyle karşılaştırıldı.

**Ölçümler:** (6793, 1024) float32; vektör dosyası 26.54 MiB; minimum norm 0.9997560381889343; maksimum norm 1.0004876852035522. Yeniden encoding örneklemi 32; minimum kosinüs 0.9999880790710449; ortalama kosinüs 0.9999986290931702. Önceden tanımlanan minimum kosinüs eşiği 0.999 aşıldı.

**Doğrulama:** FILE HASHES: PASS; CHUNK ID ORDER: PASS; VECTOR NORMALIZATION: PASS; RE-ENCODING: PASS; EMBEDDING INTEGRITY: PASS. Yerel depomu a83b4cc commit'ine fast-forward ile eşitledim.

**Sınırlılık:** Yeniden encoding testi tüm vektörler yerine 32 örnekle sınırlı. Kosinüs tutarlılığı bilimsel retrieval doğruluğu değildir. 6793 vektör üç kaynaklı yerel araştırma pilotuna aittir; üretim onayı, ChromaDB corpus indekslemesi, canlı RAG ve Kaggle aktarımı henüz gerçekleştirilmedi. corpus_embeddings.py uzak depoya henüz aktarılmadı.

**Sonraki adım:** Test edilmiş corpus_embeddings.py kaynak kodunu GitHub'a aktarmak; ardından ChromaDB kalıcı araştırma indeksini kaynak ve sayfa izlenebilirliğiyle oluşturmak.

**Durum:** Embedding bütünlük ve örnek yeniden üretilebilirlik testi tamamlandı.

## LOG-044 — 2026-12-16

**Aşama:** NLP-08.9.7.2

**Konu:** Kalıcı toplu bilimsel embedding üretimi.

**Yöntem:** corpus_embeddings.py dosyamı yerel ortamda oluşturdum ve py_compile kontrolünden geçirdim. BAAI/bge-m3 revision 5617a9f61b028005a4858fdac845db406aefb181; RTX 5050 Laptop GPU; FP16 model, batch 16, blok 256, max_seq_length 512, normalize edilmiş float32 çıktı. pilot_candidate durumunda, en az 100 token ve PDF sayfası >=21 koşullarını sağlayan 6793 chunk seçildi. Vektörler NumPy memmap ile geçici dizinde üretildi; her blokta boyut, sonlu değer ve birim norm kontrolleri uygulandı. Çıktılar embeddings_pilot_v1 dizinine taşındı.

| Kaynak | Embedding |
| --- | ---: |
| Environmental Biology | 493 |
| Biology 2e | 3481 |
| Microbiology | 2819 |
| Toplam | 6793 |

**Ölçümler:** 6793 x 1024 float32 vektör matrisi; 97.829 s; 69.44 chunk/s; peak allocated 1230.66 MiB. Önceki pilot throughput 70.86 chunk/s değerine göre yaklaşık %2.00 düşüş. CORPUS EMBEDDING: PASS. Yerel depomu b3a4507 commit'ine fast-forward ile eşitledim.

**Çıktı SHA-256:**
- embeddings.npy: 03ca6977002045a821a66dadbf8d3e1a94067955b674a3f19a67626b04072dc8
- chunk_ids.json: 445d832b70aae23b5c203dca25a71d7242bf50777ddd03fe23b0f9d4ac5d5e3b

**Sınırlılık:** Yerel araştırma pilotu 6793/18891 chunk ile sınırlı. Geçici sayfa/token filtreleri semantik içerik uygunluğunu garanti etmez. Vektör dosyalarının bağımsız yeniden okuma, hash, sıra eşleştirme ve örnek yeniden encoding testi bekliyor. ChromaDB corpus indekslemesi, retrieval validasyonu, canlı RAG entegrasyonu ve Kaggle aktarımı yapılmadı. corpus_embeddings.py henüz uzak depoya aktarılmadı.

**Sonraki adım:** Kalıcı vektör dosyalarının bağımsız bütünlük doğrulaması; kaynak kodunun GitHub'a aktarılması; ChromaDB araştırma pilotu indekslemesi.

**Durum:** Toplu embedding üretimi tamamlandı.

## LOG-043 — 2026-12-16

**Aşama:** NLP-08.9.7.1

**Konu:** RTX 5050 üzerinde BGE-M3 embedding batch performans pilotu.

**Yöntem:** pilot_candidate durumundaki kaynaklardan PDF sayfası >20 ve kayıtlı token sayısı >=100 olan chunk'lar arasından random.Random(42) ile 128 örnek seçtim. BAAI/bge-m3 revision 5617a9f61b028005a4858fdac845db406aefb181; CUDA FP16; max_seq_length=512; normalize_embeddings=True; çıktı float32. Model yerel önbellekten çevrimdışı yüklendi. Dört örnekle warm-up sonrası aynı 128 metin batch 4/8/16/32 ile işlendi; CUDA senkronizasyonu uygulandı. Model yükleme süresi 3.98 s.

| Batch | Süre (s) | Chunk/s | Peak allocated (MiB) | Peak reserved (MiB) | Min cosine vs batch 4 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 | 2.420 | 52.89 | 1119.93 | 1158.00 | 1.000000 |
| 8 | 2.135 | 59.96 | 1157.41 | 1210.00 | 0.999990 |
| 16 | 1.806 | 70.86 | 1230.66 | 1326.00 | 0.999991 |
| 32 | 1.962 | 65.25 | 1378.29 | 1542.00 | 0.999988 |

**Doğrulama:** Tüm yapılandırmalarda (128,1024) boyut, sonlu değer ve birim norm toleransı (atol=0.005) kontrolleri başarılı; CUDA OOM gözlenmedi. GPU EMBEDDING BENCHMARK: COMPLETE. Yerel depomu 614e898 commit'ine eşitledim.

**Karar:** Batch 16, ölçülen dört yapılandırma arasında en yüksek throughput değerini verdi; toplu yerel araştırma embedding üretimim için başlangıç yapılandırması olarak seçtim.

**Sınırlılık:** Her batch bir kez ölçüldü; örneklem 128 chunk ve üç pilot aday kaynağıyla sınırlı. Ölçülen GPU belleği PyTorch allocated/reserved değerleridir, toplam sistem GPU tüketimi değildir. Kosinüs tutarlılığı retrieval doğruluğu değildir. Tüm corpus embedding üretimi, kalıcı indeksleme ve öğrenciye yönelik kullanım henüz yapılmadı. Kaggle deney aktarımı henüz gerçekleştirilmedi.

**Sonraki adım:** Yerel araştırma embedding modülünün oluşturulması; kaynak manifesti filtresi, sabit model revizyonu, batch 16, float32 vektörler, chunk kimliği sırası, kalıcı çıktı ve bağımsız doğrulama. Doğrulanmış deneylerin Kaggle Notebook portföyünde yeniden üretilebilir biçimde paylaşılması.

**Durum:** GPU embedding pilotu tamamlandı.

## LOG-042 — 2026-12-16

**Aşama:** NLP-08.9.6.3

**Konu:** SHA-256 bağlantılı kaynak kullanım manifesti.

**Gerçekleşen:** Yerel PDF dosyalarımın SHA-256 değerlerini sayfa manifestindeki kaynak kimlikleriyle karşılaştırdım. data/corpus/processed/source_permissions_v1.json dosyasını oluşturdum. Kaynak düzeyinde lisans bildirimi, ilgili PDF sayfası, inceleme durumu ve kullanım kapsamı kaydedildi.

**Doğrulama:** 10 kaynak; pilot_candidate: 3; noncommercial_review: 2; scope_review: 1; permission_pending: 4. SHA256 VERIFICATION: PASS; PRODUCTION APPROVED: 0; SOURCE MANIFEST: PASS. Yerel depomu 1f2c66c commit'ine eşitledim.

**Sınırlılık:** Manifest hukuki izin belgesi değildir. Üretim onayı verilmedi. Mevcut PDF ve chunk kayıtları korunuyor.

**Sonraki adım:** CC BY bildirimi bulunan pilot adaylarından biyoloji içeriği örneklemek; sabit BGE-M3 sürümüyle CUDA FP16 embedding batch 4/8/16/32 karşılaştırması; throughput, süre, VRAM ve vektör bütünlüğü ölçümü. Üretim indekslemesi henüz yapılmayacak.

**Durum:** Kaynak manifesti tamamlandı; GPU embedding benchmark aşamasına geçildi.

## LOG-041 — 2026-12-16

**Aşama:** NLP-08.9.6.2

**Konu:** Belirsiz kaynak lisanslarının yerel PDF ön sayfalarından ayrıntılı incelemesi.

**Yöntem:** PyMuPDF ile Biochemistry Free For All PDF sayfa 7 ve dört MEB Biyoloji kitabının ilk beş PDF sayfasını okudum. Yerel depomu 833bb30 commit'ine fast-forward ile eşitledim.

**Bulgular:** Biochemistry Free For All v1.3 (2018 revizyonu) PDF sayfa 7'de CC BY-NC, atıf ve ticari olmayan kullanım ifadeleri ile All rights reserved birlikte yer alıyor. Görsel lisanslarının kitabın sonundaki eklerde belirtildiği anlaşılıyor; lisans sürümü ve kapsamı kesinleştirilmedi. MEB 10 (ISBN 978-975-11-8917-2) ve MEB 11 (ISBN 978-975-11-9921-8) PDF sayfa 2, MEB 12 (ISBN 978-975-11-6767-6) PDF sayfa 3 yayın haklarının MEB'e ait olduğunu ve metin/soru/şekillerin yeniden yayımlanmasına ilişkin kısıtlamayı belirtiyor. MEB 9'un incelenen ilk beş sayfasında lisans bildirimi bulunmadı.

**Ek veri kalitesi bulguları:** MEB 10–12 ön sayfalarında özel kullanım alanı Unicode karakterleri ve yinelenmiş başlıklar görüldü. Biyoloji dışı ön sayfalar ham corpus içinde mevcut. İlk tarama düzenli ifadesi 'Her hakkı saklıdır' varyantını yakalamamıştı.

**Doğrulama:** DETAILED LICENSE REVIEW: COMPLETE. Hukuki kullanım yetkisi kesinleştirilmiş değildir. MEB kaynakları ve kapsamı belirsiz biyokimya kaynağı üretim indeksinden beklemeye alınacak; mevcut ham dosyalar korunacak. NC-SA kaynakları ticari üretim için onaylanmış sayılmayacak. CC BY nüshaları yerel araştırma pilotu için adaydır; atıf ve üçüncü taraf istisnaları ayrıca değerlendirilecek.

**Sonraki adım:** SHA-256 doğrulamalı kaynak kapsam manifesti ve yerel araştırma pilotu seçim kuralları; ardından GPU batch performans deneyi.

**Durum:** Ayrıntılı ön sayfa incelemesi tamamlandı. Kaynak bazında üretim onayı verilmedi.

## LOG-040 — 2026-12-16

**Aşama:** NLP-08.9.6.1

**Konu:** Yerel bilimsel kaynakların lisans metadata ön taraması.

**Yöntem:** pages_v1/pages.jsonl dosyasındaki her kitabın ilk 20 PDF sayfasını telif ve lisans anahtar kelimeleriyle taradım. Yerel depomu 9189f9d commit'ine fast-forward ile eşitledim.

| Yerel kaynak | PDF sayfası | Tespit edilen lisans ifadesi |
| --- | ---: | --- |
| Biology 2e | 3, 12 | CC BY 4.0 (2018 nüshası) |
| Microbiology | 4, 11 | CC BY 4.0 (2017 nüshası) |
| Environmental Biology | 4, 9 | CC BY 4.0; aksi belirtilen içerikler hariç |
| Introduction to Genetics | 4 | CC BY-NC-SA 4.0; aksi belirtilen içerikler hariç |
| Anatomy and Physiology 2e | 4, 17 | CC BY-NC-SA 4.0 (2026 nüshası) |
| Biochemistry Free For All | 7 | CC BY NC ve All rights reserved ifadeleri birlikte; kapsam belirsiz |
| MEB Biyoloji 9–12 | — | Ön taramada lisans ifadesi bulunmadı; manuel inceleme gerekli |

**Doğrulama:** LICENSE METADATA SCAN: COMPLETE. Yerel Biology 2e ve Microbiology nüshalarının lisans metinleri, daha yeni nüshalardan farklı olabilir. Lisans kaydı dosyanın SHA-256 kimliğine bağlanmalıdır.

**Sınırlılık:** Anahtar kelime taraması hukuki izin doğrulaması değildir. Üçüncü taraf içerik istisnaları, atıf yükümlülükleri, ticari olmayan kullanım ve aynı lisansla paylaşım koşulları değerlendirilmelidir. Biochemistry ve MEB kaynaklarının kullanım izni kesinleştirilmedi. Hiçbir kaynak için koşulsuz üretim onayı verilmedi.

**Sonraki adım:** Belirsiz lisans metinlerini bağlamıyla incelemek, kaynak bazında kullanım kapsamını ve SHA-256 bağlantısını yerel manifestte tanımlamak; uygun araştırma metinleriyle GPU batch pilotu.

**Durum:** Lisans metadata ön taraması tamamlandı; kullanım kapsamı değerlendirmesi devam ediyor.

## LOG-039 — 2026-12-16

**Aşama:** NLP-08.9.5.5

**Konu:** Doğrulanmış token tabanlı chunking modülünün sürüm kontrolüne alınması.

**Gerçekleşen:** corpus_chunking.py dosyamı yeniden py_compile ve Git diff kontrolünden geçirdim. 192 satırlık kaynak kodu 835934d commit'i ile main dalına aktarıldı. Git push başarılı; terminal çıktısında HEAD ve origin/main aynı commit üzerinde görüldü.

**Doğrulama:** Uzak main dalındaki corpus_chunking.py dosyası yeniden okundu. LOG-037 ve LOG-038 kapsamında 18891 benzersiz chunk, 9496 metinli sayfa, 5005265 kaynak tokenı, 5645704 chunk tokenı ve 9395 örtüşme kontrolü doğrulandı.

**Sınırlılık:** Kaynak kullanım izinleri ve üretim embedding/indexleme henüz doğrulanmadı. Chunking parametreleri deneysel olup retrieval performansı açısından optimize edilmedi.

**Sonraki adım:** Yerel PDF kaynaklarının lisans, baskı ve kullanım kapsamı metadata incelemesi; ardından uygun kaynaklarla GPU embedding pilotu.

**Durum:** Chunking kaynak kodu aktarımı tamamlandı.

## LOG-038 — 2026-12-16

**Aşama:** NLP-08.9.5.4

**Konu:** Token tabanlı chunking algoritmasının bağımsız yeniden tokenizasyon ve örtüşme doğrulaması.

**Yöntem:** BAAI/bge-m3 tokenizer'ı, revision 5617a9f61b028005a4858fdac845db406aefb181, yerel önbellekten çevrimdışı yükledim. Kaynak sayfalarımı yeniden tokenlaştırdım; chunk pencere sınırları (384), stride (320), örtüşme (64), karakter offsetleri, kaynak metin eşitliği, başlangıç/bitiş token kapsamı ve özel tokenlar dahil yeniden tokenizasyon uzunluğu denetlendi. Boş sayfalarda chunk bulunmadığı kontrol edildi.

**Ölçümler:** 9496 sayfa, 18891 chunk, 5005265 kaynak tokenı, 5645704 chunk tokenı, 9395 komşu parça örtüşme kontrolü, maksimum 388 token, 21.25 s doğrulama süresi. Yerel depomu 4579cb5 commit'ine fast-forward ile eşitledim.

**Doğrulama:** TOKEN COUNTS: PASS; TOKEN COVERAGE: PASS; OVERLAP: PASS; OFFSET MAPPING: PASS; CHUNK VALIDATION: PASS. Önceki özet değerleri yeniden elde edildi; tüm kontrol edilen girdiler 512 token sınırının altında.

**Sınırlılık:** Yapısal doğrulama semantik parçalama kalitesini, bilimsel doğruluğu veya retrieval başarısını göstermez. 384/64 parametreleri deneysel olup optimize edilmemiştir. Kaynak kullanım izinleri ve üretim indeksleme henüz doğrulanmadı. corpus_chunking.py kodunun uzak depoya aktarımı bekliyor.

**Sonraki adım:** Test edilmiş chunking modülünün GitHub'a aktarılması; kaynak manifesti ve kullanım izinlerinin değerlendirilmesi; GPU embedding pilotu.

**Durum:** Chunking token ve örtüşme doğrulaması tamamlandı.

## LOG-037 — 2026-12-16

**Aşama:** NLP-08.9.5.3

**Konu:** Token tabanlı chunking çıktısının bağımsız veri bütünlüğü doğrulaması.

**Yapılandırma:** BAAI/bge-m3, revision 5617a9f61b028005a4858fdac845db406aefb181; pencere 384 token, örtüşme 64 token, stride 320; girdi sınırı 512 token.

**Ölçümler:** 9510 sayfa, 9496 işlenen sayfa, 14 boş sayfa, 5005265 kaynak tokenı, 18891 benzersiz chunk, 5645704 toplam chunk tokenı, kayıtlı maksimum uzunluk 388 token. Chunking summary işlem süresi 19.32 s.

| Kaynak | Chunk |
| --- | ---: |
| Biochemistry Free For All | 5905 |
| Environmental Biology | 599 |
| Introduction to Genetics | 614 |
| MEB Biyoloji 10 | 356 |
| MEB Biyoloji 11 | 451 |
| MEB Biyoloji 12 | 456 |
| MEB Biyoloji 9 | 396 |
| Anatomy and Physiology 2e | 3312 |
| Biology 2e | 3756 |
| Microbiology | 3046 |
| Toplam | 18891 |

**Doğrulama:** JSONL kayıtlarımı yeniden okudum. Her chunk'ın kaynak ve sayfa bağlantısını, karakter aralığını, orijinal metne birebir eşitliğini, SHA-256 chunk kimliğini, benzersizliğini ve kayıtlı token sınırlarını denetledim. Özet ile chunk sayısı, sayfa kapsamı ve maksimum kayıtlı token uzunluğu eşleşti. SOURCE LINKAGE: PASS; TEXT PROVENANCE: PASS; CHUNK IDENTITY: PASS; CHUNK INTEGRITY: PASS. Yerel depomu eadc698 commit'ine eşitledim.

**Sınırlılık:** Kayıtlı token uzunlukları henüz tokenizer ile bağımsız yeniden hesaplanmadı; pencere/örtüşme ve tüm token dizisinin kapsanması ayrıca sınanmalı. 384/64 deneysel parametrelerdir, optimize edilmiş oldukları gösterilmedi. Kaynak izinleri, üretim embedding ve indeksleme henüz doğrulanmadı. corpus_chunking.py kaynak kodunun uzak depoya aktarımı bekliyor.

**Sonraki adım:** Sabitlenmiş yerel BGE-M3 tokenizer ile token sayıları, pencere sınırları, karakter offsetleri, örtüşme ve sayfa kapsamının bağımsız doğrulanması.

**Durum:** Chunk çıktı bütünlüğü doğrulandı.

## LOG-036 — 2026-12-16

**Aşama:** NLP-08.9.5.2

**Konu:** Mevcut chunking modülünün ve ara çıktı dizininin kontrolü.

**Doğrulama:** corpus_chunking.py dosyamın yerel Git durumunda izlenmeyen dosya (??) olduğunu gördüm. Python py_compile sonucu SYNTAX: PASS. data/corpus/processed altında pages_v1 ve chunks_v1 dizinleri mevcut. Paylaşılan kodun son satırlarında CHUNKING: PASS mesajını yazdıran ifade bulunuyor; bu ifade tek başına çalıştırma sonucu değildir.

**Sınırlılık:** Tam kaynak kodu, chunks.jsonl ve summary.json içerikleri ve gerçek chunking çalışma sonucu henüz doğrulanmadı. Mevcut dosyalar değiştirilmedi.

**Sonraki adım:** Mevcut chunking çıktısını yeniden okuyarak kaynak bağlantıları, karakter aralıkları, token sayıları, benzersiz kimlikler ve özet istatistiklerini bağımsız doğrulamak.

**Durum:** Sözdizimi başarılı; çalışma çıktısı bütünlük doğrulaması bekliyor.

## LOG-035 — 2026-12-16

**Aşama:** NLP-08.9.5.1

**Konu:** Token tabanlı chunking modülü oluşturma girişimi.

**Hata:** Bash noclobber (set -C) etkin olduğundan mevcut corpus_chunking.py dosyamın üzerine yazma girişiminde şu hatayla karşılaştım: cannot overwrite existing file.

**Doğrulama:** Git pull çıktısı Already up to date. Yeni dosya yazımı ve ardından planlanan syntax/çalışma zamanı testleri tamamlanmadı.

**Sonraki adım:** Mevcut modülün içeriğini, Git durumunu ve chunks_v1 çıktı dizinini salt okunur biçimde incelemek. Mevcut dosyayı koruyarak uygun sürüm ve test stratejisini belirlemek.

**Durum:** İlk oluşturma girişimi durdu; mevcut modülün işlevi henüz doğrulanmadı.

## LOG-034 — 2026-12-16

**Aşama:** NLP-08.9.4.4

**Konu:** Test edilmiş PDF metin çıkarımı modülünün sürüm kontrolüne alınması.

**Gerçekleşen:** corpus_extract_pages.py dosyamı yeniden py_compile kontrolünden geçirdim. Git staging ve diff kontrolünden sonra 133 satırlık kaynak kodu 71a8056 commit'i ile main dalına aktarıldı. Git push başarılı; terminalde HEAD ve origin/main aynı commit üzerinde göründü.

**Doğrulama:** Uzak main dalında corpus_extract_pages.py dosyası yeniden okundu. Önceki LOG-032 ve LOG-033 testleri 10 kaynak, 9510 sayfa ve 23797422 karakterlik ara veri katmanını doğruladı.

**Sınırlılık:** Sayfa kayıtları bilimsel metin doğruluğu ve kullanım izni açısından henüz tam doğrulanmadı. Üretim indeksleme ve canlı entegrasyon yapılmadı.

**Sonraki adım:** BGE-M3 tokenizer ile kaynak ve sayfa izlenebilirliğini koruyan örtüşmeli token tabanlı chunking algoritması geliştirmek.

**Durum:** Kaynak kod aktarımı tamamlandı.

## LOG-033 — 2026-12-16

**Aşama:** NLP-08.9.4.3

**Konu:** Kalıcı bilimsel sayfa kayıtlarının bağımsız bütünlük doğrulaması.

**Yöntem:** pages.jsonl ve sources.json dosyalarını yeniden okudum. Kaynak kimlikleri, benzersiz page_id değerleri, kaynak dosya adları, sayfa aralıkları, kesintisiz sayfa dizileri, metin uzunlukları, kalite etiketleri ve manifest istatistikleri karşılaştırıldı.

**Doğrulama:** 9510 benzersiz sayfa kimliği, 10 geçerli kaynak, 23797422 karakter. SOURCE LINKAGE: PASS; PAGE SEQUENCE: PASS; METADATA: PASS; STATISTICS REGRESSION: PASS; CORPUS INTEGRITY: PASS. pages.jsonl boyutu 25.74 MiB.

**Sınırlılık:** Veri bütünlüğü testi bilimsel içerik doğruluğunu, metin okuma sırasını, lisans uygunluğunu veya şekil/tablo kapsamını kanıtlamaz. Token tabanlı chunking ve üretim indeksleme henüz yapılmadı. corpus_extract_pages.py yerel ortamda oluşturulup test edildi; uzak depoya kaynak kod aktarımı henüz doğrulanmadı.

**Sonraki adım:** Test edilmiş corpus_extract_pages.py dosyasını yerel Git üzerinden sürüm kontrolüne almak. Kaynak kullanım izinlerini ve sürüm metadata bilgilerini değerlendirmek; token tabanlı chunking geliştirmek.

**Durum:** Bağımsız corpus bütünlük testi tamamlandı.

## LOG-032 — 2026-12-16

**Aşama:** NLP-08.9.4.2

**Konu:** Kalıcı sayfa düzeyinde bilimsel metin çıkarım modülü.

**Gerçekleşen:** corpus_extract_pages.py dosyasını yerel ortamımda oluşturdum. SHA-256 tabanlı kaynak kimliği, sayfa numarası, benzersiz page_id, metin uzunluğu ve kalite etiketi içeren JSONL kayıtları üretildi. Kaynak envanteri ve istatistikler sources.json dosyasına yazıldı. Geçici dizinde hazırlanan çıktılar data/corpus/processed/pages_v1 dizinine taşındı. Kaynakların lisans durumu pending_review olarak bırakıldı.

**Doğrulama:** Python py_compile başarılı; 10 kaynak, 9510 sayfa, 9418 TEXT, 78 LOW_TEXT, 14 EMPTY, 23797422 karakter. LOG-031 kalite taramasındaki tüm sayısal sonuçlar birebir yeniden elde edildi. PAGE EXTRACTION: PASS.

**Sınırlılık:** Kalıcı JSONL ve manifest dosyalarının bağımsız yeniden okuma/bütünlük testi henüz yapılmadı. Kaynak lisansları, metin sırası, şekil ve tablo içeriği, az metinli sayfalar, chunking ve üretim indeksleme doğrulanmadı. Yerel modül henüz GitHub'a aktarılmadı; kitap metinleri ve PDF dosyaları aktarılmayacak.

**Sonraki adım:** Sayfa kayıtlarını yeniden okuyarak benzersiz kimlikleri, kaynak bağlantılarını, kesintisiz sayfa numaralarını ve istatistikleri doğrulamak; ardından yalnızca modül kaynak kodunu sürüm kontrolüne almak.

**Durum:** Kalıcı metin çıkarımı tamamlandı; bağımsız veri bütünlüğü testi bekliyor.

## LOG-031 — 2026-12-16

**Aşama:** NLP-08.9.4.1

**Konu:** On kitaplık corpusun otomatik sayfa düzeyinde metin çıkarımı kalite taraması.

**Yöntem:** PyMuPDF 2.2 ile tüm PDF sayfalarında get_text("text", sort=True).strip() çalıştırdım. En az 100 karakter içeren sayfalar TEXT, 1–99 karakter içerenler LOW_TEXT, 0 karakter içerenler EMPTY olarak sınıflandırıldı. Hatalar ayrıca sayıldı. Bu eşik içerik kalitesi için geçici bir tarama ölçütüdür.

| Kaynak | Sayfa | TEXT | LOW_TEXT | EMPTY | Karakter |
| --- | ---: | ---: | ---: | ---: | ---: |
| Biochemistry Free For All | 3648 | 3647 | 0 | 1 | 6800353 |
| Environmental Biology | 342 | 312 | 28 | 2 | 714363 |
| Introduction to Genetics | 413 | 386 | 25 | 2 | 614380 |
| MEB Biyoloji 10 | 192 | 190 | 0 | 2 | 656008 |
| MEB Biyoloji 11 | 239 | 237 | 2 | 0 | 774095 |
| MEB Biyoloji 12 | 213 | 210 | 1 | 2 | 767785 |
| MEB Biyoloji 9 | 224 | 222 | 2 | 0 | 740592 |
| Anatomy and Physiology 2e | 1347 | 1328 | 17 | 2 | 4267786 |
| Biology 2e | 1578 | 1575 | 2 | 1 | 4620928 |
| Microbiology | 1314 | 1311 | 1 | 2 | 3841132 |
| Toplam | 9510 | 9418 | 78 | 14 | 23797422 |

**Ölçümler:** TEXT kapsamı %99.03; sayfa işleme hatası 0; süre 69.64 s. CORPUS QUALITY AUDIT: COMPLETE.

**Sınırlılık:** Karakter sayısı bilimsel doğruluğu, metin sırasını, tablo/şekil içeriğini veya OCR gereksinimini tek başına belirlemez. 92 az metinli/boş sayfa ayrıca incelenmelidir. Tarama yalnızca istatistik üretti; metinler kalıcı ara çıktı olarak kaydedilmedi. Kaynak lisansları ve üretim kullanım izinleri henüz doğrulanmadı.

**Sonraki adım:** Kaynak SHA-256 kimlikleri, PDF sayfa numaraları ve kalite etiketleriyle yerel sayfa kayıtları ve kaynak manifesti oluşturmak; sonrasında kaynak uygunluğu ve chunking doğrulaması.

**Durum:** Corpus metin çıkarımı kalite taraması tamamlandı.

## LOG-030 — 2026-12-16

**Aşama:** NLP-08.9.3.5

**Konu:** On kitaplık yerel bilimsel corpus envanterinin tamamlanması.

**Gerçekleşen:** Anatomy and Physiology 2e kaynağını yerel corpus dizinime aktarmak için hazırlanan komutun ardından nihai PDF envanterimi doğruladım. Koleksiyon Biology 2e, Microbiology, Anatomy and Physiology 2e, Biochemistry Free For All, Introduction to Genetics, Environmental Biology ve MEB Biyoloji 9–12 kaynaklarını kapsıyor.

**Doğrulama:** 10 PDF, 10 benzersiz SHA-256, 0 birebir mükerrer dosya, 9510 PDF sayfası, 1158.27 MiB toplam boyut. CORPUS INVENTORY: PASS.

**Sınırlılık:** Paylaşılan özet toplamları doğrular; son eklenen dosyaların ayrı ayrı hash ve sayfa değerleri paylaşılmadı. Tüm sayfalarda metin çıkarımı, kaynak lisansları, chunking, embedding ve üretim koleksiyonu indeksleme henüz doğrulanmadı.

**Sonraki adım:** Tüm kaynaklar için otomatik sayfa düzeyinde metin çıkarımı ve kalite denetimi; kaynak manifesti ve sonrasında token tabanlı chunking.

**Durum:** Hedeflenen 10 kitaplık yerel dosya envanteri tamamlandı.

## LOG-029 — 2026-12-16

**Aşama:** NLP-08.9.3.4

**Konu:** Eksik anatomi kaynağının yerel dosya tespiti.

**Gerçekleşen:** Windows kullanıcı dizinimde anatomi PDF dosyalarını aradım. Üç eşleşme arasından anatomy-and-physiology-2e_-_WEB.pdf adlı hedef ders kitabını üniversite OneDrive dizinimde tespit ettim. Yerel depomu 5759160 commit'ine fast-forward ile eşitledim.

**Doğrulama:** Hedef dosyanın yol bilgisi terminal çıktısında görüldü.

**Sınırlılık:** Dosya henüz corpus dizinine kopyalanmadı; okunabilirliği, sayfa sayısı ve SHA-256 kimliği doğrulanmadı.

**Durum:** Dosya konumu tespit edildi. Aktarım ve güncel corpus envanteri bekliyor.

## LOG-028 — 2026-12-16

**Aşama:** NLP-08.9.3.3 — Yerel corpus kaynak aktarımı.

**Gerçekleşen:** Environmental Biology PDF dosyasını Windows İndirilenler klasörümden data/corpus/pdfs/environmental_biology.pdf yoluna kopyaladım. Yerel dizin listesinde 9 PDF ve yaklaşık 705 MiB toplam boyut görüldü.

**Hata:** Anatomy and Physiology 2e dosyasının beklenen Windows Downloads yolunda bulunamaması nedeniyle cp: cannot stat / No such file or directory hatası oluştu.

**Sınırlılık:** Yeni PDF dosyalarının sayfa sayıları, hash değerleri ve metin çıkarım kalitesi henüz ölçülmedi. Anatomi kitabının yerel konumu belirlenmedi.

**Sonraki adım:** Windows kullanıcı dizinimde anatomi PDF dosyasını arayıp bulunan nüshayı doğrulayarak corpus dizinime aktaracağım.

**Durum:** Environmental Biology aktarımı başarılı; anatomi aktarımı bekliyor.

## LOG-027 — 2026-12-16

**Aşama:** NLP-08.9.3.2 — MEB corpus genişletme.

**Gerçekleşen:** MEB biyoloji 10, 11 ve 12. sınıf PDF dosyalarını indirdim. İndirme betiği üç dosya için SUCCESS çıktısı verdi ve PDF başlangıç imzası kontrolünden sonra dosyaları hedef dizine taşıdı.

| Dosya | İndirme çıktısındaki boyut |
| --- | ---: |
| meb_biyoloji_10.pdf | 39.92 M |
| meb_biyoloji_11.pdf | 25.38 M |
| meb_biyoloji_12.pdf | 114.4 M |

**Doğrulama:** ls çıktısında MEB 9–12. sınıfların dört PDF dosyası mevcut. LOG-026'da kaydedilen beş dosyalık envanterin ardından paylaşılan bu ek terminal çıktısı MEB kaynaklarının indirildiğini doğruluyor. Önceki beş kaynakla birlikte beklenen yerel PDF sayısı 8.

**Sınırlılık:** Yeni PDF'lerin PyMuPDF ile açılması, sayfa sayıları, SHA-256 kimlikleri, metin çıkarım kalitesi ve yeniden kullanım izinleri henüz doğrulanmadı. Anatomy and Physiology 2e ve Environmental Biology için başarılı yerel indirme kanıtı bulunmuyor.

**Sonraki adım:** Güncel corpus envanterini yeniden ölçmek ve eksik uluslararası kaynakları tamamlamak.

**Durum:** MEB indirmeleri başarılı; içerik doğrulaması bekliyor.

## LOG-026 — 2026-12-16

**Aşama:** NLP-08.9.3.2

**Konu:** Corpus indirme sonrası dosya envanteri kontrolü.

**Gözlem:** download_biology_corpus.sh betiğimin son liste çıktısında beş PDF ve yaklaşık 486 MiB toplam boyut gördüm. Anatomy and Physiology 2e, Environmental Biology ve MEB 10–12. sınıf PDF'leri listede bulunmamaktadır. Önceki beş kaynak korunmuştur.

**Sınırlılık:** İndirme isteklerinin HTTP durumları ve hata satırları paylaşılmadığından eksik dosyaların kesin nedeni belirlenemedi. Yeni kaynakların başarıyla indirildiğine ilişkin kanıt yoktur.

**Durum:** Corpus genişletme tamamlanmadı; eksik kaynaklar için indirme ve PDF doğrulaması bekliyor.

## LOG-025 — 2026-12-16

**Aşama:** NLP-08.9.3.2 — MEB corpus kapsamının genişletilmesi.

**Kaynak seçimi:** Yerel envanterimde yalnızca 9. sınıf MEB biyoloji kitabı bulunduğundan 10, 11 ve 12. sınıf ders kitaplarını da hedef corpus kapsamına aldım. 2026–2027 eğitim öğretim yılında 9–11. sınıflarda Türkiye Yüzyılı Maarif Modeli, 12. sınıfta önceki program uygulanmaktadır (OGM duyurusu: https://ogm.meb.gov.tr/www/2026-2027-egitim-ogretim-yili-turkiye-yuzyili-maarif-modeli-taslak-cerceve-planlar-yayimlandi/icerik/2633/tr).

- 10. sınıf: https://tymm.meb.gov.tr/kitap/71/biyoloji-dersi-10sinif-ders-kitabi (13.10.2026 güncellemesi).
- 11. sınıf: https://tymm.meb.gov.tr/kitap/400/biyoloji-dersi-11sinif-ders-kitabi (04.10.2026 güncellemesi).
- 12. sınıf: https://ogm-large-cdn.eba.gov.tr/materyal/Etkilesimlikitap/79cbecfa-b783-4472-9ba2-3933ffeb9b72/pdf.pdf (MEB/EBA sunucusuna işaret eden kaynak bağlantısı).

**Sınırlılık:** PDF dosyaları henüz yerel ortamda indirilip açılmadı. Baskı, sayfa sayısı, SHA-256 ve yeniden kullanım izinleri doğrulanacak. Ücretsiz erişim açık lisans anlamına gelmez.

**Durum:** Kaynak bağlantıları belirlendi; indirme ve envanter doğrulaması bekliyor.

## LOG-024 — 2026-12-16

**Aşama:** NLP-08.9.3.1

**Konu:** Bilimsel PDF corpus envanteri ve SHA-256 kimlik doğrulaması.

**Gerçekleşen:** Yerel depomu 97afabc commit'ine fast-forward ile eşitledim. data/corpus/pdfs dizinini özyinelemeli taradım. Her PDF için SHA-256, PDF metadata başlığı, sayfa sayısı ve dosya boyutu ölçüldü. Birebir aynı dosyalar hash üzerinden kontrol edildi.

| PDF | Sayfa | MiB | SHA-256 |
| --- | ---: | ---: | --- |
| biochemistry_free_for_all.pdf | 3648 | 118.18 | 8b4640c2768e51c9036f548568020ce5ff4fb7909c77f716eb9e5899fe43bd36 |
| introduction_to_genetics.pdf | 413 | 28.29 | 62e266a313c3fdec976c750cdd69fbcd4dcc56bb4350af45cfd1dfd9a3e9ae99 |
| meb_biyoloji_9.pdf | 224 | 62.55 | d94451a6c43f3e4bec634aa5487ca98625f51e1a2016ef0a87fa60f7ca9c8676 |
| openstax_biology_2e.pdf | 1578 | 216.70 | 4d8a1900da800f4ff5793d1985aff9bbcc8093a90cac83a1fd3b592967e12354 |
| openstax_microbiology.pdf | 1314 | 60.16 | 730e45485b8fa6557bb21e6369cfbb797d96211b980721543c980a31320a0f17 |

**Doğrulama:** 5 PDF, 5 benzersiz SHA-256, 0 birebir mükerrer dosya, 7177 PDF sayfası, 485.87 MiB toplam boyut, 0 açma/envanter hatası. MEB PDF metadata başlığı boş.

**Sınırlılık:** Dosya açma başarısı tüm sayfaların metin çıkarımı başarısını kanıtlamaz. SHA-256 dosya eşitliğini belirler; farklı baskılar arasındaki içerik tekrarını belirlemez. Kaynak lisansı ve baskı bilgileri ayrıca doğrulanmalıdır. Environmental Biology ve Anatomy and Physiology 2e bu yerel envanterde bulunmamaktadır. Kitaplar henüz indekslenmedi.

**Sonraki adım:** Eksik yerel kaynakların tamamlanması ve tüm PDF'ler için kaynak manifesti ile sayfa düzeyinde metin çıkarımı kalite kontrolü.

**Durum:** Yerel corpus envanteri tamamlandı.

## LOG-023 — 2026-12-16

**Aşama:** NLP-08.9.2.3.10

**Konu:** BGE-M3 ve ChromaDB kalıcı depolama entegrasyonu.

**Gerçekleşen:** Yerel depomu dd2f324 commit'ine fast-forward ile eşitledim. Ayrı test dizininde (data/corpus/indexes/chroma_test_loZ4fI) ChromaDB PersistentClient ile biology_pilot koleksiyonunu oluşturdum. BGE-M3 revision 5617a9f61b028005a4858fdac845db406aefb181, FP16, CUDA, 512 token sınırı, normalize edilmiş embedding ve float32 vektörlerle çalıştırıldı. Model yerel önbellekten HF_HUB_OFFLINE=1 ve local_files_only=True ile yüklendi. Dört sentetik metin, kimlikleri ve kaynak metadata bilgileriyle yazıldı. Ayrı Python sürecinde koleksiyon tekrar açıldı; dört Türkçe sorguyla cosine distance tabanlı Top-1 retrieval gerçekleştirildi.

| Kavram | Cosine distance | Sonuç |
| --- | ---: | --- |
| Mitokondri | 0.41100966930389404 | PASS |
| Ribozom | 0.3731210231781006 | PASS |
| Fotosentez | 0.37434548139572144 | PASS |
| DNA | 0.4434189200401306 | PASS |

**Ölçümler:** 4 kayıt; 1024 embedding boyutu; Top-1 accuracy 1.0 (4/4); sorgu grubunun embedding ve retrieval dahil ölçülen süresi 0.476 s (model yüklemesi hariç, sonuç işleme dahil).

**Doğrulama:** DATABASE WRITE: PASS; PERSISTENCE: PASS; METADATA: PASS; CHROMADB RETRIEVAL: PASS; PERSISTENT RAG DATABASE: PASS.

**Sınırlılık:** Dört sentetik örnekle yapılan test büyük corpus performansını, bilimsel yanıt doğruluğunu veya canlı ses entegrasyonunu kanıtlamaz. Üretim koleksiyonu oluşturulmadı; kitaplar henüz indekslenmedi.

**Sonraki adım:** Yerel PDF corpus envanteri; sayfa sayısı, SHA-256 kimliği, kaynak/sürüm/lisans metadata ve toplu işleme altyapısının geliştirilmesi.

**Durum:** Kalıcı vektör veritabanı pilotu tamamlandı.

## LOG-022 — 2026-12-16

**Aşama:** NLP-08.9.2.3.9

**Konu:** ChromaDB kurulumu ve RAG ortamı regresyon testi.

**Gerçekleşen:** Yerel Git depomu fc4cb13 commit'ine fast-forward ile eşitledim. Bağımlılık envanterimi yedekledim. Python 3.12.16 tabanlı .venv-rag ortamıma ChromaDB 1.5.9 kurdum. 127 paket 18 ms'de çözümlendi, 38 paket 4.86 saniyede hazırlandı, 53 yeni paket 51 ms'de kuruldu.

**Doğrulama:** uv pip check: 127 paket uyumlu. ChromaDB 1.5.9 import başarılı. CUDA REGRESSION: PASS; PDF REGRESSION: PASS; CHROMADB IMPORT: PASS. PyTorch GPU hesaplaması ve Biology 2e PDF ön testinin sayfa sayısı ve metin uzunluğu değişmedi.

**Sınırlılık:** Henüz ChromaDB kalıcı koleksiyon oluşturma, süreçler arası yeniden açma, BGE-M3 vektörleriyle sorgulama veya corpus indeksleme testleri yapılmadı.

**Sonraki adım:** İzole bir test dizininde BGE-M3 vektörleri ve kaynak metadata bilgileriyle kalıcı ChromaDB koleksiyonu oluşturmak; ayrı Python sürecinde yeniden açarak Top-1 retrieval ve veri kalıcılığını doğrulamak.

**Durum:** Kurulum ve regresyon testleri tamamlandı.

## LOG-021 — 2026-12-16

**Aşama:** NLP-08.9.2.3.8

**Konu:** ChromaDB bağımlılık ön kontrolü.

**Gerçekleşen:** Python 3.12.16 tabanlı .venv-rag ortamımda uv pip install --dry-run çalıştırdım. Sentence Transformers 6.3.0, Transformers 5.27.1, PyTorch 2.15.0+cu132 ve PyMuPDF 2.2 sürümleri sabit tutuldu.

**Doğrulama:** ChromaDB 1.5.9; 127 paket 2.37 saniyede çözümlendi; 53 yeni paket kurulacak, 38 paket indirilecek. Mevcut paketlerin kaldırılması veya değiştirilmesi bildirilmedi. Bağımlılık çözümleme başarılı.

**Sınırlılık:** Dry-run kurulumu veya çalışma zamanı uyumluluğunu kanıtlamaz. Kalıcı vektör veritabanı henüz oluşturulmadı.

**Sonraki adım:** Bağımlılık envanteri yedeği, ChromaDB 1.5.9 kurulumu, paket uyumluluk kontrolü ve kalıcı depolama testi.

**Durum:** Ön kontrol tamamlandı.

## LOG-020 — 2026-12-16

**Aşama:** NLP-08.9.2.3.7.1 — BGE-M3 pilotu

**Deney:** Deneyimde dört Türkçe sorgu ve dört İngilizce biyoloji cümlesi kullandım. FP16 model, CUDA, max_seq_length=512, batch_size=4, normalize_embeddings=True. Vektörler float32'ye çevrilerek benzerlik matrisi hesaplandı.

| Sorgu | Doğru eşleşme | Cosine similarity |
| --- | --- | ---: |
| Mitokondrinin görevi nedir? | ATP üretimi | 0.5891 |
| Protein sentezi nerede gerçekleşir? | Ribozom | 0.6269 |
| Fotosentez hangi organelde gerçekleşir? | Kloroplast | 0.6256 |
| Kalıtsal bilgiyi hangi molekül taşır? | DNA | 0.5566 |

**Ölçümler:** Model yükleme (indirme dahil) 154.539 s; toplam kodlama ve pilot değerlendirme 0.873 s; tepe PyTorch GPU bellek tahsisi 1084.97 MiB; embedding boyutu 1024; 4/4 doğru Top-1 eşleşme (1.0); BGE-M3 PILOT: PASS.

**Sınırlılık:** Küçük sentetik pilot gerçek kitap corpusunun retrieval başarısını veya canlı ses modülleriyle eş zamanlı çalışma performansını kanıtlamaz. Benzerlik değeri doğruluk olasılığı değildir. ChromaDB, toplu PDF işleme, indeksleme ve canlı RAG entegrasyonu henüz tamamlanmadı.

**Sonraki adım:** ChromaDB bağımlılık ön kontrolü.

**Durum:** Pilot tamamlandı.

## LOG-019 — 2026-12-16

**Aşama:** NLP-08.9.2.3.7–3.7.1

**Konu:** BGE-M3 ilk yükleme hatası ve çözümü.

**Model:** BAAI/bge-m3; revision 5617a9f61b028005a4858fdac845db406aefb181.

**Hata:** use_safetensors=True ile ilk yükleme OSError verdi; yükleyici model.safetensors veya ilgili indeks dosyasını bulamadı.

**Çözüm:** Aynı revision, FP16, device=cuda, trust_remote_code=False, use_safetensors=False, weights_only=True ve TORCH_FORCE_WEIGHTS_ONLY_LOAD=1 ile yeniden denedim. pytorch_model.bin (2.27 GB) dosyasını indirdim; 391/391 ağırlık yüklemesi başarılı.

**Gözlem:** Yükleme sırasında ayrıca model.safetensors (2.27 GB) indirildi. Bu ek indirmenin nedeni henüz doğrulanmadı. Kimlik doğrulamasız HF Hub uyarısı çalışmayı engellemedi. get_sentence_embedding_dimension için FutureWarning görüldü; yeni kodlarda get_embedding_dimension kullanılacak.

**Durum:** Model yükleme sorunu giderildi. Ek dosya indirme davranışı açık inceleme konusu.

## LOG-018 — 2026-12-16

**Aşama:** NLP-08.9.2.3.5–3.6

**Konu:** Embedding kütüphanelerinin kurulumu.

**Gerçekleşen:** Dry-run ile 34 yeni paket belirledim. Kurulum komutunda önce bağımlılık envanterimi yedekleyerek mevcut PyTorch ve PyMuPDF sürümlerini sabitledim.

**Doğrulama:** Sentence Transformers 6.3.0, Transformers 5.27.1, Hugging Face Hub 2.7.0, PyTorch 2.15.0+cu132, PyMuPDF 2.2. uv pip check: 74 paket uyumlu. CUDA REGRESSION: PASS; PDF REGRESSION: PASS; EMBEDDING ENGINE: PASS.

**Durum:** Kütüphane entegrasyonu tamamlandı.

## LOG-017 — 2026-12-16

**Aşama:** NLP-08.9.2.3.3–3.4

**Konu:** RAG GPU kurulumu ve regresyon.

**Gerçekleşen:** CUDA 13.2 paket deposunda dry-run ile 29 paketin çözümlendiğini gördüm; belirlenen 28 yeni paketi kurdum.

**Doğrulama:** PyTorch 2.15.0+cu132; uv pip check 40 paket uyumlu; RTX 5050 Laptop GPU, compute capability (12, 0), CUDA available=True. GPU sonucu [2.0, 4.0, 6.0]. CUDA EXECUTION: PASS. PDF 1578 sayfa, test sayfası 4474 karakter. PDF REGRESSION: PASS. RAG ENVIRONMENT: PASS.

**Durum:** Kurulum ve regresyon tamamlandı.

## LOG-016 — 2026-12-16

**Aşama:** NLP-08.9.2.3.2

**Konu:** PyTorch ve Blackwell uyumluluğu.

**Hata:** İlk .venv sorgusunda ModuleNotFoundError: No module named 'torch'.

**Çözüm:** Mevcut ortamlarımı değiştirmeden taradım. .venv-vc: PyTorch 2.7.1+cu128; .venv-tts: PyTorch 2.15.0+cu132. İkisinde de RTX 5050 Laptop GPU, SM 120, CUDA erişimi ve [2.0, 4.0, 6.0] hesaplama testi doğrulandı. Diğer sorgulanan ortamlarda PyTorch bulunmadı.

**Karar:** Python 3.12.16 ile doğrulanmış PyTorch 2.15.0+cu132 yapılandırmasını RAG ortamım için seçtim.

**Durum:** Teşhis tamamlandı.

## LOG-015 — 2026-12-16

**Aşama:** NLP-08.9.2.3.1

**Konu:** PDF işleme motoru kurulumu.

**Gerçekleşen:** PyMuPDF 2.2 ve bağımlılıklarını bağımsız RAG ortamıma kurdum.

**Doğrulama:** Yerel openstax_biology_2e.pdf: 1578 PDF sayfası; 30. PDF sayfasından 4474 karakter çıkarıldı. PDF ENGINE: PASS.

**Sınırlılık:** Tek sayfa testi tüm corpusun işlendiğini göstermez. Sohbete yüklenen Biology 2e nüshasının 1475 sayfa olduğu önceki envanterde bildirildi. Dosya sürümleri SHA-256 ile karşılaştırılmalı; toplam yerel sayfa sayısı henüz ölçülmedi.

**Durum:** Ön test tamamlandı.

## LOG-014 — 2026-12-16

**Aşama:** NLP-08.9.2.1–2.2

**Konu:** Bağımsız RAG Python ortamı.

**Gerçekleşen:** Sistem Python 3.14.4 ve mevcut sanal ortamlarımı inceledim. uv 0.13.7 ile çevrimdışı Python 3.12.16 tabanlı .venv-rag ortamımı oluşturdum.

**Doğrulama:** Python 3.12.16; include-system-site-packages=false; .venv-rag Git dışında; çalışma dizini temiz.

**Karar:** Sesli iletişim ortamlarımı koruyacağım. RAG bağımlılıklarımı ayrı yöneteceğim.

**Durum:** Tamamlandı.

## LOG-013 — 2026-12-16

**Aşama:** NLP-08.9.1 ve NLP-08.9.2

**Konu:** Bilimsel corpus, mevcut bilgi tabanı
ve donanım altyapısının doğrulanması.

**Doğrulanan bulgular:**

- Yerel PDF sayısı: 5.
- Corpus boyutu: yaklaşık 486 MiB.
- JSON bilgi tabanı dosyası: 4.
- Processed ve indexes dizinleri boş.
- Bilgi erişim algoritmaları mevcut.
- Git çalışma dizini temiz.
- Sistem Python sürümü: 3.14.4.
- GPU: NVIDIA RTX 5050.
- GPU belleği: 8151 MiB.
- WSL RAM: 7.6 GiB.
- Kullanılabilir disk: 923 GB.
- NVIDIA sürücüsünün CUDA desteği: 13.3.

**Teknik karar:** Mevcut sesli iletişim altyapısını
koruyarak bağımsız bir RAG ortamı oluşturacağım.
PDF işleme CPU üzerinde, embedding işlemleri
uygunluk doğrulamasından sonra GPU üzerinde
gerçekleştirilecek.

**Sınırlılık:** ChromaDB, embedding ve PDF
işleme altyapısı henüz kurulmadı.
Canlı algoritmik doğrulama tamamlanmadı.

**Sonraki adım:** Python sanal ortamlarının
ve kütüphane uyumluluğunun incelenmesi.

## LOG-012 — 2026-12-14

**Konu:** Temel NLP sürümünün canlı ortamda
işlevsel ön doğrulaması.

**Gerçekleşen:** GÜLDİA uygulamamı start_biology.sh
üzerinden başlattım. Web arayüzü, WebSocket bağlantısı,
ses dönüştürme ve ASR denetimini gözlemledim.

**Deney sonuçları:**

- İncelenen konuşma turu: 3.
- ASR işlem süreleri: 2.512, 0.373, 0.497 saniye.
- Ortalama ASR işlem süresi: 1.127 saniye.
- Medyan ASR işlem süresi: 0.497 saniye.
- ASR çıktı uyumu: 0/3.
- Ortalama aktif ses oranı: %24.02.
- Referans transkript doğrulaması: 0/3.
- Ses dönüştürme HTTP istekleri: 200 OK.

**Teknik tespit:** ASR füzyonu ve bilimsel Shadow
Mode için canlı çalışma kanıtı elde edilmedi.
Başlatma betiğinde ilgili ortam değişkenleri
varsayılan olarak etkinleştirilmiyor.

**Sınırlılık:** Üç turluk pilot deney, ASR
doğruluğunu veya pedagojik başarıyı kanıtlamaz.
Python ortamları henüz ortak altyapıyı kullanıyor.

**Karar:** Mevcut kaynak kodunu değiştirmeden
algoritmaların etkin olduğu kontrollü deney
yapacağım.

**Durum:** Temel canlı iletişim doğrulandı.
Algoritmik entegrasyon doğrulaması devam ediyor.

## LOG-011 — 2026-12-14

**Konu:** NLP temel sürümünün etiketlenmesi.

**Gerçekleşen:** Mevcut kaynak kod sürümümü
v0.1.0-nlp-baseline etiketiyle sabitledim.

Etiketi yeniden oluşturma girişiminde
already exists mesajıyla karşılaştım.

**Doğrulama:** Yerel ve uzak sürüm etiketlerinin
aynı commit kimliğini gösterdiğini doğruladım.

**Karar:** Mevcut etiketi değiştirmeden koruyacağım.
Sonraki algoritmik geliştirmelerimi bu temel
sürümle karşılaştıracağım.

**Sınırlılık:** Temel sürüm henüz bağımsız
kurulum ve uçtan uca işlevsel testlerden
geçirilmedi.

**Durum:** GitHub sürüm kontrolü hazırlıkları
tamamlandı.

**Sonraki adım:** NLP uygulamasının mevcut
işlevlerinin canlı ortamda doğrulanması.

## LOG-010 — 2026-12-14

**Konu:** Bağımsız NLP kaynak kodlarının GitHub aktarımı.

**Gerçekleşen:** 56 kaynak kod dosyamı,
Git yapılandırmasını ve mühendislik günlüğümü
GULDIA-Biology-Agent depoma aktardım.

**Doğrulama:**
- Python sözdizimi: 52/52 başarılı.
- Bash sözdizimi: 3/3 başarılı.
- Güvenlik ön taraması: 56 dosya, 0 bulgu.
- Yerel ve uzak SHA-256 kimlikleri eşleşti.
- GitHub üzerindeki kaynak dosyalar doğrulandı.
- Force push kullanılmadı.

**Commit:**
58760b221bafea140c0716e7169cb30d1f0296a5842c1e7da4939a2969aa7a9d

**Sınırlılık:** Bağımsız kurulum ve canlı
entegrasyon testleri henüz tamamlanmadı.

**Durum:** İlk kaynak kod aktarımı tamamlandı.

**Sonraki adım:** Temel sürümün etiketlenmesi
ve NLP uygulamasının işlevsel doğrulanması.

## LOG-009 — 2026-12-14

**Konu:** Git geliştirici kimliği hatasının giderilmesi.

**Gerçekleşen:** İlk commit girişiminde
Author identity unknown hatasıyla karşılaştım.

**Çözüm:** Projeye özel geliştirici adı ve GitHub
noreply e-posta yapılandırmasını tanımladım.

**Doğrulama:** Git author ve committer kimlik
kontrolleri başarılı oldu. Hazırlanan 58 dosya korundu.

**Karar:** Diğer projelerin Git yapılandırmasını
değiştirmeden yerel proje kimliğini kullanacağım.

**Durum:** Kimlik sorunu giderildi.
İlk kaynak kod commit'i için ön koşullar sağlandı.

## LOG-008 — 2026-12-14

**Konu:** NLP kaynak kodlarının temel sürüm için hazırlanması.

**Gerçekleşen:** Uzak GitHub geçmişini yerel depomla
eşleştirdim. 56 kaynak kod dosyasını, Git yapılandırmasını
ve mühendislik günlüğünü staging alanına aldım.

**Doğrulama:** Toplam 58 değişiklik doğrulandı.
Mevcut README ve uzak commit geçmişi korundu.

**Sınırlılık:** Bağımsız kurulum, entegrasyon ve
uçtan uca uygulama testleri henüz tamamlanmadı.
Bilgi tabanı aktarım kapsamı dışında tutuldu.

**Durum:** Commit hazırlığı tamamlandı.

## LOG-007 — 2026-12-14

**Konu:** SHA-256 tabanlı Git yapılandırmasına geçiş.

**Gerçekleşen:** Ayrı bir SHA-256 Git deposu
oluşturdum. Uzak GitHub deposunun nesnelerini
başarıyla yerel ortama indirdim.

Eski SHA-1 Git yapılandırmasını silmeden yedekledim.

**Doğrulama:**

- Yerel nesne biçimi: SHA-256.
- Uzak depo bağlantısı: Başarılı.
- Uzak başlangıç commit kimliği: b1096d3.
- SHA-256 geçiş testi: OK.

**Karar:** GitHub üzerindeki mevcut commit
geçmişini koruyacağım. Force push kullanmayacağım.

**Durum:** Algoritma uyumsuzluğu giderildi.
Kaynak kod aktarımı henüz yapılmadı.

## LOG-006 — 2026-12-14

**Konu:** Uzak GitHub deposuna bağlantı sırasında
hash algoritması uyumsuzluğu.

**Gerçekleşen:** Yerel Git depomu uzak GitHub
deposuna bağlarken aşağıdaki hatayla karşılaştım:

fatal: mismatched algorithms: client sha1; server sha256

**Tanı:** Yerel depo SHA-1, uzak depo ise
SHA-256 nesne biçimini kullanıyordu.

**Karar:** Kaynak kodlarımı değiştirmeden SHA-256
tabanlı yeni Git yapılandırması oluşturacağım.

**Durum:** İlk bağlantı başarısız oldu.
Kaynak kod aktarımı gerçekleştirilmedi.

## LOG-005 — 2026-12-14

**Konu:** Sözdizimi ve bağımlılık kontrolleri.

**Gerçekleşen:** Python kaynak kodlarımın AST
ayrıştırma kontrollerini ve Bash sözdizimi
testlerini gerçekleştirdim.

**Doğrulama:**

- Başarılı Python kontrolü: 52.
- Başarısız Python kontrolü: 0.
- Başarılı Bash kontrolü: 3.
- CAMIID import referansı: 1.
- GitHub kimlik doğrulaması: Başarılı.

**Karar:** live_pedagogy.py modülünün bağımlılığı
nedeniyle camiid_analysis.py korunacak.

**Sınırlılık:** HTML/JavaScript, çalışma zamanı,
entegrasyon ve uçtan uca testleri henüz yapılmadı.

**Sonraki adım:** Uzak GitHub deposuyla bağlantı
kurmak ve mevcut Git geçmişini koruyarak kaynak
kod aktarımını hazırlamak.

**Durum:** Statik ön kontroller tamamlandı.

## LOG-004 — 2026-12-14

**Konu:** Kaynak kod güvenlik ön taraması.

**Gerçekleşen:** 56 kaynak kod dosyamı gömülü API
anahtarları ve olası erişim bilgileri açısından taradım.

**Doğrulama:**

- Taranan dosya: 56.
- Şüpheli bulgu: 0.
- Ön tarama sonucu: PASS.
- Mühendislik günlüğü izin kuralı: OK.

**Sınırlılık:** Düzenli ifade tabanlı ön tarama,
kapsamlı bir güvenlik denetimi değildir.

**Durum:** Güvenlik ön taraması tamamlandı.

## LOG-003 — 2026-12-14

**Konu:** Yerel Git deposu ve güvenli dosya politikası.

**Gerçekleşen:** Yerel Git depomu main dalıyla
başlattım. Allowlist tabanlı .gitignore oluşturdum.

**Karar:** Kaynak kodları ve teknik belgeleri sürüm
kontrolüne alacağım. Ses kayıtları, loglar, bilimsel
PDF kaynakları, deney verileri, erişim bilgileri
ve eski geçici yedekleri aktarım dışında tutacağım.

**Doğrulama:** Belirlenen dışlama kuralları
git check-ignore komutuyla doğrulandı.

**Durum:** Yerel Git yapılandırması tamamlandı.

## LOG-002 — 2026-12-14

**Konu:** Kaynak kodların güvenli yedeklenmesi.

**Gerçekleşen:** Python, Bash, HTML, deney kodları
ve bilimsel bilgi tabanımı yerel arşiv olarak yedekledim.

**Doğrulama:**

- Arşiv boyutu: 91 KB.
- Arşiv girdi sayısı: 86.
- GZIP bütünlük testi: Başarılı.
- SHA-256:
  70355ea7f9eab426a433750475efedd4e75bcfeb797638ecc85cbe504ee44e18

**Karar:** Orijinal kaynak kod yedeğini koruyacağım.

**Durum:** Yedekleme tamamlandı.

## LOG-001 — 2026-12-14

**Konu:** Bağımsız NLP projesinin kaynak kod envanteri
ve GitHub deposunun oluşturulması.

**Gerçekleşen:** Yerel WSL Ubuntu ortamındaki NLP
kaynak kodlarımı, algoritmalarımı, deney betiklerimi
ve uygulama arayüzümü listeledim.

GULDIA-Biology-Agent adlı özel GitHub deposunu oluşturdum.

**Karar:** NLP projemi CAMIID-Guldia projesinden
bağımsız olarak geliştireceğim.

**Doğrulama:** GitHub depo erişimi, yazma yetkisi,
Git 2.53.0 ve GitHub CLI kurulumu doğrulandı.

**Durum:** Kaynak kod aktarımı henüz yapılmadı.
