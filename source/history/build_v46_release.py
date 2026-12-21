# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v46 definitive release ROM on top of installed v45:
  1. Remove ALL temporary 0-MP showcase / Zap test cheats and restore ALL vanilla enemy abilities
     (234 Paralaser, 298 Flammenmasse, 300 Trou d'air, 553 Péplume, 554 Désastre,
      556 Colère des dieux, 565 Basta la vista) to 100% untouched vanilla records, descriptions,
     and vanilla actskl.nsarc!
  2. Finalize permanent Priest Zap line (946 Éclair / 947 Superéclair / 948 Mégaéclair):
     - Restore balanced MP costs: 4 / 10 / 22 PM (dual-stat scaling: max(PMag,PSoin) + 0.5*min).
     - Synchronize SFX, lightning impact, and damage to the exact frame using pure instant
       thunderbolt SFX 209 (SEQ_SP_t0130) via single-shot 0x0046 + tightened waits matched to
       em0710.chr (16 frames) & em0720.chr (15 frames):
         * 946 Éclair      (sp013): 0x0041 wait 850 ms -> 260 ms
         * 947 Superéclair (sp016): 0x003f/0x0041 waits 750/200 ms -> 200/150 ms
         * 948 Mégaéclair  (sp023): 0x0008 wait 500 ms -> 260 ms
  3. Add 3 brand-new permanent ultimate player spells on dedicated player IDs (949..951) and
     save-persistent spell slots 66..68 (inside DQ9's existing 9-byte = 72-bit save bitfield!):
     - 949 (slot 66): Pluie de météorites / Meteor Shower (Sage Lv 54, 32 MP, Earth, AoE, PMag 210-780)
     - 950 (slot 67): Ultratornade / Kaswooshle           (Sage Lv 50, Troubadour Lv 52, 28 MP, Wind, AoE, PMag 185-690)
     - 951 (slot 68): Fournaise / Inferno                 (Armagicien Lv 52, Sommité Lv 52, 28 MP, Fire, AoE, PMag 195-720)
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
import ndspy.narc
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from build_v40_release import repack_gp2
from build_v42_release import add_narc_files_fixed
from build_v45_release import make_bact_v45
from inspect_rom import ROM as ORIG_ROM, tagged
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V45_SHA256 = "c674b68fb02c4ac4a7528c068bfdf0ce9637f8394ae2fec06427baecd9bde15a"
OUT_DIR = ROOT / "build" / "party6" / "v46_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v46 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

RESTORE_VANILLA_ENEMY_AIDS = (234, 298, 300, 553, 554, 556, 565)
ZAP_FINAL_MP = {946: 4, 947: 10, 948: 22}

NEW_ULTIMATE_SPELLS = [
    dict(
        aid=949, slot=66, clone_from=23, mp=32, reach=3, elem=5, w4=0x7411,
        lo=280, hi=999, base=210, peak=780, spread=22, cap=2999,
        learns=[(11, 54)],  # Sage Lv 54
        tpl="sp023.bact", vfx_chr="effect/b111060.chr", sfx=813, sfx_sub=0,
        name_fr="Pluie de m<'e>t<'e>orites", name_en="Meteor Shower",
        desc_fr="Invoque une pluie de m<'e>t<'e>orites. <PLTT=7>PMag 210-780<PLTT=15>",
        desc_en="Calls down a rain of meteors on all foes. <PLTT=7>MMig 210-780<PLTT=15>",
    ),
    dict(
        aid=950, slot=67, clone_from=20, mp=28, reach=3, elem=3, w4=0x7411,
        lo=260, hi=999, base=185, peak=690, spread=18, cap=2999,
        learns=[(11, 50), (6, 52)],  # Sage Lv 50, Troubadour Lv 52
        tpl="sp020.bact", vfx_chr="effect/em0330.chr", sfx=135, sfx_sub=0,
        name_fr="Ultratornade", name_en="Kaswooshle",
        desc_fr="D<'e>cha<^i>ne une tornade titanesque sur tous. <PLTT=7>PMag 185-690<PLTT=15>",
        desc_en="Unleashes a titanic cyclone on all foes. <PLTT=7>MMig 185-690<PLTT=15>",
    ),
    dict(
        aid=951, slot=68, clone_from=23, mp=28, reach=3, elem=1, w4=0x7451,
        lo=260, hi=999, base=195, peak=720, spread=20, cap=2999,
        learns=[(9, 52), (12, 52)],  # Armagicien Lv 52, Sommité Lv 52
        tpl="sp023.bact", vfx_chr="effect/em0030.chr", sfx=123, sfx_sub=1,
        name_fr="Fournaise", name_en="Inferno",
        desc_fr="Embrase tous les ennemis d<1>une fournaise. <PLTT=7>PMag 195-720<PLTT=15>",
        desc_en="Engulfs all foes in a blazing inferno. <PLTT=7>MMig 195-720<PLTT=15>",
    ),
]

SEC7_EXTRA_SPELLS = 0x023D1A34  # 140B freed in sec[7] (was v40 temporary TEST_SKILL_INJECT, permanent code cave!)


def make_zap_bact_synced(tpl_name: str, tpl_bytes: bytes, vfx_chr: str, sfx: int) -> bytes:
    """Build timing-synchronized Zap .bact matching em0710 (16f) / em0720 (15f) with instant thunder 209."""
    blob = bytearray(make_bact_v45(tpl_name, tpl_bytes, vfx_chr, sfx, 0))
    if tpl_name == "sp013.bact":
        # 0xb8: op=0x0041 wait before hit shake/damage: 850 ms -> 260 ms
        assert struct.unpack_from("<II", blob, 0xB8) == (0x01010041, 850)
        struct.pack_into("<I", blob, 0xBC, 260)
    elif tpl_name == "sp016.bact":
        # 0xd4: op=0x003f inter-target wait 750 ms -> 200 ms; 0xdc: op=0x0041 impact wait 200 ms -> 150 ms
        assert struct.unpack_from("<II", blob, 0xD4) == (0x0101003F, 750)
        assert struct.unpack_from("<II", blob, 0xDC) == (0x01010041, 200)
        struct.pack_into("<I", blob, 0xD8, 200)
        struct.pack_into("<I", blob, 0xE0, 150)
    elif tpl_name == "sp023.bact":
        # 0xe8: op=0x0008 wait before AoE impact shake/damage: 500 ms -> 260 ms
        assert struct.unpack_from("<II", blob, 0xE8) == (0x01010008, 500)
        struct.pack_into("<I", blob, 0xEC, 260)
    else:
        raise ValueError(tpl_name)
    return bytes(blob)


def patch_actdt_b_v46(cur_gp2: bytes, orig_gp2: bytes) -> bytes:
    _, cur_entries = est.archive(cur_gp2)
    _, orig_entries = est.archive(orig_gp2)
    cur_map = dict(cur_entries)
    orig_map = dict(orig_entries)

    # 1. Append 3 strictly-ascending damage ranges (135, 136, 137) to actdamage_b.nat
    dmg = bytearray(cur_map["actdamage_b.nat"])
    old_cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert old_cnt == 110 and len(dmg) == 4 + 8 * old_cnt
    existing_ids = [struct.unpack_from("<I", dmg, 4 + i * 8)[0] & 0xFF for i in range(old_cnt)]
    assert existing_ids == sorted(existing_ids) and existing_ids[-1] == 134
    struct.pack_into("<I", dmg, 0, old_cnt + len(NEW_ULTIMATE_SPELLS))
    range_ids = {}
    for dmg_id, sp in enumerate(NEW_ULTIMATE_SPELLS, 135):
        a = (dmg_id & 0xFF) | ((sp["spread"] & 0x3FF) << 8)
        b = (sp["base"] & 0x3FF) | ((sp["base"] & 0x3FF) << 10) | ((sp["peak"] & 0x3FF) << 20)
        dmg.extend(struct.pack("<II", a, b))
        range_ids[sp["aid"]] = dmg_id
    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Update all 5 actdt_b_*.nat tables:
    #    - Restore vanilla enemy entries (234, 298, 300, 553, 554, 556, 565) verbatim from ORIG_ROM!
    #    - Set real MP costs (4 / 10 / 22) on Zap line (946, 947, 948).
    #    - Append dedicated player spells 949, 950, 951!
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actdt_b_{lang}.nat"
        orig_raw = orig_map[nm]
        orig_n = struct.unpack_from("<I", orig_raw, 0)[0] & 4095
        orig_recs = orig_raw[4 : 4 + 60 * orig_n]
        orig_strs = orig_raw[4 + 60 * orig_n :]
        orig_by_aid = {}
        for i in range(orig_n):
            w = list(struct.unpack_from("<15I", orig_recs, i * 60))
            aid = w[1] & 4095
            end = orig_strs.index(0, w[0])
            orig_by_aid[aid] = (w, orig_strs[w[0] : end])

        raw = cur_map[nm]
        hdr = struct.unpack_from("<I", raw, 0)[0]
        n = hdr & 4095
        str_len = hdr >> 12
        recs_raw = bytearray(raw[4 : 4 + 60 * n])
        strs = bytearray(raw[4 + 60 * n :])
        assert len(strs) == str_len

        by_aid = {}
        for i in range(n):
            w = list(struct.unpack_from("<15I", recs_raw, i * 60))
            aid = w[1] & 4095
            if aid in RESTORE_VANILLA_ENEMY_AIDS:
                ow, oname_b = orig_by_aid[aid]
                # Preserve exact original name string (append to strs cleanly so offsets stay valid)
                name_off = len(strs)
                strs.extend(oname_b + b"\x00")
                ow = list(ow)
                ow[0] = name_off
                struct.pack_into("<15I", recs_raw, i * 60, *ow)
                w = ow
            elif aid in ZAP_FINAL_MP:
                w[2] = (w[2] & ~0xFF) | ZAP_FINAL_MP[aid]
                struct.pack_into("<15I", recs_raw, i * 60, *w)
            by_aid[aid] = w
        assert max(by_aid) == 948

        for sp in NEW_ULTIMATE_SPELLS:
            w = list(by_aid[sp["clone_from"]])
            name_str = sp["name_fr"] if lang == "fr" else sp["name_en"]
            name_off = len(strs)
            strs.extend(name_str.encode("utf-8") + b"\x00")
            w[0] = name_off
            w[1] = (sp["aid"] & 4095) | ((sp["lo"] & 1023) << 12) | ((sp["hi"] & 1023) << 22)
            w[2] = (
                (w[2] & ~((0xFF) | (0xFF << 14) | (0x1F << 22)))
                | (sp["mp"] & 0xFF)
                | ((range_ids[sp["aid"]] & 0xFF) << 14)
                | ((sp["elem"] & 0x1F) << 22)
            )
            w[4] = sp["w4"]
            w[5] = (w[5] & 0x0FFFFFFF) | ((sp["reach"] & 0xF) << 28)
            w[7] = (w[7] & ~0x3FFF) | (sp["cap"] & 0x3FFF)
            recs_raw.extend(struct.pack("<15I", *w))

        while len(strs) % 4 != 0:
            strs.append(0)
        new_n = n + len(NEW_ULTIMATE_SPELLS)
        new_hdr = (new_n & 4095) | (len(strs) << 12)
        replacements[nm] = struct.pack("<I", new_hdr) + bytes(recs_raw) + bytes(strs)

    return repack_gp2(cur_gp2, replacements)


def patch_actexp_v46(cur_gp2: bytes, orig_gp2: bytes) -> bytes:
    _, cur_entries = est.archive(cur_gp2)
    _, orig_entries = est.archive(orig_gp2)
    cur_map = dict(cur_entries)
    orig_map = dict(orig_entries)
    replacements = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        orig_tbl = est.nat(orig_map[nm])
        # Restore or remove temporary showcase descriptions so enemy entries are 100% vanilla!
        for aid in RESTORE_VANILLA_ENEMY_AIDS:
            k = str(aid)
            if k in orig_tbl:
                tbl[k] = orig_tbl[k]
            else:
                tbl.pop(k, None)
        # Add clean FR + EN descriptions for 949, 950, 951
        for sp in NEW_ULTIMATE_SPELLS:
            tbl[str(sp["aid"])] = sp["desc_fr"] if lang == "fr" else sp["desc_en"]
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        replacements[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, replacements)


def patch_spelltable_v46(cur_raw: bytes) -> bytes:
    """Append tag-103 learn rows for slots 66..68 (Sage, Troubadour, Armagicien, Sommité)."""
    t = tagged(cur_raw)
    buf = bytearray(cur_raw)
    old_cnt, old_end, tail_len, unk = struct.unpack_from("<4I", buf, 0)
    term_off = old_end - 4
    assert struct.unpack_from("<I", buf, term_off)[0] == 0xFFFFFFFF
    last103 = [r for r in t["records"] if r["tag"] == 103][-1]
    sample_hdr = struct.unpack_from("<I", buf, last103["offset"])[0]

    new_rows = []
    for sp in NEW_ULTIMATE_SPELLS:
        for voc, lv in sp["learns"]:
            new_rows.append((voc, sp["slot"], lv))

    new_recs = bytearray()
    for voc, slot, lv in new_rows:
        new_recs.extend(struct.pack("<IIII", sample_hdr, voc, slot, lv))

    out = bytearray(buf[:term_off]) + new_recs + bytearray(buf[term_off:])
    struct.pack_into("<II", out, 0, old_cnt + len(new_rows), old_end + len(new_recs))
    chk = tagged(bytes(out))
    assert len(chk["records"]) == old_cnt + len(new_rows)
    # Verify no vocation exceeds the 20-spell tag-103 cap!
    voc_counts = {}
    for r in chk["records"]:
        if r["tag"] == 103:
            v = r["values"][0]
            voc_counts[v] = voc_counts.get(v, 0) + 1
            assert voc_counts[v] <= 20, f"Vocation {v} exceeded 20-spell cap ({voc_counts[v]})!"
    return bytes(out)


def build_sec7_slot_hooks() -> tuple[bytes, int, int]:
    """Build resident extra-slot lookup & count hooks in sec[7] (0x023D1A34) for slots 66..68."""
    table_addr = SEC7_EXTRA_SPELLS
    get_entry_addr = SEC7_EXTRA_SPELLS + 0x10
    get_count_addr = SEC7_EXTRA_SPELLS + 0x50

    table = b"".join(struct.pack("<HH", sp["slot"], sp["aid"]) for sp in NEW_ULTIMATE_SPELLS)
    table = table.ljust(0x10, b"\x00")

    get_entry = asm(
        f"""
        cmp r1, #0x42
        blt native
        cmp r1, #0x45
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
    assert len(get_entry) <= 0x40, len(get_entry)

    get_count = asm(
        """
        ldr r0, [r0]
        cmp r0, #0
        ldrne r0, [r0, #0x108]
        addne r0, r0, #3
        moveq r0, #0
        bx lr
        """,
        get_count_addr,
    )
    assert len(get_count) <= 0x30, len(get_count)

    blob = bytearray(0x80)
    blob[0x00 : 0x10] = table
    blob[0x10 : 0x10 + len(get_entry)] = get_entry
    blob[0x50 : 0x50 + len(get_count)] = get_count
    return bytes(blob), get_entry_addr, get_count_addr


def main() -> None:
    base_sha = sha(BASE_ROM)
    assert base_sha == EXPECTED_V45_SHA256, f"Expected installed v45 ({EXPECTED_V45_SHA256}), got {base_sha}"

    orig_rom = ndspy.rom.NintendoDSRom.fromFile(str(ORIG_ROM))
    orig_actspl = bytes(orig_rom.getFileByName("data/skill/actspl.nsarc"))
    orig_actskl = bytes(orig_rom.getFileByName("data/skill/actskl.nsarc"))
    orig_actdt_b = bytes(orig_rom.getFileByName("data/prm/actdt_b.gp2"))
    orig_actexp = bytes(orig_rom.getFileByName("data/prm/actexp.gp2"))

    spl_narc = ndspy.narc.NARC(orig_actspl)
    tpl_cache = {
        fn: bytes(spl_narc.files[spl_narc.filenames.idOf(fn)])
        for fn in ("sp013.bact", "sp016.bact", "sp020.bact", "sp023.bact")
    }

    # Build ONLY our 6 permanent player spell .bacts in actspl.nsarc (actskl.nsarc restored 100% vanilla!)
    new_spl = {
        "sp946.bact": make_zap_bact_synced("sp013.bact", tpl_cache["sp013.bact"], "effect/em0710.chr", 209),
        "sp947.bact": make_zap_bact_synced("sp016.bact", tpl_cache["sp016.bact"], "effect/em0710.chr", 209),
        "sp948.bact": make_zap_bact_synced("sp023.bact", tpl_cache["sp023.bact"], "effect/em0720.chr", 209),
    }
    for sp in NEW_ULTIMATE_SPELLS:
        new_spl[f"sp{sp['aid']:03d}.bact"] = make_bact_v45(
            sp["tpl"], tpl_cache[sp["tpl"]], sp["vfx_chr"], sp["sfx"], sp["sfx_sub"]
        )
    fixed_spl = add_narc_files_fixed(orig_actspl, new_spl)

    rom = ndspy.rom.NintendoDSRom.fromFile(str(BASE_ROM))

    # 1. Clean data archives
    rom.setFileByName("data/skill/actspl.nsarc", fixed_spl)
    rom.setFileByName("data/skill/actskl.nsarc", orig_actskl)  # 100% vanilla!
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_v46(bytes(rom.getFileByName("data/prm/actdt_b.gp2")), orig_actdt_b))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v46(bytes(rom.getFileByName("data/prm/actexp.gp2")), orig_actexp))
    rom.setFileByName("data/prm/spelltable.bin", patch_spelltable_v46(bytes(rom.getFileByName("data/prm/spelltable.bin"))))

    # 2. Patch arm9: remove temporary Zap test cheats + enable spell slots 66..68 in sec[7] (permanent code cave!)
    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s0_buf = bytearray(s0.data)
    s7 = next(s for s in arm9.sections if s.ramAddress == 0x023D1000)
    s7_buf = bytearray(s7.data)

    sec7_blob, get_entry_addr, get_count_addr = build_sec7_slot_hooks()
    s7_off = SEC7_EXTRA_SPELLS - s7.ramAddress
    s7_buf[s7_off : s7_off + len(sec7_blob)] = sec7_blob

    def patch_s0(addr: int, old_asm: str, new_asm: str) -> None:
        o = asm(old_asm, addr)
        n = asm(new_asm, addr)
        assert len(o) == len(n)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + len(o)]) == o, f"arm9 mismatch at {hex(addr)}: {s0_buf[off:off+len(o)].hex()}"
        s0_buf[off : off + len(n)] = n

    # Remove temporary v40 Zap test cheats
    patch_s0(0x0209ABC4, "bl 0x0209abe4", "tst r2, r3, lsl r1")
    patch_s0(0x0209AC64, "b 0x023d1db0", "b 0x02083bd0")
    # Extend spell slot cap 0x42 (66) -> 0x45 (69) for slots 66, 67, 68
    patch_s0(0x0209ABD4, "cmp r6, #0x42", "cmp r6, #0x45")
    patch_s0(0x0209AC50, "cmp r4, #0x42", "cmp r4, #0x45")
    patch_s0(0x0209A9EC, "ldr ip, [r0]", f"b {get_entry_addr}")
    patch_s0(0x0209AA50, "ldr r0, [r0]", f"b {get_count_addr}")
    # Allocate actdamage_b.nat (908 B) from battle heap2 (r7 = sl+0x58, ~31 KiB free, same lifetime as
    # actdt_b strings) instead of battle heap1 (r8 = 0x30000), freeing +908 B before the 0x26a80 enemy sub-heap!
    patch_s0(0x02079E04, "mov r1, r8", "mov r1, r7")

    s0.data = bytes(s0_buf)
    s7.data = bytes(s7_buf)
    rom.arm9 = arm9.save(compress=True)

    # 3. Patch ov0 (remove temporary v40 7-skill showcase hooks) + ov2 & ov26 (expand 66-slot stack buffers to 72+)
    overlays = rom.loadArm9Overlays()

    def patch_ov(oid: int, edits: list[tuple[int, str, str]]) -> None:
        ov = overlays[oid]
        buf = bytearray(ov.data)
        for addr, cur_asm, new_asm in edits:
            o = asm(cur_asm, addr)
            n = asm(new_asm, addr)
            assert len(o) == len(n)
            off = addr - ov.ramAddress
            assert bytes(buf[off : off + len(o)]) == o, f"ov{oid} mismatch at {hex(addr)}: {buf[off:off+len(o)].hex()}"
            buf[off : off + len(n)] = n
        ov.data = bytes(buf)
        rom.files[ov.fileID] = ov.save(compress=ov.compressed)

    patch_ov(0, [
        (0x0217C398, "b 0x023d1a34", "add r0, sl, #0x88"),
        (0x0217C3F4, "b 0x023d196c", "cmp r0, #0"),
    ])
    # ov2 field spell builder (0x02157178..0x021573ec): expand stack 0xc8 -> 0xe0 (aids[72] at sp+0, slots[72] at sp+0x90)
    patch_ov(2, [
        (0x02157178, "sub sp, sp, #0xc8", "sub sp, sp, #0xe0"),
        (0x021571E0, "add r1, sp, #0x84", "add r1, sp, #0x90"),
        (0x021571E4, "mov r2, #0x42", "mov r2, #0x48"),
        (0x021571F4, "mov r1, #0x84", "mov r1, #0x90"),
        (0x02157208, "add r1, sp, #0x84", "add r1, sp, #0x90"),
        (0x02157248, "add r1, sp, #0x84", "add r1, sp, #0x90"),
        (0x02157288, "mov r2, #0x42", "mov r2, #0x48"),
        (0x02157290, "add r0, sp, #0x84", "add r0, sp, #0x90"),
        (0x0215729C, "add r1, sp, #0x84", "add r1, sp, #0x90"),
        (0x021572A4, "mov r2, #0x42", "mov r2, #0x48"),
        (0x021572B8, "add r2, sp, #0x84", "add r2, sp, #0x90"),
        (0x021572D4, "mov r2, #0x84", "mov r2, #0x90"),
        (0x021572E0, "add r1, sp, #0x84", "add r1, sp, #0x90"),
        (0x02157318, "addne r1, sp, #0x84", "addne r1, sp, #0x90"),
        (0x021573EC, "add sp, sp, #0xc8", "add sp, sp, #0xe0"),
    ])
    # ov26 battle spell builder (0x021dc900..0x021dcdfc): shift u8 slots[] sp+0x380 -> sp+0x370
    # (82 bytes sp+0x370..0x3c1 >= 72 bits), leaving u16 aids[287] at sp+0x3c2..0x5ff 100% untouched!
    patch_ov(26, [
        (0x021DCAEC, "add r1, sp, #0x380", "add r1, sp, #0x370"),
        (0x021DCB04, "add r2, sp, #0x380", "add r2, sp, #0x370"),
        (0x021DCB18, "add fp, sp, #0x380", "add fp, sp, #0x370"),
    ])
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rom.saveToFile(str(OUT_ROM))
    cand_sha = sha(OUT_ROM)

    manifest = dict(
        installed=False,
        base_sha256=base_sha,
        candidate_rom=str(OUT_ROM),
        candidate_sha256=cand_sha,
        temporary_cheats_removed=True,
        vanilla_enemy_abilities_restored=list(RESTORE_VANILLA_ENEMY_AIDS),
        zap_line_final=dict(
            mp_costs=ZAP_FINAL_MP,
            sfx=209,
            waits_ms=dict(eclair=260, supereclair=[200, 150], megaeclair=260),
        ),
        new_ultimate_spells=[
            dict(
                aid=sp["aid"], slot=sp["slot"], name_fr=sp["name_fr"], name_en=sp["name_en"],
                mp=sp["mp"], elem=sp["elem"], range=[sp["base"], sp["peak"]],
                learns=sp["learns"], vfx=sp["vfx_chr"], sfx=[sp["sfx"], sp["sfx_sub"]],
            )
            for sp in NEW_ULTIMATE_SPELLS
        ],
        actspl_header=fixed_spl[:8].hex(),
        actskl_vanilla_exact=(orig_actskl == bytes(rom.getFileByName("data/skill/actskl.nsarc"))),
    )
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps(manifest, indent=2))
