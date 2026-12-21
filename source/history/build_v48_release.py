# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v48 release ROM cleanly on top of clean v47 rollback:
  1. Recalibrate 949 Pluie de météorites / Meteor Shower (slot 66) as intermediate tier:
       Sage Lv 44, 22 PM, Earth, all foes, 100% PMag + 50% PSoin (220..999 -> 145..520).
  2. Add permanent 952 Météore / Meteor (dedicated player ID 952, save-persistent slot 69 inside
     DQ9's 9-byte = 72-bit save bitfield; vanilla enemy 556 Colère des dieux stays 100% UNTOUCHED!):
       Sage Lv 58, 34 PM, Earth, all foes, 100% PMag + 50% PSoin (280..999 -> 220..790),
       full magic-circle spell incantation + wide AoE camera + authentic SFX bank 813 (rumble sub 0 +
       shattering impact sub 1) + staggered per-target effect/b111070.chr eruption (250 ms stagger,
       850 ms full display).
  3. Extend spell slot cap 0x45 (69) -> 0x46 (70) in arm9 + sec[7] table.
  4. Optional `--preview-meteor`: grants ONLY 952 Météore at temporary 0 PM on Ally4 (1) & Ally5 (233)
     for immediate player testing (Éclair/Superéclair/Mégaéclair & 949..951 & 556 are 100% clean!).
"""
import argparse
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "vendor"))

import extract_skill_text as est
import ndspy.narc
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from build_v40_release import repack_gp2
from build_v42_release import add_narc_files_fixed
from inspect_rom import ROM as ORIG_ROM, tagged
from install_party6 import sha

CLEAN_V47_ROM = ROOT / "build" / "rollback" / "Dragon Quest IX - Water Mod v47.nds"
EXPECTED_V47_SHA256 = "f2d40fbc071d66a98bd0c3d598f2c09dd1f03e41f48596683e52365a04281d8b"
OUT_DIR = ROOT / "build" / "party6" / "v48_release"

SEC7_EXTRA_SPELLS = 0x023D1A34   # existing 4-slot table + get_entry + get_count in sec[7]
ZAP_TABLE_ADDR = 0x023D4F98      # existing 946..948 rows in sec[5]
EXTRA_DUAL_TABLE = 0x023D3438    # 72B in sec[5] -> holds 3 x 20B = 60B for 949, 950, 952
DUAL_SEARCH_SEC5 = 0x023D4710    # 240B pure zero pad in sec[5] (0x023D4710..0x023D4800)
PREVIEW_HAS_SPELL = 0x023D1DB0   # 48B in sec[7] (< 0x023D1E00 runtime area), preview-only!

EXTRA_DUAL_ROWS = [
    # (aid, lo, hi, base, peak) -- lo/hi stored *2 (100% PMag + 50% PSoin)
    (949, 220, 999, 145, 520),  # Pluie de météorites (intermediate)
    (950, 260, 999, 185, 690),  # Ultratornade
    (952, 280, 999, 220, 790),  # Météore (ultimate)
]


def build_meteor_bact(sp023_bytes: bytes) -> bytes:
    """Build sp952.bact: sp023 wide AoE camera + full magic incantation + authentic SFX 813 (rumble + shatter)
    + Corvus-style staggered per-target effect/b111070.chr eruption (250 ms stagger, 850 ms full burst)."""
    strings = b"effect/b111070.chr\x00magic\x000\x00"
    magic_off = strings.index(b"magic\x00")
    assert magic_off == 0x13

    # Prefix 0x10..0xa0 from sp023.bact (loads slot 0x65 effect, plays caster magic incantation, darkens sky, wide AoE camera)
    prefix_words = list(struct.unpack_from("<36I", sp023_bytes, 0x10))
    assert prefix_words[0] == 0xFF000001 and prefix_words[-1] == 0x0000000B
    # CRITICAL: effect/b111070.chr\0 is 19 bytes (0x13), 1 byte longer than sp023's effect/em0220.chr\0 (0x12)!
    # Update ANIM(0x01020003, caster=7, "magic") string offset from 0x12 -> 0x13 so caster plays spell anim + cast VFX!
    assert prefix_words[20:23] == [0x01020003, 7, 0x12], f"Unexpected sp023 ANIM op: {prefix_words[20:23]}"
    prefix_words[22] = magic_off

    body_words = [
        # Authentic Corvus Colère des dieux SFX bank 813 (sub 0 = rumble, sub 1 = rock-shatter explosion)
        0x05020045, 813, 813,
        0x01010046, 0,              # rumble build-up!
        0x01010008, 300,            # 0.30 s rumble before first eruption
        # Per-target eruption loop (0x3d .. 0x3e) modeled directly after b111a.bact 0x1858..0x18ac!
        0xFF00003D,
        0x01010048, 250,            # 0.25 s stagger per target
        0x01010047, 1,              # SFX 813 sub 1: shattering rock impact on each target!
        0x01010042, 0x65,           # erupt effect/b111070.chr directly under each target!
        0x06020050, 0x3E99999A, 300,# camera shake (0.30, 300 ms)
        0x05020037, 0xFFFFFFFF, 0xFFFFFFFF,  # hit flash & damage
        0x0101003F, 850,            # 0.85 s full rock-burst hold
        0x01010041, 300,            # 0.30 s impact settle
        0x0101005F, 0,
        0x0101005D, 1,
        0xFF00003E,
        0xFF000043,
        0x01010008, 300,
        0xFF00000B,
        0xFF000002,
    ]
    all_words = prefix_words + body_words
    # Count opcodes cleanly: prefix had 17 opcodes (0x10..0x9f), body has 16 opcodes -> 33 (0x21)
    op_count = 17 + 16
    code_bytes = struct.pack(f"<{len(all_words)}I", *all_words)
    # Pad header(16B) + code to 16-byte boundary before string table
    str_base = 16 + len(code_bytes)
    pad = (-str_base) % 16
    str_base += pad
    str_len = len(strings)
    while len(strings) % 16 != 0:
        strings += b"\xFF"
    hdr = struct.pack("<4I", op_count, str_base, str_len, 3)
    return hdr + code_bytes + (b"\xFF" * pad) + strings


def patch_actdt_b_v48(cur_gp2: bytes, preview_meteor: bool) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)

    # 1. Update actdamage_b.nat: recalibrate 135 (949 Pluie: 145..520, spread=16) and append 138 (952 Météore: 220..790, spread=22)
    dmg = bytearray(cur_map["actdamage_b.nat"])
    old_cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert old_cnt == 113 and len(dmg) == 4 + 8 * old_cnt
    updated_135 = False
    for i in range(old_cnt):
        a, b = struct.unpack_from("<II", dmg, 4 + i * 8)
        if (a & 0xFF) == 135:
            a = (135 & 0xFF) | ((16 & 0x3FF) << 8)
            b = (145 & 0x3FF) | ((145 & 0x3FF) << 10) | ((520 & 0x3FF) << 20)
            struct.pack_into("<II", dmg, 4 + i * 8, a, b)
            updated_135 = True
    assert updated_135
    struct.pack_into("<I", dmg, 0, old_cnt + 1)
    a138 = (138 & 0xFF) | ((22 & 0x3FF) << 8)
    b138 = (220 & 0x3FF) | ((220 & 0x3FF) << 10) | ((790 & 0x3FF) << 20)
    dmg.extend(struct.pack("<II", a138, b138))
    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Update all 5 actdt_b_*.nat tables: recalibrate 949 (22 PM, lo=220), append 952 Météore / Meteor!
    meteor_mp = 0 if preview_meteor else 34
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actdt_b_{lang}.nat"
        raw = cur_map[nm]
        hdr = struct.unpack_from("<I", raw, 0)[0]
        n = hdr & 4095
        str_len = hdr >> 12
        recs = bytearray(raw[4 : 4 + 60 * n])
        strs = bytearray(raw[4 + 60 * n :])
        assert len(strs) == str_len

        by_aid = {}
        for i in range(n):
            w = list(struct.unpack_from("<15I", recs, i * 60))
            aid = w[1] & 4095
            if aid == 949:
                w[1] = (949 & 4095) | ((220 & 1023) << 12) | ((999 & 1023) << 22)
                w[2] = (w[2] & ~0xFF) | 22  # 22 PM intermediate tier
                struct.pack_into("<15I", recs, i * 60, *w)
            by_aid[aid] = w
        assert max(by_aid) == 951

        # Append 952 Météore / Meteor cloned from 23 (Mégabang -> full magic incantation w[6]=0x22020)
        w = list(by_aid[23])
        name_str = "M<'e>t<'e>ore" if lang == "fr" else "Meteor"
        name_off = len(strs)
        strs.extend(name_str.encode("utf-8") + b"\x00")
        w[0] = name_off
        w[1] = (952 & 4095) | ((280 & 1023) << 12) | ((999 & 1023) << 22)
        w[2] = (
            (w[2] & ~((0xFF) | (0xFF << 14) | (0x1F << 22)))
            | (meteor_mp & 0xFF)
            | ((138 & 0xFF) << 14)
            | ((5 & 0x1F) << 22)  # Earth element
        )
        w[4] = 0x7411
        w[5] = (w[5] & 0x0FFFFFFF) | ((3 & 0xF) << 28)  # all foes
        w[7] = (w[7] & ~0x3FFF) | (2999 & 0x3FFF)
        recs.extend(struct.pack("<15I", *w))

        while len(strs) % 4 != 0:
            strs.append(0)
        new_n = n + 1
        replacements[nm] = struct.pack("<I", (new_n & 4095) | (len(strs) << 12)) + bytes(recs) + bytes(strs)

    return repack_gp2(cur_gp2, replacements)


def patch_actexp_v48(cur_gp2: bytes, preview_meteor: bool) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)
    reps = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        tbl["949"] = (
            "Invoque une pluie de m<'e>t<'e>orites. <PLTT=7>PMag+PSoin 145-520<PLTT=15>"
            if lang == "fr"
            else "Calls down a rain of meteors on all foes. <PLTT=7>MMig+MMend 145-520<PLTT=15>"
        )
        if preview_meteor:
            tbl["952"] = (
                "Fait jaillir un m<'e>t<'e>ore cataclysmique. <PLTT=7>PMag+PSoin 220-790 (Test 0 PM)<PLTT=15>"
                if lang == "fr"
                else "Summons a cataclysmic meteor on all foes. <PLTT=7>MMig+MMend 220-790 (0 MP test)<PLTT=15>"
            )
        else:
            tbl["952"] = (
                "Fait jaillir un m<'e>t<'e>ore cataclysmique. <PLTT=7>PMag+PSoin 220-790<PLTT=15>"
                if lang == "fr"
                else "Summons a cataclysmic meteor on all foes. <PLTT=7>MMig+MMend 220-790<PLTT=15>"
            )
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        reps[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, reps)


def patch_spelltable_v48(cur_raw: bytes) -> bytes:
    """Update slot 66 (949 Pluie) Sage Lv 54 -> 44 and append slot 69 (952 Météore) Sage Lv 58."""
    t = tagged(cur_raw)
    buf = bytearray(cur_raw)
    old_cnt, old_end, tail_len, unk = struct.unpack_from("<4I", buf, 0)
    term_off = old_end - 4
    assert struct.unpack_from("<I", buf, term_off)[0] == 0xFFFFFFFF

    updated_66 = False
    last103_hdr = None
    for r in t["records"]:
        if r["tag"] == 103:
            last103_hdr = struct.unpack_from("<I", buf, r["offset"])[0]
            if r["values"][0] == 11 and r["values"][1] == 66:
                struct.pack_into("<I", buf, r["offset"] + 12, 44)  # Sage Lv 54 -> 44
                updated_66 = True
    assert updated_66 and last103_hdr is not None

    new_rec = struct.pack("<IIII", last103_hdr, 11, 69, 58)  # Sage Lv 58 -> slot 69 (952 Météore)
    out = bytearray(buf[:term_off]) + new_rec + bytearray(buf[term_off:])
    struct.pack_into("<II", out, 0, old_cnt + 1, old_end + len(new_rec))
    chk = tagged(bytes(out))
    assert len(chk["records"]) == old_cnt + 1
    sage_cnt = sum(1 for r in chk["records"] if r["tag"] == 103 and r["values"][0] == 11)
    assert sage_cnt <= 20, f"Sage exceeded 20-spell cap ({sage_cnt})!"
    return bytes(out)


def build_extra_slots_70() -> bytes:
    """Rebuild SEC7_EXTRA_SPELLS (0x023D1A34) for 4 extra slots: 66..69 -> (949, 950, 951, 952)."""
    table_addr = SEC7_EXTRA_SPELLS
    get_entry_addr = SEC7_EXTRA_SPELLS + 0x10
    get_count_addr = SEC7_EXTRA_SPELLS + 0x50
    table = b"".join(struct.pack("<HH", sl, aid) for sl, aid in ((66, 949), (67, 950), (68, 951), (69, 952)))
    assert len(table) == 0x10

    get_entry = asm(
        f"""
        cmp r1, #0x42
        blt native
        cmp r1, #0x46
        bge native
        sub r2, r1, #0x42
        ldr r0, ={table_addr}
        add r0, r0, r2, lsl #2
        bx lr
      native:
        ldr ip, [r0]
        b 0x0209a9f0
        .ltorg
        """,
        get_entry_addr,
    )
    assert len(get_entry) <= 0x40
    get_count = asm(
        """
        ldr r0, [r0]
        cmp r0, #0
        ldrne r0, [r0, #0x108]
        addne r0, r0, #4
        moveq r0, #0
        bx lr
        """,
        get_count_addr,
    )
    assert len(get_count) <= 0x30
    blob = bytearray(0x80)
    blob[0x00:0x10] = table
    blob[0x10 : 0x10 + len(get_entry)] = get_entry
    blob[0x50 : 0x50 + len(get_count)] = get_count
    return bytes(blob)


def build_dual_search_v48() -> tuple[bytes, bytes]:
    """Build 3-row EXTRA_DUAL_TABLE (949, 950, 952) and clean DUAL_SEARCH in sec[5]:0x023D4710."""
    extra_table = bytearray()
    for aid, lo, hi, base, peak in EXTRA_DUAL_ROWS:
        extra_table.extend(struct.pack("<H6B6H", aid, 0, 0, 0, 0, 0, 0, lo * 2, hi * 2, base, peak, 1, 1))
    assert len(extra_table) == 60

    code = asm(
        f"""
        sub r1, r0, #0x3B0
        sub r1, r1, #2
        cmp r1, #6
        bhi 0x023D4904
        cmp r1, #5
        beq 0x023D4904
        mov r8, r1
        cmp r1, #2
        ldrls r7, ={ZAP_TABLE_ADDR}
        ldrhi r7, ={EXTRA_DUAL_TABLE}
        subhi r1, r1, #3
        cmp r1, #3
        moveq r1, #2
        add r7, r7, r1, lsl #4
        add r7, r7, r1, lsl #2
        bl 0x0200F398
        mov r1, r4
        bl 0x0200FF2C
        cmp r0, #0
        ldrne r1, [r0, #0x138]
        cmpne r1, #0
        beq 0x023D4904
        ldr r2, [r1, #0x10]
        mov r0, r2, lsl #12
        mov r0, r0, lsr #22
        mov r1, r2, lsl #2
        mov r1, r1, lsr #22
        cmp r8, #2
        cmpls r0, r1
        addge r0, r1, r0, lsl #1
        addlt r0, r0, r1, lsl #1
        b 0x023D4880
        .ltorg
        """,
        DUAL_SEARCH_SEC5,
    )
    assert len(code) <= 0xE0, len(code)
    return bytes(extra_table), code


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview-meteor", action="store_true", help="Grant temporary 0-PM preview of ONLY 952 Météore on Ally4 & Ally5")
    args = ap.parse_args()

    base_sha = sha(CLEAN_V47_ROM)
    assert base_sha == EXPECTED_V47_SHA256, f"Expected clean v47 ({EXPECTED_V47_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    spl_narc = ndspy.narc.NARC(orig_actspl)
    sp023 = bytes(spl_narc.files[spl_narc.filenames.idOf("sp023.bact")])

    rom = ndspy.rom.NintendoDSRom.fromFile(str(CLEAN_V47_ROM))

    # 1. Add sp952.bact to actspl.nsarc (preserving sp946..sp951 from v47!)
    v47_spl = ndspy.narc.NARC(bytes(rom.getFileByName("data/skill/actspl.nsarc")))
    all_custom_spl = {
        fn: bytes(v47_spl.files[v47_spl.filenames.idOf(fn)])
        for fn in ("sp946.bact", "sp947.bact", "sp948.bact", "sp949.bact", "sp950.bact", "sp951.bact")
    }
    all_custom_spl["sp952.bact"] = build_meteor_bact(sp023)
    # Audit EVERY custom spell .bact for valid caster "magic" animation & string references!
    for fn, raw in all_custom_spl.items():
        op_cnt, sb, sl, sc = struct.unpack_from("<4I", raw, 0)
        sblob = raw[sb:]
        ws = struct.unpack_from(f"<{(sb - 16) // 4}I", raw, 16)
        magic_hits = [
            sblob[ws[i + 2] : sblob.find(b"\x00", ws[i + 2])]
            for i, w in enumerate(ws)
            if w == 0x01020003 and ws[i + 1] == 7
        ]
        assert magic_hits == [b"magic"], f"{fn}: broken caster anim ref: {magic_hits}"
        assert (0xFF000055 in ws) or (0x0101001A in ws), f"{fn}: missing cast wait op"
    fixed_spl = add_narc_files_fixed(orig_actspl, all_custom_spl)

    rom.setFileByName("data/skill/actspl.nsarc", fixed_spl)
    rom.setFileByName("data/skill/actskl.nsarc", orig_actskl)  # 100% vanilla!
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_v48(bytes(rom.getFileByName("data/prm/actdt_b.gp2")), args.preview_meteor))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v48(bytes(rom.getFileByName("data/prm/actexp.gp2")), args.preview_meteor))
    rom.setFileByName("data/prm/spelltable.bin", patch_spelltable_v48(bytes(rom.getFileByName("data/prm/spelltable.bin"))))

    # 2. Patch arm9 (slot cap 0x45 -> 0x46, 4-entry sec[7] table, sec[5] DUAL_SEARCH for 946..950 + 952)
    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    s7 = next(s for s in arm9.sections if s.ramAddress == 0x023D1000)
    s0_buf, s5_buf, s7_buf = bytearray(s0.data), bytearray(s5.data), bytearray(s7.data)

    # Update slot table + get_entry + get_count in sec[7]:0x023D1A34
    slots_blob = build_extra_slots_70()
    s7_buf[SEC7_EXTRA_SPELLS - s7.ramAddress : SEC7_EXTRA_SPELLS - s7.ramAddress + len(slots_blob)] = slots_blob

    # Update EXTRA_DUAL_TABLE & DUAL_SEARCH in sec[5]
    extra_table, dual_search = build_dual_search_v48()
    s5_buf[EXTRA_DUAL_TABLE - s5.ramAddress : EXTRA_DUAL_TABLE - s5.ramAddress + len(extra_table)] = extra_table
    ds_off = DUAL_SEARCH_SEC5 - s5.ramAddress
    assert all(b == 0 for b in s5_buf[ds_off : ds_off + 0xE0]), "sec[5] DUAL_SEARCH region not zero!"
    s5_buf[ds_off : ds_off + len(dual_search)] = dual_search

    e_off = 0x023D485C - s5.ramAddress
    assert bytes(s5_buf[e_off : e_off + 4]) == asm("b 0x023D1CC0", 0x023D485C)
    s5_buf[e_off : e_off + 4] = asm(f"b {DUAL_SEARCH_SEC5}", 0x023D485C)

    def patch_s0(addr: int, old_asm: str, new_asm: str) -> None:
        o, n = asm(old_asm, addr), asm(new_asm, addr)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + len(o)]) == o, f"arm9 mismatch at {hex(addr)}"
        s0_buf[off : off + len(n)] = n

    patch_s0(0x0209ABD4, "cmp r6, #0x45", "cmp r6, #0x46")
    patch_s0(0x0209AC50, "cmp r4, #0x45", "cmp r4, #0x46")

    if args.preview_meteor:
        # Grant ONLY slot 69 (952 Météore) on Ally4 (1) & Ally5 (233) without touching save!
        enum_stub = asm(
            """
            tst r2, r3, lsl r1
            bxne lr
            cmp r6, #69
            bne no
            add r2, r5, #0x500
            ldrh r2, [r2, #0x68]
            cmp r2, #1
            cmpne r2, #233
            bne no
            movs r2, #1
            bx lr
          no:
            movs r2, #0
            bx lr
            """,
            0x0209ABE4,
        )
        assert len(enum_stub) <= 68
        s0_buf[0x0209ABE4 - s0.ramAddress : 0x0209ABE4 - s0.ramAddress + len(enum_stub)] = enum_stub

        has_stub = asm(
            """
            cmp r1, #69
            bne 0x02083bd0
            add r2, r0, #0x500
            ldrh r2, [r2, #0x68]
            cmp r2, #1
            cmpne r2, #233
            bne 0x02083bd0
            mov r0, #1
            bx lr
            """,
            PREVIEW_HAS_SPELL,
        )
        assert len(has_stub) <= 48
        s7_buf[PREVIEW_HAS_SPELL - s7.ramAddress : PREVIEW_HAS_SPELL - s7.ramAddress + len(has_stub)] = has_stub

        patch_s0(0x0209ABC4, "tst r2, r3, lsl r1", "bl 0x0209abe4")
        patch_s0(0x0209AC64, "b 0x02083bd0", f"b {PREVIEW_HAS_SPELL}")

    s0.data, s5.data, s7.data = bytes(s0_buf), bytes(s5_buf), bytes(s7_buf)
    rom.arm9 = arm9.save(compress=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tag = "v48 meteor preview" if args.preview_meteor else "v48 clean"
    out_rom = OUT_DIR / f"Dragon Quest IX - {tag}.nds"
    manifest_path = OUT_DIR / ("manifest_preview.json" if args.preview_meteor else "manifest.json")
    rom.saveToFile(str(out_rom))
    cand_sha = sha(out_rom)

    manifest = dict(
        installed=False,
        preview_meteor_only=args.preview_meteor,
        base_clean_v47_sha256=base_sha,
        candidate_rom=str(out_rom),
        candidate_sha256=cand_sha,
        zap_preview_removed=True,
        enemy_556_vanilla_exact=(orig_actskl == bytes(rom.getFileByName("data/skill/actskl.nsarc"))),
        pluie_meteorites_949=dict(slot=66, sage_lv=44, mp=22, scaling="100% PMag + 50% PSoin (220..999)", dmg="145..520"),
        meteore_952=dict(slot=69, sage_lv=58, mp=(0 if args.preview_meteor else 34), real_mp=34, scaling="100% PMag + 50% PSoin (280..999)", dmg="220..790", vfx="effect/b111070.chr (per-target staggered)", sfx="813 sub 0 + sub 1"),
    )
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
