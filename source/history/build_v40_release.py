# Historical Water’s Edition patch source. See README.md in this directory.
"""Spell data writers used by later patches."""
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
from inspect_rom import tagged
from install_party6 import sha

BASE_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V39_SHA256 = "385572ffd94df50f6bf8fd0d2fd9510721ec936390887db5435dcc8864005003"
OUT_DIR = ROOT / "build" / "party6" / "v40_release"
OUT_ROM = OUT_DIR / "Dragon Quest IX - v40 candidate.nds"
MANIFEST = OUT_DIR / "manifest.json"

# New Zap line specs: (aid, spell_slot, learn_lv, clone_from, mp, reach, elem, lo, hi, base, peak, spread, cap, vfx_chr, names, descs)
# Note: mp is temporarily 0 for user visual/damage testing (final MP will be 4 / 10 / 22 once validated).
ZAP_SPELLS = [
    dict(
        aid=946, slot=61, learn_lv=8, clone_from=13, mp=0, final_mp=4, reach=2, elem=4,
        lo=60, hi=999, base=30, peak=210, spread=6, cap=999,
        bact_tpl="sp013.bact", vfx_chr="effect/em0710.chr",
        name_fr="<'E>clair", name_en="Zap",
        desc_fr="Foudroie un ennemi d<1>un <'e>clair sacr<'e>. <PLTT=7>PMag+PSoin 30-210<PLTT=15>",
        desc_en="Strikes one foe with sacred lightning. <PLTT=7>MMig+MMend 30-210<PLTT=15>",
    ),
    dict(
        aid=947, slot=62, learn_lv=24, clone_from=19, mp=0, final_mp=10, reach=4, elem=4,
        lo=140, hi=999, base=80, peak=390, spread=12, cap=1999,
        bact_tpl="sp013.bact", vfx_chr="effect/em1650.chr",
        name_fr="Super<'e>clair", name_en="Zapple",
        desc_fr="Foudroie un groupe de lumi<`e>re dor<'e>e. <PLTT=7>PMag+PSoin 80-390<PLTT=15>",
        desc_en="Blasts a group with golden lightning. <PLTT=7>MMig+MMend 80-390<PLTT=15>",
    ),
    dict(
        aid=948, slot=65, learn_lv=46, clone_from=23, mp=0, final_mp=22, reach=3, elem=4,
        lo=260, hi=999, base=165, peak=620, spread=18, cap=2999,
        bact_tpl="sp013.bact", vfx_chr="effect/em0720.chr",
        name_fr="M<'e>ga<'e>clair", name_en="Kazap",
        desc_fr="Invoque la foudre divine sur tous. <PLTT=7>PMag+PSoin 165-620<PLTT=15>",
        desc_en="Calls divine lightning upon all foes. <PLTT=7>MMig+MMend 165-620<PLTT=15>",
    ),
]

# Temporary 7-enemy VFX showcase (0 MP, zero save changes)
SHOWCASE_SKILLS = [
    # (aid, archive, bact_tpl, vfx_chr, desc_fr, desc_en)
    (234, "actskl", "sp013.bact", "effect/z024010.chr",
     "Test visuel : rayon Paralaser. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Paralaser beam. <PLTT=7>0 MP<PLTT=15>"),
    (298, "actspl", "sp021.bact", "effect/em0000.chr",
     "Test visuel : boule Flammenmasse. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Kerfrizz blast. <PLTT=7>0 MP<PLTT=15>"),
    (300, "actskl", "sp021.bact", "effect/z070110.chr",
     "Test visuel : onde Trou d<1>air. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Thin Air wave. <PLTT=7>0 MP<PLTT=15>"),
    (553, "actskl", "sp021.bact", "effect/b110060.chr",
     "Test visuel : onde P<'e>plume. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Break Down wave. <PLTT=7>0 MP<PLTT=15>"),
    (554, "actskl", "sp021.bact", "effect/b111060.chr",
     "Test visuel : pluie D<'e>sastre. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Starfall meteors. <PLTT=7>0 MP<PLTT=15>"),
    (556, "actskl", "sp013.bact", "effect/b111070.chr",
     "Test visuel : Col<`e>re des dieux. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Wrath of the Gods. <PLTT=7>0 MP<PLTT=15>"),
    (565, "actskl", "sp021.bact", "effect/eb2010.chr",
     "Test visuel : flash Basta la vista. <PLTT=7>0 PM<PLTT=15>",
     "Visual test: Blinder flash. <PLTT=7>0 MP<PLTT=15>"),
]

# Actor assignment: (actor_id, aid1, aid2)
SHOWCASE_ASSIGN = [
    (0, 300, 556),   # Water:    Trou d'air + Colère des dieux
    (3, 554, 0),     # Ally2:   Désastre
    (2, 553, 0),     # Ally3: Péplume
    (1, 298, 0),     # Ally4:    Flammenmasse
    (233, 234, 0),   # Ally5:    Paralaser
    (234, 565, 0),   # Ally6:   Basta la vista
]


def make_bact_with_effect(tpl_bytes: bytes, new_chr: str) -> bytes:
    """Replace the primary effect/*.chr string at offset 0 of a .bact string table cleanly."""
    str_off = struct.unpack_from("<I", tpl_bytes, 4)[0]
    code = bytearray(tpl_bytes[:str_off])
    str_tbl = tpl_bytes[str_off:]
    first_nul = str_tbl.index(0)
    old_chr = str_tbl[:first_nul].decode("ascii")
    assert old_chr.startswith("effect/") and old_chr.endswith(".chr"), old_chr
    tail = str_tbl[first_nul + 1 :]  # e.g. b'magic\x00...'
    new_chr_b = new_chr.encode("ascii") + b"\x00"
    delta = len(new_chr_b) - (first_nul + 1)
    # Note: in sp013.bact and sp021.bact, only string 0 (effect/*.chr) is referenced at offset 0;
    # check if any other string offset in opcodes references tail (magic at first_nul+1) — update if delta != 0!
    if delta != 0:
        old_magic_off = first_nul + 1
        # Check u32 occurrences of old_magic_off? Actually in sp013/sp021, 'magic' is at offset 0x12 (18)!
        # Let's check exact opcode referencing 'magic' (opcode 0x0003? No, 0x0003 has args 7, 18 = 0x12!).
        # Updating ANY u32 == old_magic_off in opcode 0x0003 (03 00 02 01 07 00 00 00 <off>) keeps 'magic' valid!
        pat = b"\x03\x00\x02\x01\x07\x00\x00\x00" + struct.pack("<I", old_magic_off)
        idx = code.find(pat)
        if idx != -1:
            struct.pack_into("<I", code, idx + 8, old_magic_off + delta)
    new_str = bytearray(new_chr_b + tail)
    # Trim trailing 0xFF padding and re-pad to 16-byte alignment like original
    while new_str and new_str[-1] == 0xFF:
        new_str.pop()
    while (len(code) + len(new_str)) % 16 != 0:
        new_str.append(0xFF)
    return bytes(code) + bytes(new_str)


def add_narc_files(narc_bytes: bytes, new_files: dict[str, bytes]) -> bytes:
    """Insert or replace files in a NARC archive, preserving alphabetical filename order."""
    narc = ndspy.narc.NARC(narc_bytes)
    existing = {}
    for fn in narc.filenames.files:
        existing[fn] = bytes(narc.files[narc.filenames.idOf(fn)])
    existing.update(new_files)
    names = sorted(existing.keys())
    out = ndspy.narc.NARC()
    out.filenames = ndspy.fnt.Folder(files=names)
    out.files = [existing[nm] for nm in names]
    res = out.save()
    # Round-trip check
    chk = ndspy.narc.NARC(res)
    for nm, blob in new_files.items():
        assert bytes(chk.files[chk.filenames.idOf(nm)]) == blob
    return res


def repack_gp2(orig_gp2: bytes, replacements: dict[str, bytes]) -> bytes:
    """Repack any GPC2 archive (handling both raw and region-headed members) with round-trip verification."""
    import zlib
    assert orig_gp2[:4] == b"GPC2"
    n = struct.unpack_from("<H", orig_gp2, 4)[0] & 4095
    no_w, do_w, ns = struct.unpack_from("<HHH", orig_gp2, 8)
    no, do = no_w * 4, do_w * 4
    f16 = struct.unpack_from("<I", orig_gp2, 16)[0]
    raw_members = bool(f16 & (1 << 28))
    names_region = orig_gp2[no:do]
    names = est.region(names_region)

    codec, orig_entries = est.archive(orig_gp2)
    orig_map = dict(orig_entries)
    index_raw = est.decode(orig_gp2[24:no], 12 * n, codec)

    new_index = bytearray()
    data_area = bytearray()
    for i in range(n):
        crc, a, c = struct.unpack_from("<III", index_raw, 12 * i)
        name_off = (a >> 24) | ((c >> 24) << 8)
        end = names.index(0, name_off)
        name = names[name_off:end].decode("ascii")
        assert zlib.crc32(name.encode()) == crc
        if name in replacements:
            uncomp = replacements[name]
            chunk = uncomp if raw_members else (struct.pack("<I", len(uncomp) << 3) + uncomp)
        else:
            start = do + (a & 0xFFFFFF) * 4
            length = c & 0xFFFFFF
            chunk = orig_gp2[start : start + length]
        assert len(data_area) % 4 == 0
        start_words = len(data_area) // 4
        length = len(chunk)
        new_a = start_words | ((name_off & 0xFF) << 24)
        new_c = length | (((name_off >> 8) & 0xFF) << 24)
        new_index.extend(struct.pack("<III", crc, new_a, new_c))
        data_area.extend(chunk)
        while len(data_area) % 4 != 0:
            data_area.append(0)

    new_no = 24 + len(new_index)
    assert new_no % 4 == 0
    names_pad = bytearray(names_region)
    while len(names_pad) % 4 != 0:
        names_pad.append(0)
    new_do = new_no + len(names_pad)
    new_f16 = (f16 & 0xF0000000) | ((len(data_area) // 4) & 0x0FFFFFFF)
    header = bytearray(orig_gp2[:24])
    struct.pack_into("<HHH", header, 8, new_no // 4, new_do // 4, ns)
    struct.pack_into("<I", header, 16, new_f16)
    result = bytes(header) + bytes(new_index) + bytes(names_pad) + bytes(data_area)

    _, chk_entries = est.archive(result)
    chk_map = dict(chk_entries)
    assert len(chk_entries) == n
    for nm, val in orig_map.items():
        expected = replacements.get(nm, val)
        assert chk_map[nm] == expected, f"GP2 round-trip mismatch for {nm}"
    return result


def patch_actdt_b_gp2(orig_gp2: bytes) -> bytes:
    """Append 3 damage ranges to actdamage_b.nat and 3 Zap spells (946..948) to all 5 actdt_b_*.nat."""
    _, entries = est.archive(orig_gp2)
    emap = dict(entries)

    # 1. Append 3 strictly-sorted entries (max_id+1 .. +3 = 132, 133, 134) to actdamage_b.nat
    dmg = bytearray(emap["actdamage_b.nat"])
    old_cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert old_cnt == 107 and len(dmg) == 4 + 8 * old_cnt
    existing_ids = [struct.unpack_from("<I", dmg, 4 + i * 8)[0] & 0xFF for i in range(old_cnt)]
    assert existing_ids == sorted(existing_ids) and len(set(existing_ids)) == old_cnt
    next_dmg_id = existing_ids[-1] + 1  # 132
    struct.pack_into("<I", dmg, 0, old_cnt + len(ZAP_SPELLS))
    range_ids = {}
    for dmg_id, sp in enumerate(ZAP_SPELLS, next_dmg_id):
        assert dmg_id <= 255
        a = (dmg_id & 0xFF) | ((sp["spread"] & 0x3FF) << 8)
        b = (sp["base"] & 0x3FF) | ((sp["base"] & 0x3FF) << 10) | ((sp["peak"] & 0x3FF) << 20)
        dmg.extend(struct.pack("<II", a, b))
        range_ids[sp["aid"]] = dmg_id

    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Append 946, 947, 948 to all 5 localized actdt_b_*.nat tables (sorted cleanly at end!)
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actdt_b_{lang}.nat"
        raw = emap[nm]
        hdr = struct.unpack_from("<I", raw, 0)[0]
        n = hdr & 4095
        str_len = hdr >> 12
        recs_raw = bytearray(raw[4 : 4 + 60 * n])
        strs = bytearray(raw[4 + 60 * n :])
        assert len(strs) == str_len

        # Map existing aid -> 60-byte record
        by_aid = {}
        max_aid = 0
        for i in range(n):
            w = list(struct.unpack_from("<15I", recs_raw, i * 60))
            aid = w[1] & 4095
            by_aid[aid] = w
            if aid > max_aid:
                max_aid = aid
        assert max_aid < 946

        for sp in ZAP_SPELLS:
            w = list(by_aid[sp["clone_from"]])
            name_str = sp["name_fr"] if lang == "fr" else sp["name_en"]
            name_off = len(strs)
            strs.extend(name_str.encode("utf-8") + b"\x00")

            w[0] = name_off
            w[1] = (sp["aid"] & 4095) | ((sp["lo"] & 1023) << 12) | ((sp["hi"] & 1023) << 22)
            # w[2]: bits 0..7 = mp, bits 14..21 = range_idx, bits 22..26 = element
            w[2] = (w[2] & ~((0xFF) | (0xFF << 14) | (0x1F << 22))) | (sp["mp"] & 0xFF) | ((range_ids[sp["aid"]] & 0xFF) << 14) | ((sp["elem"] & 0x1F) << 22)
            # w[4] flags: spell (1) + bounce/fizzle/tension + might (bit 14 = 0x4000) -> 0x7411
            w[4] = 0x7411
            # w[5]: bits 28..31 = reach
            w[5] = (w[5] & 0x0FFFFFFF) | ((sp["reach"] & 0xF) << 28)
            # w[7]: bits 0..13 = cap
            w[7] = (w[7] & ~0x3FFF) | (sp["cap"] & 0x3FFF)
            recs_raw.extend(struct.pack("<15I", *w))

        while len(strs) % 4 != 0:
            strs.append(0)
        new_n = n + len(ZAP_SPELLS)
        new_hdr = (new_n & 4095) | (len(strs) << 12)
        replacements[nm] = struct.pack("<I", new_hdr) + bytes(recs_raw) + bytes(strs)

    return repack_gp2(orig_gp2, replacements)


def patch_actexp_gp2(orig_gp2: bytes) -> bytes:
    """Add FR + EN (and DE/ES/IT) descriptions for 946..948 and the 7 showcase test skills."""
    _, entries = est.archive(orig_gp2)
    emap = dict(entries)
    replacements = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(emap[nm])
        is_fr = (lang == "fr")
        for sp in ZAP_SPELLS:
            tbl[str(sp["aid"])] = sp["desc_fr"] if is_fr else sp["desc_en"]
        for aid, _, _, _, d_fr, d_en in SHOWCASE_SKILLS:
            tbl[str(aid)] = d_fr if is_fr else d_en
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        replacements[nm] = packed
    return psd.repack_actexp_gp2(orig_gp2, replacements)


def patch_spelltable(raw: bytes) -> bytes:
    """Fill empty spell slots 61, 62, 65 -> 946, 947, 948 and add Priest (vocation 2) learn rows."""
    t = tagged(raw)
    buf = bytearray(raw)
    # 1. Patch tag 102 empty slots in-place
    slot_to_aid = {sp["slot"]: sp["aid"] for sp in ZAP_SPELLS}
    patched_slots = set()
    for r in t["records"]:
        if r["tag"] == 102 and r["values"][0] in slot_to_aid:
            assert r["values"][1] == 0, f"Slot {r['values'][0]} not empty!"
            off = r["offset"] + 8  # [header 4B][sid 4B][aid 4B]
            assert struct.unpack_from("<I", buf, off)[0] == 0
            struct.pack_into("<I", buf, off, slot_to_aid[r["values"][0]])
            patched_slots.add(r["values"][0])
    assert patched_slots == {61, 62, 65}

    # 2. Insert 3 new tag-103 records right before the 0xFFFFFFFF end-of-records marker
    old_cnt, old_end, tail_len, unk = struct.unpack_from("<4I", buf, 0)
    term_off = old_end - 4
    assert struct.unpack_from("<I", buf, term_off)[0] == 0xFFFFFFFF
    new_recs = bytearray()
    for sp in ZAP_SPELLS:
        # tag 103 record = [tag:u16=103, count:u16=3, voc:u32=2, slot:u32, learn_lv:u32] (16 B)
        # Wait: verify exact tag-103 binary layout from the existing last tag-103 record!
        pass
    last103 = [r for r in t["records"] if r["tag"] == 103][-1]
    sample_hdr = struct.unpack_from("<I", buf, last103["offset"])[0]
    sample_sz = (old_end - 4) - last103["offset"]
    assert sample_sz == 16, f"Unexpected tag-103 size: {sample_sz}"
    for sp in ZAP_SPELLS:
        new_recs.extend(struct.pack("<IIII", sample_hdr, 2, sp["slot"], sp["learn_lv"]))

    out = bytearray(buf[:term_off]) + new_recs + bytearray(buf[term_off:])
    struct.pack_into("<II", out, 0, old_cnt + len(ZAP_SPELLS), old_end + len(new_recs))
    # Pad to 16 bytes with 0xFF if needed (keep exact footer!)
    chk = tagged(bytes(out))
    assert len(chk["records"]) == old_cnt + len(ZAP_SPELLS)
    priest_learned = [r["values"] for r in chk["records"] if r["tag"] == 103 and r["values"][0] == 2]
    for sp in ZAP_SPELLS:
        assert [2, sp["slot"], sp["learn_lv"]] in priest_learned
    return bytes(out)
