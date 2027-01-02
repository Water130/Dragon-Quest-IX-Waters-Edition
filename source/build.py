"""Rebuild Water’s Edition (EU) from the public 126 base and a local clean dump.

Usage: python build.py clean.nds DQIX-Waters-Edition-v0.11.0.xdelta local.xdelta
"""
import argparse
import copy
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zlib

if not __debug__:
    raise SystemExit("Run Python without -O. The source checks require assertions.")

import abilities
import ability_icons
import adventure_log
import alchemy_page
import armour_icons
import consoles
import descriptions
import item_icons
import looks
import mod
import battle_squares
import battle_texts
import euro152
import german_pictures
import guest_save
import instant_kill
import wipe153
import ailment154
import boomerang_throws
import boss_brain
import boss_endgame
import boss_targets
import cards_away
import difficulties
import divination
import dual_others
import enemy_targets
import first_bosses
import fists_and_staves
import fource_for_all
import followers
import friends
import inn_guests
import inn_models
import inn_rooms
import item_sparkles
import journal151
import level_ups
import menu_room
import menu_windows
import modifiers
import more_enemies
import multiplayer
import name_bar
import new_game
import off_hand
import one_hit
import opening_clouds
import page_texts
import party_checks
import party_tactics
import patty
import quest_bubbles
import quest_markers
import rebalance
import recruit_colours
import reputation_badges
import reputation_box
import reputation_discount
import reputation_score
import reputation_shop
import second_ally
import sell_list
import scene_guests
import shop_members
import shop_texts
import skill_title
import slime_merge163
import sparkle_depth
import spell_icons
import spell_names
import thief
import together
import traits_page
import tree_icons
import two_weapons
import type_icons
import vocation_quests
import vocation_rules
import weapon_icons
import customize
import damage_colours
import whips_and_claws

CLEAN = "f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f"
# The only parts that differ in the North American version (YDQE, revision 0):
# header, program with overlays, overlay FAT entries and banner. The patch never
# reads them, so the same .xdelta works on both EU (YDQP) and US (YDQE) games.
REGIONAL = ((0, 4096), (16384, 1975296), (2234368, 2234880), (2294784, 2296832))
PATCH = "6b6adb9f2b1914de9d6cec3cf65d5b624ac51c7351d9ce0bdec5292a21999419"
BUILD126 = "d7ccac857cbeb855d753bcc43b477be92171c04eed76af8616ee99952d674cee"
BUILD127 = "64ff362eb3e2f9b0430d0a72d7f083572e433203005850b5629ca66f7544ae29"
BUILD128 = "06b237e017dba47bbc1c891cf1a0df05cf8ebb19ce39f169c88b006386d8d731"
BUILD129 = "cb46efdd8df4cc66e914101937a70bed1a8068fec10de6bfd9642895b7d46d66"
BUILD130 = "4c6ae71994d844f5f674622a4f68671bb2905d2cfa4b7b8e4e44d4fd76500e01"
BUILD137 = "cddd61d56c72d564e7fb1a05880fdfee7f317f4ca218395135cd204856e680a9"
BUILD138 = "bca7cbbc6c57b00c183d1996bc16358bd98573852134d6bbe5b5452ead939582"
BUILD139 = "2971bdf42a221727394b49ce3c4904458f2058972ecb3ef1a0a105ee6a0cde39"
BUILD140 = "60accdc95cf011b7d766089298114bcb4480f4051b17dd89d1f01c65c50357ee"
BUILD141 = "a164ed40c934695d665cf2a3958d74799e6852ce033caf4b3c1e12769b6fee59"
BUILD142 = "320f7a8f30922f50d12728168b9dc8b22ce88f7ae3ba39ec2fd0705d2ef1f542"
BUILD143 = "3acae209dc959ff91bccb966b247062fe7c46b657774ea37cc4d106b5d37649b"
BUILD144 = "ba6d2f185f64f5a8541a9f18f06b2c363b61c3518bdf1747876d9f8da2dc586f"
BUILD145 = "57d08ca8fb4bcf44e50cbe42c454b65552391e3b0a5ab5712699d00dd120291d"
BUILD146 = "ac8795dfd103c9033929b1a0a382c194c351fda17fc7795c6235ac88ab92a1c1"
BUILD147 = "7850008df8a752193c91334709583d1ad2047cdab5eeffb0e136649d35185306"
BUILD148 = "9fd5c0d500ccec8fdc5736339ebb820f3ee13c53bf854ea8d335658fdf79d080"
BUILD149 = "e21decd9622a620f73cabe2cc1d1b5c7f44698a66b96641f5092bcf6e3d4f1ba"
BUILD150 = "ea0e01c2a3d385b1d16e4027b190824a9f90407c8ac4a8ac58b7a842403d7630"
BUILD151 = "0077b96c130d0ddf01635232cf3f4750444de86bda8441461646320ced6f682f"
BUILD152 = {'en': 'cd0af08f0f9639f537a71de885a43040074e95201467dbf3ed22e3f196162abb', 'fr': 'cd0af08f0f9639f537a71de885a43040074e95201467dbf3ed22e3f196162abb', 'de': '7a67eb17f4ed6c94d9e6b1de5c058e635a0cc552aee6f28cdbb25c0e7abb6125', 'it': '8f3f6cfc0c0c204437629956c30d0d78f78744d553d7b39a5ae0f20a3a0abaf4', 'es': '32eed2f115e7c024da6726953df64173592f45b31ea0d5500224d96d5bc7b03c'}
BUILD153 = {'en': '512d71895b78565787fcf7ca712ab0f587222916f2811a3749773827e699566d', 'fr': '512d71895b78565787fcf7ca712ab0f587222916f2811a3749773827e699566d', 'de': '73d9309e0b084cec9489f271c693eabde70a043f21b9888c9d2a1c065a10fb39', 'it': '748c90b389fa876b34c6571ecf0bb2356cf66ace540fdd319e032e13798e30c1', 'es': 'e6b74e1415e81ee7bae800006046a8cfa1fb94f714ba021c535400fcd05ea93b'}
BUILD154 = {'en': '97a93fa436aa34716abcd6c192f39dcef8ad90b11d23fcea3e90ab6ca8fbe9a9', 'fr': '97a93fa436aa34716abcd6c192f39dcef8ad90b11d23fcea3e90ab6ca8fbe9a9', 'de': '0cbc6e7e64a3fe67eadce84784fe52e71e1366a73edf0e878905b347cf281eb8', 'it': 'ac09fa8c405105aaf45d2e224e4ad80917de739d0f714ca262c103aefef67f81', 'es': 'ad6cff53be1d3f01fa5d9c08580dadf837632cc152a5ade01bc889078ded0ee3'}
BUILD155 = {'en': '4be2954a0be8f66b142f93570bc155f73a05af33f885b6d099c32d99b9e663eb', 'fr': '4be2954a0be8f66b142f93570bc155f73a05af33f885b6d099c32d99b9e663eb', 'de': '833d4ec008fccb6555d1b616902543430c916481b2d5edd3808eaf2b2eb808b0', 'it': 'e5f53ba9d416bf0ed0ed1597747dff844da3e9c4b22891c36150d800d2f7c376', 'es': 'd112b864ee1e96390fad8b084018c7d44f66543f7e28db1eaba99bd18bc6e5ac'}
BUILD156 = {'en': '2180d97c0f3fdec5b9b483317625eea48167d1b6053c153bf38ae6bf1cf2b591', 'fr': '2180d97c0f3fdec5b9b483317625eea48167d1b6053c153bf38ae6bf1cf2b591', 'de': 'd59e442316fb61bcbd8e0b317ca82a73021b3a2c1b046faf8cb11fc081e3541c', 'it': 'cc2c061ae25759e81bc73b5ad701bdf9e73ea10328e35a427008a998d9c6615d', 'es': 'a1eef251ff6b83b459b57a2b2c325a1ee943046e379fe435295fde8f8a615715'}
BUILD157 = {'en': '7d1e68133dc7a55f0bab12caaee4dbb4a44c7cae1721443fb11a5ba8d145a3e5', 'fr': '7d1e68133dc7a55f0bab12caaee4dbb4a44c7cae1721443fb11a5ba8d145a3e5', 'de': '41db83126cb865bafb990060f689b8c2e226af61a14b4aee24075a97af0c3a19', 'it': '35eb3dc7e3031e7bdb07d38e848059c5278e71375cfbb34ac034e4977f4c16cb', 'es': '6c60f8bacf555b83753910cc73c2cd04be8295df296eca087f06775b943d5f64'}
BUILD158 = {'en': '15869ff06f8de2f5cc9ff39794907a021971a6b241ebedc6129632f4aa3bfd4a', 'fr': '15869ff06f8de2f5cc9ff39794907a021971a6b241ebedc6129632f4aa3bfd4a', 'de': 'de4fcd7d583f753cc6a8c979c4570f4c88e10912c1db46dffb59ecde75c644c2', 'it': '8cae7ca43b83325035994fb546ecde73f7531b0af1f9b42330ddf76dee5b2418', 'es': '7868360f0d80d79ef80ef10fb1dd1f33d84e2d3b14840b7baf926c7e41cb82a8'}
BUILD159 = {'en': '45fbc8d3a130be2b6e870ca278a206e9ee5ccd5307babb081a3175b1487beb85', 'fr': '45fbc8d3a130be2b6e870ca278a206e9ee5ccd5307babb081a3175b1487beb85', 'de': '2b0cc0fa07b54fe5704ce19c4885d9331bf5793d060533430617c059f2485c9d', 'it': 'a3cea932b51f55854c727d94f7e6b030c7039635f393e78759c738bd992c0736', 'es': 'e013bdae12c5f991e66fbdffa38fde395af7fba1adfd7e071baec4204f99e9d9'}
BUILD160 = {'en': '7c52eca52bc1922316a69c9e28de6b436ba4f3e232ff3f2a9ea275f688783bb2', 'fr': '7c52eca52bc1922316a69c9e28de6b436ba4f3e232ff3f2a9ea275f688783bb2', 'de': '9e5660b33fe37d4c38d3595b62846297f8c543bfed0c910c109d46cbb7a95c8d', 'it': '9c2dcd7421499853b689dd652794150df57b107ae5af37b4274cc7010e361bc6', 'es': 'aa2c720cf65f0e1a42af3a6c5e813b8912c2b94c1fb524f786f26475d2ad9df2'}
BUILD161 = {'en': '9a96a89a92a27456a71e28af9ce0b31c1c6057021644a3e4f295887a47b24377', 'fr': '9a96a89a92a27456a71e28af9ce0b31c1c6057021644a3e4f295887a47b24377', 'de': '15fd37f780b7b8f8254cc4c41a2aba2fef272c0865b55dae85fe0ee8557ed763', 'it': '2f83fb8f99c9578823d4604bd750f3f0360fb624bbdf234f5c60551c504aff29', 'es': 'bfa7778fdd1b62d8c51766fe7bd7687fabb00c4eedfebea099bec44cb8e9c1d4'}
BUILD162 = {'en': '164ab405f13ab1128d235df4050fe5350b4e187925e9e0708f964889c784493b', 'fr': '164ab405f13ab1128d235df4050fe5350b4e187925e9e0708f964889c784493b', 'de': '8eb9eb551eb3cb2ddc437c4ef0af40b4e29ee9f64783c608e7cbdcd73e4a9c5c', 'it': '88a195311a5b7200f45e9e35308be2ba6f1559a21abea9af2b030260863a8788', 'es': 'c13b72be31ddbda77ca9536dafd719429ae9e2f1c06ca02eaab89fba860873e3'}
BUILD163 = {'en': '5baa9c3099fbb863abae93bd234f5d83aba27fd0d5b7f469c58f1a1a130a4d5b', 'fr': '5baa9c3099fbb863abae93bd234f5d83aba27fd0d5b7f469c58f1a1a130a4d5b', 'de': '9e879670fadce515bfa040a0a15be164ad0f40081d2d0c00fb1ceea37b95e387', 'it': '8991459925973d8adafc3c7ba26f5253ac2addcf7cf2229e546038d190d6ca41', 'es': '5247acc78469b18cb6d6c36c86f4035b02b211897f4f9dae9957c0bad566fcc3'}
BUILD164 = {'en': 'fbfcc43fe807875873f7ef5104538f7d6250be24b37373d577c6b0724a78dc2d', 'fr': 'fbfcc43fe807875873f7ef5104538f7d6250be24b37373d577c6b0724a78dc2d', 'de': 'da8a1bfd83a57556aa7289116c24dff8c04f87f1d8ae6f28b324ca160247d232', 'it': '22a9a4c3163c1d77f09e713219820fa6b7d13a14d17ead13484a9ec5f46da53c', 'es': '3b675e2aa0987f1640b631bcba2d61c4aebc32cb1fec31d630c4f7d1c6f63ae3'}
BUILD165 = {'en': '4cf5f8048bde1edfb7ebf3184173d500260d4cde6d05e2a78ad8dab7d70cb7ad', 'fr': '4cf5f8048bde1edfb7ebf3184173d500260d4cde6d05e2a78ad8dab7d70cb7ad', 'de': 'bc1cb75a9f3d0879bf4a04be4353243ced96d06c9f8f426140ac49a0264ee9c1', 'it': '031a9375066c53688e9bdb07bfa23b82cc99545cc94bbfe120269e7868c3dccc', 'es': '5e9fc380fdaddf645c7a6ff90ff73addb6b16fcba11c01b9317c52e53f1c5905'}
BUILD166 = {'en': '5b54fa88c864ccac86203806ac80fd99b9fad3164dc4ef7ac4a9f1cb66001b94', 'fr': '5b54fa88c864ccac86203806ac80fd99b9fad3164dc4ef7ac4a9f1cb66001b94', 'de': 'dddfc63eb79206ceccae0d8ccda09eaf085193ba788ad2f372a31fbde3aa7199', 'it': '08984840ddac0102e4311bb8687e6dc54dc5d12ed842549d5ce33f9f5f44997c', 'es': 'd2018dfe05990d1666c4d380960d1eae2c9ba24b39c383ece8c8e2fdf5a34aa0'}
BUILD167 = {'en': '9d00b156ba60f31b1ea62b0f6e5499c3cad2d931f77dcd2c27582798233e71d7', 'fr': '9d00b156ba60f31b1ea62b0f6e5499c3cad2d931f77dcd2c27582798233e71d7', 'de': 'd1ef44d5cf7e3be962ad6816b84dbcc77616a9e6e0615ea3f21178b7f13cb9d5', 'it': 'c690a5b84dc1ad67173c072d32dd24fc708e702ace62990a5cd3bf7118058f61', 'es': 'ca3c9d76fd7873b2a8e4f96d6c070e48c6d19c50fc974b5526ca7feb27cf970f'}
BUILD168 = {'en': '3cd1d9dcb2bfe94e044f0c337e9943089a5489e85f9bae611bf51c19312c92c0', 'fr': '3cd1d9dcb2bfe94e044f0c337e9943089a5489e85f9bae611bf51c19312c92c0', 'de': '058384c32aa9ed5884167941ca270bd897c300d6e8bb4f2f91ab1df02a8b4222', 'it': 'ae65e7802e4b9e1d057038bd5860a9b0e075821702ee7d6cbb3ee0798d84fa17', 'es': '427009fa27111f1db53c4a7543ab2a2e0c4d623c3467eb4ce2a7a41138b3e524'}
BUILD169 = {'en': 'fb9c7267019838400bf7c56dbf21e5c1ce1c6cb04aa55456c94477aa9fbb8c8e', 'fr': 'fb9c7267019838400bf7c56dbf21e5c1ce1c6cb04aa55456c94477aa9fbb8c8e', 'de': 'c6dc23a56a2a96125744088aaa4ce3c65ab85ebf6d3a8c286ad27f76e33a303f', 'it': '98da06eded9cfe69cd8e68768e9cea08b1982fc04ba7ceebde63e2f8d130b013', 'es': 'b7c93dd35c3f6595eddd29cabaf935661c044b6ea8b3688f2ebeef06ad8b21eb'}
BUILD170 = {'en': 'fec4bcf2a9d24304a747cd14a87dc986f4504945369098cc405173ce4f7417f1', 'fr': 'fec4bcf2a9d24304a747cd14a87dc986f4504945369098cc405173ce4f7417f1', 'de': '9c0db9690b9ab370a599b9205b761891e694e7d965e85e564ca114676407acdc', 'it': '6af25406cc224010fce52c6085ad9141035de6be16bb53ff6ff1b4e3a2fe4da0', 'es': '8ad627f0e440a359266b71186a5e5f122ea4fb50069c5c44a8dfc8b0f86306fc'}
BUILD171 = {'en': '8daed9ca46a7ebefb02009bb25c7671d4b8712e3f551b2044f0c4d43599be491', 'fr': '8daed9ca46a7ebefb02009bb25c7671d4b8712e3f551b2044f0c4d43599be491', 'de': '7d84f3163ecda8eb1e4b83b94409e563605a01633e58ef3553b5e296e323d2e6', 'it': '8cca2187d1d7bbb3f89310b4f09e2c8d182ade8485609ab38f509a2abed801d0', 'es': '4f253b21b2f60942b78e3d3ac35a264cc7ee7eacc030be16fdfcc521ce7a7a8f'}
BUILD172 = {'en': '3244e25cd6a68cae278d7c38332cde20f478cd754f95f8d1a5d0f7315afa69a1', 'fr': '3244e25cd6a68cae278d7c38332cde20f478cd754f95f8d1a5d0f7315afa69a1', 'de': '04f9a55437ced5b16d63ad2825caa2eb4d2477343c04af71e4b5989ae79cfe86', 'it': '875819b88d5ebedc963ed5ac308d29f0ba6c01e2b0accb9424dce3aacb81510e', 'es': '586754fc8866e7a3fd717d11e45818045839797400b3db10b54b5b66fd767953'}
BUILD173 = {'en': '27d6bb73506acc0cce256135f8199bfa968cc745dc7d373f72a7e898006322ab', 'fr': '27d6bb73506acc0cce256135f8199bfa968cc745dc7d373f72a7e898006322ab', 'de': '29e94ea57c8a649453c53ed8a79ae6527abbbcf86138e5915ac16024a96ffdae', 'it': 'f4cf32c1344e54dda9d85d9ff82913a7644bdf986dcd9c8437dbf78bcc44be6d', 'es': 'c22d5c2ea76235ad61820bc562ffe633de001d4239d6fab64c1e569fc7787598'}
BUILD174 = {'en': '5baaa77316822d3c02312a29abfad04fd71e70e94c082fe0281287f0da80cf90', 'fr': '5baaa77316822d3c02312a29abfad04fd71e70e94c082fe0281287f0da80cf90', 'de': '1ab562a684697c54401ca257d3cc6a112f3278492dcb8ff4dd60b19816627461', 'it': 'f723018411d555bb0d8c04e6b2d4a096fdd130115a85fc81b6288a6515931507', 'es': '2063445421c98e74d739f031ccf16167451aaac8460bf23b40016ecc3a903cd4'}
BUILD175 = {'en': 'ec9b5a01aa465269931aa908368bdc33b5ed2f90668c071edccadd35559251c4', 'fr': 'ec9b5a01aa465269931aa908368bdc33b5ed2f90668c071edccadd35559251c4', 'de': '890fed9c350da0e675e423541dff6f19a00b5eb676bd6dcce27673abe1458ac6', 'it': '19fa401478c150b90a7e483478e0975146cfe9f73f27d2fa3d1ffc65b6dc5580', 'es': 'b361ed5fbba6e0e2b1eae086b824afe1d8639f804a559b1bbae9de7f24720980'}
BUILD176 = {'en': 'af5c23710e4acf9d6d8c8c1447d9980c8ab804ff41403f53ea7126736df37b94', 'fr': 'af5c23710e4acf9d6d8c8c1447d9980c8ab804ff41403f53ea7126736df37b94', 'de': 'c84d46282ffea70231c307068f4994bd4775841dbc46b997976d198d36a76c1f', 'it': '9b1def7738de9c61f271decbfc029f55168be6b70817d3d55f21b2df705754ea', 'es': '25b909b92b0bac70b5bd16df798154fc60c2987d3ccdbedeac51b814f7d276fc'}
BUILD177 = {'en': '032c0a2fd399e7a9f13aa2046d0d32f4f77a2115ad179b61bf7982ea8bb5bfac', 'fr': '032c0a2fd399e7a9f13aa2046d0d32f4f77a2115ad179b61bf7982ea8bb5bfac', 'de': '4d5d0c0e5cd6de5dc0b59281ff94328b817303e1c652b1e81e9da73bb2e59c12', 'it': '4eee55931b147bba1bf458145673957ccf64e277307a9d786c33fb01e8960eb9', 'es': 'eca1387611cb1ce90d851f1e3a56582927549d8967ddad52b42a823be4c063a1'}
BUILD178 = {'en': '80473f1fd07b8822632e08b6f9dc8591671c03bd92adc1c30dae8e9344d990d2', 'fr': '80473f1fd07b8822632e08b6f9dc8591671c03bd92adc1c30dae8e9344d990d2', 'de': '5581de978705234b6ac94913d2a24f5cc0a49b39750d0f07db3b415b323633dd', 'it': 'f4569f2b037b0e736144909f72e69b41d5a9d0927922dae2eb6f9eb311b38be9', 'es': '2f0c38ddc7f868b284d90cc2362ab70adb20dbfa3abaebca2d2170e568e1a663'}
BUILD179 = {'en': '2c760597f7b348d403e22c8cc0618d6c069a338a554008377c934c9f61cde09c', 'fr': '2c760597f7b348d403e22c8cc0618d6c069a338a554008377c934c9f61cde09c', 'de': 'cc24a908a92374662814bcdb97f1c5d1a1ccad582991f2166831e9da97953c4e', 'it': '7be5474bf00aee7859799a9b2c5012f10f57cc0d0ee51d76d84ef032d512d6d4', 'es': 'ab28ea73d6be70035a49513df90b0c3fc17b4eed1b2b65df93a418256f50d97a'}
BUILD180 = {'en': '8de0ca64517cf834a523e5052f3eed069398a808e5c7adfe7fad37f5535a1721', 'fr': '8de0ca64517cf834a523e5052f3eed069398a808e5c7adfe7fad37f5535a1721', 'de': '864c4841b06f2472bd7900f70ac843cdc25c81c6cac621109fdc4967bcafa7cf', 'it': '18da249e9cd1bc69161c6294539cfb9af755ce5fc6b97ae521db63be1a205982', 'es': '9282c3bde15037f78b2e398499088889bac8335a03b2a593501930c824659620'}
BUILD181 = {'en': '29c24c22db548fcbe1463d8dadd40351d250d00f7ce34dd603939eeaca97d683', 'fr': '29c24c22db548fcbe1463d8dadd40351d250d00f7ce34dd603939eeaca97d683', 'de': '107b065b23a099d2ef5c64b0049526d3717233633966bfcc7a2dc37cb651cf71', 'it': 'edabcd8b1256c20a9afa16879f63a7b9b398301f6e38953a61d8ef9f692b57c8', 'es': '2a43e3df011657b57e959651d7ad8e67d299e1a0a05367c04492dd7d145ff010'}
BUILD182 = {'en': '1e063ae18c3458e126c768dc94b4ea4b5280bbd93e27d737f8983c39bf441f38', 'fr': '1e063ae18c3458e126c768dc94b4ea4b5280bbd93e27d737f8983c39bf441f38', 'de': '5a9e6449c9f439c6ac0c3ea34b1902bb60f2434ed0c3370038e58a99da585a6a', 'it': '02c86e3ec9457ce2f23ab6c6b2dcd1be1401e38e51fcb7b08dc50151b719dfd5', 'es': 'ddf0786da2a72075bd2799c83e95cc4137d347afda3a95a3e2f5794f368611c2'}
BUILD183 = {'en': '060d2f9756f9aafffd8f26c5689f0335287109aead0f7345679088ca2c565610', 'fr': '060d2f9756f9aafffd8f26c5689f0335287109aead0f7345679088ca2c565610', 'de': '809dae6aac43f8d019678384dac888ea4b757d601b2900926b30ac25383b588b', 'it': '308c3e787e0565d0e58d476d2b33b63040b6905d9c16f25516d95ce83d8b69bd', 'es': 'ab2ba481168a7121d5924259037f728197164a87d907593c8b75d3f245ea0e09'}
BUILD184 = {'en': '93c685dde4f7e53b83d2e80f1913b1db111da13efc9fe6fa7131ec6e13cf386e', 'fr': '93c685dde4f7e53b83d2e80f1913b1db111da13efc9fe6fa7131ec6e13cf386e', 'de': 'a64f3c6c9db399dceb588347f012f52c72ace879592a9684ab501c2b2515ece9', 'it': 'ae89c01bf37d57c3c0220442b021e34536b35d8eedcb55ff2d964c6064b59184', 'es': '5e5a2d2bf387842437b78c7976a18751f4944799b85c98d8b38afc9259dcf2b4'}
BUILD185 = {'en': 'b3ed6adbbc479abb7e7afc3a985b50cf8961bf4dfe9210fdf790ceed4a335723', 'fr': 'b3ed6adbbc479abb7e7afc3a985b50cf8961bf4dfe9210fdf790ceed4a335723', 'de': 'dfe65d8153a5449199a4a4b664c95251f755be80d7555f323870836733c8cad6', 'it': 'ddae4bd0afe9bca08d8b8c7de3c0d3a0eedf15f8282529af6a8e0eb8e345b989', 'es': '4852e45db1361094a556d71b90db5d9ba9c6ab7de1ad29b539a41f711eeb8f99'}
BUILD186 = {'en': '0ccffec8ca9cd2b522b70ed500dec6c4798bdd2a9841402d8ede173cd8fa1ea5', 'fr': '0ccffec8ca9cd2b522b70ed500dec6c4798bdd2a9841402d8ede173cd8fa1ea5', 'de': '6673119f332f95b5cfe1d0fe3365781f847b493802be83c7ea39955ee2383118', 'it': '6c95954c7592e881bf95780ef955a4d680bf6d6145342174334ea260f95ab7eb', 'es': 'da1d314c8dd3db3f94e00401177022d686dc66359e73e896aa15dd0933df96fa'}
BUILD187 = {'en': '1a87f4c055108553e83e8bee41403c6a4b2294efcf6a30cb29d656566fb0a8cd', 'fr': '1a87f4c055108553e83e8bee41403c6a4b2294efcf6a30cb29d656566fb0a8cd', 'de': '959fe9b93a49be748b696e53c7494b82a393b28510a6f511371c686375a1ebb6', 'it': '21e44c4cabb416a62614dd809876abbe5295f4597ecf8c87f427cb67f2043eeb', 'es': '517c8cde0cdd4bf5b6d71711ca965e3252959b44f870a12e36f2d4910c9dca0f'}
BUILD188 = dict.fromkeys(('en', 'fr', 'de', 'it', 'es'))


def check(path, expected=None):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if expected and digest != expected:
        raise ValueError(f"{path.name}: expected SHA-256 {expected}, got {digest}")
    return digest


def program(executable):
    location = shutil.which(executable)
    if not location:
        raise ValueError(f"Missing executable: {executable}")
    return str(Path(location).resolve())


def apply(path, changes):
    """Fixed-size, disjoint edits to the temporary copy only."""
    ordered = sorted(changes)
    size = path.stat().st_size
    end = 0
    for pos, length, value in ordered:
        if not (end <= pos < pos + length <= size and length == len(value)):
            raise ValueError(f"Overlap, resize or invalid range at {pos:#x}")
        end = pos + length
    with path.open("r+b") as f:
        for pos, _, value in ordered:
            f.seek(pos)
            f.write(value)
    return len(ordered)


def shared_copy(clean, target, seed):
    """The clean game with deterministic noise in the parts that differ in the North American version."""
    shutil.copyfile(clean, target)
    with target.open("r+b") as f:
        for start, end in REGIONAL:
            f.seek(start)
            f.write(hashlib.shake_256(f"{seed} {start}".encode()).digest(end - start))
    return target


def make_patch(xdelta, clean, image, delta):
    """Build one .xdelta patch that works on both EU (YDQP) and US (YDQE) rev 0."""
    digest = check(image)
    shared, trial = delta.with_name("shared.nds"), delta.with_name("trial.nds")
    for seed in range(1, 17):
        delta.unlink(missing_ok=True)
        trial.unlink(missing_ok=True)
        # Omit application headers, paths and secondary compression.
        xdelta("-e", "-9", "-D", "-S", "none", "-A", "-s", shared_copy(clean, shared, seed), image, delta)
        # Decoding with different noise succeeds only if the patch reads none of REGIONAL.
        try:
            xdelta("-d", "-D", "-R", "-s", shared_copy(clean, shared, 0), delta, trial)
        except subprocess.CalledProcessError:
            print("The patch used some of the noise by chance. Trying again.")
            continue
        check(trial, digest)
        shared.unlink()
        trial.unlink()
        return
    raise ValueError("No patch works without the parts that differ in the North American version.")


def difficulties_and_friends(number, image, clean, zig, tmp, language, written, pages):
    """Build 162's changes to 161, plus Build 163's Issue #70 ov025 fix and (for 163+) playing with friends."""
    written = copy.deepcopy(written)
    everyone = multiplayer.apply(image, mod) if number > 162 else None
    translate = alchemy_page.translator(difficulties.translation(written, language), language, number)
    earlier, written = written, modifiers.apply(image, zig, tmp, mod, number, written, translate)
    quest_markers.connect(image, mod, written, earlier)
    vocation_quests.ask(image, mod, written, earlier)
    new_game.apply(image, zig, tmp, mod, language, 162, pages)
    if everyone:
        written["asks"]["everyone"] = everyone
    places = rebalance.apply(image, zig, tmp, mod, written["asks"])
    two_weapons.apply(image, zig, tmp, mod, written["asks"]["is_rebalanced"], *places)
    difficulties.apply(image, clean, zig, tmp, mod, language, written["asks"])
    traits_page.others(image, mod)
    written["asks"]["counts"] = vocation_rules.apply(image, zig, tmp, mod, written["asks"])
    dual_others.apply(image, mod)
    if number > 162:
        slime_merge163.apply(image, clean, mod)
    boss_brain.apply(image, zig, tmp, mod, written["asks"])
    boss_endgame.apply(image, zig, tmp, mod)
    abilities.apply(image, zig, tmp, mod, written["asks"], language)
    if number > 162:
        friends.apply(image, zig, tmp, mod, written["asks"])
        together.apply(image, zig, tmp, mod)
        consoles.apply(image, zig, tmp, mod)
    return written["asks"]


def since_163(image, zig, tmp, asks):
    """The rest of Build 164, after difficulties_and_friends."""
    abilities.apply164(image, mod)
    level_ups.apply(image, zig, tmp, mod, asks)
    followers.apply(image, zig, tmp, mod)
    opening_clouds.apply(image, mod)
    spell_names.apply(image, mod)
    page_texts.apply(image, zig, tmp, mod, asks)


def run(args):
    clean, patch = args.clean.resolve(), args.base.resolve()
    out = args.output.absolute()
    if out.suffix.lower() != ".xdelta" or out.exists() or out.is_symlink():
        raise ValueError("Choose a new .xdelta file. Existing files are never replaced.")
    check(clean, CLEAN)
    check(patch, PATCH)
    xd, zig = program(args.xdelta), program(args.zig)
    if subprocess.check_output([zig, "version"]).strip() != b"0.15.2":
        raise ValueError("Use Zig 0.15.2 for the pinned ARM build.")
    # Keep xdelta options independent of the calling shell's defaults.
    env = os.environ.copy()
    env.pop("XDELTA", None)
    root = args.work or out.parent
    with tempfile.TemporaryDirectory(prefix="dqix-", dir=root.resolve()) as folder:
        tmp = Path(folder)
        image, delta = tmp / "local.nds", tmp / "out.xdelta"

        def xdelta(*opts, stream=None):
            subprocess.run([xd, *opts], cwd=tmp, env=env, check=True, stdout=stream)

        xdelta("-d", "-D", "-R", "-s", clean, patch, image)
        print("126", check(image, BUILD126))
        apply(image, mod.edits127(image, zig, tmp))
        print("127", check(image, None if args.custom else BUILD127))
        apply(image, mod.edits128(image, clean))
        print("128", check(image, None if args.custom else BUILD128))
        apply(image, mod.edits129(image))
        print("129", check(image, None if args.custom else BUILD129))
        mod.apply130(image)
        print("130", check(image, None if args.custom else BUILD130))
        mod.apply137(image, clean, zig, tmp)
        print("137", check(image, None if args.custom else BUILD137))
        apply(image, mod.edits138(image))
        apply(image, mod.windows138(image))
        apply(image, mod.zapple138(image))
        print("138", check(image, None if args.custom else BUILD138))
        mod.apply139(image, zig, tmp)
        print("139", check(image, None if args.custom else BUILD139))
        mod.apply140(image, zig, tmp)
        print("140", check(image, None if args.custom else BUILD140))
        apply(image, mod.edits141(image, zig, tmp))
        print("141", check(image, None if args.custom else BUILD141))
        mod.apply142(image, zig, tmp)
        print("142", check(image, None if args.custom else BUILD142))
        mod.apply143(image)
        print("143", check(image, None if args.custom else BUILD143))
        mod.apply144(image)
        print("144", check(image, None if args.custom else BUILD144))
        mod.apply145(image)
        mod.icons145(image)
        print("145", check(image, None if args.custom else BUILD145))
        mod.apply146(image, zig, tmp)
        print("146", check(image, None if args.custom else BUILD146))
        written = modifiers.apply(image, zig, tmp, mod)
        print("147", check(image, None if args.custom else BUILD147))
        name_bar.apply(image, zig, tmp, mod)
        party_checks.apply(image, mod)
        mod.apply148(image, zig, tmp)
        print("148", check(image, None if args.custom else BUILD148))
        mod.apply149(image, zig, tmp)
        descriptions.apply(image, mod)
        item_icons.apply(image, mod, item_icons.FIRST)
        looks.apply(image, mod)
        print("149", check(image, None if args.custom else BUILD149))
        written = modifiers.apply(image, zig, tmp, mod, 151, written)
        mod.apply150(image, zig, tmp)
        spell_icons.apply(image, mod)
        item_icons.apply(image, mod, item_icons.rest())
        print("150", check(image, None if args.custom else BUILD150))
        journal151.apply(image,mod.asm)
        print("151", check(image, None if args.custom else BUILD151))
        euro152.apply(image,args.language)
        print("152",args.language, check(image, None if args.custom else BUILD152[args.language]))
        wipe153.apply(image, mod.asm)
        print("153", args.language, check(image, None if args.custom else BUILD153[args.language]))
        ailment154.apply(image, mod.asm)
        print("154", args.language, check(image, None if args.custom else BUILD154[args.language]))
        quest_bubbles.apply(image, mod)
        written = quest_markers.apply(image, zig, tmp, mod, written, args.language)
        enemy_targets.apply(image, mod)
        party_tactics.apply(image, mod)
        print("155", args.language, check(image, None if args.custom else BUILD155[args.language]))
        patty.apply(image, mod.asm)
        skill_title.apply(image, mod)
        written = item_sparkles.apply(image, zig, tmp, mod, written, args.language)
        pages = new_game.apply(image, zig, tmp, mod, args.language)
        print("156", args.language, check(image, None if args.custom else BUILD156[args.language]))
        battle_squares.apply(image, mod.asm)
        shop_texts.apply(image)
        sparkle_depth.apply(image, mod)
        print("157", args.language, check(image, None if args.custom else BUILD157[args.language]))
        reputation_shop.apply(image, zig, tmp, mod, args.language)
        reputation_score.apply(image, mod)
        reputation_box.apply(image, zig, tmp, mod, args.language)
        german_pictures.apply(image, mod, args.language)
        print("158", args.language, check(image, None if args.custom else BUILD158[args.language]))
        reputation_badges.apply(image, zig, tmp, mod, args.language)
        print("159", args.language, check(image, None if args.custom else BUILD159[args.language]))
        reputation_discount.apply(image, zig, tmp, mod)
        ability_icons.apply(image, zig, tmp, mod)
        traits_page.apply(image, mod)
        tree_icons.apply(image, mod)
        guest_save.apply(image, mod)
        shop_members.apply(image, mod.asm)
        print("160", args.language, check(image, None if args.custom else BUILD160[args.language]))
        traits_page.apply161(image, mod)
        item_icons.apply(image, mod, weapon_icons.WEAPONS | armour_icons.ARMOUR | type_icons.TYPES | type_icons.MEDAL)
        type_icons.apply(image, mod)
        sell_list.apply(image, mod)
        descriptions.apply161(image, mod)
        written = vocation_quests.apply(image, zig, tmp, mod, written, args.language)
        adventure_log.apply(image, mod, args.language)
        print("161", args.language, check(image, None if args.custom else BUILD161[args.language]))
        # Build 164 changes some of Build 162's hooks for multiplayer, so check 162 & 163 first, then rebuild 164 from 161.
        earlier_161 = tmp / "161.nds"
        shutil.copyfile(image, earlier_161)
        difficulties_and_friends(162, image, clean, zig, tmp, args.language, written, pages)
        print("162", args.language, check(image, None if args.custom else BUILD162[args.language]))
        slime_merge163.apply(image, clean, mod)
        print("163", args.language, check(image, None if args.custom else BUILD163[args.language]))
        shutil.copyfile(earlier_161, image)
        asks = difficulties_and_friends(163, image, clean, zig, tmp, args.language, written, pages)
        since_163(image, zig, tmp, asks)
        multiplayer.version(image, mod, 164)
        print("164", args.language, check(image, None if args.custom else BUILD164[args.language]))
        # 165 has a longer Modifiers menu, modifiers170.c. All of this is connected to the menu, so it's done again from 161 on.
        earlier_161.replace(image)
        asks = difficulties_and_friends(170, image, clean, zig, tmp, args.language, written, pages)
        since_163(image, zig, tmp, asks)
        quest_bubbles.move(image, mod)
        quest_bubbles.hide(image, mod)
        quest_bubbles.scrolls(image, mod)
        multiplayer.version(image, mod, 165)
        print("165", args.language, check(image, None if args.custom else BUILD165[args.language]))
        scene_guests.apply(image, mod)
        multiplayer.version(image, mod, 166)
        print("166", args.language, check(image, None if args.custom else BUILD166[args.language]))
        battle_texts.apply(image, clean, mod)
        multiplayer.version(image, mod, 167)
        print("167", args.language, check(image, None if args.custom else BUILD167[args.language]))
        recruit_colours.apply(image, mod)
        multiplayer.version(image, mod, 168)
        print("168", args.language, check(image, None if args.custom else BUILD168[args.language]))
        menu_windows.apply(image, mod)
        multiplayer.version(image, mod, 169)
        print("169", args.language, check(image, None if args.custom else BUILD169[args.language]))
        off_hand.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 170)
        print("170", args.language, check(image, None if args.custom else BUILD170[args.language]))
        instant_kill.apply(image, mod)
        multiplayer.version(image, mod, 171)
        print("171", args.language, check(image, None if args.custom else BUILD171[args.language]))
        cards_away.apply(image, mod)
        multiplayer.version(image, mod, 172)
        print("172", args.language, check(image, None if args.custom else BUILD172[args.language]))
        second_ally.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 173)
        print("173", args.language, check(image, None if args.custom else BUILD173[args.language]))
        more_enemies.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 174)
        print("174", args.language, check(image, None if args.custom else BUILD174[args.language]))
        damage_colours.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 175)
        print("175", args.language, check(image, None if args.custom else BUILD175[args.language]))
        menu_room.apply(image, mod)
        multiplayer.version(image, mod, 176)
        print("176", args.language, check(image, None if args.custom else BUILD176[args.language]))
        inn_rooms.apply(image, mod)
        multiplayer.version(image, mod, 177)
        print("177", args.language, check(image, None if args.custom else BUILD177[args.language]))
        first_bosses.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 178)
        print("178", args.language, check(image, None if args.custom else BUILD178[args.language]))
        inn_guests.apply(image, zig, tmp, mod)
        inn_models.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 179)
        print("179", args.language, check(image, None if args.custom else BUILD179[args.language]))
        divination.apply(image, zig, tmp, mod, asks, args.language)
        multiplayer.version(image, mod, 180)
        print("180", args.language, check(image, None if args.custom else BUILD180[args.language]))
        boss_targets.apply(image, mod)
        multiplayer.version(image, mod, 181)
        print("181", args.language, check(image, None if args.custom else BUILD181[args.language]))
        before_182 = tmp / "before-182.nds"
        shutil.copyfile(image, before_182)
        thief.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 182)
        print("182", args.language, check(image, None if args.custom else BUILD182[args.language]))
        # The Armamentalist's is in the same code, so Build 183 puts both into the game from before 182
        shutil.copyfile(before_182, image)
        thief.apply(image, zig, tmp, mod, asks, armamentalist=True)
        multiplayer.version(image, mod, 183)
        print("183", args.language, check(image, None if args.custom else BUILD183[args.language]))
        one_hit.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 184)
        print("184", args.language, check(image, None if args.custom else BUILD184[args.language]))
        boomerang_throws.apply(image, mod)
        multiplayer.version(image, mod, 185)
        print("185", args.language, check(image, None if args.custom else BUILD185[args.language]))
        whips_and_claws.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 186)
        print("186", args.language, check(image, None if args.custom else BUILD186[args.language]))
        fists_and_staves.apply(image, mod, asks, args.language)
        multiplayer.version(image, mod, 187)
        print("187", args.language, check(image, None if args.custom else BUILD187[args.language]))
        fource_for_all.apply(image, mod)
        multiplayer.version(image, mod, 188)
        print("188", args.language, check(image, None if args.custom else BUILD188[args.language]))
        if args.custom:
            count = apply(image, customize.edits(image))
            print(f"Custom table edits: {count}")
            if count:   # Battles can work out differently, so only the same edits find each other at Pavo's
                edits = repr({name: value for name, value in vars(customize).items() if name.isupper()})
                multiplayer.version(image, mod, zlib.crc32(edits.encode()))
        digest = check(image)
        make_patch(xdelta, clean, image, delta)
        with delta.open("rb") as f:
            if f.read(5) != bytes.fromhex("d6 c3 c4 00 00"):
                raise ValueError("Unexpected VCDIFF header")
        # Round-trip the patch against the clean dump before publishing any output.
        image.unlink()
        xdelta("-d", "-D", "-R", "-s", clean, delta, image)
        check(image, digest)
        check(clean, CLEAN)
        with delta.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src, dst, 1 << 20)
        check(out, check(delta))
        print("Patched ROM SHA-256", digest)
        print("Patch SHA-256", check(out))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clean", type=Path, help="Local clean EU .nds file")
    parser.add_argument("base", type=Path, help="Public v0.11.0 (build 126) xdelta")
    parser.add_argument("output", type=Path, help="New .xdelta for the clean European (YDQP) or North American (YDQE) game")
    parser.add_argument("--language", choices=tuple(BUILD188), default="en", help="Match the DS firmware language")
    parser.add_argument("--zig", default="zig")
    parser.add_argument("--xdelta", default="xdelta3")
    parser.add_argument("--work", type=Path, help="Existing folder for temporary files")
    parser.add_argument("--custom", action="store_true",
                        help="Use customize.py and allow changed 127/128/129/130/137/138/139/140/141/142/143/144/145/146/147/148/149/150/151/152/153/154/155/156/157/158/159/160/161/162/163/164/165/166/167/168/169/170/171/172/173/174/175/176/177/178/179/180/181/182/183/184/185/186/187/188 output hashes")
    try:
        run(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
