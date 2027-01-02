"""Build 185: a Fource for the whole party shows every ally again, one after another, each with the glow, its sound and their line.

The game does that itself. Command 4e in the five scripts turns the camera to each target. But battle_buff_speed134.c shortens every
buff for two or more, and takes that turn out, so only the first ally was in the picture. Here the Fources get it back, with less
time for each ally than the game's 1200 ms, so six allies take a bit over 6 seconds and not 10. A Fource for one ally and all other
buffs stay as they are."""
import struct

OVERLAY = 25
FOURCES = 177, 5                # The first one and how many
SHOWN = 448                     # Each ally's time in ms, a multiple of 16
BATTLE = 0x02184224             # The game's pointer to the battle. Its list of steps is behind +0x29c, the place in there at +0x55d8


def apply(source, mod):
    """Two places that battle_buff_speed134.c already changes. Both ask here first, and go on to that code if it isn't a Fource for two
    or more"""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    overlays = rom.loadArm9Overlays()
    overlay = overlays[OVERLAY]
    base = overlay.ramAddress
    data = bytearray(overlay.data) + bytes(-len(overlay.data) % 4)
    begin = base + len(data)
    assert overlay.bssSize == 0 and SHOWN % 16 == 0 and SHOWN < 4096        # Other numbers need movw, which the console doesn't have

    # r0 is how many allies a Fource is for, and 0 for any other move. A step has its move at 0 and its targets in a chain from +0x14
    data += asm(f"""push {{r1,r2,lr}}; mov r1,#{BATTLE & ~0xFFFFFF}; add r1,r1,#{BATTLE & 0xFFF000}; ldr r1,[r1,#{BATTLE & 0xFFF}]
        add r0,r1,#0x5500; ldr r0,[r0,#0xd8]; ldr r1,[r1,#0x29c]; add r0,r0,r0,lsl #2; add r1,r1,r0,lsl #3; add r1,r1,#0x8200
        ldrh r2,[r1,#0x1c]; mov r0,#0; sub r2,r2,#{FOURCES[0]}; cmp r2,#{FOURCES[1]}; pophs {{r1,r2,pc}}; ldr r1,[r1,#0x30]
        next: cmp r1,#0; addne r0,r0,#1; ldrne r1,[r1,#0x20]; bne next; pop {{r1,r2,pc}}""", begin)

    for at, text in {
        0x021ECEAC: f"mov r0,#{SHOWN}",                             # How long a target stays at least
        0x021ED094: "strh r1,[r0,#2]",                              # If the camera turns to each target, as the script says
    }.items():
        was = struct.unpack_from("<I", data, at - base)[0]
        before = at + 8 + 4 * ((was & 0xFFFFFF ^ 0x800000) - 0x800000)
        assert was >> 24 == 0xEB and base <= before < begin, hex(at)
        here = base + len(data)
        data += asm(f"push {{r0,lr}}; bl {begin}; cmp r0,#2; pop {{r0,lr}}; blo {before}; {text}; bx lr", here)
        mod._patch_buf142(data, base, at, asm(f"bl {before}", at), asm(f"bl {here}", at), "Fource for all")
    overlay.data, overlay.ramSize = bytes(data), len(data)
    assert base + len(data) <= min(other.ramAddress for other in overlays.values() if other.ramAddress > base)
    rom.files[overlay.fileID] = overlay.save(compress=overlay.compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(overlays)
    rom.saveToFile(str(source))
    return base + len(data) - begin
