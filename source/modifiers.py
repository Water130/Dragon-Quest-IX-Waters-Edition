"""Build 147: the Modifiers menu in Misc., see native/modifiers147.c for the menu itself. Builds
150 and 151 put a longer version with three more rows in its place, and 155 one with a page for the quest
markers, see quest_markers.py.
Build 156 has one more row on that page, for the sparkle over items, see item_sparkles.py, and Build 161 a page
for vocations, see vocation_quests.py. Build 162 has other choices for Difficulty, see difficulties.py, and pages for
alchemy and what stays with someone who changes vocation, see alchemy_page.py and vocation_rules.py.
Build 170 has a third row on the page for alchemy.

This puts the code into the game and connects it: the row in Misc., the save, and one place in the
game for each modifier."""
import os
import struct
import subprocess

# What stays in memory: the code and choices, in the last free part before Build 142's memory, and
# the French descriptions in a gap further up.
CODE, STATE, CODE_END = 0x027CF1E0, 0x027CFFC0, 0x027D0000
FRENCH, FRENCH_END = 0x027B8988, 0x027B9000
MORE, MORE_END = 0x027C1168, 0x027C1400     # And the rest of the code
# Build 149's looks.py uses what Build 147 left behind its code. A longer version has a part of its code
# and the small steps between the game and that code behind Build 141's instead.
LOOKS = 0x027CFD70
REST, REST_END = 0x027C0D50, 0x027C1000
# What goes into overlay 2, the menu: the page in space that nothing there uses, and the names
# behind its end. Overlays 0 and 3 already use that memory, it's free up to overlay 7.
PAGE, PAGE_END = 0x02181E10, 0x02182B90     # Build 148's party_checks.py has the rest
NAMES, NAMES_END = 0x02183E40, 0x021842A0
OLD, OLD_END = 0x027B20F8, 0x027B2454       # For Build 155. Drew the EXP bars after a battle, until Build 108 replaced it
GAP, GAP_END = 0x027C8F10, 0x027C9100       # Between two parts of the code, empty in all languages
EXTRA, EXTRA_END = 0x027B4DD8, 0x027B5000   # For Build 161's Vocations page: what mod.py's TM_CODE3 leaves of its part
EXTRA_TEXT, EXTRA_TEXT_END = 0x027B46A8, 0x027B4800     # And its text, in what compile_impact's code leaves
EXTRA_FR, EXTRA_FR_END = 0x027C6E00, 0x027C7000         # In French, between Transmog's memory and Levels'
BLOCK, BLOCK_END = 0x026F2000, 0x026F3400   # For Build 162's pages for alchemy and Carry Over. boss_endgame.py is before it
API = ("save load clear step battle_exp battle_gold drop_roll percent_roll drop_count difficulty walk letters sight "
       "touch misc_list misc_string misc_height page_open page_update").split()
CHECKSUM = 0x023DA600                      # Of the longer save, called with its start + 0x88
JOURNAL = 0x027B2DE0                       # Where journal151.py's save step goes on to this one
LOADER, SCALING = 0x027B0000, 0x023D2000    # Parts of the ARM9 file that go to their own address


def _target(word, at):
    """Where a branch at this address goes."""
    assert word >> 25 & 7 == 5, hex(at)
    offset = word & 0xFFFFFF
    return at + 8 + 4 * (offset - (offset >> 23 << 24))


def _section(arm9, base):
    """Where the loader's part for this address starts in the file."""
    at = arm9.find(struct.pack("<I", 0xDEC00621))
    start, end, data = struct.unpack_from("<3I", arm9, at - 0x1C)
    data -= 0x02000000
    for entry in range(start - 0x02000000, end - 0x02000000, 12):
        address, size, _ = struct.unpack_from("<3I", arm9, entry)
        if address == base:
            return data
        data += size
    raise KeyError(hex(base))


def _build(zig, work, source, transmog, asm, build):
    folder = work / f"b{build}"
    folder.mkdir(parents=True, exist_ok=True)
    names = "game_misc_list transmog_load transmog_string".split()
    known = dict(zip(names, (0, *transmog)))
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s", "-marm", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "modifiers.o")
    # The original start of the game's own Misc. list goes first, so its address is known.
    known["game_misc_list"] = CODE
    extra = (f"  . = {EXTRA:#x}; .extra : {{ *(.extra_start) *(.extra) . = ALIGN(4); }}\n"
             f"  . = {EXTRA_TEXT:#x}; .extra_text : {{ *(.extra_text) . = ALIGN(4); }}\n"
             f"  . = {EXTRA_FR:#x}; .extra_fr : {{ *(.extra_fr) . = ALIGN(4); }}\n") * (build > 156)
    extra += f"  . = {BLOCK:#x}; .block : {{ *(.block_start) *(.block .block.*) *(.block_text) }}\n" * (build > 161)
    (folder / "modifiers.ld").write_text(
        "".join(f"{name} = {value:#x};\n" for name, value in known.items()) + f"""
SECTIONS {{
  . = {GAP:#x}; .gap : {{ *(.gap) *(.gap_code) . = ALIGN(4); }}
  . = {CODE + 8:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.tips) . = ALIGN(4); }}
  . = {STATE:#x}; .bss (NOLOAD) : {{ __bss_start = .; *(.bss.mods) . = ALIGN(4); __bss_end = .; }}
  . = {MORE:#x}; .more : {{ *(.more) *(.tips_more) . = ALIGN(4); }}
  . = {REST:#x}; .rest : {{ *(.rest) . = ALIGN(4); }}
  . = {OLD:#x}; .old : {{ *(.old) . = ALIGN(4); }}
  . = {FRENCH:#x}; .french : {{ *(.tips_fr) . = ALIGN(4); }}
  . = {PAGE:#x}; .page : {{ *(.page) *(.tips_page) . = ALIGN(4); }}
  . = {NAMES:#x}; .names : {{ *(.names) . = ALIGN(16); }}
{extra}  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "modifiers.ld", folder / "modifiers.o", "-o", folder / "modifiers.elf")
    parts = []
    for name in ("text", "more", "rest", "french", "page", "names", "old", "gap",
                 *["extra", "extra_text", "extra_fr"] * (build > 156), *["block"] * (build > 161)):
        run("objcopy", "-O", "binary", f"--only-section=.{name}", folder / "modifiers.elf", folder / f"{name}.bin")
        parts.append((folder / f"{name}.bin").read_bytes())
    code = asm("push {r4-r11,lr}; b 0x02156084", CODE) + parts[0]
    names = API + ["rebalanced", "reimagined"] * (build > 161)
    api = struct.unpack_from(f"<{len(names) + 3}I", parts[0])
    assert api[0] == 0x37343142 and api[-2] == STATE and api[-1] <= CODE_END
    return code, parts[1:], dict(zip(names, api[1:]))


def apply(source, zig, work, mod, build=147, earlier=None, translate=bytes):
    """Returns everything it wrote, which is what a later build finds and replaces."""
    written = {}
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    fight, menu, pot, field, battle = (bytearray(ovs[number].data) for number in (0, 2, 6, 17, 23))
    resident, scaling = (base - _section(arm9, base) for base in (LOADER, SCALING))
    word = lambda at: struct.unpack_from("<I", arm9, at - (resident if at >= LOADER else 0x02000000))[0]

    def patch(where, at, old, new):
        """Same number of instructions in and out, and the old ones have to be there."""
        data, base = {"arm9": (arm9, 0x02000000), "resident": (arm9, resident), "scaling": (arm9, scaling),
                      "fight": (fight, ovs[0].ramAddress), "menu": (menu, ovs[2].ramAddress), "pot": (pot, ovs[6].ramAddress),
                      "field": (field, ovs[17].ramAddress), "battle": (battle, ovs[23].ramAddress)}[where]
        old, new = asm(old, at), asm(new, at)
        assert len(old) == len(new), hex(at)
        old, written[where, at] = (earlier or {}).get((where, at), old), new
        mod._patch_buf142(data, base, at, old, new, f"{where} modifiers")

    # Transmog's two functions, found through the calls of Build 140.
    load_at, name_at = _target(word(0x020A95B4), 0x020A95B4) + 16, 0x0215F5E0
    transmog = written["transmog"] = earlier["transmog"] if earlier else (
        _target(word(load_at), load_at),
        _target(struct.unpack_from("<I", menu, name_at - ovs[2].ramAddress)[0], name_at))
    code, parts, to = _build(zig, work, mod.NATIVE / f"modifiers{build}.c", transmog, asm, build)
    code, more, rest, french, page, names, texts, gap, *extra = map(translate, (code, *parts))
    written["asks"] = {f"is_{name}": to.get(name) for name in ("rebalanced", "reimagined")}
    phase = STATE + 17
    if extra:
        *written["vocations"], phase = struct.unpack_from("<3I", extra[0])

    # Small steps between the game's registers and the code above, right behind it.
    stubs, steps = {}, REST + len(rest) if earlier else CODE + len(code)

    def stub(name, source):
        nonlocal code, rest, steps
        stubs[name] = steps
        step = asm(source, steps)
        steps += len(step)
        if earlier:
            rest += step
        else:
            code += step

    stub("page", f"ldr r2,[r0,#0xbb8]; cmp r2,#0x40; bxne lr; mov r0,r5; bl {to['page_update']}; b 0x02155c84")
    stub("select", f"cmp r0,#9; beq pick; cmp r0,#8; bx lr; pick: mov r0,r8; bl {to['page_open']}; b 0x0216659c")
    stub("height", f"push {{r2,r3,lr}}; ldrsh r0,[sp,#12]; bl {to['misc_height']}; mov r1,r0; ldrsb r0,[r6,#3]; pop {{r2,r3,pc}}")
    stub("count", f"push {{r0,r1,r3,r12,lr}}; bl {to['drop_count']}; mov r2,r0; pop {{r0,r1,r3,r12,pc}}")
    stub("difficulty", f"push {{r1-r3,r12,lr}}; bl {to['difficulty']}; pop {{r1-r3,r12,pc}}")
    stub("save", f"push {{r0,r1,lr}}; sub r0,r0,#0x88; bl {to['save']}; pop {{r0,r1,lr}}; b {CHECKSUM}")
    stub("clear", f"push {{r0,lr}}; bl {to['clear']}; pop {{r0,lr}}; b 0x0208661c")
    stub("walk", f"push {{r1-r3,r12,lr}}; mul r0,r4,r5; mov r1,r8; bl {to['walk']}; pop {{r1-r3,r12,pc}}")
    stub("letters", f"push {{r1-r3,r12,lr}}; mov r0,r9; bl {to['letters']}; mov r9,r0; add r0,r10,#0x5b; pop {{r1-r3,r12,pc}}")
    # The battle notes which phase it's in.
    stub("phase", f"ldr r0,[r7,#0xea8]; push {{r1,lr}}; ldr r1,phase; strb r0,[r1]; pop {{r1,pc}}; phase: .word {phase:#x}")
    stub("sight", f"push {{r1-r3,r12,lr}}; mov r0,r5; bl {to['sight']}; pop {{r1-r3,r12,pc}}")
    stub("touch", f"push {{r1-r3,r12,lr}}; mov r0,r9; bl {to['touch']}; pop {{r1-r3,r12,pc}}")
    for where, data, start, end in (("resident", code, CODE, LOOKS), ("resident", more, MORE, MORE_END),
                                    ("resident", rest, REST, REST_END), ("resident", french, FRENCH, FRENCH_END),
                                    ("menu", page, PAGE, PAGE_END), ("menu", names, NAMES, NAMES_END)):
        assert len(data) <= end - start, f"{start:#x}: {len(data)} bytes"
        written[where, start] = data
        old = earlier[where, start] if earlier else bytes(len(data) if start != CODE else CODE_END - CODE)
        if start == NAMES:
            assert ovs[2].ramAddress + len(menu) == NAMES + (len(old) if earlier else 0) and not ovs[2].bssSize
            assert not earlier or menu[-len(old):] == old
            menu[NAMES - ovs[2].ramAddress:] = data
            continue
        old = old.ljust(len(data), b"\0")
        mod._patch_buf142(*((arm9, resident) if where == "resident" else (menu, ovs[2].ramAddress)), start, old,
                          data.ljust(len(old), b"\0"), "modifiers")

    if texts:
        assert len(texts) <= OLD_END - OLD
        at = OLD - resident
        old = earlier.get(("resident", OLD)) or asm("push {r4-r7,r11,lr}; ldr r7,[pc,#0x58]", OLD)
        assert arm9[at:at + len(old)] == old
        arm9[at:at + len(texts)] = written["resident", OLD] = texts
        assert len(gap) <= GAP_END - GAP
        old = earlier.get(("resident", GAP), b"")
        mod._patch_buf142(arm9, resident, GAP, old.ljust(len(gap), b"\0"), gap.ljust(len(old), b"\0"), "modifiers")
        written["resident", GAP] = gap

    for data, start, end in zip(extra, (EXTRA, EXTRA_TEXT, EXTRA_FR), (EXTRA_END, EXTRA_TEXT_END, EXTRA_FR_END)):
        assert len(data) <= end - start, f"{start:#x}: {len(data)} bytes"
        old = earlier.get(("resident", start), b"")
        mod._patch_buf142(arm9, resident, start, old.ljust(len(data), b"\0"), data.ljust(len(old), b"\0"), "modifiers")
        written["resident", start] = data
    for block in extra[3:]:
        # The part of the pages for alchemy and Carry Over, a block of its own in the ARM9 file
        from rebalance import expand
        assert len(block) <= BLOCK_END - BLOCK, len(block)
        expand(arm9, BLOCK, block + bytes(-len(block) % 4), 0)
        pick_up, recipes, written["asks"]["equipped"] = struct.unpack_from("<3I", block)
        if build > 162:     # Which rows are the same for everyone who plays together, and where a visitor has the host's
            written["asks"].update(zip(("shared", "visit"), struct.unpack_from("<2I", block, 12)))
        patch("field", 0x021AEC08, "bl 0x0207d548", f"bl {pick_up}")
        patch("pot", 0x0215AF50, "bl 0x02153744", f"bl {recipes}")
        ovs[6].data = bytes(pot)
        rom.files[ovs[6].fileID] = ovs[6].save(compress=ovs[6].compressed)

    # The page and its row in Misc. The list has ten rows now, two bytes more than its readers left
    # room for on the stack.
    patch("menu", 0x02155C34, "ldr r2,[r0,#0xbb8]", f"bl {stubs['page']}")
    patch("menu", 0x02156080, "push {r4-r11,lr}", f"b {to['misc_list']}")
    patch("menu", 0x02166344, "cmp r0,#8", f"bl {stubs['select']}")
    for at in (name_at, 0x0215F68C):
        patch("menu", at, f"bl {transmog[1]}", f"bl {to['misc_string']}")
    for start, end, size in ((0x0215F4EC, 0x0215F63C, 0x1C), (0x0215F648, 0x0215F69C, 0x14),
                             (0x0215BE04, 0x0215BF28, 0x14), (0x02161CF4, 0x021622E4, 0x14),
                             (0x0216616C, 0x0216659C, 0x14)):
        patch("menu", start, f"sub sp,sp,#{size}", f"sub sp,sp,#{size + 4}")
        patch("menu", end, f"add sp,sp,#{size}", f"add sp,sp,#{size + 4}")
    patch("menu", 0x0215BEBC, "cmp r5,#0; ldrsb r1,[r6,#4]; ldrsb r0,[r6,#3]; movlt r5,#0; sub r1,r1,r5",
          f"bl {stubs['height']}; mov r0,r0; mov r0,r0; mov r0,r0; mov r0,r0")

    # The save
    if build < 155:
        patch("arm9", 0x020AACD4, f"bl {CHECKSUM}", f"bl {stubs['save']}")
    else:       # Build 151's journal151.py saves the quests there, then goes on to the menu's step
        old = earlier.get("journal") or _target(struct.unpack("<I", earlier["arm9", 0x020AACD4])[0], 0x020AACD4)
        mod._patch_buf142(arm9, resident, JOURNAL, asm(f"b {old}", JOURNAL), asm(f"b {stubs['save']}", JOURNAL), "journal modifiers")
        written["journal"] = stubs["save"]
        written["arm9", 0x020AACD4] = earlier["arm9", 0x020AACD4]
    patch("resident", load_at, f"bl {transmog[0]}", f"bl {to['load']}")

    patch("arm9", 0x02000EA4, "bl 0x0208661c", f"bl {stubs['clear']}")

    # The modifiers
    patch("battle", 0x021EE078, "bl 0x0200c630", f"bl {to['battle_exp']}")
    patch("battle", 0x021EE0A0, "bl 0x0200c630", f"bl {to['battle_gold']}")
    patch("battle", 0x021F4A04, "bl 0x02032380", f"bl {to['drop_roll']}")
    patch("battle", 0x021F4ACC, "bl 0x02032380", f"bl {to['drop_roll']}")
    patch("battle", 0x021F47E8, "bl 0x0207430c", f"bl {to['percent_roll']}")
    patch("battle", 0x021EEDE0, "mov r2,#1", f"bl {stubs['count']}")
    patch("battle", 0x021EEDE8, "mov r3,r2", "mov r3,#1")
    patch("battle", 0x021EEE44, "mov r2,#1", f"bl {stubs['count']}")
    patch("scaling", 0x023D2004, "ldr r0,[pc,#16]", f"b {stubs['difficulty']}")

    patch("arm9", 0x02033628, "mul r0,r4,r5", f"bl {stubs['walk']}")
    patch("arm9", 0x02065D34, "add r0,r10,#0x5b", f"bl {stubs['letters']}")
    patch("arm9", 0x02079114, "ldrb r0,[r5,#0x13a]", f"bl {stubs['sight']}")
    patch("field", 0x02196778, "ldrb r0,[r9,#0x17d]", f"bl {stubs['touch']}")
    patch("field", 0x0218C6C4, "bl 0x0218cbd4", f"bl {to['step']}")
    patch("fight", 0x021606D0, "ldr r0,[r7,#0xea8]", f"bl {stubs['phase']}")

    for number, data in ((0, fight), (2, menu), (17, field), (23, battle)):
        ovs[number].data = bytes(data)
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return written
