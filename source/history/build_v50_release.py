# Historical Water’s Edition patch source. See README.md in this directory.
"""Build clean final v50 release ROM on top of clean v49 rollback:
  1. Add permanent 953 Vent émeraude / Emerald Gale (slot 70, 71/72 native save slots used,
     keeping vanilla spelltable.bin tag 102 100% untouched!):
       - Prêtre (voc 2) Lv 68 (21st Priest spell via table-driven arm9 hook in sec[5])
       - 40 PM, Wind (elem=3), All foes (reach=3), 100% max + 50% min (PMag / PSoin), 205..730 (lo=270..hi=999, spread=20)
       - Authentic unused Level-5 effect/em0800.chr (giant emerald wind shockwave) + full sp023 caster "magic"
         incantation + wide AoE camera + SFX 134 (Mégatornade).
  2. Fix latent sp952.bact (Météore) header op_count mismatch (33 -> 32) and enforce strict
     hdr_op_count == real_op_count + valid caster "magic" anim audit across ALL 8 custom spells (sp946..sp953).
  3. Zero temporary preview spells (no Crame/Supercrame, no 0-PM preview hooks, vanilla actskl.nsarc).
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import extract_skill_text as est
import ndspy.narc
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from build_v40_release import repack_gp2
from build_v42_release import add_narc_files_fixed
from inspect_rom import ROM as ORIG_ROM
from install_party6 import sha

CLEAN_V49_ROM = ROOT / "build" / "rollback" / "Dragon Quest IX - Water Mod v49.nds"
EXPECTED_V49_SHA256 = "590a09bd381cabf49daa22493a4e45acafcec532f0e2a708f98e293b8c3f9657"
OUT_DIR = ROOT / "build" / "party6" / "v50_release"

SEC7_EXTRA_SPELLS = 0x023D1A34   # table(20B for 66..70) + get_entry(at +0x14, 44B) + get_count(at +0x50)
ZAP_TABLE_ADDR = 0x023D4F98      # 4 x 20B in sec[5]: 946, 947, 948, 953 (0x023D4F98..0x023D4FE7 < 0x023D4FF0 guard!)
EXTRA_DUAL_TABLE = 0x023D3438    # 3 x 20B in sec[5]: 949, 950, 952
DUAL_SEARCH_SEC5 = 0x023D4710    # 240B in sec[5] (0x023D4710..0x023D47FF)
EXTRA_LEARN_LVL = 0x023D1CC0     # 96B in sec[7] (dead v47 DUAL_SEARCH cave 0x023D1CC0..0x023D1D1F)
EXTRA_VOC_SPELLS = 0x023D3558    # 20B in sec[5] pure zero pad (0x023D3558..0x023D356B)
EXTRA_ENUM_UPTO = 0x023D38C0     # 64B in sec[5] (existing v49 cave)

# >20-spell vocations: (voc, slot, learn_lv)
OVERFLOW_VOC_SPELLS = [
    (3,  68, 66),  # Mage Lv 66 -> slot 68 (951 Fournaise)
    (10, 66, 46),  # Sage Lv 46 -> slot 66 (949 Pluie de météorites)
    (10, 69, 72),  # Sage Lv 72 -> slot 69 (952 Météore)
    (2,  70, 68),  # Prêtre Lv 68 -> slot 70 (953 Vent émeraude)
]


def count_real_bact_ops(raw: bytes) -> int:
    _, sb, _, _ = struct.unpack_from("<4I", raw, 0)
    off = 16
    cnt = 0
    while off < sb:
        w = struct.unpack_from("<I", raw, off)[0]
        if w == 0xFFFFFFFF:
            break
        cnt += 1
        argc = 6 if w == 0xA505000C else ((w >> 16) & 0xFF)
        off += 4 + 4 * argc
    return cnt


def build_emerald_gale_bact(sp023_bytes: bytes) -> bytes:
    """Build sp953.bact (Vent émeraude): sp023 wide AoE camera + full magic incantation + SFX 134 + effect/em0800.chr."""
    strings = b"effect/em0800.chr\x00magic\x000\x00"
    magic_off = strings.index(b"magic\x00")
    zero_off = strings.index(b"\x000\x00") + 1

    op_cnt, old_sb, _, _ = struct.unpack_from("<4I", sp023_bytes, 0)
    words = list(struct.unpack_from(f"<{(old_sb - 16) // 4}I", sp023_bytes, 16))
    patched_anim = patched_sfx = patched_spawn = False
    for i, w in enumerate(words):
        if w == 0x01020003 and words[i + 1] == 7:
            words[i + 2] = magic_off
            patched_anim = True
        elif w == 0x05020045:
            words[i + 1] = 134
            words[i + 2] = 134
            patched_sfx = True
        elif w == 0x05030015 and words[i + 1] == 0x65:
            words[i + 3] = zero_off
            patched_spawn = True
        elif w == 0x01010008 and words[i + 1] == 0x1F4:
            words[i + 1] = 420
    assert patched_anim and patched_sfx and patched_spawn

    code_bytes = struct.pack(f"<{len(words)}I", *words)
    str_base = 16 + len(code_bytes)
    pad = (-str_base) % 16
    str_base += pad
    str_len = len(strings)
    while len(strings) % 16 != 0:
        strings += b"\xFF"
    out = struct.pack("<4I", op_cnt, str_base, str_len, 3) + code_bytes + (b"\xFF" * pad) + strings
    assert count_real_bact_ops(out) == op_cnt
    return out


def fix_sp952_opcount(sp952_bytes: bytes) -> bytes:
    """Fix latent hdr op_count 33 -> 32 on sp952.bact (Météore)."""
    buf = bytearray(sp952_bytes)
    real = count_real_bact_ops(bytes(buf))
    assert real == 32
    struct.pack_into("<I", buf, 0, real)
    return bytes(buf)


def patch_actdt_b_v50(cur_gp2: bytes) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)

    # 1. Append actdamage_b entry 139: 205..730, spread=20
    dmg = bytearray(cur_map["actdamage_b.nat"])
    old_cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert old_cnt == 114 and len(dmg) == 4 + 8 * old_cnt
    struct.pack_into("<I", dmg, 0, old_cnt + 1)
    a139 = (139 & 0xFF) | ((20 & 0x3FF) << 8)
    b139 = (205 & 0x3FF) | ((205 & 0x3FF) << 10) | ((730 & 0x3FF) << 20)
    dmg.extend(struct.pack("<II", a139, b139))
    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Append 953 Vent émeraude / Emerald Gale in all 5 actdt_b_*.nat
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
            by_aid[w[1] & 4095] = w
        assert max(by_aid) == 952

        w = list(by_aid[23])  # Mégabang: exact all-foes reach=3, w[3]=0x40000, full magic incantation
        nm_s = "Vent <'e>meraude" if lang == "fr" else "Emerald Gale"
        off = len(strs)
        strs.extend(nm_s.encode("utf-8") + b"\x00")
        w[0] = off
        w[1] = (953 & 4095) | ((270 & 1023) << 12) | ((999 & 1023) << 22)
        w[2] = (
            (w[2] & ~((0xFF) | (0xFF << 14) | (0x1F << 22)))
            | (40 & 0xFF)        # 40 PM
            | ((139 & 0xFF) << 14)
            | ((3 & 0x1F) << 22) # Wind element
        )
        w[4] = 0x7411
        w[5] = (w[5] & 0x0FFFFFFF) | ((3 & 0xF) << 28)  # All foes
        w[7] = (w[7] & ~0x3FFF) | (2999 & 0x3FFF)
        recs.extend(struct.pack("<15I", *w))

        while len(strs) % 4 != 0:
            strs.append(0)
        new_n = n + 1
        replacements[nm] = struct.pack("<I", (new_n & 4095) | (len(strs) << 12)) + bytes(recs) + bytes(strs)

    return repack_gp2(cur_gp2, replacements)


def patch_actexp_v50(cur_gp2: bytes) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)
    reps = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        tbl["953"] = (
            "D<'e>cha<^i>ne un vent <'e>meraude sacr<'e>. <PLTT=7>PMag+PSoin 205-730<PLTT=15>"
            if lang == "fr"
            else "Unleashes a sacred emerald gale on all foes. <PLTT=7>MMig+MMend 205-730<PLTT=15>"
        )
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        reps[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, reps)


def build_extra_slots_71() -> tuple[bytes, int]:
    """Rebuild SEC7_EXTRA_SPELLS (0x023D1A34) for 5 extra slots: 66..70 -> (949, 950, 951, 952, 953)."""
    table_addr = SEC7_EXTRA_SPELLS
    get_entry_addr = SEC7_EXTRA_SPELLS + 0x14  # 0x023D1A48
    get_count_addr = SEC7_EXTRA_SPELLS + 0x50  # 0x023D1A84 (unchanged!)
    table = b"".join(
        struct.pack("<HH", sl, aid)
        for sl, aid in ((66, 949), (67, 950), (68, 951), (69, 952), (70, 953))
    )
    assert len(table) == 0x14

    get_entry = asm(
        f"""
        cmp r1, #0x42
        blt native
        cmp r1, #0x47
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
    assert len(get_entry) <= 0x3C, len(get_entry)

    get_count = asm(
        """
        ldr r0, [r0]
        cmp r0, #0
        ldrne r0, [r0, #0x108]
        addne r0, r0, #5
        moveq r0, #0
        bx lr
        """,
        get_count_addr,
    )
    assert len(get_count) <= 0x30

    blob = bytearray(0x80)
    blob[0x00:0x14] = table
    blob[0x14 : 0x14 + len(get_entry)] = get_entry
    blob[0x50 : 0x50 + len(get_count)] = get_count
    return bytes(blob), get_entry_addr


def build_sec5_blobs() -> tuple[bytes, bytes, bytes, bytes, bytes]:
    # 1. Row 3 of ZAP_TABLE at 0x023D4FD4 for 953 Vent émeraude (270..999 -> 205..730, max+0.5*min)
    row_953 = struct.pack("<H6B6H", 953, 0, 0, 0, 0, 0, 0, 270 * 2, 999 * 2, 205, 730, 1, 1)
    assert len(row_953) == 20

    # 2. DUAL_SEARCH_SEC5 at 0x023D4710 (handles 946..948 & 953 via ZAP_TABLE max+0.5*min; 949,950,952 via EXTRA_DUAL_TABLE PMag+0.5*PSoin; 951 fallthrough)
    dual_code = asm(
        f"""
        sub r1, r0, #0x3B0
        sub r1, r1, #2
        cmp r1, #7
        bhi 0x023D4904
        cmp r1, #5
        beq 0x023D4904
        mov r8, r1
        cmp r1, #7
        moveq r1, #3
        ldreq r7, ={ZAP_TABLE_ADDR}
        beq calc_row
        cmp r1, #2
        ldrls r7, ={ZAP_TABLE_ADDR}
        ldrhi r7, ={EXTRA_DUAL_TABLE}
        subhi r1, r1, #3
        cmp r1, #3
        moveq r1, #2
      calc_row:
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
        bls use_maxmin
        cmp r8, #7
        beq use_maxmin
        add r0, r1, r0, lsl #1
        b 0x023D4880
      use_maxmin:
        cmp r0, r1
        addge r0, r1, r0, lsl #1
        addlt r0, r0, r1, lsl #1
        b 0x023D4880
        .ltorg
        """,
        DUAL_SEARCH_SEC5,
    )
    assert len(dual_code) <= (0x023D4800 - DUAL_SEARCH_SEC5), f"dual_code too big: {len(dual_code)}"

    # 3. EXTRA_VOC_SPELLS (20B at 0x023D3558)
    voc_tbl = bytearray()
    for voc, sl, lv in OVERFLOW_VOC_SPELLS:
        voc_tbl.extend(struct.pack("<4B", voc, sl, lv, 0))
    voc_tbl.extend(b"\x00\x00\x00\x00")
    assert len(voc_tbl) == 20

    # 4. EXTRA_ENUM_UPTO at 0x023D38C0
    enum_code = asm(
        f"""
        ldr r0, ={EXTRA_VOC_SPELLS}
      loop:
        ldrb r5, [r0], #4
        cmp r5, #0
        beq done
        cmp r5, r1
        bne loop
        ldrb r6, [r0, #-2]
        cmp r6, r2
        bgt loop
        ldrb r5, [r0, #-3]
        strb r5, [r3, r4]
        add r4, r4, #1
        b loop
      done:
        mov r0, r4
        b 0x0209ab88
        .ltorg
        """,
        EXTRA_ENUM_UPTO,
    )
    assert len(enum_code) <= 64, len(enum_code)

    # 5. EXTRA_LEARN_LVL at 0x023D1CC0 (92B <= 96B dead v47 cave)
    learn_code = asm(
        f"""
        add r1, r6, r5, lsl #1
        add r1, r1, #0x100
        ldrh r7, [r1, #0x6c]
        ldr sl, [sp]
        ldr r4, ={EXTRA_VOC_SPELLS}
      loop:
        ldrb r0, [r4], #4
        cmp r0, #0
        beq done
        cmp r0, r5
        bne loop
        ldrb r2, [r4, #-2]
        cmp r7, r2
        cmpge r2, sl
        ble loop
        ldrb r1, [r4, #-3]
        strb r1, [fp, sb]
        add sb, sb, #1
        mov r0, r6
        bl 0x02083b70
        b loop
      done:
        mov r0, sb
        b 0x0209ab2c
        .ltorg
        """,
        EXTRA_LEARN_LVL,
    )
    assert len(learn_code) <= (0x023D1D20 - EXTRA_LEARN_LVL), f"learn_code too big: {len(learn_code)}"

    return row_953, dual_code, bytes(voc_tbl), enum_code, learn_code


def main() -> None:
    base_sha = sha(CLEAN_V49_ROM)
    assert base_sha == EXPECTED_V49_SHA256, f"Expected clean v49 ({EXPECTED_V49_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    spl_narc = ndspy.narc.NARC(orig_actspl)
    sp023 = bytes(spl_narc.files[spl_narc.filenames.idOf("sp023.bact")])

    rom = ndspy.rom.NintendoDSRom.fromFile(str(CLEAN_V49_ROM))
    v49_spl = ndspy.narc.NARC(bytes(rom.getFileByName("data/skill/actspl.nsarc")))
    all_custom_spl = {
        fn: bytes(v49_spl.files[v49_spl.filenames.idOf(fn)])
        for fn in ("sp946.bact", "sp947.bact", "sp948.bact", "sp949.bact", "sp950.bact", "sp951.bact")
    }
    all_custom_spl["sp952.bact"] = fix_sp952_opcount(bytes(v49_spl.files[v49_spl.filenames.idOf("sp952.bact")]))
    all_custom_spl["sp953.bact"] = build_emerald_gale_bact(sp023)

    # STRICT audit on ALL 8 custom spells (sp946..sp953): exact hdr_op_count + valid caster "magic" anim + wait op!
    for fn, raw in all_custom_spl.items():
        hdr_ops, sb, _, _ = struct.unpack_from("<4I", raw, 0)
        real_ops = count_real_bact_ops(raw)
        assert hdr_ops == real_ops, f"{fn}: op_count mismatch hdr={hdr_ops} vs real={real_ops}"
        sblob = raw[sb:]
        ws = struct.unpack_from(f"<{(sb - 16) // 4}I", raw, 16)
        magic_hits = [
            sblob[ws[i + 2] : sblob.find(b"\x00", ws[i + 2])]
            for i, w in enumerate(ws)
            if w == 0x01020003 and ws[i + 1] == 7
        ]
        assert magic_hits == [b"magic"], f"{fn}: broken caster anim ref: {magic_hits}"
        assert (0xFF000055 in ws) or (0x0101001A in ws), f"{fn}: missing cast wait op"

    rom.setFileByName("data/skill/actspl.nsarc", add_narc_files_fixed(orig_actspl, all_custom_spl))
    rom.setFileByName("data/skill/actskl.nsarc", orig_actskl)  # 100% vanilla!
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_v50(bytes(rom.getFileByName("data/prm/actdt_b.gp2"))))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v50(bytes(rom.getFileByName("data/prm/actexp.gp2"))))
    # spelltable.bin tag 102 stays 100% vanilla!

    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    s7 = next(s for s in arm9.sections if s.ramAddress == 0x023D1000)
    s0_buf, s5_buf, s7_buf = bytearray(s0.data), bytearray(s5.data), bytearray(s7.data)

    # Patch sec[7] extra slots (66..70 -> 949..953)
    slots_blob, get_entry_addr = build_extra_slots_71()
    s7_buf[SEC7_EXTRA_SPELLS - s7.ramAddress : SEC7_EXTRA_SPELLS - s7.ramAddress + len(slots_blob)] = slots_blob

    # Patch sec[5]
    row_953, dual_code, voc_tbl, enum_code, learn_code = build_sec5_blobs()

    # Check row_953 slot (0x023D4FD4..0x023D4FE8) & voc_tbl slot (0x023D3558..0x023D356C) are pure zero
    off_953 = (ZAP_TABLE_ADDR + 60) - s5.ramAddress
    assert all(b == 0 for b in s5_buf[off_953 : off_953 + 20]), "0x023D4FD4 not zero!"
    s5_buf[off_953 : off_953 + 20] = row_953

    off_vt = EXTRA_VOC_SPELLS - s5.ramAddress
    assert all(b == 0 for b in s5_buf[off_vt : off_vt + 20]), "0x023D3558 not zero!"
    s5_buf[off_vt : off_vt + 20] = voc_tbl

    # Zero-fill & rewrite DUAL_SEARCH_SEC5 (0x023D4710..0x023D4800) in sec[5] and EXTRA_LEARN_LVL (0x023D1CC0..0x023D1D20) in sec[7]
    s5_buf[DUAL_SEARCH_SEC5 - s5.ramAddress : 0x023D4800 - s5.ramAddress] = b"\x00" * (0x023D4800 - DUAL_SEARCH_SEC5)
    s5_buf[DUAL_SEARCH_SEC5 - s5.ramAddress : DUAL_SEARCH_SEC5 - s5.ramAddress + len(dual_code)] = dual_code
    s7_buf[EXTRA_LEARN_LVL - s7.ramAddress : 0x023D1D20 - s7.ramAddress] = b"\x00" * (0x023D1D20 - EXTRA_LEARN_LVL)
    s7_buf[EXTRA_LEARN_LVL - s7.ramAddress : EXTRA_LEARN_LVL - s7.ramAddress + len(learn_code)] = learn_code

    # Rewrite EXTRA_ENUM_UPTO at 0x023D38C0
    s5_buf[EXTRA_ENUM_UPTO - s5.ramAddress : EXTRA_ENUM_UPTO - s5.ramAddress + 64] = b"\x00" * 64
    s5_buf[EXTRA_ENUM_UPTO - s5.ramAddress : EXTRA_ENUM_UPTO - s5.ramAddress + len(enum_code)] = enum_code

    def patch_s0(addr: int, old_asm: str, new_asm: str) -> None:
        o, n = asm(old_asm, addr), asm(new_asm, addr)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + len(o)]) == o, f"arm9 mismatch at {hex(addr)}"
        s0_buf[off : off + len(n)] = n

    patch_s0(0x0209A9EC, "b 0x023D1A44", f"b {get_entry_addr}")
    patch_s0(0x0209AB28, "b 0x023D4798", f"b {EXTRA_LEARN_LVL}")
    patch_s0(0x0209ABD4, "cmp r6, #0x46", "cmp r6, #0x47")
    patch_s0(0x0209AC50, "cmp r4, #0x46", "cmp r4, #0x47")

    s0.data, s5.data, s7.data = bytes(s0_buf), bytes(s5_buf), bytes(s7_buf)
    rom.arm9 = arm9.save(compress=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_rom = OUT_DIR / "Dragon Quest IX - v50 candidate.nds"
    rom.saveToFile(str(out_rom))

    manifest = {
        "installed": False,
        "base_clean_v49_sha256": base_sha,
        "candidate_rom": str(out_rom),
        "candidate_sha256": sha(out_rom),
        "vent_emeraude_953": {
            "slot": 70,
            "class": "Prêtre",
            "lv": 68,
            "mp": 40,
            "element": "Vent / Wind",
            "reach": "Tous / All foes",
            "scaling": "100% max + 50% min (PMag/PSoin) (270..999)",
            "dmg": "205..730",
            "vfx": "effect/em0800.chr",
            "sfx": 134,
        },
        "sp952_opcount_fixed": "33 -> 32",
        "all_8_custom_bacts_strict_audit": True,
        "tag102_vanilla_untouched": True,
        "preview_spells_removed": True,
        "slots_used": "71/72 (0..70)",
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
