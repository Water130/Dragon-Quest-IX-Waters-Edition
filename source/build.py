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
import scene_guests
import sell_list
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
BUILD165 = {'en': '615c76010f141a313eb9a0423196e6fb42ebae3b35ffc2370eedb5de259995b3', 'fr': '615c76010f141a313eb9a0423196e6fb42ebae3b35ffc2370eedb5de259995b3', 'de': '8766a362d0f65620f942bacd01470f313acae07c7fac50a1da35ed0fe794aff3', 'it': '2968b3510aaa4aa42159412e7896c0ff7f58dd1664ab51a22dcf6634c70be68b', 'es': '3cf051a79ff7f2ef6e571e6003c5e21d22bc96ce495737bb9cde25d8f9852354'}
BUILD166 = {'en': 'bd8cb727b63866fafcd49aff7a6aead3946d689da9c6cb2c3c826f3b9def76e0', 'fr': 'bd8cb727b63866fafcd49aff7a6aead3946d689da9c6cb2c3c826f3b9def76e0', 'de': '6b173f39fc7d589026c09b86bd5846ee34867897bccd197d5cd65d3257832822', 'it': '0f99005ac149d130f0a3973a95b05063a002121be5cc01c1e84b68a135a57da4', 'es': 'beaba385176c7f3c577ab960904aa09ef393e6a027ac1b677ac1055a3ea10c92'}
BUILD167 = {'en': '7a0e24050388df5b8db7c4ac4483ead2930a6eb748966200b200d78371c28f4e', 'fr': '7a0e24050388df5b8db7c4ac4483ead2930a6eb748966200b200d78371c28f4e', 'de': 'b3e14b0a5c3a7537113599ac34fa02ab37e1bcc010be800d74ac77a39742c373', 'it': '79d0b7fce595c6d9392debd6c6dfa1be5a1d1a4cdceb64228279b0f38808a882', 'es': '3a22e1c0c32e0fa4b3add91c2212fd2ef872a20b8609288f71b0829219c449bc'}
BUILD168 = {'en': 'b0b00c0f5baa7cf4211d97b99d7446f0d16caa65113e4a026bbf68f4e9bca3cf', 'fr': 'b0b00c0f5baa7cf4211d97b99d7446f0d16caa65113e4a026bbf68f4e9bca3cf', 'de': '16b4741cf3861d82ddcfd4dd5953ea550a3e2090bbb4b74fcaf1035380a04b24', 'it': '63b26f9a26f927623994cda89511de3b4ed1ab66ae271343d90295c799fe1b49', 'es': 'd579b4b9c06992f77945ddbe6906f3032c66bb57ac890084e96bfd894a59b835'}
BUILD169 = {'en': '53c1177a57b5d1a24b199f2934c65f86a1ad87130096b75b75ea584369e92828', 'fr': '53c1177a57b5d1a24b199f2934c65f86a1ad87130096b75b75ea584369e92828', 'de': '199adfbd1da47cb88b585283ec67d27435e24a75a3361c6e5f85feb8a0f910eb', 'it': '6f50ab06898954efb9d95e9a79ceab10dacae008c868d22188d5419f229b91de', 'es': '203d063fcfd0f5c42199856e5a425081e11101df3013eee6d73b76a681ab7ce5'}
BUILD170 = {'en': '4dd787d25df9088e224e241caff75ed8fa857172d2337cb51a053cf12e92aab3', 'fr': '4dd787d25df9088e224e241caff75ed8fa857172d2337cb51a053cf12e92aab3', 'de': 'c461fb95315f71c1bc0d869cde63e22dbc4ab6072ed79fb636ff00f7ca719b1b', 'it': 'b9ec9cfe24f35cd5c96373441567fc724938c5ae34b265c140389e773e8e6863', 'es': '23c7e7bc726837675656f5981ee0d5249e7edf09cf0fdb3457a45b668e26ce39'}
BUILD171 = {'en': '5b50c1b7f780d000e497fabe03700b6285c857b777dffdb3b24a82ee0f8183dd', 'fr': '5b50c1b7f780d000e497fabe03700b6285c857b777dffdb3b24a82ee0f8183dd', 'de': '07b4bd47a1328a4264b7917759d60b101273c1e948b17bb4b94e3f1669e3979f', 'it': 'f647f5d3d36bd6ae89359ce5cfc8057fcc4642b091aabcd20c9764c594b96dbe', 'es': '46d42ebd7279f8ebc0f8a676269f39b9976af0ef9a01460be14fc53fd5c99707'}
BUILD172 = {'en': '7801c7b3b0bb17fd11532910c98d6fbd3f6421a7e37d96600b0c0f5af8ff983c', 'fr': '7801c7b3b0bb17fd11532910c98d6fbd3f6421a7e37d96600b0c0f5af8ff983c', 'de': '2c76e675aa8316003588f6458321c65742489c34292a520989d7c681ac28d125', 'it': 'bf3db3be1991f530d7c3978c1a81585359ffc6e086e577a009abfdd76fb3fbfb', 'es': 'f1f9dc2470f92284692ce1fd7517d5b9cf271a5419ec2ffbe4cc073de7a22d57'}
BUILD173 = {'en': '43630651910e8999a7121c8040053474bd0218e893778872ed5395b8dd7a06ea', 'fr': '43630651910e8999a7121c8040053474bd0218e893778872ed5395b8dd7a06ea', 'de': 'fa1eabf069fce5e1542d241f9da9ea698dafd01a5c9a925a085e8401f3257303', 'it': 'a704eb5511c697682d7dfb383f3076cfb5a4fcdcf7e9a4405e679941d99f027d', 'es': 'ce012bfb6654c93a5482f0ab90f0fea1adc75026c2a7c2ce80278ed70083b2df'}
BUILD174 = {'en': 'e7b2390e3394417b77b503fadfae53a3589ab2827cb28ab7b8ec21e0cc5be668', 'fr': 'e7b2390e3394417b77b503fadfae53a3589ab2827cb28ab7b8ec21e0cc5be668', 'de': '5354ef6dd963e7b3b92c99cadbdd915c3288fa240822e45b04e137afdca451c9', 'it': '9f876dc204c744be68b5ace264481be430e50a17a3e11645d47ba06b21f84f09', 'es': '047616189d371d8e8d596ab0ab2972711336eed16a18925459e074f780a565e6'}
BUILD175 = {'en': '9cba10a94887a43ec165dc60263e2be359f3aa3785b9db17da253984548d5030', 'fr': '9cba10a94887a43ec165dc60263e2be359f3aa3785b9db17da253984548d5030', 'de': '29eb1a3624132e85d04f78ee32cb60de217f4265a070fb1d3335a114ca3ee5be', 'it': 'f3529299fd2086cb2f6d5dc93f8cae07cab8bc56dd16bb170b36cc395fbc292a', 'es': '0bf88fea70580ea40f5ca4963f762b9a729b2a2ebbcdefbaec4fd5712c373f6c'}
BUILD176 = {'en': 'bdd2aed79bf030c45db654412b22bb74dc364d95805759678da1808dc6a130d2', 'fr': 'bdd2aed79bf030c45db654412b22bb74dc364d95805759678da1808dc6a130d2', 'de': 'fe2e847446a486c4ca12fbe6987251f718eb70f6f99687bddb2812b97b57d294', 'it': '192fd76df60a7b5e58e671e7225e72f44e3e711055e305476f2f3ee2a2110007', 'es': '98e09138d212c6e2bb5d9c7ae73f1521e7d7e8c2768fda00da181957cd4617ce'}
BUILD177 = {'en': 'e22ac941c3a27b4390765f1720cc5d2c1c67d85643e57a3bc043fa4c9a78d33e', 'fr': 'e22ac941c3a27b4390765f1720cc5d2c1c67d85643e57a3bc043fa4c9a78d33e', 'de': '4109b35dd61020c9a5f0f93df79c19897ac2dfba91148ca74b38758b2fa54f3a', 'it': '298f2a91f5915d1e98ae847802656e0964c75b5266563e032a971e4619c5dc64', 'es': '43d4cb9db645dfcae2c7516819bd8172720b9095fa0983833db335001bbe740f'}
BUILD178 = {'en': '2420589287e4e065c7d104ba3a210bdb0116329c9cb28ca65b7abc1a2c42c356', 'fr': '2420589287e4e065c7d104ba3a210bdb0116329c9cb28ca65b7abc1a2c42c356', 'de': '7ef0d9f005d089f944c10de99958b690b80fecb6c95d505835178fe92510ec43', 'it': '4e1330a3d6def40a8fb3afeab6e8655a93a61bf5e844d46487b9e0dc361c80a3', 'es': '7aa1fec0112344bb3cd0125d23c2c164faf56ad1488e099a8452a8224e21050b'}
BUILD179 = {'en': 'c7f35ee7855b0b971ab258d34912cfa2f6451372d5873c24e4bc0729c3a38466', 'fr': 'c7f35ee7855b0b971ab258d34912cfa2f6451372d5873c24e4bc0729c3a38466', 'de': 'bbcecdd7b886b51940593631280250f308cf59a2dc41dc0f446224b10d94c157', 'it': '0f915a896e5fdd4e9d3a1f9af2e48ecf66db7d854e4019738b0c9e5f2bf57d3f', 'es': '3e2ee658dbb65ef6df5ce659b4c51fe19e326b06e12d0903439ce6d3f7e58d91'}
BUILD180 = {'en': 'e71754de93b1e2a9907719847b9ea50c110cbfb823738025a4650664e089fe15', 'fr': 'e71754de93b1e2a9907719847b9ea50c110cbfb823738025a4650664e089fe15', 'de': 'c3aada87c1e796c6fd24543e1ef80dc81e46e657cc3b31261b58a766a7b6d108', 'it': 'c874794373220739dc8fcddc8ea278c2c80ae4591412a8dea283ca18e34875a5', 'es': '1dc85a56c6bd0dc52cf863918a1c682e2bb1d759db0f632ecc1a0ac75bb5ff13'}
BUILD181 = {'en': '0cc8cbf9482d646595c1a8798ab0402012ec05639a3cbbe712d091200e5449ea', 'fr': '0cc8cbf9482d646595c1a8798ab0402012ec05639a3cbbe712d091200e5449ea', 'de': '0431bac2615a11518a66bb4604a4862102580c95f42b60c3aa506b1ce46a14fc', 'it': 'a827d6ab07d7eb77b77f09020e48ebec4fff57ea4b6779307d805e6d75a82a65', 'es': '0d1290311939d9a1b78b982b8ee3162db082a8c919767629f851835fd7eefb59'}
BUILD182 = {'en': '919463a539742918cca19bb723e649ba8b0261c3bee0c01a791829bbab038867', 'fr': '919463a539742918cca19bb723e649ba8b0261c3bee0c01a791829bbab038867', 'de': 'ce6677b6fddf849764f1f673a4f78e00d9b6057b9cf576c350a6197424929f1b', 'it': '77183722b20c48a64e985761f9cef394253ffac0687dc5b4eb058be72bc2d6e9', 'es': '1c79251f432904d0d521292721fd3d62d87cb965c01d19b7628256e255dfab0c'}
BUILD183 = {'en': '6150a509448ef0299c96ea80e8e7ee5c4909633e6e06230a5ab4a2dc5ff296d8', 'fr': '6150a509448ef0299c96ea80e8e7ee5c4909633e6e06230a5ab4a2dc5ff296d8', 'de': '62275a44a0716550945e454d39aaa5ee8489d24c9fdb4f42b51168c6f4cf0513', 'it': '50779f812a441f03393a46eb85517b8b39c2ec95547590e25b33aba947716520', 'es': '42211cb5c92bc6bed756d6df523c1fad946f755f84abd94ba8dc917574dbdba5'}
BUILD184 = {'en': '5459a4878d8389f48d07a95767fb31d6003933e930bd185e5e61a63cb8e14b57', 'fr': '5459a4878d8389f48d07a95767fb31d6003933e930bd185e5e61a63cb8e14b57', 'de': 'b2463344c4b8c1a812dacfd90bfffe48ca168fccfa96ea9144f0edac84509a34', 'it': 'cd645242832ed7be69ce614b46d6c1eb6c1d44a3957fec1f8ec0a142ef41245b', 'es': '370a912d485f9f081efd2d063106094e085a0ff20437f37f35a43230bc227d5c'}
BUILD185 = {'en': '33155206b446302dfd19e088675ae8cb9ab02886891dbf53b147b1e536f3c6a4', 'fr': '33155206b446302dfd19e088675ae8cb9ab02886891dbf53b147b1e536f3c6a4', 'de': 'd351a4f77bf46f701045d526f6a48c5568fbd46272a783055fdf68badd3f999b', 'it': '25f8f223b89da26e3c80670f6a256994e9ff71fab37cb27e318ad194b1f971f6', 'es': 'ebee5de5f8e891282239ec05bcf69102dfd1317be2b74549797ee3caa61e8c1b'}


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
    """Build 164 changes on top of difficulties_and_friends()."""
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
        # Build 165 adds Recipe Markers to Modifiers (modifiers170.c), so rebuild from 161 with the longer menu.
        earlier_161.replace(image)
        asks = difficulties_and_friends(170, image, clean, zig, tmp, args.language, written, pages)
        since_163(image, zig, tmp, asks)
        quest_bubbles.move(image, mod)
        quest_bubbles.hide(image, mod)
        quest_bubbles.scrolls(image, mod)
        scene_guests.apply(image, mod)
        battle_texts.apply(image, clean, mod)
        recruit_colours.apply(image, mod)
        multiplayer.version(image, mod, 165)
        print("165", args.language, check(image, None if args.custom else BUILD165[args.language]))
        menu_windows.apply(image, mod)
        multiplayer.version(image, mod, 166)
        print("166", args.language, check(image, None if args.custom else BUILD166[args.language]))
        off_hand.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 167)
        print("167", args.language, check(image, None if args.custom else BUILD167[args.language]))
        instant_kill.apply(image, mod)
        multiplayer.version(image, mod, 168)
        print("168", args.language, check(image, None if args.custom else BUILD168[args.language]))
        cards_away.apply(image, mod)
        multiplayer.version(image, mod, 169)
        print("169", args.language, check(image, None if args.custom else BUILD169[args.language]))
        second_ally.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 170)
        print("170", args.language, check(image, None if args.custom else BUILD170[args.language]))
        more_enemies.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 171)
        print("171", args.language, check(image, None if args.custom else BUILD171[args.language]))
        damage_colours.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 172)
        print("172", args.language, check(image, None if args.custom else BUILD172[args.language]))
        menu_room.apply(image, mod)
        multiplayer.version(image, mod, 173)
        print("173", args.language, check(image, None if args.custom else BUILD173[args.language]))
        inn_rooms.apply(image, mod)
        multiplayer.version(image, mod, 174)
        print("174", args.language, check(image, None if args.custom else BUILD174[args.language]))
        first_bosses.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 175)
        print("175", args.language, check(image, None if args.custom else BUILD175[args.language]))
        inn_guests.apply(image, zig, tmp, mod)
        inn_models.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 176)
        print("176", args.language, check(image, None if args.custom else BUILD176[args.language]))
        divination.apply(image, zig, tmp, mod, asks, args.language)
        multiplayer.version(image, mod, 177)
        print("177", args.language, check(image, None if args.custom else BUILD177[args.language]))
        boss_targets.apply(image, mod)
        multiplayer.version(image, mod, 178)
        print("178", args.language, check(image, None if args.custom else BUILD178[args.language]))
        before_179 = tmp / "before-179.nds"
        shutil.copyfile(image, before_179)
        thief.apply(image, zig, tmp, mod, asks)
        multiplayer.version(image, mod, 179)
        print("179", args.language, check(image, None if args.custom else BUILD179[args.language]))
        # The Armamentalist's is in the same code, so Build 180 puts both into the game from before 179
        shutil.copyfile(before_179, image)
        thief.apply(image, zig, tmp, mod, asks, armamentalist=True)
        multiplayer.version(image, mod, 180)
        print("180", args.language, check(image, None if args.custom else BUILD180[args.language]))
        one_hit.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 181)
        print("181", args.language, check(image, None if args.custom else BUILD181[args.language]))
        boomerang_throws.apply(image, mod)
        multiplayer.version(image, mod, 182)
        print("182", args.language, check(image, None if args.custom else BUILD182[args.language]))
        whips_and_claws.apply(image, zig, tmp, mod)
        multiplayer.version(image, mod, 183)
        print("183", args.language, check(image, None if args.custom else BUILD183[args.language]))
        fists_and_staves.apply(image, mod, asks, args.language)
        multiplayer.version(image, mod, 184)
        print("184", args.language, check(image, None if args.custom else BUILD184[args.language]))
        fource_for_all.apply(image, mod)
        multiplayer.version(image, mod, 185)
        print("185", args.language, check(image, None if args.custom else BUILD185[args.language]))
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
    parser.add_argument("--language", choices=tuple(BUILD185), default="en", help="Match the DS firmware language")
    parser.add_argument("--zig", default="zig")
    parser.add_argument("--xdelta", default="xdelta3")
    parser.add_argument("--work", type=Path, help="Existing folder for temporary files")
    parser.add_argument("--custom", action="store_true",
                        help="Use customize.py and allow changed 127/128/129/130/137/138/139/140/141/142/143/144/145/146/147/148/149/150/151/152/153/154/155/156/157/158/159/160/161/162/163/164/165/166/167/168/169/170/171/172/173/174/175/176/177/178/179/180/181/182/183/184/185 output hashes")
    try:
        run(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
