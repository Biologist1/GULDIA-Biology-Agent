"""Development-only merge of AI-reviewed outside-pool evidence.

The report is the exact local, bounded lexical-search export. These labels
are provisional; no independent expert approval, gold export or proof of
absence is performed. Original review state is preserved in a separate file.
"""
import argparse
import collections
import copy
import json
from pathlib import Path
import paper_validation as v
from paper_ai_review_v3 import EXPECTED, pool_map

EXTRA_SHA = "8d54a3388fd586cf5d91449b183f32bed3596ce8d401bf391d0928de369b0bcf"

# IDs only; no textbook passage text is stored in source control.
DECISIONS = {'cell-02': {'relevant': ['48d4cacc7ae5657397eb8600b12123fbde659194c88928f6cb31d6f0168b408c',
                          'c74db66369ed9ebf597688d3d483d14bf86b3a80fa55e79492a7533cbc1a2902',
                          'dfe3b0892f8c3f909d44ac1dabdf1862f5b709154c2d0fcec94b05e91374a670',
                          '7e3fcbd2f3ea8e0dd2f73be47c0753b1fb755cd1ff14d20d478c01a5975268bb',
                          '6ea3573c76e211c66bf39e994128292cd2d2eedf12f43d170e47e460455a3997',
                          '289ffbe64a7d57296d97cf8bcdd8c1b41366adf41366096d6e174dc528f062a1',
                          '5e99e242c5a948ef01fe1983e6f1fbba7df444a660fe9429ad405c646841aa73'],
             'irrelevant': ['6ca6a48009a65f02fd79d4acc33823e16395af00639db3a48b44e09a777fc71a',
                            'c37768d81b4225de971b22d753d50d8fb45607f8525baa87c0a8013daa284e3f',
                            'b9d324b1026f2241c66372e71b96be7e5340760ab53b1262dfdb533d21c5f328',
                            '08bda893c0df0c37b415d5a1b46d7fe7290db04ea6e9eabfaa271b03ea6d1681'],
             'uncertain': ['23ca384a415ef37425662c3614f681986d0b70574ce7c249bd701880f67ff7fe']},
 'cell-07': {'relevant': ['34f6ec06f1462e1d8c11ad430efe6b130d69aa595b27e3570bf617d4899afed7',
                          '7972fbdb3faf91f804394845694757b0820711b9b8e2f26cbb5de5356c343d81',
                          'cf265d9d93dda9b327e72690bd53ca514674d36625e407be006201c45ae4b9ee',
                          '9bfdfb494578df392a7d98a48f6e54f5dbf743f7e22257f6e1b3bd3de0a21c48',
                          '53fdcce6119697e0bd96b3043473d7196479d5eb7345c5e7f4443a83ea90ab1f',
                          '800e808a9f8f9ccff283e92998a5c3873de6352ac889bdffd6676ce09eaad07f',
                          '8d58ae9b8fa08302151430a3fda9db3c95123ef48b92cb8a98477f39f8536972',
                          'dd41d3deaef16daaff57da7cc2de31a6cf6954077f9f96e9272caa7a47706875',
                          '92dcf27f6cbc3e50e2bd035f5102efac6d0e601cbfd7bde8219cfd07ddc7380c',
                          '98124886d4721692a179658783f9bf1cb4495ef43ad5a43ca86b3dfb1a4f833a'],
             'irrelevant': ['b9d324b1026f2241c66372e71b96be7e5340760ab53b1262dfdb533d21c5f328',
                            'a15a6748bde5855229965ea16217de523b58d7f2ab8bb2eb6186a2c235f9c9a6']},
 'cell-12': {'relevant': ['dfe3b0892f8c3f909d44ac1dabdf1862f5b709154c2d0fcec94b05e91374a670',
                          'd8bd176ea294cae9cac730f2c8f14c2e5b5482d8c3c3e6230477b1f852dc7360',
                          'f5082bfd5eb423de66ea13407f2c9dc53a6e4d427fa5be16dd0b0a8c9c3b3f89',
                          '09c25a624b042091ab25f831fb409fca3c72e07a314f0e4b7467ae819a675ce5',
                          'b5f7534e2c9aa298a54196196f57c16fcf1f9f05851f1834c3c9e841b4230cce',
                          '543a4e1f4dbad82de8f8f5725a966ab679137e386ebac47a9736d347d849aaf4',
                          '0be6750e51a7267b7ad77b21ca2fbcc798b509b8009fe937cd9f596ea84bb3e2',
                          '67b8e27ee4144423fce1229383231822767889ee74cfe9824a5ef784409c159a',
                          'ea369e65ea318f33d8edfd0d694fae083fe0367d83075b7335ef7f8f79880305',
                          'bf03b34ebfe0f6eea1833f38ab8fa30301a40eec577a680e8fcc9dd50c56c0b7'],
             'irrelevant': ['79ece17819ca542472ea31f273ef56b5f1bf2aedd4aef54c0af13c18ed3e728e'],
             'uncertain': ['285838ed756415e02b4f8394c79640aa3f5294b2360ca3e08ebf0e16834983b7']},
 'cell-17': {'relevant': ['bdb07b9943d67061d1ce690fba68b9c435e9e15dde21511573cfa62a94398f0b',
                          '9c222bd36a72d292f84f1f42bc86dc0f63f2107a9e009da4ccd86c6dda865431',
                          'c138c1c8f181eb4bd14757658ff94509d7eb1fb8508ee6aeb25f8c860aa665ce',
                          'fbf629e09d108ecb8965f053a62323fcb2de1bcc1ba90db8752c426b3fb7f76f',
                          '4b663023b5d424802887eeabc52a03b1509e59305e37cc78ae5fadc83dc0213c',
                          '12a585772b62c86081e9c8353a26947b4e5a87c6e64accc0860d6a70ae5b3794']},
 'genetics-02': {'relevant': ['587232dfe37d2c73e6389d85e614cef25a3f653e0b4e6fed600eb2bb420ce462',
                              '96943b843b360b718f2fb12a25d0d7e9ba938525df3b084d5b69956f5cf11b30'],
                 'irrelevant': ['e42386461cd4b8c6c5f16aeda0a12af029cf29e079ebf3f9bd33394ed176d150',
                                'c74db66369ed9ebf597688d3d483d14bf86b3a80fa55e79492a7533cbc1a2902',
                                'caad0cbc13b8e77f26a6c99715554838609244db23642307bcbef8995d1b54fe',
                                '373b9474f07fcc936d5f02909c27f18dcfdd3fd97ed0e39eed318ac2023e3746',
                                'a347d4702bc06be3208196a259e4ac98e17b37e7d7497e7475d0e46d6bd3a541',
                                'd876aef4bb2d046a001e57e9058978a850d592e49697803cfde475bee2c0ca53',
                                '88104f399c94c5f6c87067da81003685ff55ad93019b58feff8e1913afe1c224',
                                'd9c28b3e3a9639725c1a04cfe5cecb20adfe8e39780346166d06628057df238b'],
                 'uncertain': ['93e29cb37f07742cecb9f3b7abb5e8dac10348cc3b9d27deb9bf8d06ca1e2207',
                               '45ad8b8d006d691d6d440151e430353552145bb3921dd692a4192cb882a80205']},
 'genetics-07': {'relevant': ['f9ac6edc7d579d09ea104f119e8bc225c36f32df601047b79b60d068d9be8e27',
                              '13ba54c29a82756caa5b7e99247c173cbbbf8cfa3e79995ae19e95dffa45c8fb',
                              'ccfdc870b343d5508b6e58f6f408d68f219dd4aa8593978992298b82fc7ceb9b',
                              '5397a4ed9bc16d1ade99c4797005c819940b5626d3cd8780626048e30244e4fc',
                              '1a1742e91e7ef8434c3300fe8854a62021e57dd9a5e1fbe8c96cfa8e9c27272d',
                              '7a3d41f4f43522e00a78c0f4e116918485617f4a1d81d6d97145da867399981b',
                              '1c94dcbc60e94b08316ff607a83c7688020eef0c376e088288c47d6e2f51b5f8'],
                 'irrelevant': ['de40665722232e6ad0d9333284badb7b78d6135186a3249cb40c3dbbab988210',
                                'aa2bb8b764eb6ca8522f36249e6c72830ccfbbd15f8c278b61669d94cc461cf9',
                                '6aa107a37ca85f2dbd34e59dc73c6971499402aef5ab00ef2a25fa4df7e3f41a',
                                'ee1c4fbb84e4929af7a727718fa3f4d1ed5d795a1a2de76788cba38dd1cc920c',
                                '974f421ae3eeb04bda42b5c579a0809752a1ebc127179e9de76a9fd9531cce3a']},
 'genetics-12': {'relevant': ['d19aef90c45ba721396bf5cea02e712682f5172efcec6919008e48f317405bfa',
                              '266b08c553fe2ed77efb609ad61832fd1e6d32b5f377a55c3693096e0409c609',
                              'a3b1f2d6ff6d4cfae1c6159dbdbbe0a75bd7165c427bfd0eeefc64155c2ac5f5',
                              '19236b54e6f3f389c164389441c1bbb116dada33aa4498c79cd1c259d9f8f8e3'],
                 'irrelevant': ['6b63e35a303d5aa61f33f8787ca4dfe5f1817cf64238ef83cfe1e0fde612a86b',
                                '458376ca6be23ed1fbc2ec5185d8ec44e1ac80bfe9807120889c0ac2fb964677',
                                '3dc3683d89bf59c224a6e5e1cb965fb4a0b51a8a9bdc85fd86ccdcb1bb97af60',
                                '0d1327f1f95b09ee48e5a4a39da1cc84483e58b1dd28ad88b7e3af5bb5111acb',
                                'da29f283daf0d656807f99cf67b1b26990c67de32298f31ceaf85fd875962ef4'],
                 'uncertain': ['f0915c38d1d6bd0e302202be1a7cf50dedbff1302df449e911f6f091f374932f',
                               'b76dd683e75af5c4ade1f8bb00c215143fb77bf0889101627e4411866c88b9d6',
                               '19172d8963810f9096ab122bbaf1be33788b459a45667514c9eade455ac0f638']},
 'genetics-17': {'relevant': ['f7252dd951f961e750b4861c3f6059b97c19a8c5d1c843338b0d48c287739e03',
                              '759a1be244f287aece041beb6a9b0804f9f30114e867f9c1f7a03425d7dc398b',
                              'ac23a715d79d18a1342af999e4ecd596bcc338d51041d1076e970f01f51e55cf',
                              '1cb52484bfa3301391debc4dd2dcb54f804981dee16187e397cbcac5e25f90eb',
                              'e0ac2663d05544b1ec771984dbe321057da15517b694bc093d73b198fead69ed',
                              'a279ce2f4fd3c5d2804c6f343fe8d056422fd2ee09c67cd546000f0585d59fc9',
                              '7e9c6e392ffa4b09fa9f73a7917b73f3fa4224eae5debb07e98e71352f8eb0c7'],
                 'irrelevant': ['5d040968768dc134643658f44f6dd0a1415fcb3aee571cb210300dfb6d31fd6d',
                                'e020bb0e3eb531476903c3eb29a558b176535cd9a8e8c0072bf62869f5f661d0',
                                '13738ce52170e0915134fe767a4c0219fc240a5961a1ef1761a36ad7c7f19358',
                                'b7fa4cb18ea46a72ed278930b7c12f5a6b9751b43e9934306199d1ba44018a08'],
                 'uncertain': ['45670f41a6fa707673b11c8ec25e7df5da78701cf1c94fd55778843d2e77f1c1']},
 'metabolism-02': {'relevant': ['f14c9a05816fc0ed8f81bd1bf29a24df319f3b7be8dffac46807778440541a8d',
                                'bb1f2bab11ee4f67c18ad81156fb804028c35ca9eb64f77c0cf0a245f2aa2c7b'],
                   'irrelevant': ['fd593997ad706b8c97879ac1b69a45cc551d68f5738752f799b341791d66c6fa',
                                  '19aa39096a5799e8b793f4dd7f0ba346d0547875cceb9dfbd79f646136fb2619',
                                  '63a74abf5b14ccea484af9c77fa6c8408535ea38745cff0b7c7baad2d5bcb3ad',
                                  'd172d5b2aadb3ce68ebf6c5fe08b6321bf5735c769dded92b900067751fd5b9d'],
                   'uncertain': ['9499d8cd6d1726b159662ad57d8327c72d2b8106615a5913b862658467e8612d']},
 'metabolism-07': {'relevant': ['54034c4867107c3af640b142d35148a3c5f82162825ce1110da5a7b1ac60043c',
                                '14ccf78f95c515b87e40d64edc34649426b6ad0179ebb4df6a64640a7ce8f203'],
                   'irrelevant': ['db9473435f973a7a5a9dce84aba5f2baca282b7824df62aa57812be4004215c1',
                                  'fc68fa8e5edb085a88da33f703f76e1bd0ebe82d741971251020749166114d56',
                                  'cbb99c660f45815bc5b973b2dc1aaaf8a04257729811da68f82c76c9f29cd920',
                                  '0fe8161b5e43c0e8f4b7745fac8f676779f0c394f6d4ed24206dd5b30725063d',
                                  '1717175885485ed972b4c5aa11cd0ba748643f34dc7bf33e4fe551e632b47ed1',
                                  '8379964bf491a4aa6e2d213469ba0dd8f2edf3dc0431ccabbe0f56021d1ddcbb',
                                  'd2568473b3bcf09a2f0a674f2c33a2764657b39acae7428cb0cc2a18c010cb91',
                                  'ba6818ca7005bf412235611391b818a419f9025bf1360030585714dc909adcd5'],
                   'uncertain': ['26599a7e313d415638cae4b9fb38975cebc74ef2f7cd78ecb364c89696347d56',
                                 '914f81ddc634def1a4a3e2abaa3ffa84c7a8d0b06719dc45caeb02fe7f418dea']},
 'metabolism-12': {'relevant': ['be6b269f21cf4fa997da09c37f6614ae83d6c27e8d21109d2ee83261c9f2159c',
                                '7bb6f041ce0470faf7ad8b75211babff51e4cab10c37b596bd8dfa1330c3dee1',
                                '26599a7e313d415638cae4b9fb38975cebc74ef2f7cd78ecb364c89696347d56',
                                'a37f2cbe95c391c3859410843086219e2a4e4d6c001f6e758116adabb24ca188',
                                '9badf638cf3a62b7d53abf8c846ebebbce148ab3cad344dd3c0ad3177a495bec'],
                   'irrelevant': ['ed735956296750f773250d9fea9688f88fd746b3435b351f83cd713512ac6f14',
                                  'e29a0e88f87b2a387fc5c3c57d726ebd9b1c203a31296a969e4fc45581d32b5c',
                                  '2f96d71ec6cac15b72226d580f56e2d8ec919bcaf026a81ccc989ca0da1a1a25']},
 'metabolism-17': {'irrelevant': ['ed0aa0dde1d8d45f6032d44852abb02a0f0c8582b85c9b6beb600e47ec1f8493',
                                  '45638c612ae2c6ac6f64bef40faa03049fcd57f9b1d69665154372c80a343464',
                                  '29e3e94ff579927085338ac924e0d3ba442f4a4c08bc5159e53d39a7da01ae5b',
                                  '176233e403ad0a6094b2826b24873751f8a12a971e6407d07d0dac8682ed9231',
                                  'a347d4702bc06be3208196a259e4ac98e17b37e7d7497e7475d0e46d6bd3a541',
                                  '43ad46383aebeb3c79b974f85b9f386bc3a807df342c20a585abc715b41558e5',
                                  '46ee0caeb42a1d1ab5d110f3f7fa730cf1f8861fca1295d912d4c2851c185687',
                                  'f190593dc4f930f671fee0d6b42104503ffb19a735d1eb847bfb2b9f8d431908',
                                  '5148e89a51ad7210550a7da4c8610193e5aa58cb08deded3ac836f9a875b43fd',
                                  'f660af8dc3dca5f921a08c4aaa34dea5da35399a0d3bcd13a57b55d395bddc9d']},
 'physiology-02': {'relevant': ['3585015bd60252de29506135580a8ba87bee3591f55c36378e6463674049ab3e',
                                'a10ded987a1d00e3384029d095466e64490bfd65f7e022d194660c80f84a503d',
                                'b7a177024297fba53a3a5d33f304864aa50a3ba1103cd4864150b5aea621f9c4',
                                '54f185d09c866b7f827fe303d48b89d529db0571dfdea58b2fab8ff5c674cd80',
                                '756d085086478f7be46e7e7a56b753af8eaefe84ae28413b713fe7518255059a',
                                '57af1ad422a4348936de747450c1e6c24c7e5485b5f7a381d4694fcbd08fd578'],
                   'irrelevant': ['88747072a544a75cc60fb4f2af6b01898193bc1667ea7047db2bb1e476acf1c6',
                                  '597e20620b4d8068ec0f21002e8a7558eac18727f25b70cf70ca59113ca65f02',
                                  'dde3e2174433c97a56cda1f4b50aaa0192af5fdbc8f22bdef9fb34092d915eb1',
                                  '527f139e211b20f93a29595bd66d5175669445a7bb20bbaa6e8515929f5df72e',
                                  '968395132b406acc7505ccf6afc0243cb414d5328fa5545753901e3a990d43c9']},
 'physiology-07': {'relevant': ['004970d0b6f783f642911b8299cebf67cf5b61c9dd9608db79760d338a96b8ae',
                                '8f228abb5dc8d0892946c69d1156658ceaa7b01b9e97650a0b4e8ff5d88bf35f',
                                'f58c66b9ace0b249b8da470cd2e6d9c856203713276ca363ebd044adabc67dee',
                                'b868e0b070588ce2a57fbc48d7cd7897ac33d52a76e8973b3ec21e5ae39db064'],
                   'irrelevant': ['d73d86f169d9dc50ee000884268442d248ac0e2767dc2cca2fa47609a86734e7']},
 'physiology-12': {'relevant': ['c00942cfac1ed087bdc8449cc3805837bf4bc860f00c5f7c83e5740da9acde28',
                                '7887bbdd285b0f184dfe2d21656a2c3f72b1ca64bdd7230467ca08e4fd10c8e5',
                                'bcf8f1ad872034ffcd228db24913a675c651346d4fd43ed721aff0af55fac931'],
                   'irrelevant': ['67aaf0808196ff05c1efafca1f6e4d19f7971b0e66a962fed394f7e8e18e6be6',
                                  '7fbe3fdf5a5f1c70a26c59f212cc7f74a33ee3728aafac2adc53a55ae5fbcab0',
                                  '033569bc1ca25bcfbcc9d9df072a50e57dacb30ce2fd29068bf47e5da456a204'],
                   'uncertain': ['a6f74e06188e74037f207ede370816eb95e8abdfe69c658e1c1bd519c9f5c1ad']},
 'physiology-17': {'relevant': ['8461d572d1bef0ddb98e54bdae9ed448d844eb2000c29a343b1e60e72ab0ccf4',
                                '1b82322de2113045135845968e218477132cdee54660ae94387e40724bc09f72',
                                'cc0f95815f6cf7fd8597ff6358847fd5ce3a8da8ee041f7bfe68b9eb5d2f951e'],
                   'irrelevant': ['3cdcc511f036c00b9ceee118dcbd0881e3e513f70d1a3cf66ebbfe38ed88aa25',
                                  'ba64852a863effc052774cf92896c9dae203fbf3ea6dd0fc9bd9777272db469e',
                                  '22ebab30f6e40fad6add13d51efd76c7721636d030cf1d7beee930096fc81733',
                                  'a9c649f76b7538303ee8872fe47b4762eeaf50d803aceda266d225566cc8c2c5',
                                  '5b00c1aba4e0388f53b83f878393acea725f276fe5563549a2d524477d22deb2',
                                  '041b21d6379fa3357f9abf9ba1bac033ad3958b304adaf41fba5f3373d32befb'],
                   'uncertain': ['1525dca79270e097fb4687a4245568f82206ad61668aae242c5c58517491a5d4',
                                 '81894fcf8a17c387817e7b8ce593be51aa9c9d01a14f8330e8ce9c83545121cc',
                                 '7776575a65cc25dd1e8b1eda847ae2f383d10af1eb0c9b391a770fcd0382fd2f']},
 'ecology-02': {'relevant': ['eb4c9b474575899def73ea7e901023766154ad9c83007867e2725cb62be437be'],
                'irrelevant': ['c7a15b6d465c371e4f1cfe733781bb2356c221cee9e5ee7cec80141b6ada8453',
                               '25ee0ce41cbd2d7278a961e45a25c8afce8323c14bed298801ab866339ea5766',
                               'eb5b65645b75901179555dd1a94f62557ee45f2d57158ec31906d25248b04dcd',
                               '41a908d33ea09594d4c48c1bff558578a2d2e6a66abc6a683730327cc2feb7be',
                               '79ece17819ca542472ea31f273ef56b5f1bf2aedd4aef54c0af13c18ed3e728e',
                               '131816715e74e1d737b5a1da918a6df7053a18371700d16fc2b8940343b9653b',
                               '441b793ef174bd1ef074a7241e99b70b3821ae52df8946f23e6a6c127841f949'],
                'uncertain': ['7a68ec6926831bcdfd59acfe2e71d38ab4274e763687627b00139b457fc63f00',
                              '23a6b3d6df8cbe4a7063020be5924a335093e6af2eb1674db51e5a127df85f28',
                              '7724417e97b1fd1ee4fc2b2839154dbb065efde93a9bae2bee260d3ec3783f2a',
                              '368fd27e9d03845469f4f36b74ffef3f379c86ea88a5fed0441df69365b02696']},
 'ecology-07': {'relevant': ['8d0d195134402f095e7b9760832904823b3649c66d4e5a9926f73a4a0f269e9d',
                             'f7a77300907d6145ecb255d327c9959eb148857b733c7b89e90c6d36ed1d68f7',
                             '16879546242edcffa1b23ec420888943dde3eb5568c50ed5849d801bc34ef92b',
                             '2b524116861cbbcb34d67e189e3d38fca92e838d2bbf407cfa4e60cf97063e63',
                             '7e01d0a434ed3a19accbb90727e46c29254830a681b207a613873eca9b0c72b8',
                             'ba6818ca7005bf412235611391b818a419f9025bf1360030585714dc909adcd5',
                             '27a132c06724d2d691d78f844bfc48ee0d82877a3ce80d44520533c081e26798',
                             'a13e45fb7605b3a431cf39699a77d91278fb91d47e8e82c032e5aafda42fbf47'],
                'irrelevant': ['ed735956296750f773250d9fea9688f88fd746b3435b351f83cd713512ac6f14',
                               'e29a0e88f87b2a387fc5c3c57d726ebd9b1c203a31296a969e4fc45581d32b5c'],
                'uncertain': ['629aef813e0f4cbea5f6a1a506ab838caa8d3dfa2e87cfc6bd29e9126ed6b56e',
                              '5f28a228471b070e7bbe10fc215e63f75b7ec84a7469ab4e45db195c3b747a50']},
 'ecology-12': {'relevant': ['3a4f0fdd7d178a1d0a985a46960bb1b7d2012c900dfd54f07f15d178a5ac0a77',
                             '3ff261a4bc7bce4d6b6fd4862fee8549df60daf8723525a5b441030720b16965',
                             '334d90f485c3089bc0bd85a9c3e5d1a74f83bdbdddea8ed66b8eb492c52b6d76',
                             'f036ae58c9076be1f78142bf9d48f12ed8370738a3669ba56ea680e4773e7324'],
                'irrelevant': ['181e40e93ea5b578ee538eca1502b0327e5b3bb032952d7670fa2e55ab72e771',
                               '861361f6737e71f8e1aae1d63a3eed8c84be718ea2d78a536a13c17d2c7cb17f',
                               'c7a15b6d465c371e4f1cfe733781bb2356c221cee9e5ee7cec80141b6ada8453',
                               '1343da44e92c4d28af1e22dfe7d9d7ff981c45198982dbe9f79da040ed806677',
                               '8ca0b8f7e1960585c101ad067b4002401ab4157b5d11a121f4175e7fd35708b9'],
                'uncertain': ['439eb33682bf247d07fdd7d8ab55098298acd75256abd97e69861e2762885736']},
 'ecology-17': {'relevant': ['f68e6ff6a9ca492f6c979a6e42a28f35683e1b4c750d0a5b20fe5dcb4d7dc4ff',
                             '03e402535304ac3edc1d663f079d9252f1becb64aa68ed1165806efb1cda9ebd',
                             'ec803fed0814debc32ce220acdb07d93ec87d98b70e5e205d99150adb44504e9'],
                'irrelevant': ['95d890a1dda7a30e217399cc6792df61a95e8fc095f192dc61180fc03408ab9a',
                               '398b991364b93afb5a7ce7973dafcd509732a4569300c7da933cd5988f60ca58',
                               'c7f4ca953fa0fe567dd77d8dd61c3512132e1cec993a82f06c2a1eb0dce922d8',
                               'd1b2e75b19564a76203da2bcba899461be9e1a97aa1581dfecf2a35a9f5aaa68',
                               'dc0f01f31f8b5f1a95a355e964e68a443187aa0d7df96c0b0558e180d95a4d8c',
                               'f2d5f32969e4a28aca161976f7af123b9c0f501dbe2a5a25acadaec9b4d18ab7',
                               '5ad8d98354d5a00d9f8278efc454d20061d47a26f9c2413f85e99fa4a113f474',
                               '667288948176270e7fe9b877ef77dce34dd2ec5bc9d123498598f080ded88d10',
                               '6e310ebb63826d7b263d0058f5125f9e545be09d5ae7fa062e2e8b88bed8bf62']},
 'probe-02': {},
 'probe-06': {},
 'probe-10': {},
 'probe-14': {},
 'probe-18': {}}

REASONS = {'cell-02': {'relevant': 'Protein sentezinde ribozom ve rRNA/tRNA/mRNA rolü, doğrudan verilen sentez veya çeviri '
                         'işlevi.',
             'irrelevant': 'Çekirdek/ribozom oluşumu, bölüm başlığı veya cevaplanmamış seçenek; mekanizma kanıtı '
                           'değil.',
             'uncertain': 'RNA açıklamasının sonu kesik; ribozom işlevi açık değil.'},
 'cell-07': {'relevant': 'Makromolekül/organeller/patojenlerin yıkımı, hidrolitik enzimler ve fagolizozom '
                         'örnekleri.',
             'irrelevant': 'Sınav seçeneği tek başına yeterli değil.',
             'uncertain': ''},
 'cell-12': {'relevant': 'Mitokondride solunum ve ATP üretimi; bitkide/bitki- hayvan hücrelerinde mitokondri '
                         'bulunması; fotosentezle üretilen besinlerin metabolizması.',
             'irrelevant': 'Mitokondri genomu ve biyoteknoloji; enerji işlevine doğrudan destek yok.',
             'uncertain': 'Mitokondri ve metabolizma bağlantısı var, temel işlevi açıkça kurmuyor.'},
 'cell-17': {'relevant': 'S döneminde DNA çoğalması, kardeş kromatitler veya S dönemi işaretleyicisi; '
                         'interkinezde S olmadığından çoğalma yok.',
             'irrelevant': '',
             'uncertain': ''},
 'genetics-02': {'relevant': 'A–T ve/veya G–C eşleşmesi açık.',
                 'irrelevant': 'Baz sınıfı veya RNA/indeks/sınav; normal DNA baz eşleşmesi açık değil.',
                 'uncertain': 'RNA ile karşılaştırma, DNA bağlamı dolaylı.'},
 'genetics-07': {'relevant': 'Bir amino asidin farklı kodonlarla kodlanması, wobble veya sessiz mutasyon örneği.',
                 'irrelevant': 'Genel translasyon, mutasyon tipleri, ilaç mekanizması veya kodon tanımı; çoklu '
                               'kodon-eş amino asit ilişkisi yok.',
                 'uncertain': ''},
 'genetics-12': {'relevant': 'Gametlerde alel ayrılması, her bir alelin aktarımı ve ayrılma yasası.',
                 'irrelevant': 'Bağlı genler, rekombinasyon, popülasyon veya HLA; ayrılma ilkesinin mekanizması '
                               'değil.',
                 'uncertain': 'Ayrılma kavramı var ancak bağımsız dağılım/hesaplama ile karışık.'},
 'genetics-17': {'relevant': 'Dış sinyal, hücre yoğunluğu, glikoz, çevresel uyaran veya çevreye duyarlı '
                             'promotörle ifade değişimi.',
                 'irrelevant': 'Sınav, protein katlanması, izolasyon/PCR; çevre–gen ifadesi bağı açık değil.',
                 'uncertain': 'Stres ile protein düzeyi ilişkisi var; ifade ve protein stabilitesi '
                              'ayrıştırılamıyor.'},
 'metabolism-02': {'relevant': 'Enzimlerin aktivasyon enerjisini düşürerek reaksiyonu hızlandırdığı açık.',
                   'irrelevant': 'Başlık, sınav veya farklı terimler.',
                   'uncertain': 'Geçiş durumu ile aktif bölge uyumu var ama aktivasyon enerjisi düşüşü açık '
                                'değil.'},
 'metabolism-07': {'relevant': 'Krebs döngüsündeki CO₂, ATP/GTP, NADH ve FADH₂ ürünleri.',
                   'irrelevant': 'Kontrol yolları, fermantasyon, giriş metabolitleri veya sınav; döngü ürünleri '
                                 've enerji işlevi açık değil.',
                   'uncertain': 'Anabolik ara ürünler ya da öncül geçiş reaksiyonu; soru kapsamına dolaylı.'},
 'metabolism-12': {'relevant': 'Fermantasyonda NAD+ yenilenmesi ve glikolizin sürdürülmesi.',
                   'irrelevant': 'Yanıtlanmamış test veya farklı fermantasyon türü.',
                   'uncertain': ''},
 'metabolism-17': {'relevant': '',
                   'irrelevant': 'Molekül formülü, dört karbonlu Krebs ara ürünü, karbonhidrat veya indeks/cevap '
                                 'listesi; C4 bitki fotorespirasyonunu açıklamıyor.',
                   'uncertain': ''},
 'physiology-02': {'relevant': 'Hemoglobinin oksijeni bağlaması, dokulara taşıması veya oksijen afinitesini '
                               'etkileyen pH.',
                   'irrelevant': 'CO₂ taşıma, diğer proteinler, test sorusu ya da genel solunum terimi; oksijen '
                                 'taşıma açıklaması yok.',
                   'uncertain': ''},
 'physiology-07': {'relevant': 'İnsülinin kan glikozunu azaltması ve glukagonun artırması, salgılanma koşulları '
                               've karşıt etkiler.',
                   'irrelevant': 'Yanıtlanmamış test seçenekleri.',
                   'uncertain': ''},
 'physiology-12': {'relevant': 'İnce bağırsak villuslarının emilim alanını artırması veya hasarlanması halinde '
                               'emilimin azalması.',
                   'irrelevant': 'Açık uçlu soru, böcek boşaltım sistemi, indeks.',
                   'uncertain': 'Mikrovillusun genel yüzey işlevi; ince bağırsak bağlamı yok.'},
 'physiology-17': {'relevant': 'Ksilemde su/mineral ya da floemde fotosentez ürünlerinin taşınması doğrudan '
                               'belirtiliyor.',
                   'irrelevant': 'Anatomi, sınav, her iki doku birlikte anılmış; ayrım belirli değil.',
                   'uncertain': 'Doku yerleşimi, ortak taşıma veya mekanizma bağlamı; net madde–doku ayrımı '
                                'eksik.'},
 'ecology-02': {'relevant': 'Nişin kaynak kullanımı ve türler arası etkileşimi, habitatın fiziksel bulunma ortamı '
                            'olarak örneklenmesi.',
                'irrelevant': 'Adaptif radyasyon, çeşitlilik/genomik veya sınav; niş–habitat ayrımı açıklanmıyor.',
                'uncertain': 'Nişin cümlesi kesilmiş veya yalnız işlev örnekleri var; iki kavramın ayrımı '
                             'dolaylı.'},
 'ecology-07': {'relevant': 'CO₂’nin organik bileşiklere fiksasyonu ve/veya solunumla CO₂ geri verilmesi.',
                'irrelevant': 'Yanıtlanmamış çoktan seçmeli ve doğru/yanlış soruları.',
                'uncertain': 'Gaz değişimi veya karbon döngüsüne genel atıf; dönüşüm yönü açık değil.'},
 'ecology-12': {'relevant': 'Üstel artış ve kaynak sınırlılığı/taşıma kapasitesiyle lojistik büyüme.',
                'irrelevant': 'Sınav, insan nüfusu tarihçesi ya da bölüm hedefi; model mekanizması açık değil.',
                'uncertain': 'Bakteri durağan evresi ve taşıma kapasitesi var, lojistik eğri ilişkisi dolaylı.'},
 'ecology-17': {'relevant': 'Besin artışı, mikroorganizma/alg çoğalması, ayrışma ve çözünmüş oksijen tükenmesi.',
                'irrelevant': 'Başka bağlamda besin/oksijen birlikteliği, göl dolaşımı veya fotoğraf kredisi; '
                              'nedensel bağlantı yok.',
                'uncertain': ''}}

NICHE_CLAIMS = [
    "Habitat, bir türün yaşadığı fiziksel ortamdır; örneğin laboratuvarda bir test tüpü.",
    "Ekolojik niş, türün gerekli kaynakları nasıl elde ettiğini ve komünitedeki diğer türlerle nasıl etkileştiğini açıklar.",
    "Aynı habitatı paylaşan türler farklı nişlerde bulunabilir; tüm kaynaklar için aynı nişi paylaşmaları rekabetçi dışlanmaya yol açabilir.",
]

def precision_bounds(state, pool, questions, k=10):
    # An exploratory measure on ordinary development questions only.
    ids={q["question_id"] for q in questions if q["probe_type"]=="ordinary"}
    totals=collections.defaultdict(collections.Counter)
    for rec in pool["records"]:
        qid=rec["question_id"]
        if qid not in ids: continue
        labels=state["reviews"][qid]["labels"]
        for name,ranked in rec["rankings"].items():
            v.need(len(ranked)>=k,"Not enough ranked candidates")
            for cid in ranked[:k]:
                lab=labels.get(cid,"uncertain")
                v.need(lab in {"relevant","irrelevant","uncertain"},"Bad relevance label")
                totals[name][lab]+=1
    result={}
    for name,c in totals.items():
        n=sum(c.values())
        v.need(n==len(ids)*k,"Incorrect top-k denominator")
        result[name]={"n":n,"known_relevant":c["relevant"],"known_irrelevant":c["irrelevant"],
                      "uncertain":c["uncertain"],
                      "lower":c["relevant"]/n,"upper":(c["relevant"]+c["uncertain"])/n}
    return {"kind":"AI_preliminary_precision_bounds_not_gold","split":"dev",
            "ordinary_questions":len(ids),"k":k,"conditions":result,
            "limitation":"Conditional on current AI prelabels; not statistical confidence intervals, not expert-validated precision, and no recall claim."}

def apply(state,pool,extra,questions):
    v.need(state.get("binding")==EXPECTED and extra.get("binding")==EXPECTED,"Dataset binding mismatch")
    v.need(state.get("provenance",{}).get("review_version")==3,"Expected V3 review state")
    v.need(extra.get("kind")=="outside_pool_lexical_candidates_not_gold"
           and extra["active_chunks_searched"]==6793 and extra["evidence_verified"] is False,
           "Unexpected extra search report")
    pools=pool_map(pool)
    exrecords={r["question_id"]:r for r in extra["records"]}
    v.need(len(extra["records"])==25 and set(exrecords)==set(pools)==set(DECISIONS)==set(state["reviews"]),"Question mismatch")
    out=copy.deepcopy(state);audit=[];counts=collections.Counter();skipped=collections.Counter()
    for q,groups in DECISIONS.items():
        record=out["reviews"][q]
        src=exrecords[q]
        docs={c["id"]:c for c in src["candidates"]}
        v.need(len(docs)==src["exported"] and not (set(docs)&pools[q]),"Candidate duplicate or outside-pool violation")
        plan=[(cid,lab) for lab,ids in groups.items() for cid in ids]
        v.need(len(plan)==len(docs) and {cid for cid,_ in plan}==set(docs),"Extra review plan mismatch")
        for cid,lab in plan:
            doc=docs[cid]
            reason=REASONS[q][lab]
            counts[lab]+=1
            audit.append({"question_id":q,"chunk_id":cid,"source":doc["source"],"pdf_page":doc["page"],
                          "label":lab,"group_rationale":reason})
            if record.get("approved") or record.get("search_checked") or cid in record["labels"]:
                skipped["preserved"]+=1
                continue
            record["labels"][cid]=lab
            skipped["added"]+=1
    niche=out["reviews"]["ecology-02"]
    niche_relevant=DECISIONS["ecology-02"]["relevant"]
    if (not niche.get("approved") and not niche.get("search_checked") and not niche.get("reviewer")
        and niche.get("answerable") is None and not niche.get("expected_claims")
        and all(niche["labels"].get(cid)=="relevant" for cid in niche_relevant)):
        niche["answerable"]=True
        niche["expected_claims"]=NICHE_CLAIMS.copy()
    before_prov=out.get("provenance",{})
    pool_counts=collections.Counter(lab for q,r in out["reviews"].items()
                                    for cid,lab in r["labels"].items() if cid in pools[q])
    search_counts=collections.Counter(lab for q,r in out["reviews"].items()
                                      for cid,lab in r["labels"].items()
                                      if cid in {c["id"] for c in exrecords[q]["candidates"]})
    all_counts=collections.Counter(lab for r in out["reviews"].values() for lab in r["labels"].values())
    out["provenance"]={**before_prov,"review_version":4,"kind":"AI_assisted_preliminary_triage_not_gold",
        "human_review_required":True,
        "method_v4":"Question-specific excerpt screening and targeted full-text passage checks of 208 exported candidates; ambiguous retained.",
        "outside_pool_lexical_search_executed":True,
        "outside_pool_search_completed_by_ai":False,
        "outside_pool_report_sha256":EXTRA_SHA,
        "active_chunks_searched":extra["active_chunks_searched"],
        "outside_pool_match_occurrences":sum(x["outside_pool_unique_matches"] for x in extra["records"]),
        "outside_pool_exported_occurrences":sum(x["exported"] for x in extra["records"]),
        "outside_pool_ai_review_counts":dict(counts),"outside_pool_merge":dict(skipped),
        "pooled_counts":dict(pool_counts),"applied_extra_counts":dict(search_counts),"counts":dict(all_counts),
        "questions_with_proposed_support":sum(r["answerable"] is True for r in out["reviews"].values()),
        "outside_pool_ai_review_v4":audit,
        "preliminary_precision_at_10":precision_bounds(out,pool,questions),
        "unresolved_note":"Only exported extra candidates screened; remaining matches and uncertain records not independently adjudicated. No final answerability inference from zero lexical hits."}
    for q,r in state["reviews"].items():
        for field in ("reviewer","search_note","search_checked","approved"):
            v.need(out["reviews"][q].get(field)==r.get(field),"Review attestation changed")
        if r.get("approved") or r.get("search_checked"):
            v.need(out["reviews"][q]==r,"Protected reviewed question changed")
        for cid,lab in r["labels"].items():
            v.need(out["reviews"][q]["labels"].get(cid)==lab,"Existing label changed")
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--draft",type=Path,default=v.OUTPUT/"dev_questions_v2.jsonl")
    p.add_argument("--pool",type=Path,default=v.OUTPUT/"dev_candidates_v2.json")
    p.add_argument("--state",type=Path,default=v.OUTPUT/"dev_review_working_v3.json")
    p.add_argument("--extra",type=Path,default=v.OUTPUT/"dev_extra_search_v3.json")
    p.add_argument("--output",type=Path,default=v.OUTPUT/"dev_review_working_v4.json")
    a=p.parse_args()
    v.need({"draft_sha256":v.sha(a.draft),"pool_sha256":v.sha(a.pool)}==EXPECTED,"Dev dataset hash mismatch")
    v.need(v.sha(a.extra)==EXTRA_SHA,"Exact outside-pool search report hash mismatch")
    out=apply(v.load(a.state),v.load(a.pool),v.load(a.extra),v.read_rows(a.draft))
    v.write(a.output,out)
    print("POOLED",out["provenance"]["pooled_counts"])
    print("EXTRA",out["provenance"]["applied_extra_counts"])
    print("TOTAL",out["provenance"]["counts"])
    print("PROPOSED SUPPORT",out["provenance"]["questions_with_proposed_support"])
    print("NOT GOLD — independent reviews and remaining adjudication outstanding")

if __name__=="__main__":
    main()
