# Historical Water’s Edition patch source. See README.md in this directory.
"""Build v49 release ROM cleanly on top of clean v48:
  1. Rebalance MP costs, damage curves, and learning levels of all 7 custom spells (946..952)
     for strict coherence with vanilla Mega-/Giga- spells:
       - Éclair / Zap (946, slot 61):              Prêtre Lv 8,   4 PM, 1 foe,  20..145 (max+0.5*min PMag/PSoin)
       - Superéclair / Zapple (947, slot 62):      Prêtre Lv 30, 14 PM, 1 grp,  70..340 (max+0.5*min PMag/PSoin)
       - Mégaéclair / Kazap (948, slot 65):        Prêtre Lv 56, 32 PM, All,   185..640 (max+0.5*min PMag/PSoin)
       - Pluie de météorites / Meteor Shower (949, slot 66): Sage (voc 10) Lv 46, 26 PM, All, 145..440 (PMag+0.5*PSoin)
       - Ultratornade / Kaswooshle (950, slot 67): Troubadour (voc 6) Lv 64 & Sommité (voc 12) Lv 64, 38 PM, All, 195..690 (PMag+0.5*PSoin)
       - Fournaise / Inferno (951, slot 68):       Mage (voc 3) Lv 66, 38 PM, All, 195..710 (PMag)
       - Météore / Meteor (952, slot 69):          Sage (voc 10) Lv 72, 44 PM, All, 220..790 (PMag+0.5*PSoin)
  2. Fix Sage (voc 10) vs Ranger (voc 11) assignment:
       - Remove accidental slots 66/67/69 from Ranger (voc 11), restoring clean 7/20 vanilla Ranger spells.
       - Move Pluie de météorites (slot 66, Lv 46) & Météore (slot 69, Lv 72) to Sage (voc 10) alongside
         Mage's Fournaise (slot 68, Lv 66) via a table-driven >20-spell arm9 hook in sec[5].
  3. Complete Wind (Tornade -> Ultratornade) line on Troubadour (voc 6) & Sommité (voc 12):
       - Troubadour (voc 6): vanilla Tornade 12 / Supertornade 30 / Mégatornade 36 + Gigatornade 54 + Ultratornade 64.
       - Sommité (voc 12): Tornade 12 / Supertornade 28 / Mégatornade 38 / Gigatornade 54 / Ultratornade 64.
"""
import json
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.append(str(ROOT / "vendor"))

import extract_skill_text as est
import ndspy.rom
import party6_skill_descriptions as psd
from build_mod import asm
from build_v40_release import repack_gp2
from inspect_rom import tagged
from install_party6 import sha

ACTIVE_V48_ROM = pathlib.Path(r"inputs/previous.nds")
EXPECTED_V48_SHA256 = "7e87e76ded4b9ed691446511cc0ac41f7e5c9873ade761d89666f923387fcaae"
OUT_DIR = ROOT / "build" / "party6" / "v49_release"

ZAP_TABLE_ADDR = 0x023D4F98      # 3 x 20B in sec[5] (946, 947, 948)
EXTRA_DUAL_TABLE = 0x023D3438    # 3 x 20B in sec[5] (949, 950, 952)
EXTRA_VOC_SPELLS = 0x023D38B0    # 16B in sec[5] pure zero pad (0x023D38B0..0x023D38BF)
EXTRA_ENUM_UPTO = 0x023D38C0     # 64B in sec[5] pure zero pad (0x023D38C0..0x023D38FF)
EXTRA_LEARN_LVL = 0x023D4798     # 104B in sec[5] pure zero pad (0x023D4798..0x023D47FF)

# (aid, did, mp, lo, hi, base, peak, spread)
SPELL_SPECS = [
    (946, 132,  4,  60, 999,  20, 145,  5),  # Éclair / Zap
    (947, 133, 14, 140, 999,  70, 340, 12),  # Superéclair / Zapple
    (948, 134, 32, 260, 999, 185, 640, 18),  # Mégaéclair / Kazap
    (949, 135, 26, 220, 999, 145, 440, 15),  # Pluie de météorites / Meteor Shower
    (950, 136, 38, 260, 999, 195, 690, 18),  # Ultratornade / Kaswooshle
    (951, 137, 38, 260, 999, 195, 710, 20),  # Fournaise / Inferno
    (952, 138, 44, 280, 999, 220, 790, 22),  # Météore / Meteor
]

DESC_UPDATES = {
    "946": (
        "Foudroie un ennemi d<'1>un <'e>clair sacr<'e>. <PLTT=7>PMag+PSoin 20-145<PLTT=15>",
        "Strikes one foe with sacred lightning. <PLTT=7>MMig+MMend 20-145<PLTT=15>",
    ),
    "947": (
        "Foudroie un groupe de lumi<`e>re dor<'e>e. <PLTT=7>PMag+PSoin 70-340<PLTT=15>",
        "Blasts a group with golden lightning. <PLTT=7>MMig+MMend 70-340<PLTT=15>",
    ),
    "948": (
        "Invoque la foudre divine sur tous. <PLTT=7>PMag+PSoin 185-640<PLTT=15>",
        "Calls divine lightning down on all foes. <PLTT=7>MMig+MMend 185-640<PLTT=15>",
    ),
    "949": (
        "Invoque une pluie de m<'e>t<'e>orites. <PLTT=7>PMag+PSoin 145-440<PLTT=15>",
        "Calls down a rain of meteors on all foes. <PLTT=7>MMig+MMend 145-440<PLTT=15>",
    ),
    "950": (
        "D<'e>cha<^i>ne une tornade titanesque sur tous. <PLTT=7>PMag+PSoin 195-690<PLTT=15>",
        "Unleashes a titanic cyclone on all foes. <PLTT=7>MMig+MMend 195-690<PLTT=15>",
    ),
    "951": (
        "Embrase tous les ennemis d<'1>une fournaise. <PLTT=7>PMag 195-710<PLTT=15>",
        "Engulfs all foes in a blazing inferno. <PLTT=7>MMig 195-710<PLTT=15>",
    ),
    "952": (
        "Fait jaillir un m<'e>t<'e>ore cataclysmique. <PLTT=7>PMag+PSoin 220-790<PLTT=15>",
        "Summons a cataclysmic meteor on all foes. <PLTT=7>MMig+MMend 220-790<PLTT=15>",
    ),
}

# >20-spell vocations handled by arm9 hook (voc, slot, learn_lv)
OVERFLOW_VOC_SPELLS = [
    (3,  68, 66),  # Mage Lv 66 -> slot 68 (951 Fournaise)
    (10, 66, 46),  # Sage Lv 46 -> slot 66 (949 Pluie de météorites)
    (10, 69, 72),  # Sage Lv 72 -> slot 69 (952 Météore)
]


def patch_actdt_b_v49(cur_gp2: bytes) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)

    # 1. Update actdamage_b.nat entries 132..138
    spec_by_did = {did: (base, peak, spread) for _, did, _, _, _, base, peak, spread in SPELL_SPECS}
    dmg = bytearray(cur_map["actdamage_b.nat"])
    cnt = struct.unpack_from("<I", dmg, 0)[0]
    assert cnt == 114 and len(dmg) == 4 + 8 * cnt
    updated_dids = set()
    for i in range(cnt):
        a, b = struct.unpack_from("<II", dmg, 4 + i * 8)
        did = a & 0xFF
        if did in spec_by_did:
            base, peak, spread = spec_by_did[did]
            a_new = (did & 0xFF) | ((spread & 0x3FF) << 8)
            b_new = (base & 0x3FF) | ((base & 0x3FF) << 10) | ((peak & 0x3FF) << 20)
            struct.pack_into("<II", dmg, 4 + i * 8, a_new, b_new)
            updated_dids.add(did)
    assert updated_dids == set(spec_by_did), f"Missing dids: {set(spec_by_did) - updated_dids}"
    replacements = {"actdamage_b.nat": bytes(dmg)}

    # 2. Update MP & lo/hi in all 5 actdt_b_*.nat tables
    spec_by_aid = {aid: (mp, lo, hi) for aid, _, mp, lo, hi, _, _, _ in SPELL_SPECS}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actdt_b_{lang}.nat"
        raw = bytearray(cur_map[nm])
        hdr = struct.unpack_from("<I", raw, 0)[0]
        n = hdr & 4095
        found = set()
        for i in range(n):
            off = 4 + i * 60
            w = list(struct.unpack_from("<15I", raw, off))
            aid = w[1] & 4095
            if aid in spec_by_aid:
                mp, lo, hi = spec_by_aid[aid]
                w[1] = (aid & 4095) | ((lo & 1023) << 12) | ((hi & 1023) << 22)
                w[2] = (w[2] & ~0xFF) | (mp & 0xFF)
                struct.pack_into("<15I", raw, off, *w)
                found.add(aid)
        assert found == set(spec_by_aid), f"{nm} missing aids: {set(spec_by_aid) - found}"
        replacements[nm] = bytes(raw)

    return repack_gp2(cur_gp2, replacements)


def patch_actexp_v49(cur_gp2: bytes) -> bytes:
    _, ents = est.archive(cur_gp2)
    cur_map = dict(ents)
    reps = {}
    for lang in ("de", "en", "es", "fr", "it"):
        nm = f"actexp_{lang}.nat"
        tbl = est.nat(cur_map[nm])
        for aid_s, (d_fr, d_en) in DESC_UPDATES.items():
            # Keep DQ9 French apostrophe token <1> matching existing strings
            txt = d_fr.replace("<'1>", "<1>") if lang == "fr" else d_en
            tbl[aid_s] = txt
        packed = psd.pack_nat(tbl)
        assert est.nat(packed) == tbl
        reps[nm] = packed
    return psd.repack_actexp_gp2(cur_gp2, reps)


def patch_spelltable_v49(cur_raw: bytes) -> bytes:
    """Rebalance Priest Zap levels, remove accidental Ranger (11) slots 66/67/69,
    and grant full Wind line (Tornade..Ultratornade) to Troubadour (6) & Sommité (12)."""
    t = tagged(cur_raw)
    old_cnt, old_end, tail_len, unk = struct.unpack_from("<4I", cur_raw, 0)
    term_off = old_end - 4
    assert struct.unpack_from("<I", cur_raw, term_off)[0] == 0xFFFFFFFF

    # Levels to update in-place: (voc, slot) -> new_lv
    updates = {
        (2, 61): 8,    # Prêtre: Éclair Lv 8
        (2, 62): 30,   # Prêtre: Superéclair Lv 30
        (2, 65): 56,   # Prêtre: Mégaéclair Lv 56
        (6, 67): 64,   # Troubadour: Ultratornade Lv 64
    }
    # Rows to remove: accidental Ranger (11) slots 66, 67, 69
    removals = {(11, 66), (11, 67), (11, 69)}
    # Rows to append: (voc, slot, lv)
    additions = [
        (6,  15, 54),  # Troubadour: Gigatornade Lv 54
        (12, 12, 12),  # Sommité: Tornade Lv 12
        (12, 13, 28),  # Sommité: Supertornade Lv 28
        (12, 14, 38),  # Sommité: Mégatornade Lv 38
        (12, 15, 54),  # Sommité: Gigatornade Lv 54
        (12, 67, 64),  # Sommité: Ultratornade Lv 64
    ]

    recs_out = bytearray()
    removed = set()
    updated = set()
    last103_hdr = None
    recs = t["records"]
    for idx, r in enumerate(recs):
        end_off = recs[idx + 1]["offset"] if idx + 1 < len(recs) else term_off
        chunk = bytearray(cur_raw[r["offset"] : end_off])
        if r["tag"] == 103:
            last103_hdr = struct.unpack_from("<I", chunk, 0)[0]
            key = (r["values"][0], r["values"][1])
            if key in removals:
                removed.add(key)
                continue
            if key in updates:
                struct.pack_into("<I", chunk, 12, updates[key])
                updated.add(key)
        recs_out.extend(chunk)

    assert removed == removals, f"Expected to remove {removals}, removed {removed}"
    assert updated == set(updates), f"Expected to update {set(updates)}, updated {updated}"
    assert last103_hdr is not None

    for voc, sl, lv in additions:
        recs_out.extend(struct.pack("<IIII", last103_hdr, voc, sl, lv))

    new_cnt = old_cnt - len(removals) + len(additions)
    new_end = 16 + len(recs_out) + 4
    out = struct.pack("<4I", new_cnt, new_end, tail_len, unk) + bytes(recs_out) + cur_raw[term_off:]
    chk = tagged(out)
    assert len(chk["records"]) == new_cnt

    # Verify every vocation stays strictly <= 20 spells in spelltable.bin!
    counts = {}
    for r in chk["records"]:
        if r["tag"] == 103:
            v = r["values"][0]
            counts[v] = counts.get(v, 0) + 1
    for v, c in counts.items():
        assert c <= 20, f"Vocation {v} exceeded 20-spell table cap: {c}"
    assert counts[2] == 20 and counts[3] == 20 and counts[6] == 11 and counts[10] == 20 and counts[11] == 7 and counts[12] == 16, counts
    return out


def build_arm9_blobs() -> tuple[bytes, bytes, bytes, bytes, bytes]:
    # 1. ZAP_TABLE (946, 947, 948)
    zap_tbl = bytearray()
    for aid, _, _, lo, hi, base, peak, _ in SPELL_SPECS[:3]:
        zap_tbl.extend(struct.pack("<H6B6H", aid, 0, 0, 0, 0, 0, 0, lo * 2, hi * 2, base, peak, 1, 1))
    assert len(zap_tbl) == 60

    # 2. EXTRA_DUAL_TABLE (949, 950, 952)
    extra_dual = bytearray()
    for aid, _, _, lo, hi, base, peak, _ in (SPELL_SPECS[3], SPELL_SPECS[4], SPELL_SPECS[6]):
        extra_dual.extend(struct.pack("<H6B6H", aid, 0, 0, 0, 0, 0, 0, lo * 2, hi * 2, base, peak, 1, 1))
    assert len(extra_dual) == 60

    # 3. EXTRA_VOC_SPELLS table (16B): (voc, slot, lv, 0) * 3 + terminator
    voc_tbl = bytearray()
    for voc, sl, lv in OVERFLOW_VOC_SPELLS:
        voc_tbl.extend(struct.pack("<4B", voc, sl, lv, 0))
    voc_tbl.extend(b"\x00\x00\x00\x00")
    assert len(voc_tbl) == 16

    # 4. EXTRA_ENUM_UPTO at sec[5]:0x023D38C0 (r1=voc, r2=max_lv, r3=out_buf, r4=count; r0,r5,r6,ip,lr free)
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

    # 5. EXTRA_LEARN_LVL at sec[5]:0x023D4798 (r5=voc, r6=char, [sp]=old_lv, fp=out_buf, sb=count; r0-r4,r7,r8,sl free)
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
        blt loop
        cmp r2, sl
        ble loop
        ldrb r8, [r4, #-3]
        mov r0, r6
        mov r1, r8
        bl 0x02083b70
        strb r8, [fp, sb]
        add sb, sb, #1
        b loop
      done:
        mov r0, sb
        b 0x0209ab2c
        .ltorg
        """,
        EXTRA_LEARN_LVL,
    )
    assert len(learn_code) <= 104, len(learn_code)

    return bytes(zap_tbl), bytes(extra_dual), bytes(voc_tbl), enum_code, learn_code


def main() -> None:
    base_sha = sha(ACTIVE_V48_ROM)
    assert base_sha == EXPECTED_V48_SHA256, f"Expected clean v48 ({EXPECTED_V48_SHA256}), got {base_sha}"

    rom = ndspy.rom.NintendoDSRom.fromFile(str(ACTIVE_V48_ROM))
    rom.setFileByName("data/prm/actdt_b.gp2", patch_actdt_b_v49(bytes(rom.getFileByName("data/prm/actdt_b.gp2"))))
    rom.setFileByName("data/prm/actexp.gp2", patch_actexp_v49(bytes(rom.getFileByName("data/prm/actexp.gp2"))))
    rom.setFileByName("data/prm/spelltable.bin", patch_spelltable_v49(bytes(rom.getFileByName("data/prm/spelltable.bin"))))

    arm9 = rom.loadArm9()
    s0 = arm9.sections[0]
    s5 = next(s for s in arm9.sections if s.ramAddress == 0x023D3000)
    s0_buf, s5_buf = bytearray(s0.data), bytearray(s5.data)

    zap_tbl, extra_dual, voc_tbl, enum_code, learn_code = build_arm9_blobs()

    # Overwrite ZAP_TABLE & EXTRA_DUAL_TABLE in sec[5]
    s5_buf[ZAP_TABLE_ADDR - s5.ramAddress : ZAP_TABLE_ADDR - s5.ramAddress + len(zap_tbl)] = zap_tbl
    s5_buf[EXTRA_DUAL_TABLE - s5.ramAddress : EXTRA_DUAL_TABLE - s5.ramAddress + len(extra_dual)] = extra_dual

    # Place table + hooks into strictly verified zero caves in sec[5]
    for addr, blob, cap in (
        (EXTRA_VOC_SPELLS, voc_tbl, 16),
        (EXTRA_ENUM_UPTO, enum_code, 64),
        (EXTRA_LEARN_LVL, learn_code, 104),
    ):
        off = addr - s5.ramAddress
        assert all(b == 0 for b in s5_buf[off : off + cap]), f"sec[5] cave {hex(addr)} not zero!"
        s5_buf[off : off + len(blob)] = blob

    # Redirect arm9 0x0209AB28 & 0x0209AB84 to our new Mage+Sage hooks in sec[5]
    def patch_s0(addr: int, old_asm: str, new_asm: str) -> None:
        o, n = asm(old_asm, addr), asm(new_asm, addr)
        off = addr - s0.ramAddress
        assert bytes(s0_buf[off : off + len(o)]) == o, f"arm9 mismatch at {hex(addr)}"
        s0_buf[off : off + len(n)] = n

    patch_s0(0x0209AB28, "b 0x023D196C", f"b {EXTRA_LEARN_LVL}")
    patch_s0(0x0209AB84, "b 0x023D1BF8", f"b {EXTRA_ENUM_UPTO}")

    s0.data, s5.data = bytes(s0_buf), bytes(s5_buf)
    rom.arm9 = arm9.save(compress=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_rom = OUT_DIR / "Dragon Quest IX - v49 candidate.nds"
    rom.saveToFile(str(out_rom))

    manifest = {
        "installed": False,
        "base_clean_v48_sha256": base_sha,
        "candidate_rom": str(out_rom),
        "candidate_sha256": sha(out_rom),
        "rebalanced_spells": {
            "946_eclair": {"class": "Prêtre", "lv": 8, "mp": 4, "dmg": "20-145"},
            "947_supereclair": {"class": "Prêtre", "lv": 30, "mp": 14, "dmg": "70-340"},
            "948_megaeclair": {"class": "Prêtre", "lv": 56, "mp": 32, "dmg": "185-640"},
            "949_pluie_meteorites": {"class": "Sage", "lv": 46, "mp": 26, "dmg": "145-440"},
            "950_ultratornade": {"classes": ["Troubadour Lv 64", "Sommité Lv 64"], "mp": 38, "dmg": "195-690"},
            "951_fournaise": {"class": "Mage", "lv": 66, "mp": 38, "dmg": "195-710"},
            "952_meteore": {"class": "Sage", "lv": 72, "mp": 44, "dmg": "220-790"},
        },
        "wind_line_additions": {
            "Troubadour": ["Tornade 12", "Supertornade 30", "Mégatornade 36", "Gigatornade 54", "Ultratornade 64"],
            "Sommité": ["Tornade 12", "Supertornade 28", "Mégatornade 38", "Gigatornade 54", "Ultratornade 64"],
            "Ranger": "restored to clean 7/20 vanilla spells (removed accidental slots 66/67/69)",
        },
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=2, ensure_ascii=False))
