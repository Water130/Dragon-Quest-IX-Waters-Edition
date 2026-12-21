# Historical Water’s Edition patch source. See README.md in this directory.
"""v30: Permanent Save Anywhere (Divers -> Sauvegarder / Misc. -> Save).

Turns the field X-menu's Quick Save entry into a true permanent, dual-bank,
exact-position Save Anywhere feature:
  1. Works anywhere the X-menu can open (overworld, towns, dungeons, grottos,
     Ship, Starflight Express), automatically staying locked during cutscenes,
     battles, and map transitions.
  2. Writes BOTH Bank 0 and Bank 1 permanently (`isQuickSave = 0`, full dual-bank
     CRC32 redundancy) via `0x020aad2c(..., flags=0x20, isQuickSave=0)`.
  3. Preserves `SAVE_AREA` (`+0x2CD4`, last Church) so party wipeout still
     respawns safely at the last visited Church and Title Screen preview always
     has a valid location name.
  4. Saves exact current map, XYZ, facing, sub-area/region, local map flags,
     and active grotto state using DQ9's native Quick Save serializers (`+0x69E0`
     & `+0x6DD0`), tagged with unused Water Mod save byte `+0x7011 = 1` (already
     covered by the extended CRC32).
  5. Plays the save chime and cleanly closes the X-menu back to gameplay without
     quitting to the Title Screen.
  6. On "Continue your adventure", resumes at the exact saved position & map
     (`bootMode = 5`) WITHOUT deleting the save (infinite reloads!). Subsequent
     Church saves reset `+0x7011 = 0` so reloading after a Church save resumes
     at the Church as usual.
  7. Bonus safety fix: widens `0x020abcb8` (legacy Bank 0 -> Bank 1 copy) from
     `0x6FE4` to `0x74E4` at literal `0x020abd28` so 6-party saves are never
     truncated.
"""
import re
import struct
from build_mod import asm
import extract_skill_text as est
import party6_skill_descriptions as sd
from party6_save_format import MAGIC, END

# Placed inside sec[4]'s empty tail right after v29 8x8 icons (0x023D5EA0..0x023D5F10)
BASE = 0x023D5F10
LIMIT = 0x023D6000

EXACT_POS_RAM_FLAG = BASE          # 4 bytes (0x023D5F10..0x023D5F14)
SAVE_POS_CHK = BASE + 0x04         # 16 bytes (0x023D5F14..0x023D5F24)
SAVE_LOC_CHK = BASE + 0x14         # 16 bytes (0x023D5F24..0x023D5F34)
SAVE_FLAG_HOOK = BASE + 0x24       # 56 bytes (0x023D5F34..0x023D5F6C)
LOAD_POS_CHK = BASE + 0x5C         # 108 bytes (0x023D5F6C..0x023D5FD8)
CONT_BOOTMODE_HOOK = BASE + 0xC8   # 40 bytes (0x023D5FD8..0x023D6000)

STR_TM_FR = {
    "4008": "Sauvegarder",
    "4027": "Enregistre d<'e>finitivement votre aventure <`a> cet endroit.",
    "4700": "Voulez-vous sauvegarder votre journal d<1>aventure ici<?>",
    "4701": "Enregistrement de votre aventure.\\nNe pas <'e>teindre la console ni retirer\\nla carte de jeu DS<!>",
    "4702": "Votre aventure a <'e>t<'e> sauvegard<'e>e.",
    "4703": "Sauvegarde impossible en mode multijoueur.",
}

STR_TM_EN = {
    "4008": "Save Game",
    "4027": "Permanently saves your adventure at your current location.",
    "4700": "Do you want to save your adventure log here?",
    "4701": "Recording your adventure log.\\nDo not turn the power OFF\\nor remove the DS Game Card!",
    "4702": "Your adventure log has been saved.",
    "4703": "You cannot save here in multiplayer mode.",
}


def sec4_compiled():
    """Compile all Save Anywhere hooks for sec[4] empty tail 0x023D5F10..0x023D6000."""
    lo, hi = struct.unpack("<2I", MAGIC)

    save_pos = asm(
        """
        cmp r8, #0
        tsteq sb, #0x20
        beq 0x020aab58
        b 0x020aaaa8
        """,
        SAVE_POS_CHK,
    )
    assert len(save_pos) <= SAVE_LOC_CHK - SAVE_POS_CHK, len(save_pos)

    save_loc = asm(
        """
        cmp r8, #0
        tsteq sb, #0x20
        beq 0x020aac04
        b 0x020aab88
        """,
        SAVE_LOC_CHK,
    )
    assert len(save_loc) <= SAVE_FLAG_HOOK - SAVE_LOC_CHK, len(save_loc)

    # Replaces `b 0x023da680` at arm9:0x020aacbc. Preserves r0=[sp] and calls
    # party6_save.save(bank_base) at 0x023da000, then tags bank[+0x7011]=1 when
    # flags bit 0x20 (Save Anywhere) is set (stays 0 on Church/other saves).
    save_flag = asm(
        """
        ldr r0, [sp]
        push {r0-r4, r12, lr}
        ldr r4, [r0, #4]
        cmp r4, #0
        beq sf_done
        mov r0, r4
        bl 0x023da000
        tst sb, #0x20
        movne r1, #1
        addne r0, r4, #0x7000
        strbne r1, [r0, #0x11]
      sf_done:
        pop {r0-r4, r12, lr}
        b 0x020aacc0
        """,
        SAVE_FLAG_HOOK,
    )
    assert len(save_flag) <= LOAD_POS_CHK - SAVE_FLAG_HOOK, len(save_flag)

    # Replaces `cmp r8, #0` at arm9:0x020ab1ac (inside 0x020aaf94, after verifyOnly exit).
    # Resets EXACT_POS_RAM_FLAG=0 on every load; if r8==0 (Bank 0 normal load) and
    # bank has DQ9W6SV1 magic + byte[+0x7011]==1, sets EXACT_POS_RAM_FLAG=1 and
    # runs native 0x020a9d88 + 0x020a9e40 exact-position/grotto restore!
    load_pos = asm(
        f"""
        ldr r3, ={EXACT_POS_RAM_FLAG}
        mov r2, #0
        strb r2, [r3]
        cmp r8, #0
        bne lp_exact
        ldr r0, =0x6f7c
        add r0, sb, r0
        ldr r1, [r0]
        ldr r2, =0x{lo:08x}
        cmp r1, r2
        bne lp_normal
        ldr r1, [r0, #4]
        ldr r2, =0x{hi:08x}
        cmp r1, r2
        bne lp_normal
        ldrb r1, [r0, #0x11]
        cmp r1, #1
        bne lp_normal
        mov r2, #1
        strb r2, [r3]
      lp_exact:
        b 0x020ab1b4
      lp_normal:
        b 0x020ab1d0
        .ltorg
        """,
        LOAD_POS_CHK,
    )
    assert len(load_pos) <= CONT_BOOTMODE_HOOK - LOAD_POS_CHK, len(load_pos)

    # Replaces `bl 0x0200fba4` at ov004:0x0216d57c ("Continue your adventure").
    # Passes bootMode = 5 when EXACT_POS_RAM_FLAG == 1, else vanilla 0 (Church spawn).
    cont_boot = asm(
        f"""
        ldr r2, ={EXACT_POS_RAM_FLAG}
        ldrb r3, [r2]
        cmp r3, #1
        moveq r1, #5
        movne r1, #0
        b 0x0200fba4
        .ltorg
        """,
        CONT_BOOTMODE_HOOK,
    )
    assert CONT_BOOTMODE_HOOK + len(cont_boot) <= LIMIT, (hex(CONT_BOOTMODE_HOOK + len(cont_boot)), hex(LIMIT))

    return [
        (EXACT_POS_RAM_FLAG, bytes(4)),
        (SAVE_POS_CHK, save_pos),
        (SAVE_LOC_CHK, save_loc),
        (SAVE_FLAG_HOOK, save_flag),
        (LOAD_POS_CHK, load_pos),
        (CONT_BOOTMODE_HOOK, cont_boot),
    ]


def arm9_patches():
    return [
        (0x020AAAA0, asm(f"b 0x{SAVE_POS_CHK:08X}", 0x020AAAA0), asm("cmp r8, #0", 0x020AAAA0), "save exact pos when flags&0x20"),
        (0x020AAB7C, asm(f"b 0x{SAVE_LOC_CHK:08X}", 0x020AAB7C), asm("cmp r8, #0", 0x020AAB7C), "save local/grotto state when flags&0x20"),
        (0x020AACBC, asm(f"b 0x{SAVE_FLAG_HOOK:08X}", 0x020AACBC), asm("b 0x023DA680", 0x020AACBC), "write +0x7011 exact-pos tag after party6_save"),
        (0x020AB1AC, asm(f"b 0x{LOAD_POS_CHK:08X}", 0x020AB1AC), asm("cmp r8, #0", 0x020AB1AC), "restore exact pos/grotto when +0x7011==1"),
        (0x020ABD28, struct.pack("<I", END), struct.pack("<I", 0x6FE4), "widen legacy Bank0->Bank1 copy 0x6FE4 -> 0x74E4"),
    ]


def ov002_patches():
    """Patch field X-menu Quick Save handler (ov002:0x02169efc) to perform
    permanent dual-bank Save Anywhere and cleanly return to field without quitting."""
    sub3_old = b"".join(
        [
            asm("bne 0x0216a2b0", 0x0216A270),
            asm("ldr r0, [pc, #0x80]", 0x0216A274),
            asm("add r2, r6, #0x1000", 0x0216A278),
            asm("mov r3, #0", 0x0216A27C),
            asm("mov r1, #0x3c", 0x0216A280),
            asm("strb r3, [r2, #0x9af]", 0x0216A284),
            asm("bl 0x0209c688", 0x0216A288),
            asm("mov r0, r5", 0x0216A28C),
            asm("mvn r1, #0xf", 0x0216A290),
            asm("mov r2, #0xb4", 0x0216A294),
            asm("bl 0x0203b238", 0x0216A298),
            asm("add r0, r8, #0x1000", 0x0216A29C),
            asm("ldr r1, [r0, #0xbc0]", 0x0216A2A0),
            asm("add r1, r1, #1", 0x0216A2A4),
            asm("str r1, [r0, #0xbc0]", 0x0216A2A8),
            asm("b 0x0216a2dc", 0x0216A2AC),
        ]
    )
    # Close MessageManager(r6) + ov002 save-popup WIN0 ([r8]) before exiting X-menu
    # to field (state 0x2b); 0x021557FC also clears DISPCNT_A WIN0 on ov002 unload.
    sub3_new = asm(
        """
        bne    0x0216a2dc
        add    r2, r6, #0x1000
        mov    r3, #0
        strb   r3, [r2, #0x9af]
        mov    r0, r6
        bl     0x02043214
        ldr    r0, [r8]
        cmp    r0, #0
        beq    exit_menu
        ldr    r1, [r0, #0x0c]
        cmp    r1, #0
        ldrbne r2, [r1, #0x3f]
        bicne  r2, r2, #1
        strbne r2, [r1, #0x3f]
        ldr    r0, [r0, #0x10]
        cmp    r0, #0
        addne  r0, r0, #0x28
        movne  r1, #0
        blne   0x020e2cd4
      exit_menu:
        add    r0, r8, #0x1000
        mov    r1, #0
        strb   r1, [r0, #0xcc2]
        str    r1, [r0, #0xbc0]
        mov    r1, #0x2b
        str    r1, [r0, #0xbb8]
        """,
        0x0216A270,
    )
    assert len(sub3_new) <= 0x0216A2DC - 0x0216A270, len(sub3_new)
    sub3_new += asm("nop", 0x0216A270) * ((0x0216A2DC - 0x0216A270 - len(sub3_new)) // 4)

    sub65_old = b"".join(
        [
            asm("bl 0x0200f398", 0x0216A25C),
            asm("mov r1, #0", 0x0216A260),
            asm("bl 0x0200fba4", 0x0216A264),
        ]
    )
    sub65_new = asm("nop; nop; nop", 0x0216A25C)
    assert len(sub65_new) == len(sub65_old) == 12

    return [
        (0x021557FC, asm("bic r1, r1, #0x3f00", 0x021557FC), asm("bic r1, r1, #0x1f00", 0x021557FC), "ov002 X-menu destructor also clears DISPCNT_A WIN0 bit 13"),
        (0x0216A1D4, asm("mov r2, #0x20", 0x0216A1D4), asm("mov r2, #0", 0x0216A1D4), "ov002 save flags=0x20"),
        (0x0216A1D8, asm("mov r3, #0", 0x0216A1D8), asm("mov r3, #1", 0x0216A1D8), "ov002 isQuickSave=0 (permanent dual-bank)"),
        (0x0216A25C, sub65_new, sub65_old, "ov002 preserve bootMode after field save"),
        (0x0216A270, sub3_new, sub3_old, "ov002 close MessageManager + popup WIN0 + DISPCNT_A bit 13 and close X-menu cleanly to field"),
    ]


def ov004_patches():
    return [
        (0x0216D57C, asm(f"bl 0x{CONT_BOOTMODE_HOOK:08X}", 0x0216D57C), asm("bl 0x0200fba4", 0x0216D57C), "ov004 Continue uses bootMode=5 for Save Anywhere"),
    ]


def build_str_tm_gp2(orig_gp2: bytes) -> bytes:
    """Update str_tm_fr.nat and str_tm_en.nat inside data/bin/menu/str_tm.gp2."""
    _, entries = est.archive(orig_gp2)
    emap = dict(entries)
    fr = dict(est.nat(emap["str_tm_fr.nat"]))
    en = dict(est.nat(emap["str_tm_en.nat"]))

    for k, v in STR_TM_FR.items():
        assert k in fr, k
        stripped = re.sub(r"<[^>]+>", "", v.replace("\\n", ""))
        assert all(ord(c) < 128 for c in stripped), f"Non-ASCII in FR {k}: {v!r}"
        fr[k] = v
    for k, v in STR_TM_EN.items():
        assert k in en, k
        stripped = re.sub(r"<[^>]+>", "", v.replace("\\n", ""))
        assert all(ord(c) < 128 for c in stripped), f"Non-ASCII in EN {k}: {v!r}"
        en[k] = v

    fr_bin = sd.pack_nat(fr)
    en_bin = sd.pack_nat(en)
    assert est.nat(fr_bin) == fr
    assert est.nat(en_bin) == en
    return sd.repack_actexp_gp2(orig_gp2, {"str_tm_fr.nat": fr_bin, "str_tm_en.nat": en_bin})
