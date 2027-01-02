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
import wipe153
import ailment154
import boss_brain
import boss_endgame
import difficulties
import dual_others
import enemy_targets
import followers
import friends
import item_sparkles
import journal151
import level_ups
import modifiers
import multiplayer
import name_bar
import new_game
import opening_clouds
import page_texts
import party_checks
import party_tactics
import patty
import quest_bubbles
import quest_looks
import quest_markers
import rebalance
import reputation_badges
import reputation_box
import reputation_discount
import reputation_score
import reputation_shop
import scene_guests
import sell_list
import shop_members
import shop_texts
import skill_title
import sparkle_depth
import spell_icons
import spell_names
import together
import traits_page
import tree_icons
import two_weapons
import type_icons
import vocation_quests
import vocation_rules
import weapon_icons
import customize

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
BUILD163 = {'en': 'c699c84e30f59c5a91b009dfe7b4f2e573407a4004f04517e32498cd91727215', 'fr': 'c699c84e30f59c5a91b009dfe7b4f2e573407a4004f04517e32498cd91727215', 'de': '1b1d076e5ea4b83658b97c949861b2dde52c73123c6e3daa3aaa0730d7b4f2d2', 'it': '2c56df706739992b8439462d8c906e1d27cbe604a32360538fd782c87fa342e7', 'es': '5ee56d97abdf099c30bd5436e5233eb75a29e6cba434c6f742165d2dd2b2fb84'}
BUILD164 = {'en': '89710ad5581b8e3f3a799c061a20cbe511915d8b282bb269fa4a3e1befbca347', 'fr': '89710ad5581b8e3f3a799c061a20cbe511915d8b282bb269fa4a3e1befbca347', 'de': 'f2470d99f888c871af2b13cb45db7644d70ab87eee9285ebae6429c7f02ed8d7', 'it': '9a6582951b4def9d5a9f23f418533e075562d536f9504269c0b10b1c10bb69cd', 'es': '7bd09bf9a7c97864e826e14b798b89de5d7bd421daccb48cd6424bc96cd490c6'}
BUILD165 = {'en': '0d13e62aeaba8aee2e8c1273f95c7f934a5710e1f7b8fe5e4fbd6bca953276ee', 'fr': '0d13e62aeaba8aee2e8c1273f95c7f934a5710e1f7b8fe5e4fbd6bca953276ee', 'de': 'de2821677de535cf7f17a6137bf7ad28a4c3086b7ff98c87c09b32fc63b10a5b', 'it': 'aea4881faf67e95aeeba2faf66815d537e1fd9aa6f4661bd0ea92f82c5fd1b55', 'es': 'cab76dfb276caa4b4a21b4a60d7081a0956e4c2d2b64d867b302db4605bc448c'}
BUILD166 = {'en': '4086ca56e9b280b82c69b51867e85b8f1d15b07301f8b61d0967f2b181b1ffcc', 'fr': '4086ca56e9b280b82c69b51867e85b8f1d15b07301f8b61d0967f2b181b1ffcc', 'de': '41d0abe98c3ce68d3a2dcb39b27dca58d5896dab2c5af56a4699aff960037ee9', 'it': '60a84958aed8d05f870ab09c6ccea1f490762d5ee4d4274bfd56598e117822a7', 'es': 'ca584dd3c8453dbe7d739096e5f03fc2cad55aea3c6810955d1c334e37c19e6b'}
BUILD167 = {'en': '09ac55677ada88043030c68ce99e2cb213a1addaccee8aa7342b408448b45075', 'fr': '09ac55677ada88043030c68ce99e2cb213a1addaccee8aa7342b408448b45075', 'de': 'a60e394a429547dac1e727a4334dff87514651d8cc40ed9958cb0c4948631d93', 'it': '39cef6d86d9eb64d0c6e5cea4cbc7c1e717ed48764835a88dc3e2d510bd71c04', 'es': '26942bcc2d9e4768b021db31889fbc519647a18eae7412c4f7889178ded3c43e'}
BUILD168 = {'en': '699add2485b996a072ba6367e43d1f09c8ac844e85bf61b7d9da90e3d1b6ba81', 'fr': '699add2485b996a072ba6367e43d1f09c8ac844e85bf61b7d9da90e3d1b6ba81', 'de': '07d391ee084892eb79e24b08beff3187a6b7a2f60a889cd652de7c7c1477545e', 'it': 'd6395c66e2cdc89391edb61d96607b919ac87a7e2f7087b4a8f1489f0547570b', 'es': 'e0d21ff01db72b32e33ac7658547e0699ab3ccc649da25e2f496118c63874835'}
BUILD169 = {'en': '8132f6d3e7f68aeffa84b0617e793f44df5643359a0777e902dd7c0d3adafe3b', 'fr': '8132f6d3e7f68aeffa84b0617e793f44df5643359a0777e902dd7c0d3adafe3b', 'de': 'da3355d65f64f18388e52c1aac40fae68032a82efc44abbe768499abad506653', 'it': 'adec5cfadc1e1aced6b4be5520483f817ccb10071695e3e15e27ae5e0b9c9875', 'es': '4497a0083108847fea6b3b6a325f9e86ed2d891ac1d4316c3d3f2a72c9d8d38c'}
BUILD170 = {'en': '15972c927c30519dc23a4f604047ddf97f21f49a4711554b2143023947041a12', 'fr': '15972c927c30519dc23a4f604047ddf97f21f49a4711554b2143023947041a12', 'de': 'dade659a7ee327d6b5e0e6c4667fe8b3bcf4cb10dfa7ce432cdc3e4d62c776fc', 'it': '13088b8f03b19647417cd9b1ac0f260905ddbf8115ebcaf856f48af0574040a2', 'es': 'b39c112db504e091f15919a79d14243e465391e247e0c28d41fcf5b3c4785cb7'}
BUILD171 = {'en': '36b81aa1d81c2cea1c0d5068586f454560d98d50c770c3727a45734578e1e93f', 'fr': '36b81aa1d81c2cea1c0d5068586f454560d98d50c770c3727a45734578e1e93f', 'de': 'cc5c6ee404c02b58836ab2a9309ed60d491c302deee0ec4a8a614f49f564cfb6', 'it': '9178c0b2ccc482bd0ee038a61ffddc2e2a17da1e08c6bbea1e44f27e0d6af7df', 'es': '62023f7ef56f6862f0ed06fc2fc9fed0ef073b4d3e18a98a2dff62b0097fdda5'}
NEWEST = max(int(name[5:]) for name in globals() if name.startswith("BUILD"))


def check(path, expected=None):
    with path.open("rb") as f:
        digest = hashlib.file_digest(f, "sha256").hexdigest()
    if expected and digest != expected:
        raise ValueError(f"{path.name}: expected SHA-256 {expected}, got {digest}")
    return digest


def finish(number, image, args):
    """The end of a build from 163 on. Its number is also the one that consoles compare before a visit."""
    multiplayer.version(image, mod, number)
    print(number, args.language, check(image, None if args.custom else globals()[f"BUILD{number}"][args.language]))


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


SINCE_163 = (    # What each build after 163 changes
    (164, lambda image, zig, tmp, asks: abilities.apply164(image, mod)),
    (165, lambda image, zig, tmp, asks: level_ups.apply(image, zig, tmp, mod, asks)),
    (166, lambda image, zig, tmp, asks: followers.apply(image, zig, tmp, mod)),
    (167, lambda image, zig, tmp, asks: opening_clouds.apply(image, mod)),
    (168, lambda image, zig, tmp, asks: spell_names.apply(image, mod)),
    (169, lambda image, zig, tmp, asks: page_texts.apply(image, zig, tmp, mod, asks)),
)


def difficulties_and_friends(number, image, clean, zig, tmp, language, written, pages):
    """Build 162's changes to 161, and since 163 also what playing with friends needs. Gives back where its questions are."""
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
    boss_brain.apply(image, zig, tmp, mod, written["asks"])
    boss_endgame.apply(image, zig, tmp, mod)
    abilities.apply(image, zig, tmp, mod, written["asks"], language)
    if number > 162:
        friends.apply(image, zig, tmp, mod, written["asks"])
        together.apply(image, zig, tmp, mod)
        consoles.apply(image, zig, tmp, mod)
    return written["asks"]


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
        # 163 has changes of its own in what 162 changes. So 162 is only made to check it, and 163 starts from 161 too.
        earlier = tmp / "161.nds"
        shutil.copyfile(image, earlier)
        difficulties_and_friends(162, image, clean, zig, tmp, args.language, written, pages)
        print("162", args.language, check(image, None if args.custom else BUILD162[args.language]))
        shutil.copyfile(earlier, image)
        asks = difficulties_and_friends(163, image, clean, zig, tmp, args.language, written, pages)
        finish(163, image, args)
        for number, change in SINCE_163:
            change(image, zig, tmp, asks)
            finish(number, image, args)
        # 170 has a longer Modifiers menu. All of this is connected to the menu, so it's done again from 161 on.
        earlier.replace(image)
        asks = difficulties_and_friends(170, image, clean, zig, tmp, args.language, written, pages)
        for _, change in SINCE_163:
            change(image, zig, tmp, asks)
        quest_bubbles.move(image, mod)
        quest_bubbles.hide(image, mod)
        quest_bubbles.scrolls(image, mod)
        quest_looks.apply(image, mod)
        finish(170, image, args)
        scene_guests.apply(image, mod)
        finish(171, image, args)
        battle_texts.apply(image, clean, mod)
        finish(167, image, args)
        if multiplayer.version(image, mod) != NEWEST:
            raise ValueError(f"Build {NEWEST} has to end with finish({NEWEST}, image, args)")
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
    parser.add_argument("--language", choices=tuple(BUILD171), default="en", help="Match the DS firmware language")
    parser.add_argument("--zig", default="zig")
    parser.add_argument("--xdelta", default="xdelta3")
    parser.add_argument("--work", type=Path, help="Existing folder for temporary files")
    parser.add_argument("--custom", action="store_true",
                        help="Use customize.py and allow changed 127/128/129/130/137/138/139/140/141/142/143/144/145/146/147/148/149/150/151/152/153/154/155/156/157/158/159/160/161/162/163/164/165/166/167/168/169/170/171 output hashes")
    try:
        run(parser.parse_args())
    except (OSError, ValueError, subprocess.CalledProcessError) as err:
        sys.exit(str(err))
