# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v45 candidate ROM on top of installed v44:
  Fix SFX and VFX glitches reported by user on v43/v44:
    1. 946 Éclair (sp013.bact) & 947 Superéclair (sp016.bact):
       Move SFX trigger BEFORE the 0x003d per-target loop and switch opcode 0x0047 -> 0x0046
       (matching sp023.bact / sp072.bact / sp074.bact) so thunder SFX 209 & 211 play once cleanly
       without 0x0047 per-target stacking/clipping!
    2. 298 Flammenmasse (sp023.bact + 123 SEQ_SP_m0030):
       Switch 0x0046 sub-index 0 (quiet charge-up SE_SP_m0030) -> 1 (inferno explosion SE_SP_m0031)!
    3. 553 Péplume (sp023.bact):
       Replace b110060.chr (boss casting circle!) with b110010.chr (Corvus Form 1 real AoE attack)
       + SFX 809 (SEQ_SP_b110b) sub=1!
    4. 234 Paralaser (sp013.bact):
       Replace z024010.chr (tiny hit spark) with z024011.chr (laser beam) + clean 0x0046 SFX 650!
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import ndspy.narc
import ndspy.rom
from build_v42_release import add_narc_files_fixed
from build_v43_release import make_bact_v43
from inspect_rom import ROM as ORIG_ROM
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V44_SHA256 = "db38f6023eb910a65a225d28d7d77fa63ba99ca31566972962d65fa8117d6c90"
OUT_DIR = ROOT / "build" / "party6" / "v45_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v45 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

# (aid, archives, tpl, vfx_chr, sfx_id, sfx_sub)
V45_BACTS = [
    (946, ("actspl",), "sp013.bact", "effect/em0710.chr", 209, 0),  # Éclair (clean 0x0046 before target loop!)
    (947, ("actspl",), "sp016.bact", "effect/em0710.chr", 211, 0),  # Superéclair (clean 0x0046 once before target loop!)
    (948, ("actspl",), "sp023.bact", "effect/em0720.chr", 211, 0),  # Mégaéclair (unchanged, already clean)
    (554, ("actspl", "actskl"), "sp023.bact", "effect/b111060.chr", 813, 0),  # Pluie de météorites
    (300, ("actskl",), "sp020.bact", "effect/em0330.chr", 135, 0),  # Trou d'air (future Ultratornade)
    (298, ("actspl",), "sp023.bact", "effect/em0030.chr", 123, 1),  # Flammenmasse: SE_SP_m0031 explosion (sub=1)!
    (234, ("actskl",), "sp013.bact", "effect/z024011.chr", 650, 0), # Paralaser: actual laser beam + clean 0x0046!
    (553, ("actskl",), "sp023.bact", "effect/b110010.chr", 809, 1), # Péplume: real attack VFX (not casting circle!)
    (556, ("actskl",), "sp023.bact", "effect/b111070.chr", 814, 0), # Colère des dieux
    (565, ("actskl",), "sp023.bact", "effect/eb2010.chr", 652, 0),  # Basta la vista (frost breath in vanilla)
]


def make_bact_v45(tpl_name: str, tpl_bytes: bytes, new_chr: str, sfx_id: int, sfx_sub: int) -> bytes:
    blob = bytearray(make_bact_v43(tpl_bytes, new_chr, sfx_id))
    if tpl_name == "sp013.bact":
        # Original 0xa4..0xb8 (20 B):
        #   0xa4: ff00003d
        #   0xa8: 01010042 00000064
        #   0xb0: 01010047 00000000
        # Reorder to fire 0x0046 [sfx_sub] ONCE right before 0x003d (exact same 20 B, zero offset shift!):
        orig = struct.pack("<5I", 0xFF00003D, 0x01010042, 0x00000064, 0x01010047, 0x00000000)
        assert bytes(blob[0xA4:0xB8]) == orig, blob[0xA4:0xB8].hex()
        blob[0xA4:0xB8] = struct.pack("<5I", 0x01010046, sfx_sub, 0xFF00003D, 0x01010042, 0x00000064)
    elif tpl_name == "sp016.bact":
        # Original 0xa4..0xbc (24 B):
        #   0xa4: ff00003d
        #   0xa8: 05020037 ffffffff ffffffff
        #   0xb4: 01010047 00000000
        # Reorder to fire 0x0046 [sfx_sub] ONCE right before 0x003d (exact same 24 B, zero offset shift!):
        orig = struct.pack("<6I", 0xFF00003D, 0x05020037, 0xFFFFFFFF, 0xFFFFFFFF, 0x01010047, 0x00000000)
        assert bytes(blob[0xA4:0xBC]) == orig, blob[0xA4:0xBC].hex()
        blob[0xA4:0xBC] = struct.pack("<6I", 0x01010046, sfx_sub, 0xFF00003D, 0x05020037, 0xFFFFFFFF, 0xFFFFFFFF)
    elif tpl_name == "sp023.bact":
        # 0xac: 01010046 <sub_idx>
        assert struct.unpack_from("<II", blob, 0xAC) == (0x01010046, 0)
        struct.pack_into("<I", blob, 0xB0, sfx_sub)
    elif tpl_name == "sp020.bact":
        assert struct.unpack_from("<II", blob, 0xCC) == (0x01010046, 0)
        struct.pack_into("<I", blob, 0xD0, sfx_sub)
    else:
        raise ValueError(tpl_name)
    return bytes(blob)


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V44_SHA256, f"Expected installed v44 ({EXPECTED_V44_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    spl_narc = ndspy.narc.NARC(orig_actspl)
    tpl_cache = {
        fn: bytes(spl_narc.files[spl_narc.filenames.idOf(fn)])
        for fn in ("sp013.bact", "sp016.bact", "sp020.bact", "sp023.bact")
    }

    new_spl = {}
    new_skl = {}
    summary = []
    for aid, arcs, tpl_name, vfx_chr, sfx_id, sfx_sub in V45_BACTS:
        blob = make_bact_v45(tpl_name, tpl_cache[tpl_name], vfx_chr, sfx_id, sfx_sub)
        fname = f"sp{aid:03d}.bact"
        for arc in arcs:
            if arc == "actspl":
                new_spl[fname] = blob
            else:
                new_skl[fname] = blob
        summary.append(dict(aid=aid, template=tpl_name, vfx_chr=vfx_chr, sfx=sfx_id, sub=sfx_sub))

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))
    fixed_spl = add_narc_files_fixed(orig_actspl, new_spl)
    fixed_skl = add_narc_files_fixed(orig_actskl, new_skl)
    rom.setFileByName("data/skill/actspl.nsarc", fixed_spl)
    rom.setFileByName("data/skill/actskl.nsarc", fixed_skl)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        bacts=summary,
        actspl_header=fixed_spl[:8].hex(),
        actskl_header=fixed_skl[:8].hex(),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
