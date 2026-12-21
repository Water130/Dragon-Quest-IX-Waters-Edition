# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v51 release ROM cleanly on top of clean v50 (supports `--preview-sizz` and clean final mode):
  1. Add permanent 954 Crame / Sizz (slot 71) & 955 Supercrame / Sizzle (slot 25) for Armagicien (voc 8):
       - Keep spelltable.bin tag 102 & tag 103 100% VANILLA (zero index shift, vanilla overlaps untouched!);
         handle slot 25 & slots 66..71 cleanly in SEC7_EXTRA_SPELLS (72/72 native save slots 0..71).
       - 954 Crame / Sizz (slot 71): Armagicien Lv 16, 8 PM, Fire, 1 group
         (cloned from Superglace aid=16: exact reach=4 & w[3]=0x30008!), PMag 34..155 (lo=100..hi=999, spread=8),
         effect/em0600.chr (simultaneous multi-target ground flames, SFX 121, exact op_count=27).
       - 955 Supercrame / Sizzle (slot 25): Armagicien Lv 42, 22 PM, Fire, All foes
         (cloned from Mégabang aid=23: exact reach=3 & w[3]=0x40000!), PMag 88..260 (lo=220..hi=999, spread=14),
         effect/em0610.chr (simultaneous multi-target wall of flames, SFX 122, exact op_count=27).
  2. Extend table-driven >20-spell arm9 hook (EXTRA_VOC_SPELLS in sec[5]) cleanly to 6 entries:
       - Armagicien (8): Crame Lv 16 (slot 71), Supercrame Lv 42 (slot 25)
       - Mage (3):       Fournaise Lv 66 (slot 68)
       - Sage (10):      Pluie de météorites Lv 46 (slot 66), Météore Lv 72 (slot 69)
       - Prêtre (2):     Vent émeraude Lv 68 (slot 70)
  3. Relocate DUAL_SEARCH out of party6_exp_v20.STATE (0x023D4710..0x023D47F0) into pure static
     code padding sec[4]:0x023D5C68..0x023D5D00 (148B <= 152B), fixing the post-EXP-bar battle crash.
"""
import argparse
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
from build_v50_release import count_real_bact_ops
from inspect_rom import ROM as ORIG_ROM
from install_party6 import sha

CLEAN_V50_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V50_SHA256 = "96e19286970683abbacc03ccbd0c2291f7907433f87cfac7f167772e279972ca"
OUT_DIR = ROOT / "build" / "party6" / "v51_release"

SEC7_EXTRA_SPELLS = 0x023D1A34   # get_entry at +0x00 (56B <= 80B), get_count at +0x50 (unchanged!)
SEC5_VOC_SPELLS = 0x023D3558     # 28B in sec[5] (6 entries + terminator, 0x023D3558..0x023D3573)
SEC5_SLOT_TABLE = 0x023D3578     # 28B in sec[5] (7 entries: 66..71 + 25, 0x023D3578..0x023D3593 < 0x023D35A0!)
SEC5_EXP_STATE = 0x023D4710      # 0xE0B live runtime EXP bar state (party6_exp_v20.STATE) — MUST STAY ZERO!
SEC5_DUAL_BRANCH = 0x023D485C    # `b DUAL_SEARCH` inside Endgame Balance damage hook
SEC4_DUAL_SEARCH = 0x023D5C68    # 152B pure static code padding between palette_pool UPLOAD & REMAP_RANGE (< 0x023D5D00)
PREVIEW_HAS_SPELL = 0x023D1DB0   # 56B in sec[7] (< 0x023D1E00), preview-only!

OVERFLOW_VOC_SPELLS = [
    (8,  71, 16),  # Armagicien Lv 16 -> slot 71 (954 Crame)
    (8,  25, 42),  # Armagicien Lv 42 -> slot 25 (955 Supercrame)
    (3,  68, 66),  # Mage Lv 66 -> slot 68 (951 Fournaise)
    (10, 66, 46),  # Sage Lv 46 -> slot 66 (949 Pluie de météorites)
    (10, 69, 72),  # Sage Lv 72 -> slot 69 (952 Météore)
    (2,  70, 68),  # Prêtre Lv 68 -> slot 70 (953 Vent émeraude)
]


def build_per_target_bact(sp023_bytes: bytes, eff_path: str, sfx_id: int, hold_ms: int) -> bytes:
    """Build exact-opcount simultaneous multi-target AoE .bact with full sp023 caster "magic" incantation + wide camera."""
    strings = f"{eff_path}\x00magic\x000\x00".encode("ascii")
    magic_off = strings.index(b"magic\x00")

    prefix_words = list(struct.unpack_from("<36I", sp023_bytes, 0x10))
    assert prefix_words[0] == 0xFF000001 and prefix_words[-1] == 0x0000000B
    assert prefix_words[20:23] == [0x01020003, 7, 0x12]
    prefix_words[22] = magic_off

    body_words = [
        0x05020045, sfx_id, sfx_id,
        0x01010046, 0,
        0xFF00003D,
        # Zero per-target wait inside 0x3D..0x3E -> all targeted enemies erupt in flames simultaneously!
        0x01010042, 0x65,
        0x06020050, 0x3E4CCCCD, 250,
        0x05020037, 0xFFFFFFFF, 0xFFFFFFFF,
        0x0101005F, 0,
        0x0101005D, 1,
        0xFF00003E,
        0xFF000043,
        0x01010008, hold_ms,
        0xFF00000B,
        0xFF000002,
    ]
    all_words = prefix_words + body_words
    code_bytes = struct.pack(f"<{len(all_words)}I", *all_words)
    str_base = 16 + len(code_bytes)
    pad = (-str_base) % 16
    str_base += pad
    str_len = len(strings)
    while len(strings) % 16 != 0:
        strings += b"\xFF"
    tmp = struct.pack("<4I", 0, str_base, str_len, 3) + code_bytes + (b"\xFF" * pad) + strings
    real_ops = count_real_bact_ops(tmp)
    assert real_ops == 27, real_ops
    return struct.pack("<4I", real_ops, str_base, str_len, 3) + code_bytes + (b"\xFF" * pad) + strings


def patch_actdt_b_v51(cur_gp2: bytes, preview_sizz: bool) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)

    # 1. Append actdamage_b entries 140 (954 Crame: 34..155, spread=8) & 141 (955 Supercrame: 88..260, spread=14)
    dmg = bytearray(cur_map["actdamage_b.nat"])
    old_cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert old_cnt == 115 and len(dmg) == 4 + 8 * old_cnt
    struct.pack_into("<I", dmg, 0, old_cnt + 2)
    for did, base, peak, spread in ((140, 34, 155, 8), (141, 88, 260, 14)):
        a = (did & 0xFF) | ((spread & 0x3FF) << 8)
        b = (base & 0x3FF) | ((base & 0x3FF) << 10) | ((peak & 0x3FF) << 20)
        dmg.extend(struct.pack("<II", a, b))
    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Append 954 Crame (cloned from 16 Superglace -> exact group reach=4 & w[3]=0x30008!)
    #    & 955 Supercrame (cloned from 23 Mégabang -> exact all-foes reach=3 & w[3]=0x40000!)
    mp_954 = 0 if preview_sizz else 8
    mp_955 = 0 if preview_sizz else 22
    specs = [
        (954, 16, "Crame", "Sizz", mp_954, 140, 1, 4, 100, 999),
        (955, 23, "Supercrame", "Sizzle", mp_955, 141, 1, 3, 220, 999),
    ]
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
            off = 4 + i * 60
            w = list(struct.unpack_from("<15I", recs, i * 60))
            aid = w[1] & 4095
            if preview_sizz and aid == 951:
                w[2] = w[2] & ~0xFF  # temporary 0 PM on Fournaise / Inferno for preview comparison!
                struct.pack_into("<15I", recs, i * 60, *w)
            by_aid[aid] = w
        assert max(by_aid) == 953

        for aid, tmpl_aid, fr_nm, en_nm, mp, did, elem, reach, lo, hi in specs:
            w = list(by_aid[tmpl_aid])
            nm_s = fr_nm if lang == "fr" else en_nm
            off = len(strs)
            strs.extend(nm_s.encode("utf-8") + b"\x00")
            w[0] = off
            w[1] = (aid & 4095) | ((lo & 1023) << 12) | ((hi & 1023) << 22)
            w[2] = (
                (w[2] & ~((0xFF) | (0xFF << 14) | (0x1F << 22)))
                | (mp & 0xFF)
                | ((did & 0xFF) << 14)
                | ((elem & 0x1F) << 22)
            )
            w[4] = 0x7451  # Fire spell flags matching Flamme/Fournaise
            w[5] = (w[5] & 0x0FFFFFFF) | ((reach & 0xF) << 28)
            w[7] = (w[7] & ~0x3FFF) | (2999 & 0x3FFF)
            recs.extend(struct.pack("<15I", *w))

        while len(strs) % 4 != 0:
            strs.append(0)
        new_n = n + len(specs)
        replacements[nm] = struct.pack("<I", (new_n & 4095) | (len(strs) << 12)) + bytes(recs) + bytes(strs)

    return repack_gp2(cur_gp2, replacements)


def patch_actexp_v51(cur_gp2: bytes, preview_sizz: bool) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)
    suf_fr = " (Test 0 PM)" if preview_sizz else ""
    suf_en = " (0 MP test)" if preview_sizz else ""
    descs = {
        "954": (
            f"Embrase un groupe par le sol. <PLTT=7>PMag 34-155{suf_fr}<PLTT=15>",
            f"Scorches a group with ground flames. <PLTT=7>MMig 34-155{suf_en}<PLTT=15>",
        ),
        "955": (
            f"Fait jaillir un mur de flammes. <PLTT=7>PMag 88-260{suf_fr}<PLTT=15>",
            f"Raises a blazing wall of flames. <PLTT=7>MMig 88-260{suf_en}<PLTT=15>",
        ),
    }
    if preview_sizz:
        descs["951"] = (
            "Embrase tous les ennemis d<1>une fournaise. <PLTT=7>PMag 195-710 (Test 0 PM)<PLTT=15>",
            "Engulfs all foes in a blazing inferno. <PLTT=7>MMig 195-710 (0 MP test)<PLTT=15>",
        )
    reps = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        for k, (dfr, den) in descs.items():
            tbl[k] = dfr if lang == "fr" else den
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        reps[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, reps)


def build_slots_72_blobs() -> tuple[bytes, bytes, bytes]:
    # 1. SEC5_SLOT_TABLE (28B): 66..71 -> 949..954, idx 6 -> (25, 955)
    slot_tbl = b"".join(
        struct.pack("<HH", sl, aid)
        for sl, aid in ((66, 949), (67, 950), (68, 951), (69, 952), (70, 953), (71, 954), (25, 955))
    )
    assert len(slot_tbl) == 28

    # 2. SEC7_EXTRA_SPELLS (get_entry at 0x023D1A34, get_count at 0x023D1A84)
    get_entry_addr = SEC7_EXTRA_SPELLS
    get_count_addr = SEC7_EXTRA_SPELLS + 0x50
    get_entry = asm(
        f"""
        cmp r1, #25
        moveq r2, #6
        beq hit
        cmp r1, #0x42
        blt native
        cmp r1, #0x48
        bge native
        sub r2, r1, #0x42
      hit:
        ldr r0, ={SEC5_SLOT_TABLE}
        add r0, r0, r2, lsl #2
        bx lr
      native:
        ldr ip, [r0]
        b 0x0209a9f0
        .ltorg
        """,
        get_entry_addr,
    )
    assert len(get_entry) <= 0x50, len(get_entry)

    get_count = asm(
        """
        ldr r0, [r0]
        cmp r0, #0
        ldrne r0, [r0, #0x108]
        addne r0, r0, #7
        moveq r0, #0
        bx lr
        """,
        get_count_addr,
    )
    assert len(get_count) <= 0x30

    sec7_blob = bytearray(0x80)
    sec7_blob[0x00 : len(get_entry)] = get_entry
    sec7_blob[0x50 : 0x50 + len(get_count)] = get_count

    # 3. SEC5_VOC_SPELLS (28B): 6 overflow vocation-spell rows + 4B terminator
    voc_tbl = bytearray()
    for voc, sl, lv in OVERFLOW_VOC_SPELLS:
        voc_tbl.extend(struct.pack("<4B", voc, sl, lv, 0))
    voc_tbl.extend(b"\x00\x00\x00\x00")
    assert len(voc_tbl) == 28

    return slot_tbl, bytes(sec7_blob), bytes(voc_tbl)


def build_dual_search_sec4() -> bytes:
    """Relocate DUAL_SEARCH out of party6_exp_v20.STATE (0x023D4710) into pure static padding sec[4]:0x023D5C68..0x023D5D00 (<= 152B).

    Handles:
      - 946 Éclair, 947 Superéclair, 948 Mégaéclair, 953 Vent émeraude: ZAP_TABLE (0x023D4F98), 100% max + 50% min (PMag/PSoin)
      - 949 Pluie de météorites, 950 Ultratornade, 952 Météore: EXTRA_DUAL_TABLE (0x023D3438), 100% PMag + 50% PSoin
      - 951 Fournaise, 954 Crame, 955 Supercrame, and all vanilla spells: fallthrough cleanly to 0x023D4904!
    """
    code = asm(
        """
        sub r1, r0, #0x3b0
        sub r1, r1, #2
        cmp r1, #7
        bhi 0x023d4904
        cmp r1, #5
        beq 0x023d4904
        ldr r7, =0x023D4F98
        cmp r1, #7
        moveq r1, #3
        beq got_tbl
        cmp r1, #2
        bls got_tbl
        ldr r7, =0x023D3438
        sub r1, r1, #3
        cmp r1, #3
        moveq r1, #2
      got_tbl:
        add r7, r7, r1, lsl #4
        add r7, r7, r1, lsl #2
        bl 0x0200f398
        mov r1, r4
        bl 0x0200ff2c
        cmp r0, #0
        ldrne r1, [r0, #0x138]
        cmpne r1, #0
        beq 0x023d4904
        ldr r2, [r1, #0x10]
        lsl r0, r2, #12
        lsr r0, r0, #22
        lsl r1, r2, #2
        lsr r1, r1, #22
        cmp r0, r1
        tstlt r7, #0x1000
        addeq r0, r0, r1, lsl #1
        addne r0, r1, r0, lsl #1
        b 0x023d4880
        .ltorg
        """,
        SEC4_DUAL_SEARCH,
    )
    assert len(code) <= 152, f"DUAL_SEARCH_SEC4 too big: {len(code)}B > 152B"
    return code


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview-sizz", action="store_true", help="Grant temporary 0-PM Crame & Supercrame on Ally4 (1, Mage) ONLY")
    ap.add_argument("--base", type=pathlib.Path, default=CLEAN_V50_ROM, help="Base clean v50 ROM path")
    args = ap.parse_args()

    base_sha = sha(args.base)
    assert base_sha == EXPECTED_V50_SHA256, f"Expected clean v50 ({EXPECTED_V50_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    spl_narc = ndspy.narc.NARC(orig_actspl)
    sp023 = bytes(spl_narc.files[spl_narc.filenames.idOf("sp023.bact")])

    rom = ndspy.rom.NintendoDSRom.fromFile(str(args.base))
    v50_spl = ndspy.narc.NARC(bytes(rom.getFileByName("data/skill/actspl.nsarc")))
    all_custom_spl = {
        fn: bytes(v50_spl.files[v50_spl.filenames.idOf(fn)])
        for fn in ("sp946.bact", "sp947.bact", "sp948.bact", "sp949.bact", "sp950.bact", "sp951.bact", "sp952.bact", "sp953.bact")
    }
    all_custom_spl["sp954.bact"] = build_per_target_bact(sp023, "effect/em0600.chr", sfx_id=121, hold_ms=700)
    all_custom_spl["sp955.bact"] = build_per_target_bact(sp023, "effect/em0610.chr", sfx_id=122, hold_ms=800)

    # STRICT audit across ALL 10 custom spells (sp946..sp955)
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
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_v51(bytes(rom.getFileByName("data/prm/actdt_b.gp2")), args.preview_sizz))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v51(bytes(rom.getFileByName("data/prm/actexp.gp2")), args.preview_sizz))
    # spelltable.bin tag 102 remains 100% VANILLA!

    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s4 = next(s for s in arm9.sections if s.ramAddress == 0x023D5000)
    s5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    s7 = next(s for s in arm9.sections if s.ramAddress == 0x023D1000)
    s0_buf, s4_buf, s5_buf, s7_buf = bytearray(s0.data), bytearray(s4.data), bytearray(s5.data), bytearray(s7.data)

    slot_tbl, sec7_blob, voc_tbl = build_slots_72_blobs()
    dual_sec4 = build_dual_search_sec4()

    # CRITICAL FIX: Restore sec[5] 0x023D4710..0x023D47F0 (party6_exp_v20.STATE) to pure zeroes,
    # relocate DUAL_SEARCH into verified pure-static padding sec[4] 0x023D5C68..0x023D5D00 (<= 152B),
    # and repatch sec[5] 0x023D485C: `b 0x023D4710` -> `b 0x023D5C68`!
    off_exp_state = SEC5_EXP_STATE - s5.ramAddress
    s5_buf[off_exp_state : off_exp_state + 0xE0] = bytes(0xE0)
    off_dual_br = SEC5_DUAL_BRANCH - s5.ramAddress
    old_dual_br = asm("b 0x023D4710", SEC5_DUAL_BRANCH)
    assert bytes(s5_buf[off_dual_br : off_dual_br + 4]) == old_dual_br, "0x023D485C branch mismatch!"
    s5_buf[off_dual_br : off_dual_br + 4] = asm(f"b {SEC4_DUAL_SEARCH}", SEC5_DUAL_BRANCH)
    off_s4 = SEC4_DUAL_SEARCH - s4.ramAddress
    assert all(b == 0 for b in s4_buf[off_s4 : off_s4 + 152]), "sec[4] 0x023D5C68..0x023D5D00 not zero!"
    s4_buf[off_s4 : off_s4 + len(dual_sec4)] = dual_sec4

    # Check SEC5_SLOT_TABLE (0x023D3578..0x023D3594) is pure zero before writing
    off_st = SEC5_SLOT_TABLE - s5.ramAddress
    assert all(b == 0 for b in s5_buf[off_st : off_st + 28]), "0x023D3578 not zero!"
    s5_buf[off_st : off_st + 28] = slot_tbl

    # Expand SEC5_VOC_SPELLS (0x023D3558..0x023D3574, overwriting old 20B + 8B zero pad)
    off_vt = SEC5_VOC_SPELLS - s5.ramAddress
    assert all(b == 0 for b in s5_buf[off_vt + 20 : off_vt + 28]), "0x023D356C not zero!"
    s5_buf[off_vt : off_vt + 28] = voc_tbl

    # Write SEC7_EXTRA_SPELLS (get_entry at 0x023D1A34, get_count at 0x023D1A84)
    s7_buf[SEC7_EXTRA_SPELLS - s7.ramAddress : SEC7_EXTRA_SPELLS - s7.ramAddress + len(sec7_blob)] = sec7_blob

    def patch_s0(addr: int, old_asm: str, new_asm: str) -> None:
        o, n = asm(old_asm, addr), asm(new_asm, addr)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + len(o)]) == o, f"arm9 mismatch at {hex(addr)}"
        s0_buf[off : off + len(n)] = n

    patch_s0(0x0209A9EC, "b 0x023D1A48", f"b {SEC7_EXTRA_SPELLS}")
    patch_s0(0x0209ABD4, "cmp r6, #0x47", "cmp r6, #0x48")
    patch_s0(0x0209AC50, "cmp r4, #0x47", "cmp r4, #0x48")

    if args.preview_sizz:
        # Grant ONLY slots 71 (954 Crame), 25 (955 Supercrame), and 68 (951 Fournaise/Inferno) on Ally4 (1, Mage) ONLY!
        enum_stub = asm(
            """
            tst r2, r3, lsl r1
            bxne lr
            cmp r6, #71
            cmpne r6, #25
            cmpne r6, #68
            bne no
            add r2, r5, #0x500
            ldrh r2, [r2, #0x68]
            cmp r2, #1
            bne no
            movs r2, #1
            bx lr
          no:
            movs r2, #0
            bx lr
            """,
            0x0209ABE4,
        )
        assert len(enum_stub) <= 68, len(enum_stub)
        s0_buf[0x0209ABE4 - s0.ramAddress : 0x0209ABE4 - s0.ramAddress + len(enum_stub)] = enum_stub

        has_stub = asm(
            """
            cmp r1, #71
            cmpne r1, #25
            cmpne r1, #68
            bne 0x02083bd0
            add r2, r0, #0x500
            ldrh r2, [r2, #0x68]
            cmp r2, #1
            bne 0x02083bd0
            mov r0, #1
            bx lr
            """,
            PREVIEW_HAS_SPELL,
        )
        assert len(has_stub) <= 48, len(has_stub)
        s7_buf[PREVIEW_HAS_SPELL - s7.ramAddress : PREVIEW_HAS_SPELL - s7.ramAddress + len(has_stub)] = has_stub

        patch_s0(0x0209ABC4, "tst r2, r3, lsl r1", "bl 0x0209abe4")
        patch_s0(0x0209AC64, "b 0x02083bd0", f"b {PREVIEW_HAS_SPELL}")

    s0.data, s4.data, s5.data, s7.data = bytes(s0_buf), bytes(s4_buf), bytes(s5_buf), bytes(s7_buf)
    rom.arm9 = arm9.save(compress=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    tag = "v51 sizz preview" if args.preview_sizz else "v51 clean"
    out_rom = OUT_DIR / f"Dragon Quest IX - {tag}.nds"
    manifest_path = OUT_DIR / ("manifest_preview.json" if args.preview_sizz else "manifest.json")
    rom.saveToFile(str(out_rom))

    manifest = {
        "installed": False,
        "preview_sizz_only": args.preview_sizz,
        "base_clean_v50_sha256": base_sha,
        "candidate_rom": str(out_rom),
        "candidate_sha256": sha(out_rom),
        "crame_954": {
            "slot": 71,
            "class": "Armagicien (voc 8)",
            "lv": 16,
            "mp": 0 if args.preview_sizz else 8,
            "real_mp": 8,
            "reach": "1 groupe (cloned from Superglace w[3]=0x30008)",
            "dmg": "PMag 34..155 (lo=100..hi=999)",
            "vfx": "effect/em0600.chr (simultaneous flames, exact op_count=27)",
            "sfx": 121,
        },
        "supercrame_955": {
            "slot": 25,
            "class": "Armagicien (voc 8)",
            "lv": 42,
            "mp": 0 if args.preview_sizz else 22,
            "real_mp": 22,
            "reach": "Tous (cloned from Mégabang w[3]=0x40000)",
            "dmg": "PMag 88..260 (lo=220..hi=999)",
            "vfx": "effect/em0610.chr (simultaneous wall of flames, exact op_count=27)",
            "sfx": 122,
        },
        "dual_search_sec4_crash_fix": "0x023D5C68..0x023D5CFC (restored EXP STATE 0x023D4710..0x023D47F0 to zero)",
        "tag102_vanilla_untouched": True,
        "all_10_custom_bacts_strict_audit": True,
        "slots_used": "72/72 (0..71)",
    }
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
