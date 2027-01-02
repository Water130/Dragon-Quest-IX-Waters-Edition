"""Build 168: the party keeps its colours when someone new is recruited at Patty's.

With six characters the mod hands out the 3D palette memory itself (history/party6_palette_pool.py): the party has the range
0xD590 to 0xF9B0, and loading something in a range frees what was there. Before the character creator opens, the game empties the
map's range, which ends at 0xD590, but the mark for the next palette still stands where the last text box left it, at 0xF9B0. So
the creator's figure got the party's range. The hero's helmet, shield and other parts lost their place, the next character to
load was given the same one, and both were drawn with the wrong colours until the game was loaded again.

The mark now goes to the map's range first, as it does for the Equip page."""
SITE = 0x0217E88C                           # Overlay 3, opening the creator: empties the map's range, r0
CODE, END = 0x027CB620, 0x027CB640          # Free, right behind history/build_v115.py's CARD_TGT_LOAD_V115
RESET = 0x0207DF60
SET = 0x020BB940                            # Sets the mark to r2 and [r0,#4], without freeing anything


def apply(source, mod):
    from modifiers import LOADER, _section
    asm = mod.asm
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    at = CODE - LOADER + _section(arm9, LOADER)
    new = asm(f"push {{r4,lr}}; mov r4,r0; bl {RESET:#x}; ldr r2,[r4,#0x60]!; mov r0,r4; pop {{r4,lr}}; b {SET:#x}", CODE)
    assert not any(arm9[at:at + END - CODE]) and len(new) <= END - CODE
    arm9[at:at + len(new)] = new
    rom.arm9 = bytes(arm9)
    overlays = rom.loadArm9Overlays()
    three = overlays[3]
    data = bytearray(three.data)
    mod._patch_buf142(data, three.ramAddress, SITE, asm(f"bl {RESET:#x}", SITE), asm(f"bl {CODE:#x}", SITE), "creator's palettes")
    three.data = bytes(data)
    rom.files[three.fileID] = three.save(compress=three.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)
    rom.saveToFile(str(source))
