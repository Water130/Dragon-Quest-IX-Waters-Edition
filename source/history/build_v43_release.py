# Historical Water’s Edition patch source. See README.md in this directory.
from preimages import expected_hex
"""Build v43 candidate ROM on top of installed v42:
  Part A — CRITICAL 6-to-3 Ally-Death & Stack-Overflow Fixes:
    When any ally in physical slots 0..3 dies (e.g. Ally3 phys 2) or 233/234 is placed in slots 0..3,
    party6_order.py sorts living members first and coffins last, shifting 233/234 into legacy [save+0xf78..0xf7b]
    and pushing dead 0..3 members to SIDE[4..5]. Five remaining legacy 4-entry loops caused:
      1) ov17 0x021B7670..0x021B769C (PRIMARY BUG): Battle Entry Loop B wrote OOB at [sp+0x18+233] and left
         flags[dead]=0, making FULL_PARTY/ENROLL fail and collapsing battle to vanilla 3 members!
      2) ov17 0x021B761C..0x021B7654: Battle Entry Loop A only registered legacy 4 entries (skipped SIDE[4..5]).
      3) ov17 0x0219720C..0x02197238: Field nearby-char check wrote 32-bit OOB at [sp+233*4 = sp+0x3A4]!
      4) ov0  0x02164D94..0x02164DD4: Battle Init [rec+0x87]=1 loop skipped SIDE[4..5] (dead Ally3 on surprise).
      5) arm9 0x02086F00 -> sec[4]:0x023D5660: Global is_actor_in_party now checks SIDE[0..count-1] when valid.
    Patches 1-4 fit 100% in-place by calling existing resident GET_PARTY_LIST (sec[4]:0x023D53E8).

  Part B — Reworked Zap Line VFX/Cameras/SFX, Pluie de météorites (554), & Fixed Trou d'air (300) / Flammenmasse (298):
    - Replace Zam debuff SFX (124) on Zap spells with pure thunder SFX (209 SEQ_SP_t0130 / 211 SEQ_SP_t0150).
    - 946 Éclair:      sp013.bact (1 enemy)     + em0710.chr + SFX 209
    - 947 Superéclair: sp016.bact (group wide camera + bolt on EVERY enemy in group!) + em0710.chr + SFX 211
    - 948 Mégaéclair:  sp023.bact (all enemies wide camera + sky darken + shake!)     + em0720.chr + SFX 211
    - 554 Pluie de météorites / Meteor Shower (formerly Désastre):
        Renamed in actdt_b_*.nat + actexp_*.nat, spell incantation bit w[4]|=1 set so caster plays full
        magic circle incantation, sp023.bact + b111060.chr + Corvus meteor SFX 813 (installed in actspl & actskl).
    - 300 Trou d'air:    sp020.bact (all enemies wind camera) + em0330.chr (vacuum vortex, fixes ice sword) + SFX 135
    - 298 Flammenmasse:  sp023.bact (all enemies wide camera) + em0030.chr (giant inferno, fixes tiny Frizz) + SFX 123
    - Clean authentic SFX & AoE cameras on remaining showcase skills (234->650, 553->707, 556->sp023+814, 565->652).
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import extract_skill_text as est
import ndspy.code
import ndspy.fnt
import ndspy.narc
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from build_v40_release import repack_gp2
from build_v42_release import add_narc_files_fixed
from inspect_rom import ROM as ORIG_ROM
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V42_SHA256 = "077ea4cd606ebf76b379cdfcdfd529c2869016560f1545940a7671831be455d3"
OUT_DIR = ROOT / "build" / "party6" / "v43_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v43 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

GET_PARTY_LIST = 0x023D53E8
SIDE = 0x023DBF00
IS_ACTOR_IN_PARTY_HOOK = 0x023D5660  # verified 160-byte zero run in sec[4] (0x023D5660..0x023D5700)

# (aid, archives_tuple, bact_tpl, vfx_chr, sfx_id)
V43_BACTS = [
    # Permanent Priest Zap line (pure thunder SFX, proper single / group / all-enemies cameras!)
    (946, ("actspl",), "sp013.bact", "effect/em0710.chr", 209),  # Éclair / Zap (1 enemy, thunderbolt)
    (947, ("actspl",), "sp016.bact", "effect/em0710.chr", 211),  # Superéclair / Zapple (group camera + bolt per target!)
    (948, ("actspl",), "sp023.bact", "effect/em0720.chr", 211),  # Mégaéclair / Kazap (all-foes camera + sky darken!)
    # 554 Désastre -> Pluie de météorites / Meteor Shower (full spell incantation + wide AoE camera + meteors!)
    (554, ("actspl", "actskl"), "sp023.bact", "effect/b111060.chr", 813),
    # Fixed Trou d'air (300) & Flammenmasse (298)
    (300, ("actskl",), "sp020.bact", "effect/em0330.chr", 135),  # Trou d'air: huge vacuum vortex (no more ice sword!)
    (298, ("actspl",), "sp023.bact", "effect/em0030.chr", 123),  # Flammenmasse: giant blazing fireball AoE (no more tiny Frizz!)
    # Remaining showcase skills with proper cameras & authentic SFX (zero Zam 124!)
    (234, ("actskl",), "sp013.bact", "effect/z024010.chr", 650),  # Paralaser
    (553, ("actskl",), "sp023.bact", "effect/b110060.chr", 707),  # Péplume
    (556, ("actskl",), "sp023.bact", "effect/b111070.chr", 814),  # Colère des dieux (reach=3 -> wide AoE camera!)
    (565, ("actskl",), "sp023.bact", "effect/eb2010.chr", 652),   # Basta la vista
]


def make_bact_v43(tpl_bytes: bytes, new_chr: str, new_sfx: int) -> bytes:
    """Replace string 0 (effect/*.chr), relocate ALL subsequent string offsets, and patch the 0x0045 SFX pair."""
    str_off = struct.unpack_from("<I", tpl_bytes, 4)[0]
    code = bytearray(tpl_bytes[:str_off])
    str_tbl = tpl_bytes[str_off:]
    first_nul = str_tbl.index(0)
    old_chr = str_tbl[:first_nul].decode("ascii")
    assert old_chr.startswith("effect/") and old_chr.endswith(".chr"), old_chr

    # 1. Patch the 0x0045 (play SFX archive) instruction pair (05020045 <sfx> <sfx>)
    sfx_hits = []
    for off in range(8, str_off - 8, 4):
        w0, w1, w2 = struct.unpack_from("<III", code, off)
        if w0 == 0x05020045 and w1 == w2 and 80 <= w1 <= 935:
            sfx_hits.append((off, w1))
    assert len(sfx_hits) == 1, f"Expected unique 0x0045 SFX opcode in template, got {sfx_hits}"
    sfx_off, old_sfx = sfx_hits[0]
    struct.pack_into("<II", code, sfx_off + 4, new_sfx, new_sfx)

    # 2. Parse all subsequent string offsets and relocate their code references if length changes
    raw_strs = str_tbl.rstrip(b"\xff")
    sub_offs = []
    pos = first_nul + 1
    while pos < len(raw_strs):
        end = raw_strs.index(0, pos)
        sub_offs.append((pos, raw_strs[pos:end].decode("ascii")))
        pos = end + 1

    tail = str_tbl[first_nul + 1 :]
    new_chr_b = new_chr.encode("ascii") + b"\x00"
    delta = len(new_chr_b) - (first_nul + 1)

    if delta != 0:
        for old_off, s in sub_offs:
            hits = [i for i in range(8, str_off, 4) if struct.unpack_from("<I", code, i)[0] == old_off]
            assert len(hits) == 1, f"Expected unique code ref to string {s!r} (off={old_off}), got {hits}"
            struct.pack_into("<I", code, hits[0], old_off + delta)

    new_str = bytearray(new_chr_b + tail)
    while new_str and new_str[-1] == 0xFF:
        new_str.pop()
    while (len(code) + len(new_str)) % 16 != 0:
        new_str.append(0xFF)
    return bytes(code) + bytes(new_str)


def patch_overlay(overlays: dict, rom: ndspy.rom.NintendoDSRom, ov_id: int, patches: list[tuple[int, bytes, bytes]]) -> None:
    ov = overlays[ov_id]
    buf = bytearray(ov.data)
    for addr, expected, new_code in patches:
        assert len(expected) == len(new_code), (hex(addr), len(expected), len(new_code))
        off = addr - ov.ramAddress
        actual = bytes(buf[off : off + len(expected)])
        assert actual == expected, f"ov{ov_id} mismatch at {hex(addr)}: got {actual.hex()}, expected {expected.hex()}"
        buf[off : off + len(new_code)] = new_code
    ov.data = bytes(buf)
    rom.files[ov.fileID] = ov.save(compress=True)


def build_death_fix_patches() -> tuple[list, list, tuple[int, bytes, bytes], tuple[int, bytes]]:
    # 1. ov17 0x021B761C..0x021B7654 (56B): Battle Entry Loop A
    ov17_loop_a_old = bytes.fromhex(
        expected_hex(56, "2ae8e141e08af9bea6dd77e7f9b42ac377eb6025fe935e193c42d39017d0feb5")
    )
    ov17_loop_a_new = asm(
        f"""
        bl {GET_PARTY_LIST}
        mov r8, r0
        mov r9, r1
      loop:
        subs r9, r9, #1
        blt 0x021b7654
        ldrb r1, [r8, r9]
        mov r0, r5
        bl 0x0200fe00
        cmp r0, #0
        ldrhne r1, [r10, #0x24]
        movne r2, #1
        blne 0x02053f8c
        b loop
        nop
        """,
        0x021B761C,
    )
    assert len(ov17_loop_a_new) == 56, len(ov17_loop_a_new)

    # 2. ov17 0x021B7670..0x021B769C (44B): Battle Entry Loop B (PRIMARY 6-to-3 & sp+0x101 OOB FIX!)
    ov17_loop_b_old = bytes.fromhex(
        expected_hex(44, "6412f2e22a33ec81d7fc765a6dd5fc951ceb06e26fc8763faeea5052ef614334")
    )
    ov17_loop_b_new = asm(
        f"""
        bl {GET_PARTY_LIST}
        add r2, sp, #0x18
        mov r3, #1
      loop:
        subs r1, r1, #1
        blt 0x021b769c
        ldrb ip, [r0, r1]
        cmp ip, #4
        strblo r3, [r2, ip]
        b loop
        nop
        nop
        """,
        0x021B7670,
    )
    assert len(ov17_loop_b_new) == 44, len(ov17_loop_b_new)

    # 3. ov17 0x0219720C..0x02197238 (44B): Field Nearby Check (sp+0x3A4 932-byte OOB FIX!)
    ov17_field_old = bytes.fromhex(
        expected_hex(44, "72885972bea5a79e1a71de0011f1072059335f54815bfbacb8502d08b718fe2b")
    )
    ov17_field_new = asm(
        f"""
        bl {GET_PARTY_LIST}
        add r2, sp, #0
        mov r3, #1
      loop:
        subs r1, r1, #1
        blt 0x02197238
        ldrb ip, [r0, r1]
        cmp ip, #4
        strlo r3, [r2, ip, lsl #2]
        b loop
        nop
        nop
        """,
        0x0219720C,
    )
    assert len(ov17_field_new) == 44, len(ov17_field_new)

    ov17_patches = [
        (0x021B761C, ov17_loop_a_old, ov17_loop_a_new),
        (0x021B7670, ov17_loop_b_old, ov17_loop_b_new),
        (0x0219720C, ov17_field_old, ov17_field_new),
    ]

    # 4. ov0 0x02164D94..0x02164DD4 (64B): Battle Init [rec+0x87]=1 Loop
    ov0_init_old = bytes.fromhex(
        expected_hex(64, "5788fd4d067073e9f301dd01399684d9cfce0abb117ea41d1e5ce0ea20ec8c5a")
    )
    ov0_init_new = asm(
        f"""
        bl {GET_PARTY_LIST}
        mov r5, r0
        mov r4, r1
        mov r8, #0
        add r9, r10, #0x760
      loop:
        cmp r8, r4
        bge 0x02164dd4
        ldrb r2, [r5, r8]
        mov r1, #1
        add r0, r9, #0x3000
        bl 0x0217feb0
        add r8, r8, #1
        b loop
        nop
        nop
        nop
        """,
        0x02164D94,
    )
    assert len(ov0_init_new) == 64, len(ov0_init_new)
    ov0_patches = [(0x02164D94, ov0_init_old, ov0_init_new)]

    # 5. arm9 0x02086F00 -> sec[4]:0x023D5660: Global is_actor_in_party SIDE-aware
    arm9_hook_old = asm("mov r3, #0", 0x02086F00)
    arm9_hook_new = asm(f"b {IS_ACTOR_IN_PARTY_HOOK}", 0x02086F00)
    sec4_code = asm(
        f"""
        ldr r2, ={SIDE}
        ldrb r3, [r2, #7]
        cmp r3, #1
        bne fallback
        ldrb r3, [r2, #6]
        cmp r3, #6
        bhi fallback
        b scan
      fallback:
        ldrb r3, [r0, #0xf7c]
        add r2, r0, #0xf00
        add r2, r2, #0x78
      scan:
        subs r3, r3, #1
        blt absent
        ldrb ip, [r2, r3]
        cmp r1, ip
        bne scan
        mov r0, #1
        bx lr
      absent:
        mov r0, #0
        bx lr
        .ltorg
        """,
        IS_ACTOR_IN_PARTY_HOOK,
    )
    assert len(sec4_code) <= 0xA0, len(sec4_code)

    return ov17_patches, ov0_patches, (0x02086F00, arm9_hook_old, arm9_hook_new), (IS_ACTOR_IN_PARTY_HOOK, sec4_code)


def patch_actdt_b_meteor(cur_gp2: bytes) -> bytes:
    """Rename 554 Désastre -> Pluie de météorites (FR) / Meteor Shower (EN/others) and set spell bit w[4]|=1."""
    _, entries = est.archive(cur_gp2)
    emap = dict(entries)
    replacements = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actdt_b_{lang}.nat"
        raw = emap[nm]
        hdr = struct.unpack_from("<I", raw, 0)[0]
        n = hdr & 4095
        str_len = hdr >> 12
        recs_raw = bytearray(raw[4 : 4 + 60 * n])
        strs = bytearray(raw[4 + 60 * n :])
        assert len(strs) == str_len

        found = False
        for i in range(n):
            w = list(struct.unpack_from("<15I", recs_raw, i * 60))
            if (w[1] & 4095) == 554:
                new_name = "Pluie de m<'e>t<'e>orites" if lang == "fr" else "Meteor Shower"
                name_off = len(strs)
                strs.extend(new_name.encode("utf-8") + b"\x00")
                w[0] = name_off
                # Set spell flags + magic-circle incantation bit (w[4] bit 0 & bit 10, w[6] 0x2000 instead of 0x1000)
                w[4] = (w[4] & ~0x0800) | 0x0401
                w[6] = (w[6] & ~0x3000) | 0x2000
                struct.pack_into("<15I", recs_raw, i * 60, *w)
                found = True
                break
        assert found, f"aid 554 not found in {nm}"

        while len(strs) % 4 != 0:
            strs.append(0)
        new_hdr = (n & 4095) | (len(strs) << 12)
        replacements[nm] = struct.pack("<I", new_hdr) + bytes(recs_raw) + bytes(strs)
    return repack_gp2(cur_gp2, replacements)


def patch_actexp_meteor(cur_gp2: bytes) -> bytes:
    """Update 554 description to Pluie de météorites / Meteor Shower (FR + EN/others)."""
    _, entries = est.archive(cur_gp2)
    emap = dict(entries)
    replacements = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(emap[nm])
        if lang == "fr":
            tbl["554"] = "Invoque une pluie de m<'e>t<'e>orites. <PLTT=7>0 PM (test)<PLTT=15>"
        else:
            tbl["554"] = "Calls down a rain of meteors. <PLTT=7>0 MP (test)<PLTT=15>"
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        replacements[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, replacements)


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V42_SHA256, f"Expected installed v42 ({EXPECTED_V42_SHA256}), got {base_sha}"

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
    bact_summary = []
    for aid, arcs, tpl_name, vfx_chr, sfx_id in V43_BACTS:
        blob = make_bact_v43(tpl_cache[tpl_name], vfx_chr, sfx_id)
        fname = f"sp{aid:03d}.bact"
        for arc in arcs:
            if arc == "actspl":
                new_spl[fname] = blob
            else:
                new_skl[fname] = blob
        bact_summary.append(dict(aid=aid, archives=list(arcs), template=tpl_name, vfx_chr=vfx_chr, sfx=sfx_id, size=len(blob)))

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))

    # Part A: Death-bug & stack-overflow fixes
    ov17_patches, ov0_patches, (a9_addr, a9_old, a9_new), (s4_addr, s4_code) = build_death_fix_patches()
    overlays = rom.loadArm9Overlays()
    patch_overlay(overlays, rom, 17, ov17_patches)
    patch_overlay(overlays, rom, 0, ov0_patches)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s0_buf = bytearray(s0.data)
    s0_off = a9_addr - s0.ramAddress
    assert bytes(s0_buf[s0_off : s0_off + len(a9_old)]) == a9_old, "arm9 0x02086F00 mismatch"
    s0_buf[s0_off : s0_off + len(a9_new)] = a9_new
    s0.data = bytes(s0_buf)

    s4 = arm9.sections[4]
    s4_buf = bytearray(s4.data)
    s4_off = s4_addr - s4.ramAddress
    assert all(b == 0 for b in s4_buf[s4_off : s4_off + len(s4_code)]), "sec[4] hook space not zero"
    s4_buf[s4_off : s4_off + len(s4_code)] = s4_code
    s4.data = bytes(s4_buf)
    rom.arm9 = arm9.save(compress=True)

    # Part B: Reworked .bact NARCs + 554 Pluie de météorites metadata
    fixed_spl = add_narc_files_fixed(orig_actspl, new_spl)
    fixed_skl = add_narc_files_fixed(orig_actskl, new_skl)
    rom.setFileByName("data/skill/actspl.nsarc", fixed_spl)
    rom.setFileByName("data/skill/actskl.nsarc", fixed_skl)
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_meteor(bytes(rom.getFileByName("data/prm/actdt_b.gp2"))))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_meteor(bytes(rom.getFileByName("data/prm/actexp.gp2"))))

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        death_fixes=dict(
            ov17_loop_a="0x021b761c..0x021b7654",
            ov17_loop_b="0x021b7670..0x021b769c",
            ov17_field_oob="0x0219720c..0x02197238",
            ov0_battle_init="0x02164d94..0x02164dd4",
            arm9_is_actor_in_party="0x02086f00 -> 0x023d5660",
        ),
        bacts=bact_summary,
        actspl_header=fixed_spl[:8].hex(),
        actskl_header=fixed_skl[:8].hex(),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
