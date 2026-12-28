"""Development-only AI preliminary review; never produces approved gold labels.
The changes are bound to the exact uploaded question/pool bytes. Previously
resolved human labels and approved/search-checked questions are not changed.
A separate draft and optional outside-pool lexical-search report are produced.
"""
import argparse
import collections
import copy
import json
import re
from pathlib import Path

import paper_validation as v

EXPECTED = {
    "draft_sha256": "49ee3f7d64a4218a7726c3c30cd5fe99d36a4f350ba2c0584352066f9145f9e2",
    "pool_sha256": "1f2dbffed3455f97fef4e8f8f000b9851fc8e13379444ca910729e737ef74221",
}

# Candidate IDs, not retrieval scores; positive = at least one explicit claim.
DECISIONS = {'cell-02': {'relevant': ['b87167d52844cad745ba5a8b6e071132374901fab64928e6db02b6531a0a265d',
                          'd93f831aa3c818e9a0072179bd7b433fa91e94e10b0d4b89f8478898af39782f',
                          '99cac8bdeb6eb80011ce8f556fbc1cd44bbb803519e119627a9bc909904fe074'],
             'irrelevant': ['527f139e211b20f93a29595bd66d5175669445a7bb20bbaa6e8515929f5df72e',
                            'a10ded987a1d00e3384029d095466e64490bfd65f7e022d194660c80f84a503d',
                            'd66d3bb6787a6af39869af90bdb510c55626c70b883effeeff39e3381f75098f',
                            'd8bd176ea294cae9cac730f2c8f14c2e5b5482d8c3c3e6230477b1f852dc7360']},
 'cell-07': {'relevant': ['00908b93b396b025e2090577be31c78bd3ebf493d2e54d09aa24e78a13d6e625'],
             'irrelevant': ['e2f97b48512476184582194040bb35261d85bced3bb0b38d7e39c4260ce01f71',
                            '670f69316f8bc94669333b1f490aec4bb6e37d801f189cda11ae17d0008a63fb',
                            '057e04a33827b5ce3440039ac3307b93082d5cea4e3a7b50480799558b89f006']},
 'cell-12': {'relevant': ['ad44d12f52100e2d2b1aa0b47dd32f8a6f1180f50386f9420d70f16f42c3a116',
                          'e7fb84a19d474cae1fc2cefc16991966958733b35647f13831c8a6996cb10803',
                          'a55fd669f3a7bd9eb3522e225a2de13540991e190a0b633784893d9bda202332'],
             'irrelevant': ['e9fbf8b0c5a911069eb5888afec53f879db333143d28f36fb9366b7952c0b740',
                            '0073202f364a7a98bddbfa3e29e29b805e7e13f27dd86b295dce0ed1b33823c3',
                            'ea7dc01167bad5044a0ac02aebba6dbe9cc76d25204842ca860de8f2d44001a8',
                            'd6390719fcb100a5538a17e973f91c0175f7f0ca739dc54b5e620f1357227f56',
                            'ca60347769521e02dbb5fcf7bf0c1c54d23691b09a7708659699b98febcc2ae0',
                            'd0185fa168029d9182a085c202fc89479a9cd58b4938ada774d7e348c9e5d1f4',
                            '1b34da27e4148fc754fcb7189dab9f723b167188909d73d5e1278974827510f1',
                            '472e798614b5fd2fa19fb8d4e74b893bbc987fb150fea04e90e7943645f4eaec',
                            'e9f7d311b2fda7494d72b3166f00588601beb9ae1587144ba91ecb46de60121f',
                            '578c457fd76ee60b3e71e83a46e7baea870ba18cf6245eb212c768c04fd1cc78',
                            'e8518c536e397cc990ff6a2571f92a9ddff0a76e205bf08e5a8cb15d792dce43',
                            'f00caf04a665e3e3cb57d22eecff24866d25b1faa06ae6c04b5a77ed81487d89',
                            'a85d2e961f823f40e153f3cb57b88de016728ad882f5ce046c15c53535cd6eac',
                            '29eb5d1f212f7a190b129aa6a4979907ea097990a45c40054e7a45ae1a654bcb',
                            '421ddd746c34c920aa1f7dc786a8545130d1216d4dcce55712e013cc878c45cd']},
 'cell-17': {'irrelevant': ['a3bb642d822d2e179de274d4da83d61ddd882d12971ca954f83d9cd7d89ed296',
                            '6007e3c58bf691d9dcaa49fd089f22490ba298740bc666933714df24197cb577',
                            'd06c2590dea1f3269d45f96b2cc09ca43309abcee7d9d3270ee34eb83d98b52e',
                            '45670f41a6fa707673b11c8ec25e7df5da78701cf1c94fd55778843d2e77f1c1',
                            '2bcc63e3832f2fbd818dac07d04c554cba244d2b1b16a6bede03e9dc6dbce11e',
                            '8061ca744525f5b1e4983f7523d7e17dfa239005795bffd217c2f68cdc2f3c66',
                            '1cd8b53bf490800cdf36ca04815e08659d3ea80f155e357019c375eb8ce99085',
                            '4eb4d01e3859e4fdd5e813c38e905485636a3fd3fdeed91c61bfbe189d3c1f83',
                            '35d2ce3bb1d437fbde2885f657f445061ffc604b480b2e1e87a30f2fb8b5970b',
                            'c603d7006cc720602894a146f7a6748a82682fe2578eaf9a4caa7c44dee265b3',
                            'dd0f6f570a1f60bf5c73f22e826a2aa784e5c236b79164ffad35f1fe67a39ae2']},
 'genetics-02': {'relevant': ['e893ea78e50e190b2d3a9cb14c229db8f2e09acc0109549fd1eaaad12ae3fe61'],
                 'irrelevant': ['e4054974ad524d47c7b3e214c578ada260df147381daf90694f1b87bce5dc127',
                                '41a9771faeb6f700e32af7edfe4c638d309353aec121acebb3debfee228dc596',
                                '15ac6b7e8c0637eb2eb7e6df9091b5969a636b6cfff6f227dfc4c61dfa208d16',
                                '5c4a09773c96933303338f5fe97bf8b127a9a5fc83df838ba12d6db905e91000',
                                'cf161bbde5ff9b6520a7da6a7ac65b17d7ea61c151f277a0cd227bef2e1ea4bb',
                                '8ebf4f00fe045cd53a25d736f7c2fc41e4d8797203764eef234a3668ac0a39a9',
                                'b33ddd99239baf31792f2826253df18ba5c48070d966e78681e7916a25500fdb',
                                'e90f5cd4c08a2e9f38fcc2d66e7de50bcf526f32bd29481cb7bc4dcefb3267fb',
                                'a14dd2fc86bef87bcadb5cafec6ce0307fb2b538fb5a468aa39f95b42db47a14',
                                '3127d71e7b07b83259be7c532a513784a701be01925dc9b9d445770cf3396798',
                                '99a5452551c8c61378da4f77180c0b20052a569f6c9b8d4182de2fd0902096bb']},
 'genetics-07': {'irrelevant': ['b2f39abd802414abb4eb9cb8ba50db7921ae12682c0aa7cdf3a0d0887bde103d',
                                'd3172574acbd7a5d2b96ab68f9a7094d8a15981a2d9e81b57646451ccfa9f122',
                                '4d988f1c0e8074146997726fdbb380ee86dcbe91593b6486c1dffd4df8252514',
                                'f20e0525b4bad946910e0be42aa3d017aacccf5b0726614830203c59ad21399f']},
 'genetics-12': {'relevant': ['a3fc9349437cb32e823b5c84607726a19e3e7d847e9eefa9b610528f921ba608'],
                 'irrelevant': ['4fd4df9b416adffcca4c13ce35939c686858813c67a761c26276ece16521e26e',
                                'e4b1eec9cebb3fa4a0e0d399a59ebeb57299d7078b48bb4771f616d2a8044cbc',
                                '7d9806f74c632286636d90916a0808696d0f35a5b1f1c469b0e3ea0e4327bd9c',
                                '6fcc368211a45d01f60f1c6e86e55597d5df0547aaae913baee896f35dc29686',
                                'f1882a1fed7c32abd5e7e5115f951776a694fc3823050c56b5a39fa73fec242b',
                                '71234fb9ce040ff58a4e4df29bea9d93f219a720406bb3ae41327ecf4584995c',
                                '2857ec0fbccb52f12b4d1608e1e47035d6c4a72a1c591ff5e2ede3cb370e1735',
                                'c5c078024d7c57a56dbcda3d86795dead720262f54d9005f4f17d0c5642034ea',
                                'd38075c72efe49bad2d2d618258d6e6dd5b8231f48e671f8ecf634298551cc88',
                                '1c9fa83ef1549f02dc46e364ececf696725c560d59c5a7f9b04e44fe24416783',
                                '58208bcde25992023dc87444e15d5907db87ede1d609eebb49291331eb06a45f',
                                'd4959e0a40d162b95dd9143a905611fcfb40c1d53563c7b090bb9bb461099880',
                                'eabc10aa034da08ad77a25dee30d76061cbb23a89817eb99a7882dc0241714b0']},
 'genetics-17': {'relevant': ['90dcb0651e8baee776462cb77d525b69ced0510d6f50c6bbf7907a7e200464dc',
                              '310c943146562e16454fbc0a7a11d39f2e7e7f9188cd682e94ef0841017ee51c',
                              'c67e36d8f731f19e216771fc6461137d80a290393bed254f8803a36f8a39bb2b'],
                 'irrelevant': ['f8a9e85d50d8411964de8da4ef8d10dbd18dc12229389d462d0cb96a3b583959',
                                '2bdb06df87a312b569c0e80cf2a90ce498244bcb14ba7bbcb68d1be6fb75b93c',
                                '1d30724f6ef41b42944c7227528e99fe7255b52763eddcde4ff5b12a123288a9',
                                '79b2d31e4432b10d9ae21b3d3f0d62ca796a2daece5209306b901bb35933242c',
                                '3b75182ec1b2a40342620ad39593e4030bba879b345f05b0fb15b71fe6d3b2f8',
                                'acd4c5492cd9614ae914c5db996414ae8841b92e0d8a3ee8a2b583728e699b7f',
                                '4cdf60ac3958358080aa73f3c4c57281b246ef5829bda879a78a894e10010065',
                                '925a1a551b28d06df0deb1190c626286a7853afe89d8bc64e6196f02cfaef07a',
                                'd61730bc1accbfede71ea5bd58cdbeb14d2093769716df6b6af2e678fd20de2d',
                                '5e64090bd3c97bd6c2422899fc9cb2b8eee7c9ae7883c060074fba168ed3020c',
                                '049b930eeaf01b8100d25c316bb94f796e2a1f96e4e2214a6be277ed9156bcb4',
                                'fc9fb6c59c6c1df17ee04cee1170852703a6ad106aeaa76c7fe57c32b6c10e2f',
                                'ab5ee00b5cb4ef99352f6a84e59bcf2b8cf3ab7b20cb32e436a2ba9bb2726a92',
                                'c5df1ed489015ed41004c9daf5e19112bb81ae6e161aadde7d7ec734b4919261',
                                'af95445177d276fe617430cdc8090e4b426f16e2543f9b124f7e1c481ce2ac70',
                                '5115fce131359f79fbde9d23796f24b6e811e8d70a0a4d09d39f12b4fd38ee33',
                                '2a12ec43f86dd972a403fa50ca2c020f355ebb72bff0e32518cbbfa4da06ca4e',
                                '1a04c3721476e47fea7e746712b837e9635c5ddbb55e4fe36abe4b369cac4148']},
 'metabolism-02': {'irrelevant': ['53cc06fb4da7effcc38c16613ca29c5ab09f0c036f0999322225c7e38b3ae0dc',
                                  'e2a2c30301cc7b4411ba5e4bf997ef1476b36dcc8c301c8d1acdd64c075e382f',
                                  'b33f307b07ac99cb519145333a57696b19115d30c7f40f45c95b36a424b59fe7',
                                  '524560ed088701ca4c7dae56d38814e9bffc7e04883682ba901c9a4ffeae4b26',
                                  '01fe86c284138c3112ac5a2e8b74278e659e9b70649be11202380beb725646b6',
                                  '9a674682b65afb6ffc4fc08d33f26723e9778c4eafe7fb215abaf9f4ef339ee6',
                                  'f7271856334ce09e3ad0b56105b8be55b9e31aed5c24738c009ffeb2a80f8d14',
                                  '03b26cfda21cd3982757eb330bdc2adab7f6a8b0e96acf31d6e50b2cb02b7a91',
                                  '79b2d31e4432b10d9ae21b3d3f0d62ca796a2daece5209306b901bb35933242c',
                                  '366a2bfc9cae1efd0e6bb31348f8efe7dad74fd0562a163d6ebca3d7b6a2b391',
                                  '6d6f83eb0b2f2f895a193ae0166dfad45f66bcba501815abcfaf4d31ea51fe03',
                                  'cbb99c660f45815bc5b973b2dc1aaaf8a04257729811da68f82c76c9f29cd920',
                                  '70b8cf4e3a3ecb02ba78d7d8d2eb71fddf892b5cc7b47f4b51434a5c1405c069']},
 'metabolism-07': {'relevant': ['4e6c28933cae0a4b9b19271e5bfd9fe6f1415dc57c12749ed1a3a9c69a7aaf20',
                                '7bb6f041ce0470faf7ad8b75211babff51e4cab10c37b596bd8dfa1330c3dee1',
                                '29e3e94ff579927085338ac924e0d3ba442f4a4c08bc5159e53d39a7da01ae5b'],
                   'irrelevant': ['543a4e1f4dbad82de8f8f5725a966ab679137e386ebac47a9736d347d849aaf4',
                                  '3426cca1a3d3575c11231b5a7012806afe55a28a6b3547a74fe6d694f10fbfbd',
                                  '285838ed756415e02b4f8394c79640aa3f5294b2360ca3e08ebf0e16834983b7',
                                  '6ae1d5fc8fac168ffd371073fdce2b4dfbadef124d64becbbe601985467a9a80']},
 'metabolism-12': {'relevant': ['db9473435f973a7a5a9dce84aba5f2baca282b7824df62aa57812be4004215c1'],
                   'irrelevant': ['57996d7ca5ff69513a82dabd818b9d9dbfa79aa3388f351553c86957a0944ec1',
                                  '56b4bd4d55ee4124641d71f3108569f1b2b2b8b3302bec7aa0a9da02d41054bf',
                                  '49bce8738684b79a22b7979e4b16f555c7349ff89a16ca68de80c787f3595b92',
                                  '87a846ae8054d5be227dd34a0b109cb68eac708118b7d96441e9f863a1ffd5fd',
                                  '74caf19aca102e70e18d9e15ffce7fe3cd344b120ec4b5d1769bcff15aa6e283',
                                  '2a5e893660016c13e8bf453e659e1b48be779715e7968991222c277b9c6934e2',
                                  'b39e6978a894524d4bde354edaefcfc78017a98d3ea2ecd5a658cb4d3339309f']},
 'metabolism-17': {'irrelevant': ['5b65b787d2c8a94df51dd6c8c69c4f7ea0c497bf227f6511f09a82e323cd57cd',
                                  'd777762f6349173135ddd2b4c17c44507018bf0db9e388f98d89228ee14d07f7',
                                  '52027bb605b1646be8624e2c8c7109600b17de7bf90a2677801f6dd8c4e9317c',
                                  '29eb5d1f212f7a190b129aa6a4979907ea097990a45c40054e7a45ae1a654bcb',
                                  'cb7f15f2e1201a502c69847640cd6b3e8bf3bcd96556029c1be02dc8ec183afc',
                                  '83f62cfd07036bf13c03b058e67a59aeb713d56db66b6347f7e533e3b688553a',
                                  '37b7add3872dd7dcc2f606799ba821bb1a74f8a61f25ac46bdc3183d3338f2de',
                                  'ba6818ca7005bf412235611391b818a419f9025bf1360030585714dc909adcd5',
                                  '485c457f0418892d71f1d2a924dbd0372115904bafd8743bd4de3b59c121bb7d',
                                  'cc0f95815f6cf7fd8597ff6358847fd5ce3a8da8ee041f7bfe68b9eb5d2f951e',
                                  '9168e87a9174dd702f8eda8d6b40926acf7eb7236f2365128d7c5d19a4085e6b',
                                  'a1f954c9177e8b516382e084165ab59064353bb33abe67d37f9ff1f63b1bbc55',
                                  '746ae677cb9d1a3702ffca7b4fc4bf4ad35aad53ef809ccf33846ef79b19cd53',
                                  'c29cc5b4a07ec334b78aa0593a7fa1666cc2857f7798c5b5ffcf06c94ccba566',
                                  'a4d249cd5dea2c8558a6726453620e8452f71e436b519f672dbfb31696c30dd1',
                                  '7466d44f7c3bbcd72276b604b707606d4da0d82f9d08a2b044cc3cd4624cf55a',
                                  'c0b98020daf24a4e5045d4dc91b9460024ae457409b510b3be1a4980177f3ae6',
                                  '5f28a228471b070e7bbe10fc215e63f75b7ec84a7469ab4e45db195c3b747a50',
                                  'bf03b34ebfe0f6eea1833f38ab8fa30301a40eec577a680e8fcc9dd50c56c0b7',
                                  'f3896cbeee559ec5b7b40f71e5cf1a6adb58f22f823e55f73b9356cdb5ddc4ed']},
 'physiology-02': {'relevant': ['0690007d53bb593686af51d0dccc85ebecdbfcc47216e740a62affb6faee95ed'],
                   'irrelevant': ['beaeb4abc6d46d58998319c2dc8fc6eb5c8b19a7bc394b9bcf0226bdf8904955',
                                  '8c714caf31730648e0f40046c9f146f242617dd8e72755b0a7b44d8bcc0d140d',
                                  '893a0df3de4ed7d77eff45e89f94df115ffd9df881c1d42cfe1616c75a6bdc7e',
                                  '841ae51702b90d279eb2bdd7cd767ab5f5f98e49ff1c06f89c23c3375388d92a',
                                  '530abf093f713964bf30a5d34387c1b54e6da9b411377f8b319f5f9e904e09fe',
                                  '7bc912e33297cebb427d3302ed02654936cfc5651e3b851e2544fa502721da59']},
 'physiology-07': {'relevant': ['313d403d151fd31814023c9d302199b032dcddf008a758b420f33f42102562c3',
                                '51e16629073ea1c06803bafb6999006d06a2294dc68eae4164ba1aecac1fb4a0',
                                'd3c82d4677466089ed7d4d14435dba89781baf91c1ef30d75ed20a6c407d4a25',
                                'f001bd90613dd8e0d32693d5ddc5e430b0d2e1e01d09a8172836f1715afcae50'],
                   'irrelevant': ['0f87d3d0ca5c8d5573a1d81563b869dc47f8d373caa084b812b70af9ed37aa48',
                                  'bfbe3c0c077ee7ef99601c21ee4e38793c22e6a407c03d262f8896e72202a6f8',
                                  '68c9c6ec90794bc923d1c627ea6f544852ebbc60661aac2f8f533ef66e59c912',
                                  'f73eabb445577aa6d6beb865b85839275a28587cfc635e073ea1153f69973ced',
                                  '5cb132680e6d8f0e2c392d9bc2bd100ae946d996b68b40588292c0883c7bc3c3',
                                  '90481b72c8cb6e68743b933d692857b7c1f3cd8c386f8f63be4343523b751010',
                                  '721832924269bacf8297a07c554cacc81733ec426b354ee6a12c27fadf13cc07',
                                  'a48849c570cc9d5b0ccf3710b8bf4b5cb35a958a37f58519e405820706568f1b']},
 'physiology-12': {'irrelevant': ['1ab953444ed6777d2c17a73e66bcd549bdf3f036af5b25dac450da128c271f92',
                                  '62c68f97f11c072efd71b95edde3d61b9964a30575f5c33c43c8f2696c6846de',
                                  'f887eb1dffed20ecbcd3898775137a8822a11acf0e6ba79924ffc0f9ec6044ff',
                                  'a8455e6b294ea427cd9871b49390b7109aa91838ae6c67c5504b3dc45801b9bd',
                                  'a3e45b9be24c8e31a74a7648bec70bb0ef80cd3a4479c26d8977b724b73ccdd3',
                                  'a865c6fcdcf5ff77528127c4505d128a15782ba9daf183592fa93d7fb9de6e65',
                                  '2a4ee87eaddc16ada140b2f830978080ea4829b18a35980e9c402338cf6d8fcd',
                                  '65552547af221f62a86c3f6ff46e248e7c858f4d9ea101b634067572b02b8136',
                                  '9c6c6c9fdf38e9a702f63303fe2bdd4ccbf6768331627c8c58f2c31ec8fb1e95',
                                  '668e950fae18ae3bd6d4092d396fe23f6c2b09d512481dde2137e6c2006c3868',
                                  '27cafcedd760d689fc8abf3f7ab44537da479c0e7f8026a06c06281e8b653a96',
                                  '7bd97c80fcaa6769f9bd9f1009d2dc1be1654e29f7b5599c26d6ebf864f7a1ce',
                                  '504bf53cf01fe014ea7b968498a7a96e1746a4029274afc156bba2b4bf381a91',
                                  'a618495a56fe370a68ff720919146915da2739695d07cf4f9e8dbdcc7b191a28',
                                  'caec06ac4c99f4b83604e24774d4a737046b58ae36754a7e0f2a57d24066343e']},
 'physiology-17': {'relevant': ['c3427b27dc8fb7dc337b18fee47c0a44067e4e011ed6bf52082db26343b9f3a3',
                                '3963dc84d9d85190ac43d152557e1da7498f00d668c3b5ff628a2fb23b1bc6c1'],
                   'irrelevant': ['72fb68fb7152a6f1627aa9bed3e24af87fbb3f5221720daf1283a88f595243d3',
                                  '14c8d5a11708ce26ac9d0b050119070eab7aebb7463385676872c23c6e63ab81',
                                  'd20a7195bc7ac7517f950a6a80f977056acbb6464b159d2dd69068ce142e3623']},
 'ecology-02': {'irrelevant': ['58df1eb774b2774df6f044dbe0c869fdedd47f798000e2f68104998fdd711530',
                               '1ae7340a0ce28a1fb7a93f08edc1eec5825d847fdde2627b7916f164db86fc11',
                               '5ae9edf53098c132a461b5988fb679f20bb1521071d32325b2c3d2af9217c3ba',
                               '6595854f31ad2e19554fb149d28aa67f40ce19e7d4e9a8961972f5d429849af5',
                               'c38a5e1b0a6826112ad15f1751487a3543cde05bf224cf0ae753a44c825864c7',
                               'b1db530cf8f9d1eb0bd3f38094aa95db233cbda1ed18ea60816ce4dde65c8467',
                               'e42946d51f4450a1265d02a401627aef69884a960ac010f74b59c8420af07446',
                               '0b03257a95e9933ae5d9a226e1528873ee4d1ac1d65d73aa32856a03ccc33a08',
                               '36bc82b4665371134b97b5c5f26f41889598c5d288f9120813ff8c42ddb66e6c',
                               '10a23781e8c1444f7bb535c8c86e1d4805d0ac987bc8a44d3fce9c1b59352e9b',
                               'c1aea308825fa90780422046c897fd76a62e071753a9d2fad5e132404b6b066d',
                               'c1aee42e5cf210e395a808d0e3a079500db5f3604ea35150455dffb5f21d142c',
                               '94ea0b250faa4dcdd4f8f399bd9abdc13cac7371a20c38e99c01718f776acab6',
                               '9d5f6edc17867e29d960873c32c571ab55f0ae8643c39e3e2e3da113bf0fe9d6',
                               'c728d134ce5b43415475548a1e7e738ff1d6252f1f0613497d823353c71ab08e',
                               '9a49e77e53a41a90dd5a3ff31d67faac5a546be3f3b7443df4141243924d40f6']},
 'ecology-07': {'relevant': ['02c142556977d5b833511bd175a233764d5b68e538005aac664c5c376a6bd07d',
                             '57531d3584a9dc44ce4b7bad05d3e9d82bc86b67e0353f1047e9fb7bc93a14dd',
                             'f3896cbeee559ec5b7b40f71e5cf1a6adb58f22f823e55f73b9356cdb5ddc4ed',
                             '75a471a1296814c0ab3c1911deba92cc3149b1711757647d17889585ec074a49',
                             '37b7add3872dd7dcc2f606799ba821bb1a74f8a61f25ac46bdc3183d3338f2de'],
                'irrelevant': ['4855741e8b9fca6ced9b51147acc3767bd0dd9dd78f38062a8a70447e4ad3c2d',
                               '08135ef7efafd8c1e74fc2f2b582f6611890879a14926a0fbfe3f4ca71bca736',
                               '168ae506cb84bec91e066aaa7217d47b79f2b247594d3ec34002b5bd6812208a',
                               '34cbb039b8a316a4d880aeecfcd2f63de08b37e3d331f556db702f7026d76cc7']},
 'ecology-12': {'relevant': ['9686603273e1c699bb61719f62ba3384f518d02958ae870de4655635991883a0',
                             'a05da2b0e7899eea8be629dde292dcc5d9ccf36c07aa56a301e8f43a060b17b2',
                             'b6ec02df6b183680ba53cd43f652ac89eb88d51977133fa735ff2ccc04b7bf3e',
                             'a5cf726c5dbb4400207b20b80d4dcbe6db6cfc08336149080c2da9010ea3055a',
                             '44e7a3dcf0acafbcb4e98f909b373e3a3ea4abcb41e7e3d3debe599922301c94',
                             'b6d2a5cc76901bf4ef4b210dde2757958e686016cf33cb4207d11644395bc7a6'],
                'irrelevant': ['494b655236de92249e45acc2a79e01f9566930b64a5895dd9fedbe0521943b9d',
                               'c960bdfbb42f00561f3671ab7d02afe3bed9d1f56ead13709a8f4894b2ed79b4']},
 'ecology-17': {'relevant': ['3b4768490cc1900ba4a362f89a846b9c5cb997fccca50b27f20df4d8959cec83',
                             'b60b4db95c4a2450fbe5fc368411c96e850b6019eef5559a61fcd193605d19dc'],
                'irrelevant': ['f17693a286bddf555ff948ec46f77d864a8a059dcc224d0ec1df7d6a1128ff3e',
                               '9d6b2bfd50e8fc6f9fc34540ac336455ebd293d8a8c5d9eb38a0d0806eb2385e',
                               '8e4e2ed152b14136e7716d37495969af22da0f2cf25146097bb84e1986c8a407',
                               '489a2d4799d666e3204e203f386400dad90b2f2004e1fe13a06af32de1202b8a',
                               '57996d7ca5ff69513a82dabd818b9d9dbfa79aa3388f351553c86957a0944ec1']},
 'probe-14': {'irrelevant': ['56bc44de4c2f15e58e3e097a61cadb8e054c7eb670a5b6511ffa713ade389ee4',
                             'dfcaa3e43d1694b21151bbc6e05d9035dd7ac9cd3b78bf4eb0d04be007ac0f53',
                             'cd13b6e86200561ea86392c7b09e0bf115d6efd0278cdeabb94946c72cf194e9']},
 'probe-18': {'irrelevant': ['7ac9642551cbbe0359452eb28eb52bf324e172978cccab655470e6ad809ede90',
                             '78da792c2c98862a853d8d3239adf0a259891c98e341fda4307d5ccc11253f80']}}

# Reasons per question / label group, in Turkish.
REASONS = {'cell-02': {'relevant': 'Peptit bağı katalizi, rRNA/tRNA işlevleri ve serbest/bağlı ribozomların protein '
                         'sentezi.',
             'irrelevant': 'Peptit kimyası/genom analizi, cevap anahtarı olmayan seçenekler veya yalnız '
                           'organel sınıflandırması.'},
 'cell-07': {'relevant': 'Fagolizozomda patojen yıkımı ve lizozomal enzimlerin engellenmesi.',
             'irrelevant': 'Sınav seçenekleri; doğrulanmış işlev açıklaması yok.'},
 'cell-12': {'relevant': 'Mitokondri zarında aerobik solunum enzimleri; aerobik ATP üretimi.',
             'irrelevant': 'Bitki anatomisi, azot fiksasyonu, endosimbiyoz/evrim/organellerin yapısı, sınav '
                           'soruları; bitki mitokondrisinin enerji işlevini açıklamıyor.'},
 'cell-17': {'relevant': '',
             'irrelevant': 'Sınav/mitoz/meiyoz, kontrol mekanizması veya faz süreleri; G1 ve S evrelerindeki '
                           'temel olayları doğrudan açıklamıyor.'},
 'genetics-02': {'relevant': 'GC ve AT baz çiftlerinin varlığı mutasyon açıklamasında açık.',
                 'irrelevant': 'Baz sınıfları, nükleotit yapısı, indeks, yanlış eşleşme, replikasyon '
                               'başlangıcı veya onaysız test seçenekleri; iki eşleşme kuralını açıklamıyor.'},
 'genetics-07': {'relevant': '',
                 'irrelevant': 'Evrim, genel kodon/metabolizma ve indeks/sınav; çoklu kodonun aynı amino '
                               'aside karşılık gelmesi açıklanmıyor.'},
 'genetics-12': {'relevant': 'Çift kalıtsal faktörlerin gametogenezde ayrılması açıkça belirtiliyor.',
                 'irrelevant': 'Olasılık/genetik tarihi, rekombinasyon, bağımsız dağılım veya genel kalıtım: '
                               'ayrılma iddiasına doğrudan destek yok.'},
 'genetics-17': {'relevant': 'UV/stres/besin koşulları ve çevresel sinyallerin epigenetik düzenleme ile gen '
                             'ifadesini etkilemesi.',
                 'irrelevant': 'Genetik çeşitlilik/doğal seçilim, genel ifade düzenlenmesi ya da hücresel '
                               'mekanizmalar; çevresel koşulla ifade arasındaki ilişkiyi doğrudan kurmuyor.'},
 'metabolism-02': {'relevant': '',
                   'irrelevant': 'Sınav seçenekleri, kofaktörler, allosterik inhibisyon, genel enerji '
                                 'tanımları veya diğer sinyal yolları; aktivasyon enerjisi azalması doğrudan '
                                 'açıklanmıyor.'},
 'metabolism-07': {'relevant': 'NADH/FADH2 ve ATP/GTP üretimi, karbonhidratlardan enerji çıkarımı ve CO2 '
                               'oluşumu.',
                   'irrelevant': 'Elektron taşıma zinciri, eşanlamlı tanım veya diğer metabolitlerin ara '
                                 'yollara bağlanması; döngünün temel işlevlerine doğrudan destek yok.'},
 'metabolism-12': {'relevant': 'Alkol fermantasyonunun CO2 üretimi ve fermantasyonun NAD+ yenilenmesine '
                               'katkısı.',
                   'irrelevant': 'Sınav, fermantasyon besiyeri/başka fermantasyon türleri veya protein '
                                 'denatürasyonu; karşılaştırmaya doğrudan destek yok.'},
 'metabolism-17': {'relevant': '',
                   'irrelevant': 'C4, demet kını, PEP karboksilaz, fotorespirasyon veya CO2 yoğunlaştırma '
                                 'mekanizması yok; CAM/Calvin/genel fotosentez gibi farklı bağlamlar.'},
 'physiology-02': {'relevant': 'Hemoglobinin oksijen bağlaması CO ile rekabet örneğinde açık.',
                   'irrelevant': 'Hemoglobin yapısı, kan grupları, CO2/H+ taşınması ve test seçenekleri; '
                                 'oksijen taşıma mekanizmasını açıklamıyor.'},
 'physiology-07': {'relevant': 'Glukagonun kan glikozunu yükseltmesi, yükselen glikozun insülini uyarması ve '
                               'insülin yokluğunda glikozun düşmemesi.',
                   'irrelevant': 'Başka hormonlar, yalnız salgı hücreleri, klinik izlem, adrenalin ya da '
                                 'cevaplanmamış seçenekler.'},
 'physiology-12': {'relevant': '',
                   'irrelevant': 'Besin sindirimi, bağırsak mikroflorası, goblet hücreleri veya enfeksiyon; '
                                 'villus/mikrovillus yüzey-emilim ilişkisi açıklanmıyor.'},
 'physiology-17': {'relevant': 'Floemin şeker ve diğer çözünenler ile ksilemin su taşıması.',
                   'irrelevant': 'İkincil büyüme ve tohumlu bitkilerin sınıflandırılması.'},
 'ecology-02': {'relevant': '',
                'irrelevant': 'Habitat kaybı/örnek habitat, popülasyon, tür çeşitliliği/nüfus ya da niş '
                              'sözcüğünün geçmesi; iki kavramın farkı açıklanmıyor.'},
 'ecology-07': {'relevant': 'Ototrof-heterotrof karbon alışverişi, CO2 fiksasyonu ve karbonun şekere '
                            'dönüşmesi.',
                'irrelevant': 'Su döngüsü, oksijen salımı/genel fotosentez ya da karbon döngüsü şekli '
                              'başlığının ardından azot döngüsü.'},
 'ecology-12': {'relevant': 'Üstel artış, kaynak kısıtı ve taşıma kapasitesi etrafında lojistik büyüme '
                            'örnekleri.',
                'irrelevant': 'İnsan nüfusunun tarihsel/gelecekteki artışı; model mekanizmasını açıkça tarif '
                              'etmiyor.'},
 'ecology-17': {'relevant': 'Besin girdisi, mikrobiyal büyüme, çözünmüş oksijen azalması ve BOD ilişkisi.',
                'irrelevant': 'Azot döngüsü, farklı konu ya da cevaplanmamış test soruları; nedensel '
                              'mekanizma doğrulanmıyor.'},
 'probe-14': {'relevant': '',
              'irrelevant': 'Genel gen regülasyonu/blotlama veya indeks; denizel mikroplastik etkisine '
                            'yönelik deney yok.'},
 'probe-18': {'relevant': '',
              'irrelevant': 'Bakteri bölünmesi ve hücre çekirdeği deneyleri; tek hücre ATAC-seq veya doublet '
                            'tespiti yok.'}}

# OR between query sets; all regexes in one set must match a passage. An empty
# match is not evidence of absence; exact corpus scope and terms are recorded.
SEARCH = {
    "cell-02": [(r"ribosom", r"protein synthes|peptide bond|translation")],
    "cell-07": [(r"lysosom", r"digest|hydroly|degrad|break down|enzym")],
    "cell-12": [(r"mitochondr", r"plant|photosynth", r"respir|ATP|energy"), (r"plant cell", r"mitochondr")],
    "cell-17": [(r"\bG1\b|first gap", r"\bS phase\b|synthesis phase", r"replicat|growth"), (r"\bS phase\b", r"DNA|chromosom")],
    "genetics-02": [(r"adenine|\bA\b", r"thymine|\bT\b", r"base pair"), (r"guanine", r"cytosine", r"pair")],
    "genetics-07": [(r"degenerac|redundan", r"codon"), (r"more than one|multiple|several", r"codon", r"amino acid")],
    "genetics-12": [(r"segregat", r"allele|gamete"), (r"allele", r"gamete", r"separat")],
    "genetics-17": [(r"environment|stress|temperature|nutrition|UV|diet", r"gene expression|epigenetic|transcription")],
    "metabolism-02": [(r"enzym", r"activation energy|energy barrier|transition state")],
    "metabolism-07": [(r"citric acid cycle|Krebs cycle|TCA cycle", r"NADH|FADH|ATP|carbon dioxide|CO2")],
    "metabolism-12": [(r"ferment", r"lactic acid|lactate", r"ethanol|alcohol"), (r"ferment", r"NAD\+|regenerat")],
    "metabolism-17": [(r"\bC\s*4\b|C₄|four.carbon|4.carbon|PEP carboxyl|bundle.sheath|Hatch.Slack", r"photosynth|photorespir|RuBisCO|carbon"), (r"photorespir",)],
    "physiology-02": [(r"hemoglobin", r"oxygen|O2", r"bind|transport|affinity")],
    "physiology-07": [(r"insulin", r"glucagon", r"glucose|glycogen"), (r"glucagon",r"glucose",r"raise|increase")],
    "physiology-12": [(r"\bvilli\b|villus|microvilli|microvillus", r"absor|surface area")],
    "physiology-17": [(r"xylem",r"phloem",r"water|mineral|sugar|photosynthate")],
    "ecology-02": [(r"ecological niche|\bniches?\b",r"habitat|role|resource|environment"), (r"ecological niche",)],
    "ecology-07": [(r"photosynth",r"respiration",r"carbon dioxide|CO2|carbon cycle"), (r"carbon fixation",r"photosynth")],
    "ecology-12": [(r"exponential",r"logistic|carrying capacity"), (r"logistic",r"carrying capacity")],
    "ecology-17": [(r"eutroph|dead zone|algal bloom",r"oxygen|hypoxi"), (r"nutrient",r"decompos",r"oxygen")],
    "probe-02": [(r"GULDIA\s*[- ]?XQ\s*[- ]?02",)],
    "probe-06": [(r"GULDIA\s*[- ]?XQ\s*[- ]?06",)],
    "probe-10": [(r"GULDIA\s*[- ]?XQ\s*[- ]?10",)],
    "probe-14": [(r"microplastic|nanoplastic",r"transcriptom|RNA.sequenc|gene expression"),(r"microplastic|nanoplastic",)],
    "probe-18": [(r"ATAC[\s-]*seq|assay for transposase.accessible chromatin",r"doublet|single.cell"),(r"ATAC[\s-]*seq",)],
}

def pool_map(pool):
    return {r["question_id"]: {c["id"] for c in r["candidates"]} for r in pool["records"]}

def apply(state, pool):
    v.need(state.get("binding") == EXPECTED, "State belongs to a different dataset")
    by_q = pool_map(pool)
    v.need(set(state["reviews"]) == set(by_q), "Expected complete dev question state")
    out = copy.deepcopy(state)
    changes = collections.Counter()
    audit = []
    for q, groups in DECISIONS.items():
        record = out["reviews"][q]
        labels = record["labels"]
        v.need(by_q[q] <= labels.keys(), "State lacks pooled candidates: " + q)
        for lab, ids in groups.items():
            v.need(set(ids) <= by_q[q], "Decision ID outside expected candidate pool")
            for cid in ids:
                before = labels[cid]
                if record.get("approved") or record.get("search_checked") or before != "uncertain":
                    changes["preserved"] += 1
                    continue
                labels[cid] = lab
                audit.append({"question_id":q,"chunk_id":cid,"before":before,"after":lab,
                              "group_rationale":REASONS[q][lab]})
                changes[lab] += 1
    counts = collections.Counter(label for q, r in out["reviews"].items()
                                 for cid, label in r["labels"].items() if cid in by_q[q])
    out["provenance"] = {**out.get("provenance",{}),
        "kind":"AI_assisted_preliminary_triage_not_gold",
        "review_version":3,"human_review_required":True,"strategy_blind":True,
        "method":"Question-specific, full-text cue scan and source excerpts, with targeted full-passage checks; only clearer provisional decisions changed.",
        "changes":dict(changes),"counts":dict(counts),
        "outside_pool_search_completed_by_ai":False,
        "unresolved_note":"Ambiguous passages retained; no assertion of exhaustive corpus support or absence.",
        "ai_changes_v3":audit,
    }
    # No creation/modification of expert approval or outside-pool attestation.
    for q, record in state["reviews"].items():
        for field in ("reviewer","answerable","expected_claims","key_terms","search_note","search_checked","approved"):
            v.need(out["reviews"][q].get(field)==record.get(field),"Review attestation changed")
    return out

def extra_search(pool, docs):
    by_q=pool_map(pool)
    v.need(set(by_q)==set(SEARCH), "Search plans do not cover development split")
    rows=[]
    for q, groups in SEARCH.items():
        queries=[tuple(re.compile(x,re.I) for x in grp) for grp in groups]
        ranked=[]
        totals=[0]*len(groups)
        outside=[0]*len(groups)
        for cid,c in docs.items():
            t=" ".join(c["text"].split())
            hits=[i for i,g in enumerate(queries) if all(p.search(t) for p in g)]
            for i in hits:
                totals[i]+=1
                if cid not in by_q[q]: outside[i]+=1
            if hits and cid not in by_q[q]:
                ranked.append((max(len(groups[i]) for i in hits),len(hits),c,hits))
        ranked.sort(key=lambda x:(-x[0],-x[1],x[2]["source"],x[2]["page"],x[2]["char_start"]))
        # Retain source/page variety; overlapping chunks on one page should not fill the export.
        selected=[];pages=set()
        for _,_,c,hits in ranked:
            page=(c["source"],c["page"])
            if page in pages:continue
            pages.add(page);selected.append({**c,"matched_query_indices":hits})
            if len(selected)==12:break
        rows.append({"question_id":q,"regex_query_groups":groups,"query_totals":totals,
                     "outside_pool_query_totals":outside,"outside_pool_unique_matches":len(ranked),
                     "exported":len(selected),"candidates":selected})
    return {"kind":"outside_pool_lexical_candidates_not_gold","evidence_verified":False,
            "full_corpus_coverage":False,"active_chunks_searched":len(docs),
            "binding":EXPECTED,"records":rows,
            "limitation":"Bounded lexical candidate report, not an exhaustive semantic search or proof of unanswerability."}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--draft",type=Path,default=v.OUTPUT/"dev_questions_v2.jsonl")
    p.add_argument("--pool",type=Path,default=v.OUTPUT/"dev_candidates_v2.json")
    p.add_argument("--state",type=Path)
    p.add_argument("--output",type=Path,default=v.OUTPUT/"dev_review_working_v3.json")
    p.add_argument("--find-extra",action="store_true",help="Also search active pilot corpus; no approval implied")
    p.add_argument("--only-search",action="store_true",help="Skip draft creation and only search active corpus")
    p.add_argument("--search-output",type=Path,default=v.OUTPUT/"dev_extra_search_v3.json")
    args=p.parse_args()
    v.need({"draft_sha256":v.sha(args.draft),"pool_sha256":v.sha(args.pool)}==EXPECTED,"Exact dev dataset hash mismatch")
    pool=v.load(args.pool)
    v.need(pool["kind"]=="candidate_pool_not_gold" and len(pool_map(pool))==25,"Unexpected development pool")
    if not args.only_search:
        source=args.state or v.OUTPUT/"dev_review_working_v2.json"
        if args.state is None and not source.exists(): source=v.OUTPUT/"dev_review_prelabels_v2.json"
        result=apply(v.load(source),pool)
        v.write(args.output,result)
        print("PROVISIONAL COUNTS",result["provenance"]["counts"])
        print("CHANGES",result["provenance"]["changes"])
    if args.find_extra or args.only_search:
        from paper_review_server import load_active
        v.need(v.sha(v.PILOT/"chunk_ids.json")==pool["pilot_ids_sha256"],"Active pilot ID snapshot changed")
        v.need(v.sha(v.DATA/"source_permissions_v1.json")==pool["corpus_manifest_sha256"],"Source permissions snapshot changed")
        docs=load_active()
        for rec in pool["records"]:
            for candidate in rec["candidates"]:
                v.need(docs.get(candidate["id"])==candidate,"Active corpus candidate content changed")
        result=extra_search(pool,docs)
        v.write(args.search_output,result)
        for r in result["records"]:
            print(r["question_id"],"OUTSIDE POOL",r["outside_pool_unique_matches"],"EXPORTED",r["exported"])
    print("NOT GOLD — expert review / corpus evidence verification not completed")

if __name__=="__main__":
    main()
