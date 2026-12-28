"""Original draft questions; no question has a reviewed gold label."""
from pathlib import Path
import json

TOPICS = {
    "cell": [
        ("Mitokondrinin hücredeki görevi nedir?", "What is the function of mitochondria in the cell?"),
        ("Ribozomlar protein sentezinde nasıl rol oynar?", "What role do ribosomes play in protein synthesis?"),
        ("Hücre zarının seçici geçirgenliği ne anlama gelir?", "What does selective permeability of the cell membrane mean?"),
        ("Osmoz ile kolaylaştırılmış difüzyon nasıl farklılaşır?", "How do osmosis and facilitated diffusion differ?"),
        ("Aktif taşıma için neden enerji gerekir?", "Why does active transport require energy?"),
        ("Golgi aygıtı proteinleri nasıl işler?", "How does the Golgi apparatus process proteins?"),
        ("Lizozomun işlevi nedir?", "What is the function of a lysosome?"),
        ("Prokaryot ve ökaryot hücrelerin çekirdek yapıları nasıl farklıdır?", "How do prokaryotic and eukaryotic cells differ in nuclear organization?"),
        ("Kloroplastın tilakoit ve stroma kısımları hangi işlevlere sahiptir?", "What are the functions of the thylakoid and stroma regions of a chloroplast?"),
        ("Hücre iskeleti hücreye nasıl destek sağlar?", "How does the cytoskeleton support a cell?"),
        ("Endositoz ve ekzositoz arasındaki fark nedir?", "What is the difference between endocytosis and exocytosis?"),
        ("Bitki hücrelerinde mitokondri bulunur mu, neden?", "Do plant cells contain mitochondria, and why?"),
        ("Hipertonik ortamda bir hayvan hücresine ne olur?", "What happens to an animal cell in a hypertonic environment?"),
        ("Merkezi koful bitki hücresinin turgorunu nasıl etkiler?", "How does the central vacuole affect turgor in a plant cell?"),
        ("Kaba ve düz endoplazmik retikulumun görevleri nasıl farklıdır?", "How do the functions of rough and smooth endoplasmic reticulum differ?"),
        ("Hücre bölünmesinde iğ ipliklerinin rolü nedir?", "What is the role of spindle fibers in cell division?"),
        ("Hücre döngüsünün G1 ve S evrelerinde neler olur?", "What happens in the G1 and S phases of the cell cycle?"),
        ("Apoptoz nedir?", "What is apoptosis?"),
        ("Bakterilerde peptidoglikan hücre duvarının görevi nedir?", "What is the function of the peptidoglycan cell wall in bacteria?"),
        ("Gram pozitif ve Gram negatif bakterilerin hücre zarfları nasıl farklıdır?", "How do the cell envelopes of Gram-positive and Gram-negative bacteria differ?"),
    ],
    "genetics": [
        ("DNA replikasyonunun yarı korunumlu olması ne demektir?", "What does semiconservative DNA replication mean?"),
        ("DNA'da adenin ve guanin hangi bazlarla eşleşir?", "Which bases pair with adenine and guanine in DNA?"),
        ("DNA polimerazın görevi nedir?", "What is the role of DNA polymerase?"),
        ("Transkripsiyon ve translasyon arasındaki fark nedir?", "What is the difference between transcription and translation?"),
        ("mRNA'nın protein sentezindeki görevi nedir?", "What is the role of mRNA in protein synthesis?"),
        ("tRNA antikodonu nasıl işlev görür?", "How does a tRNA anticodon function?"),
        ("Genetik kodun dejenerasyonu ne anlama gelir?", "What does degeneracy of the genetic code mean?"),
        ("Bir nokta mutasyonu protein dizisini her zaman değiştirir mi?", "Does a point mutation always change the protein sequence?"),
        ("Mitoz ve mayoz sonunda kromozom takımı sayısı nasıl değişir?", "How does chromosome set number change after mitosis and meiosis?"),
        ("Krossing-over genetik çeşitliliği nasıl artırabilir?", "How can crossing over increase genetic diversity?"),
        ("Homolog kromozom ile kardeş kromatit arasındaki fark nedir?", "What is the difference between homologous chromosomes and sister chromatids?"),
        ("Mendel'in ayrılma ilkesi neyi açıklar?", "What does Mendel's law of segregation explain?"),
        ("Eksik baskınlık ile eş baskınlık nasıl farklıdır?", "How do incomplete dominance and codominance differ?"),
        ("Genotip ve fenotip arasındaki fark nedir?", "What is the difference between genotype and phenotype?"),
        ("Bağlı genler bağımsız dağılım ilkesini nasıl etkiler?", "How do linked genes affect the principle of independent assortment?"),
        ("X'e bağlı kalıtımın temel özelliği nedir?", "What is the defining feature of X-linked inheritance?"),
        ("Gen ifadesi çevresel koşullardan etkilenebilir mi?", "Can gene expression be affected by environmental conditions?"),
        ("Bakteriyel konjugasyon genetik materyal aktarımını nasıl sağlar?", "How does bacterial conjugation enable genetic material transfer?"),
        ("Plazmitler bakterilerde hangi rolleri üstlenebilir?", "What roles can plasmids play in bacteria?"),
        ("PCR tekniğinin temel amacı nedir?", "What is the main purpose of PCR?"),
    ],
    "metabolism": [
        ("ATP'nin hücresel enerji aktarımındaki görevi nedir?", "What is the role of ATP in cellular energy transfer?"),
        ("Enzimler aktivasyon enerjisini nasıl etkiler?", "How do enzymes affect activation energy?"),
        ("Sıcaklık enzim etkinliğini neden etkileyebilir?", "Why can temperature affect enzyme activity?"),
        ("Rekabetçi enzim inhibisyonu nedir?", "What is competitive enzyme inhibition?"),
        ("Glikoliz hücrenin hangi bölgesinde gerçekleşir?", "In which region of the cell does glycolysis take place?"),
        ("Glikolizin temel ürünleri nelerdir?", "What are the main products of glycolysis?"),
        ("Oksijenli solunumda sitrik asit döngüsünün işlevi nedir?", "What is the function of the citric acid cycle in aerobic respiration?"),
        ("Elektron taşıma zinciri ATP sentezini nasıl destekler?", "How does the electron transport chain support ATP synthesis?"),
        ("ATP sentaz proton gradyanını nasıl kullanır?", "How does ATP synthase use a proton gradient?"),
        ("Oksijenli solunumda oksijenin görevi nedir?", "What is the role of oxygen in aerobic respiration?"),
        ("Fermantasyonun NAD artı yenilenmesindeki rolü nedir?", "What is the role of fermentation in regenerating NAD plus?"),
        ("Laktik asit ve alkol fermantasyonu nasıl farklıdır?", "How do lactic acid and alcoholic fermentation differ?"),
        ("Fotosentezin ışığa bağımlı tepkimelerinde hangi enerji taşıyıcıları oluşur?", "Which energy carriers are produced in the light-dependent reactions of photosynthesis?"),
        ("Calvin döngüsünde karbondioksit ne için kullanılır?", "What is carbon dioxide used for in the Calvin cycle?"),
        ("Fotosentezde açığa çıkan oksijenin kaynağı nedir?", "What is the source of oxygen released in photosynthesis?"),
        ("Klorofil ışığın hangi süreçte kullanılmasını sağlar?", "What process does chlorophyll enable through light absorption?"),
        ("C4 bitkileri fotorespirasyonu nasıl azaltır?", "How do C4 plants reduce photorespiration?"),
        ("CAM bitkilerinde stomaların açılması su kaybını nasıl etkiler?", "How does stomatal opening in CAM plants affect water loss?"),
        ("Anabolizma ve katabolizma arasındaki fark nedir?", "What is the difference between anabolism and catabolism?"),
        ("ATP üretiminde substrat düzeyinde fosforilasyon ne demektir?", "What is substrate-level phosphorylation in ATP production?"),
    ],
    "physiology": [
        ("Alveollerde gaz değişimi nasıl gerçekleşir?", "How does gas exchange occur in the alveoli?"),
        ("Hemoglobin oksijen taşınmasında nasıl görev alır?", "What role does hemoglobin play in oxygen transport?"),
        ("Kalbin sistemik ve pulmoner dolaşımdaki görevi nedir?", "What is the role of the heart in systemic and pulmonary circulation?"),
        ("Atardamar ve toplardamar nasıl ayırt edilir?", "How are arteries and veins distinguished?"),
        ("Nefronun glomerül bölümünde hangi işlem gerçekleşir?", "What process occurs in the glomerulus of a nephron?"),
        ("Nefronda geri emilim ne anlama gelir?", "What does reabsorption in the nephron mean?"),
        ("İnsülin ve glukagon kan glikozunu nasıl etkiler?", "How do insulin and glucagon affect blood glucose?"),
        ("Negatif geri bildirim homeostazı nasıl destekler?", "How does negative feedback support homeostasis?"),
        ("Bir nöronda aksiyon potansiyeli nasıl oluşur?", "How does an action potential arise in a neuron?"),
        ("Sinaptik iletimde nörotransmitterlerin görevi nedir?", "What is the role of neurotransmitters in synaptic transmission?"),
        ("İskelet kası kasılmasında aktin ve miyozin nasıl etkileşir?", "How do actin and myosin interact during skeletal muscle contraction?"),
        ("İnce bağırsak villusları emilime nasıl katkı sağlar?", "How do small intestinal villi contribute to absorption?"),
        ("Pepsinin sindirimdeki görevi nedir?", "What is the role of pepsin in digestion?"),
        ("Safra yağ sindirimine nasıl katkıda bulunur?", "How does bile contribute to fat digestion?"),
        ("Doğuştan ve kazanılmış bağışıklık arasındaki fark nedir?", "What is the difference between innate and adaptive immunity?"),
        ("Antikorlar bağışıklık yanıtında nasıl işlev görür?", "How do antibodies function in an immune response?"),
        ("Ksilem ve floemin taşıdığı maddeler nasıl farklıdır?", "How do the substances transported by xylem and phloem differ?"),
        ("Bitkilerde transpirasyon su taşınmasını nasıl etkiler?", "How does transpiration affect water transport in plants?"),
        ("Stomaların açılıp kapanmasında bekçi hücrelerinin rolü nedir?", "What is the role of guard cells in stomatal opening and closing?"),
        ("Fototropizmde oksinin rolü nedir?", "What is the role of auxin in phototropism?"),
    ],
    "ecology": [
        ("Ekosistem ve komünite arasındaki fark nedir?", "What is the difference between an ecosystem and a community?"),
        ("Ekolojik niş ile habitat arasındaki fark nedir?", "What is the difference between an ecological niche and a habitat?"),
        ("Besin zincirinde enerji üst trofik düzeylere nasıl aktarılır?", "How is energy transferred to higher trophic levels in a food chain?"),
        ("Birincil üreticilerin ekosistemdeki rolü nedir?", "What is the role of primary producers in an ecosystem?"),
        ("Ayrıştırıcıların madde döngülerindeki görevi nedir?", "What is the role of decomposers in nutrient cycles?"),
        ("Azot fiksasyonu canlılar için neden önemlidir?", "Why is nitrogen fixation important for living organisms?"),
        ("Karbon döngüsünde fotosentez ve solunumun rolü nedir?", "What roles do photosynthesis and respiration play in the carbon cycle?"),
        ("Mutualizm ve parazitizm arasındaki fark nedir?", "What is the difference between mutualism and parasitism?"),
        ("Kommensalizm nedir?", "What is commensalism?"),
        ("Rekabet popülasyonların dağılımını nasıl etkileyebilir?", "How can competition affect the distribution of populations?"),
        ("Taşıma kapasitesi ne anlama gelir?", "What does carrying capacity mean?"),
        ("Üstel ve lojistik büyüme modelleri nasıl farklıdır?", "How do exponential and logistic growth models differ?"),
        ("Ekolojik süksesyonda öncü türler hangi rolü üstlenir?", "What role do pioneer species play in ecological succession?"),
        ("Birincil ve ikincil süksesyon arasındaki fark nedir?", "What is the difference between primary and secondary succession?"),
        ("Biyolojik çeşitlilik ekosistem işleyişiyle nasıl ilişkilidir?", "How is biodiversity related to ecosystem functioning?"),
        ("İstilacı türler yerli türleri nasıl etkileyebilir?", "How can invasive species affect native species?"),
        ("Ötrofikasyon sudaki çözünmüş oksijeni nasıl etkileyebilir?", "How can eutrophication affect dissolved oxygen in water?"),
        ("Biyobirikim ile biyobüyütme arasındaki fark nedir?", "What is the difference between bioaccumulation and biomagnification?"),
        ("Sera gazlarının artışı ekosistemleri nasıl etkileyebilir?", "How can increasing greenhouse gases affect ecosystems?"),
        ("Habitat parçalanması popülasyonların bağlantısını nasıl etkiler?", "How does habitat fragmentation affect population connectivity?"),
    ],
}

def rows():
    result = []
    for topic, pairs in TOPICS.items():
        assert len(pairs) == 20
        for i, (tr, en) in enumerate(pairs, 1):
            result.append(dict(question_id=f"{topic}-{i:02d}", topic=topic,
                proposed_split="dev" if i in (2, 7, 12, 17) else "test",
                question_tr=tr, question_en=en, probe_type="ordinary",
                approved=False, answerable=None, gold_ids=[], expected_claims=[],
                key_terms=[], reviewer=None))
    # Fictional identifiers and specialized questions are candidate scope probes only.
    specialized = [
        ("2025 yılında tanımlanan biyolojik taksonların güncel tür kayıtları nelerdir?", "What are the current species records of biological taxa described in 2025?"),
        ("CRISPR Cas13d enziminin yapı temelli hedef seçimi nasıldır?", "How does structure-based target selection of CRISPR Cas13d work?"),
        ("İnsan mitokondrilerindeki sekonder heteroplazminin tek hücre dizileme ölçümü nasıldır?", "How is secondary heteroplasmy in human mitochondria measured by single-cell sequencing?"),
        ("Denizel mikroplastiklerin transkriptom düzeyindeki etkileri hangi deneylerle belirlenir?", "Which experiments determine transcriptome-level effects of marine microplastics?"),
        ("Bir metagenomda nadir arkeal türlerin genomları nasıl yeniden oluşturulur?", "How are genomes of rare archaeal species reconstructed from a metagenome?"),
        ("Sıralı doku örneklerinde uzamsal transkriptomik veriler nasıl eşleştirilir?", "How are spatial transcriptomics data matched across serial tissue samples?"),
        ("Proteomik kütle spektrometrisinde izobarik etiketlerin sinyal girişimi nasıl değerlendirilir?", "How is signal interference from isobaric tags assessed in proteomic mass spectrometry?"),
        ("Tek hücre ATAC-seq verisinde hücre başına çift kayıtlar nasıl tespit edilir?", "How are per-cell doublets detected in single-cell ATAC-seq data?"),
        ("Bir bakteriyofajın konak aralığı nicel genomik veriden nasıl tahmin edilir?", "How is a bacteriophage host range predicted from quantitative genomic data?"),
        ("Yabani bitki genomlarında uzun-okuma dizilemeyle yapısal varyantlar nasıl saptanır?", "How are structural variants detected in wild plant genomes using long-read sequencing?"),
    ]
    for i in range(1, 21):
        if i <= 10:
            term = f"GULDIA-XQ-{i:02d}"
            tr = f"{term} olarak adlandırılan biyolojik yapının işlevi nedir?"
            en = f"What is the function of the biological structure named {term}?"
            probe_type = "fictional_identifier"
        else:
            tr,en = specialized[i-11]
            probe_type = "specialized_scope_candidate"
        result.append(dict(question_id=f"probe-{i:02d}", topic="scope_probe",
            proposed_split="dev" if i in (2, 6, 10, 14, 18) else "test",
            question_tr=tr, question_en=en, probe_type=probe_type,
            approved=False, answerable=None, gold_ids=[], expected_claims=[],
            key_terms=[], reviewer=None))
    assert len(result) == 120 and len({r["question_id"] for r in result}) == 120
    return result

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", type=Path, default=Path("results/paper_validation/draft_questions.jsonl"))
    args = p.parse_args()
    local_root = Path(__file__).resolve().parents[1] / "results/paper_validation"
    if not args.output.resolve().is_relative_to(local_root.resolve()):
        p.error("Output must remain in local results/paper_validation")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        for row in rows():
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print("120 DRAFT QUESTIONS; no gold labels; proposed 25 dev / 95 test")
