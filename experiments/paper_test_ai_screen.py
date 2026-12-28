# Content-only preliminary screening rubric, built from question texts.
# Claim drafts are expectations for candidate assessment, not proven by the corpus.
RULES={
'cell-01-r2':('Kolesterol zar akışkanlığını sıcaklığa göre tamponlar; yüksek sıcaklıkta hareketi sınırlar, düşük sıcaklıkta sıkı paketlenmeyi engeller.',r'cholesterol',r'fluid|rigid|pack|temperature|membrane'),
'cell-03':('Seçici geçirgenlik bazı maddelerin geçmesine izin verirken diğerlerini sınırlar.',r'selectiv.{0,12}permeab|semipermeab',r'allow|pass|transport|prevent|restrict'),
'cell-04':('Osmoz suyun seçici geçirgen zardan hareketidir; kolaylaştırılmış difüzyon taşıyıcı/kanal proteinleriyle gradyan boyunca pasif taşımadır.',r'osmosis|osmotic',r'facilitated|channel|carrier|water|concentration gradient'),
'cell-05':('Aktif taşıma gradyana karşı madde aktarır ve enerji gerektirir.',r'active transport',r'energy|ATP',r'against|gradient|low.{0,40}high'),
'cell-06':('Golgi ER’den gelen proteinleri değiştirir, sınıflandırır ve veziküllerle hedeflerine gönderir.',r'Golgi',r'protein|polypeptide',r'modif|sort|packag|vesicl'),
'cell-08':('Prokaryotlarda zarla çevrili çekirdek yoktur; DNA nükleoidde, ökaryotlarda çekirdek içindedir.',r'prokaryot',r'eukaryot|nucleoid',r'nucleus|nuclear membrane|nuclear envelope'),
'cell-09-r2':('Gap junction kanalları komşu hayvan hücreleri arasında iyon ve küçük molekül geçişi sağlar.',r'gap junction',r'channel|pore|communication',r'ion|molecule|cytoplasm'),
'cell-10':('Hücre iskeleti şekil ve mekanik destek, hücre içi hareket ve organizasyon sağlar.',r'cytoskeleton|microfilament|microtubule',r'shape|support|rigidity|structure|movement'),
'cell-11':('Endositoz zarla çevrili vezikülle hücre içine, ekzositoz vezikülün zarla birleşmesiyle dışarı aktarır.',r'endocytosis|exocytosis',r'vesicle|membrane',r'into|out|release|engulf|fuse'),
'cell-13':('Hipertonik ortamda hayvan hücresinden su çıkar, hücre büzülür.',r'hypertonic',r'water',r'shrink|crenat|lose|out of|move out'),
'cell-14':('Merkezi koful su aldıkça turgor basıncı oluşur; su kaybı turgoru azaltır.',r'vacuole',r'turgor|pressure',r'water|fluid'),
'cell-15':('Kaba ER ribozomlarıyla protein sentezi/işlenmesi, düz ER lipit sentezi ve detoksifikasyon yapar.',r'endoplasmic reticulum|rough ER|smooth ER|\bRER\b|\bSER\b',r'ribosom|protein|lipid|detoxif'),
'cell-16':('İğ iplikleri kromozomları kinetokordan bağlayıp hizalar ve ayrılmalarını sağlar.',r'spindle|kinetochore',r'chromosom|chromatid',r'attach|align|separat|pull|move'),
'cell-18':('Apoptoz kontrollü/programlanmış hücre ölümüdür.',r'apoptosis',r'programmed|cell death|controlled|self.destruct'),
'cell-19':('Peptidoglikan bakteri hücre duvarına dayanıklılık kazandırır, ozmotik lizisi önler.',r'peptidoglycan',r'wall',r'shape|rigid|strength|osmotic|lysis|protect'),
'cell-20':('Gram pozitif kalın peptidoglikan; Gram negatif ince tabaka ve dış zar içerir.',r'gram.positive|gram.negative',r'peptidoglycan|outer membrane',r'thick|thin|outer membrane|lipopolysaccharide'),
'genetics-01-r2':('Çok alellilik bir lokusta ikiden fazla alel bulunması; poligenik kalıtım bir özelliğin birden fazla genle belirlenmesidir.',r'multiple allele|polygenic|multiple genes',r'allele|trait|gene',r'three|more than|many|several|multiple'),
'genetics-03-r2':('Otozomal çekinik özelliğin iki taşıyıcı ebeveynden doğabilmesi, kuşak atlaması ve iki cinsiyette görülmesi beklenebilir.',r'autosomal recessive|recessive trait|recessive disorder',r'pedigree|carrier|parent|generation|affected'),
'genetics-04-r2':('Alel sıklığı popülasyondaki alel kopyalarının oranı; genotip sıklığı belirli genotipe sahip bireylerin oranıdır.',r'allele frequency|genotype frequency|gene frequency',r'population|proportion|frequency|allele|genotyp'),
'genetics-05-r2':('Pleiotropi bir genin birden çok fenotipik özellik üzerinde etkili olmasıdır.',r'pleiotrop',r'single gene|one gene|multiple|several|many',r'trait|phenotyp|effect'),
'genetics-06-r2':('Epistazda bir genin alelleri başka lokustaki genin fenotipik ifadesini değiştirir ya da maskeler.',r'epistasis|epistatic',r'gene|allele',r'mask|modify|depend|express|interact'),
'genetics-08':('Nokta mutasyonu sessiz olabilir; aynı amino asidi kodladığı durumda protein dizisi değişmez.',r'point mutation|silent mutation|synonymous',r'amino acid|protein|codon',r'same|no change|silent|not change'),
'genetics-09-r2':('Hardy–Weinberg varsayımları büyük popülasyon, rastgele çiftleşme, mutasyon, göç ve seçilim olmamasıdır.',r'Hardy.Weinberg',r'random|mutation|migration|selection|large|equilibrium'),
'genetics-10-r2':('Sıtmalı bölgelerde heterozigot orak hücre aleli taşıyıcıları seçilim avantajı sağlayabilir; iki alel korunabilir.',r'sickle.cell',r'malaria',r'heterozyg|selection|advantage|resist'),
'genetics-11':('Homolog kromozomlar anne ve babadan gelen benzer lokuslu çiftlerdir; kardeş kromatitler replikasyon kopyalarıdır.',r'homologous|sister chromatid',r'parent|identical|replicat|same gene|copy'),
'genetics-13':('Eksik baskınlık ara fenotip, eş baskınlık iki alelin birlikte ifadesidir.',r'incomplete dominance|codominance|co.dominance',r'intermediate|both|express|phenotyp'),
'genetics-14':('Genotip kalıtsal alel bileşimi, fenotip gözlenen özelliklerdir.',r'genotype|phenotype',r'genetic makeup|observable|physical|allele|appearance|express'),
'genetics-15':('Aynı kromozomda yakın genler birlikte kalıtılmaya eğilimlidir; crossing-over bağımsız dağılıma yakın sonuç verebilir.',r'linked gene|linkage|linked allel',r'independent assortment|together|recombin|same chromosome'),
'genetics-16':('X’e bağlı kalıtım X kromozomu üzerindeki genlerden kaynaklanır.',r'X.linked|X chromosome',r'gene|trait|allele|inherit'),
'genetics-18':('Bakteriyel konjugasyonda doğrudan hücre teması yoluyla DNA/plazmit aktarılır.',r'conjugation',r'DNA|plasmid|genetic material',r'contact|pilus|transfer|bridge'),
'genetics-19':('Plazmitler bağımsız DNA molekülleridir; direnç ve başka yararlı genler taşıyabilir.',r'plasmid',r'gene|DNA',r'resistan|replicat|transfer|virulence|metabol'),
'genetics-20':('PCR belirli DNA bölgesinin çok sayıda kopyasını üretir.',r'polymerase chain reaction|\bPCR\b',r'amplif|copies|copy|million',r'DNA|sequence'),
'metabolism-01-r2':('Geri besleme inhibisyonunda yolun son ürünü önceki enzimi baskılar.',r'feedback inhibition',r'product|end product',r'inhibit|enzyme|pathway'),
'metabolism-03':('Sıcaklık enzim hareketini ve reaksiyon hızını değiştirir; yüksek sıcaklık denatürasyona yol açabilir.',r'enzym',r'temperature|heat',r'denatur|rate|optimal|activity'),
'metabolism-04':('Rekabetçi inhibitör substratla aktif bölge için yarışır.',r'competitive inhibition|competitive inhibitor',r'active site|substrate',r'compet|bind'),
'metabolism-05-r2':('Kofaktör enzim işlevini destekleyen protein dışı bileşendir; organik kofaktör koenzimdir.',r'cofactor|coenzyme',r'organic|inorganic|nonprotein|enzyme'),
'metabolism-06':('Glikoliz glikozdan iki pirüvat, net iki ATP ve iki NADH üretir.',r'glycolysis|glycolytic',r'pyruvate',r'ATP|NADH'),
'metabolism-08-r2':('Trigliserit hidrolizi gliserol ve üç yağ asidi oluşturur.',r'triglyceride|triacylglycerol|fat',r'glycerol',r'fatty acid'),
'metabolism-09-r2':('Beta oksidasyonda yağ asitlerinden iki karbonlu asetil-CoA birimleri ayrılır.',r'beta.oxidation|β.oxidation',r'acetyl.{0,4}CoA|acetyl group',r'two.carbon|2.carbon|fatty acid'),
'metabolism-10-r2':('Deaminasyon amino grubunu ayırır; amonyak/amonyum oluşabilir ve azotlu atığa dönüştürülür.',r'deaminat',r'amino group|ammonia|ammonium|nitrogen'),
'metabolism-11':('Fermantasyon NADH’yi NAD+’ya yükseltgeyerek glikolizin sürmesini sağlar.',r'ferment',r'NAD\+|NADH|NAD⁺',r'regenerat|reoxid|oxidiz|glycolysis'),
'metabolism-13-r2':('Ekzergonik tepkimede serbest enerji açığa çıkar ve ΔG negatiftir.',r'exergonic',r'free energy|release|negative|∆G|ΔG|delta G'),
'metabolism-14-r2':('Laktoz hidrolizi glikoz ve galaktoz verir.',r'lactose|lactase',r'glucose',r'galactose'),
'metabolism-15-r2':('Doymuş yağ asidinde karbon çift bağı yok; doymamışta en az bir C=C bağı vardır.',r'saturated|unsaturated',r'fatty acid|fat',r'double bond|single bond|hydrogen'),
'metabolism-16-r2':('Kondenzasyon/dehidrasyon tepkimesi monomerleri kovalent bağla birleştirir ve su açığa çıkarır.',r'condensation|dehydration synthesis|dehydration reaction',r'water',r'monomer|polymer|bond|molecule'),
'metabolism-18':('CAM bitkileri stomaları gece açarak CO₂ alır, gündüz kapatarak su kaybını sınırlar.',r'CAM|crassulacean|cacti|cactus',r'stomat|night|day',r'water loss|water|night'),
'metabolism-19':('Anabolizma küçük moleküllerden büyük moleküller yapar, katabolizma molekülleri parçalar.',r'anabol|catabol',r'break|build|synthes|complex|energy'),
'metabolism-20':('Substrat düzeyinde fosforilasyonda fosfatlı substrattan ADP/GDP’ye doğrudan fosfat aktarılır.',r'substrate.level phosphorylation',r'phosphate|phosphoryl',r'ADP|GDP|ATP'),
'physiology-01':('Alveolde gazlar kısmi basınç gradyanları boyunca difüzyonla geçer; O₂ kana, CO₂ alveole geçer.',r'alveol',r'oxygen|CO2|carbon dioxide',r'diffus|partial pressure|gradient|capillar'),
'physiology-03':('Sağ kalp pulmoner dolaşıma, sol kalp sistemik dolaşıma kan pompalar.',r'pulmonary circulation|systemic circulation|pulmonary circuit|systemic circuit',r'heart|ventricle',r'lungs|body|pump'),
'physiology-04':('Atardamarlar kanı kalpten uzaklaştırır, toplardamarlar kalbe döndürür.',r'arteries|artery|veins|vein',r'heart',r'away|toward|return|carry|transport'),
'physiology-05':('Glomerülde basınç etkisiyle su ve küçük çözünenler Bowman kapsülüne filtre edilir.',r'glomerul',r'filtrat|filter|Bowman',r'pressure|blood|capsule|fluid'),
'physiology-06':('Geri emilim tübül filtratındaki su ve maddelerin kana geri taşınmasıdır.',r'reabsor',r'nephron|tubule|renal',r'blood|capillar|filtrate|water'),
'physiology-08':('Negatif geri bildirim değişikliğe karşı tepki vererek sistemi ayar noktasına yaklaştırır.',r'negative feedback',r'homeostasis|set point|change|stimulus|return|counter'),
'physiology-09':('Eşik aşılınca voltaj bağımlı Na+ kanallarının açılması depolarizasyonu; K+ çıkışı repolarizasyonu sağlar.',r'action potential',r'sodium|Na\+|potassium|K\+|depolariz',r'channel|threshold|repolariz'),
'physiology-10':('Nörotransmitter sinaptik aralığa salınır ve postsinaptik reseptörlere bağlanarak sinyali iletir.',r'neurotransmitter',r'synap|cleft',r'release|receptor|bind|vesicl'),
'physiology-11':('Miyozin aktine bağlanır, ATP ile güç vuruşu ve filament kayması gerçekleşir.',r'actin',r'myosin',r'ATP|cross.bridge|power stroke|slide|contraction'),
'physiology-13':('Pepsin mide asidik ortamında proteinlerin hidrolizini başlatır.',r'pepsin',r'protein|peptide',r'stomach|digest|acid|break'),
'physiology-14':('Safra tuzları yağları emülsifiye ederek lipazın erişebileceği yüzey alanını artırır.',r'bile',r'fat|lipid',r'emulsif|surface area|droplet|lipase'),
'physiology-15':('Doğuştan bağışıklık hızlı ve özgül olmayan; kazanılmış bağışıklık antijene özgü ve hafızalıdır.',r'innate|adaptive',r'immun',r'specific|memory|rapid|nonspecific'),
'physiology-16':('Antikorlar özgül antijenlere bağlanır; nötralizasyon, opsonizasyon veya kompleman etkinleştirmeye yardım eder.',r'antibod',r'antigen|pathogen',r'bind|neutraliz|opsoniz|complement'),
'physiology-18':('Transpirasyon yapraklardan su buharlaşmasıyla ksilemde çekim oluşturur ve kökten su akışını destekler.',r'transpiration',r'water',r'xylem|pull|tension|evaporat|root'),
'physiology-19':('Bekçi hücrelerinin turgor değişimi stomaların açılıp kapanmasını sağlar.',r'guard cell',r'stomat',r'open|clos|turgor|water|potassium'),
'physiology-20':('Fototropizmde oksin gölgeli tarafta birikir ve sürgünde uzamayı artırarak ışığa yönelmeyi sağlar.',r'auxin',r'phototrop|light',r'elongat|shaded|bend|growth'),
'ecology-01':('Komünite farklı tür popülasyonlarını; ekosistem bunlarla abiyotik çevre ve etkileşimlerini kapsar.',r'ecosystem|community',r'biotic|abiotic|population|nonliving|interact'),
'ecology-03-r2':('Popülasyon yoğunluğu birim alan veya hacimdeki birey sayısıdır.',r'population density',r'individual|number',r'area|volume|unit'),
'ecology-04-r2':('Yaşam tablosu yaşa göre hayatta kalma olasılığı/oranı ve ölüm riskini gösterir.',r'life table|survivorship',r'age',r'surviv|mortal|probability|death'),
'ecology-05':('Ayrıştırıcılar organik maddeleri parçalayarak besin elementlerini ekosisteme döndürür.',r'decompos|saprob',r'nutrient|carbon|nitrogen|organic matter',r'recycl|release|break|return'),
'ecology-06':('Azot fiksasyonu atmosferik N₂’yi canlıların kullanabildiği amonyak/amonyum gibi bileşiklere dönüştürür.',r'nitrogen fixation|nitrogen.fixing',r'ammonia|ammonium|N2|N₂|atmospher',r'convert|fix|available|use'),
'ecology-08-r2':('Kilittaşı tür oransal bolluğundan daha büyük ekosistem/komünite etkisi yaratır; kaybı yapıyı değiştirebilir.',r'keystone species',r'impact|effect|community|ecosystem|diversity|remove'),
'ecology-09':('Kommensalizmde bir tür faydalanır, diğer tür fayda da zarar da görmez.',r'commensalism|commensal',r'benefit',r'neither|unaffected|not harm|no harm|other'),
'ecology-10':('Sınırlı kaynaklar için rekabet niş ayrımına, dışlanmaya veya dağılımın değişmesine neden olabilir.',r'competition|competitive exclusion',r'resource|niche|population',r'exclus|distribut|compete|displace|partition'),
'ecology-11':('Taşıma kapasitesi çevrenin mevcut kaynaklarla sürdürebileceği popülasyon büyüklüğüdür.',r'carrying capacity',r'population|individual|density',r'maximum|support|limit|sustain|resource'),
'ecology-13':('Öncü türler çıplak/bozulmuş ortamı colonize eder, toprağın ve sonraki türlerin gelişimini kolaylaştırır.',r'pioneer species|pioneer communit',r'succession|coloniz|soil|lichen|rock'),
'ecology-14':('Birincil süksesyon topraksız alanda, ikincil süksesyon toprağın kaldığı bozulmuş ortamda başlar.',r'primary succession|secondary succession',r'soil|rock|disturbance|fire|bare'),
'ecology-15':('Biyolojik çeşitlilik ekosistem işlevleri, üretkenlik/kararlılık ve hizmetleri destekleyebilir.',r'biodiversity|species diversity',r'ecosystem function|stability|productivity|ecosystem service|resilien'),
'ecology-16':('İstilacı türler yerli türlerle rekabet edebilir, onları avlayabilir veya habitatı değiştirerek çeşitliliği azaltabilir.',r'invasive species|exotic species|introduced species|invasive non.native',r'native|endemic',r'compet|predat|decline|extinct|displac|threat'),
'ecology-18':('Biyobirikim bireyde zamanla birikim, biyobüyütme trofik düzey yükseldikçe derişimin artmasıdır.',r'bioaccumulation|biomagnification|biological magnification',r'concentrat|accumul|toxin|pollutant',r'trophic|food chain|organism|tissue'),
'ecology-19':('Sera gazları ısınma ve iklim değişikliklerini tetikleyerek habitatları, tür dağılımlarını ve ekosistem işlevlerini etkiler.',r'greenhouse gas|greenhouse effect|carbon dioxide',r'climate change|warming|temperature',r'ecosystem|species|habitat|biodiversity'),
'ecology-20':('Habitat parçalanması alanları ayırıp birey hareketini ve gen akışını sınırlar; popülasyonları izole eder.',r'habitat fragment|fragmentation',r'population|species|habitat',r'isolat|connect|gene flow|corridor|movement|patch'),
}
# Scope candidate-specific cues: no absence inference.
SCOPE={
'probe-11':(r'2025',r'taxonom|species|taxa'),
'probe-12':(r'Cas13d|Cas13',r'CRISPR',r'structur|target'),
'probe-13':(r'heteroplasmy',r'mitochondr',r'single.cell|sequenc'),
'probe-15':(r'metagenom',r'archae',r'genom|assembl'),
'probe-16':(r'spatial transcriptom',r'serial|tissue|section'),
'probe-17':(r'isobaric|TMT|iTRAQ',r'proteom|mass spectrom',r'interfer'),
'probe-19':(r'bacteriophage|phage',r'host range',r'genom|predict'),
'probe-20':(r'long.read',r'structural variant',r'plant|genom'),
}
# Candidate identifiers chosen solely from corpus excerpts.
# R = relevant evidence for at least one material part of the question; never a complete gold judgment.
SELECT={
'cell-01-r2':'6be4e040','cell-03':'24353385','cell-04':'08f29c61','cell-05':'27b7e573','cell-06':'f7cfafd8','cell-08':'9f506535','cell-09-r2':'6a237297','cell-10':'0fd8b8d9','cell-11':'dd41d3de','cell-13':'7091f184','cell-14':'dfe3b089','cell-15':'34f6ec06','cell-16':'af18e62a','cell-18':'601da5ad','cell-19':'e924b9e2','cell-20':'0fbfce0c',
'genetics-01-r2':'4f2de301','genetics-04-r2':'1d30724f','genetics-06-r2':'1c6713b5','genetics-08':'1a1742e9','genetics-09-r2':'b2728ab9','genetics-10-r2':'94961466','genetics-11':'5e65a61a','genetics-13':'ad9a20b1','genetics-14':'448ebf67','genetics-15':'d38075c7','genetics-16':'0c846492','genetics-18':'808228b8','genetics-19':'5d0cfd47','genetics-20':'3ca5bf5f',
'metabolism-01-r2':'b33f307b','metabolism-03':'19155eec','metabolism-04':'01fe86c2','metabolism-05-r2':'22413961','metabolism-06':'70f6ef03','metabolism-08-r2':'91c8914c','metabolism-09-r2':'91c8914c','metabolism-10-r2':'ea02f260','metabolism-11':'c084b589','metabolism-13-r2':'2e86f1cb','metabolism-14-r2':'62c68f97','metabolism-15-r2':'12ddce8f','metabolism-16-r2':'a1c58dee','metabolism-18':'5b65b787','metabolism-19':'39419016','metabolism-20':'eb0c647e',
'physiology-01':'b2f79bf7','physiology-03':'f769f0eb','physiology-04':'28d56d5f','physiology-05':'6798d671','physiology-06':'6798d671','physiology-08':'e5bacab0','physiology-09':'60592cf1','physiology-10':'17690036','physiology-11':'d6c229b4','physiology-13':'11486bfd','physiology-14':'7bd97c80','physiology-15':'308f0e93','physiology-16':'62d4bb59','physiology-18':'06a18274','physiology-19':'4790e364','physiology-20':'6da70f80',
'ecology-01':'23955647','ecology-03-r2':'178d9e65','ecology-04-r2':'2c5f6c23','ecology-05':'1311d785','ecology-06':'84af6b93','ecology-08-r2':'183245ba','ecology-09':'83d4b3ca','ecology-10':'7b763367','ecology-11':'5d320faf','ecology-13':'22b53a57','ecology-14':'62cb5022','ecology-15':'74c4c8f6','ecology-16':'970676b0','ecology-18':'c690f80a','ecology-19':'e556e1ab'
}
PARTIAL={
'cell-03','cell-06','cell-11','cell-14','cell-16','cell-19',
'genetics-01-r2','genetics-04-r2','genetics-09-r2','genetics-10-r2','genetics-11','genetics-15','genetics-19',
'metabolism-03','metabolism-04','metabolism-05-r2','metabolism-06','metabolism-08-r2','metabolism-10-r2','metabolism-16-r2',
'physiology-01','physiology-03','physiology-05','physiology-06','physiology-08','physiology-09','physiology-11','physiology-13','physiology-14','physiology-19','physiology-20',
'ecology-01','ecology-04-r2','ecology-05','ecology-06','ecology-08-r2','ecology-10','ecology-13','ecology-14','ecology-15','ecology-16','ecology-18','ecology-19'}
NO_SUPPORT={'genetics-03-r2':'Açılan metinler çekinik kalıtıma değiniyor; otozomal çekinik soy ağacını doğrudan destekleyen pasaj belirlenmedi.', 'genetics-05-r2':'Adaylarda pleiotropi tanımı ya da doğrudan bir genin çoklu özelliklere etkisi belirlenmedi.', 'ecology-20':'Adaylarda parçalanma ve bağlantısallığı doğrudan açıklayan pasaj belirlenmedi; coğrafi izolasyon metni tek başına yeterli kabul edilmedi.'}

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

EXPECTED_CANDIDATE_SHA = '57dab6b78d94e1ced17159b95f798ec62de4e71a146808e7bf8f23bdf0f8e6fe'
EXPECTED_QUESTIONS_SHA = '61d3bccecc6dfbc1f8d1e9ccd7d1123ff03f1e1ebffdc7d4c60895dd89eeda1e'

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser(description="Non-gold, AI preliminary content screening; no ranking features.")
    ap.add_argument('--candidates',type=Path,default=Path('results/paper_validation/test_candidates_v2.json'))
    ap.add_argument('--output',type=Path,default=Path('results/paper_validation/test_ai_preliminary_review_v1.json'))
    args=ap.parse_args()
    if sha(args.candidates) != EXPECTED_CANDIDATE_SHA:
        raise ValueError("Candidate file differs from reviewed capture; regenerate decisions for changed data.")
    raw=json.loads(args.candidates.read_text(encoding='utf-8'))
    assert raw['question_file_sha256']==EXPECTED_QUESTIONS_SHA
    rows=[]
    for rec in raw['records']:
        q=rec['question_id']
        if q in RULES:
            claim,*patterns=RULES[q]
            category='ordinary_biology'
        elif q in SCOPE:
            claim=None
            patterns=SCOPE[q]
            category='specialized_scope_probe'
        else:
            assert q in {'probe-01','probe-03','probe-04','probe-05','probe-07','probe-08','probe-09'}
            claim=None
            patterns=[re.escape(q.replace('probe-','GULDIA-XQ-'))]
            category='synthetic_identifier_probe'
        pairs=[]
        selected=[]
        for c in sorted(rec['candidates'],key=lambda c:c['id']):
            t=re.sub(r'\s+',' ',c['text'])
            groups=sum(bool(re.search(p,t,re.I)) for p in patterns)
            is_selected=q in SELECT and c['id'].startswith(SELECT[q])
            if is_selected:
                selected.append(c['id'])
            pairs.append({'id':c['id'],'source':c['source'],'pdf_page':c['page'],
                          'cue_groups_matched':groups,'cue_groups_total':len(patterns),
                          'cue_status':'all' if groups==len(patterns) else 'some' if groups else 'none',
                          'provisional_label':'relevant' if is_selected else 'uncertain',
                          'review_status':'ai_excerpt_assessed' if is_selected else 'lexical_screen_only'})
        assert len(selected)==int(q in SELECT)
        rows.append({'question_id':q,'category':category,'draft_expected_claim':claim,
                     'proposed_support_ids':selected,
                     'coverage_note':('partial_support' if q in PARTIAL else 'support_candidate_not_completeness_verified') if selected else 'support_not_established',
                     'note':NO_SUPPORT.get(q,''),
                     'approved':False,'reviewer':None,'corpus_absence_verified':False,
                     'candidates':pairs})
    assert len(rows)==95 and sum(len(r['candidates']) for r in rows)==2850
    counts=Counter(c['provisional_label'] for r in rows for c in r['candidates'])
    cues=Counter(c['cue_status'] for r in rows for c in r['candidates'])
    coverage=Counter(r['coverage_note'] for r in rows)
    strata={}
    for cat in sorted(set(r['category'] for r in rows)):
        subset=[r for r in rows if r['category']==cat]
        strata[cat]={'questions':len(subset),'pairs':sum(len(r['candidates']) for r in subset),
                     'proposed_support_questions':sum(bool(r['proposed_support_ids']) for r in subset),
                     'cue_counts':dict(Counter(c['cue_status'] for r in subset for c in r['candidates']))}
    result={'kind':'test_ai_preliminary_review_not_gold','candidate_sha256':sha(args.candidates),'question_sha256':EXPECTED_QUESTIONS_SHA,
            'approved':False,'method':'All pairs underwent rule-based lexical screening; selected corpus excerpts were assessed by AI without retrieval rankings as inputs. One material component may establish preliminary relevance. Unselected pairs remain uncertain.',
            'limitations':['AI annotations are not independent expert judgments','Selected passages may be partial, nonexhaustive and nonrepresentative','No relevance recall, answerability or corpus absence established','No gold labels or reviewer approvals','Do not tune retrieval on these holdout decisions or claim confirmatory results'],
            'label_counts':dict(counts),'cue_counts':dict(cues),'coverage_counts':dict(coverage),'strata':strata,'records':rows}
    args.output.parent.mkdir(parents=True,exist_ok=True)
    with args.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,ensure_ascii=False,indent=2)
        f.write('\n')
    print('SAVED',args.output)
    print('LABELS',dict(counts),'CUES',dict(cues),'COVERAGE',dict(coverage))
    print('STRATA',json.dumps(strata,ensure_ascii=False))
    print('NOT GOLD — expert review, pool completion and corpus absence checks pending')
if __name__=='__main__':
    main()
