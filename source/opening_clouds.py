"""Build 167: the clouds have their picture again when the hero flies over the Observatory in the opening, and blue chests
keep their colours after it.

From a new game on, the mod keeps texture memory free for characters 5 and 6. Two pictures of the opening need that room, one on
map 4100 and one on map 4101. history/sky126.py lends the unused place of character 6, but only knew the first. The other cloud
found no room, and the game still sent its palette to video memory, to address 0, where the mod keeps the one of the blue chest.

This is the same code with a table of both pictures. The first cloud isn't drawn anymore when the second one is loaded, so they
never need the place together."""
import struct
import zlib

from modifiers import LOADER, _section

SITE = 0x0207E540                           # Where the model loader has asked for texture memory. r7 is the model's TEX0 block
CODE, END = 0x027B4800, 0x027B4900          # sky126.py's place. mod.py's TM_CODE3 is right behind it
OLD = 0x7914B07F                            # Its code and the zeros up to END
PICTURES = (0x40B0, b"cut43_cloud_n"), (0x40C0, b"ev1_c46_clo_1")      # The length of the TEX0 block, and the picture's name in it


def code(asm):
    table = b"".join(struct.pack("<I16s", word, name) for word, name in PICTURES)
    return asm(f"""
        cmp r0,#0; bne {SITE + 4:#x}
        push {{r1-r5}}
        ldr r1,[sp,#32]; cmp r1,#0x4000; bne done       // The picture's size
        ldr r1,[r7,#0x14]; cmp r1,#0x90; bne done
        adr r4,table; mov r5,#{len(PICTURES)}
    next:
        ldr r1,[r7,#4]; ldr r2,[r4]; cmp r1,r2; bne skip
        ldr r1,[r7,#0x58]; ldr r2,[r4,#4]; cmp r1,r2
        ldreq r1,[r7,#0x5c]; ldreq r2,[r4,#8]; cmpeq r1,r2
        ldreq r1,[r7,#0x60]; ldreq r2,[r4,#12]; cmpeq r1,r2
        ldreq r1,[r7,#0x64]; ldreq r2,[r4,#16]; cmpeq r1,r2
        beq found
    skip:
        add r4,r4,#20; subs r5,r5,#1; bne next
        b done
    found:                                              // Nobody may have character 6's place
        ldr r1,models
        ldr r2,[r1,#4]; cmp r2,#4
        ldreq r2,[r1,#12]; cmpeq r2,#0; bne done
        ldr r2,party; ldrb r2,[r2]; cmp r2,#1
        ldreq r2,[r1,#0xed4]; cmpeq r2,#0x4000; bne done
        ldr r1,[r1,#0xed0]; ldr r2,place; cmp r1,r2
        moveq r0,r1
    done:
        pop {{r1-r5}}
        cmp r0,#0; b {SITE + 4:#x}
    models: .word 0x023DD400
    party: .word 0x023DBF06
    place: .word 0x04007000
    table: .word {",".join(map(hex, struct.unpack(f"<{len(table) // 4}I", table)))}
    """, CODE)


def apply(source, mod):
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9 = bytearray(rom.arm9)
    at = CODE - LOADER + _section(arm9, LOADER)
    new = code(mod.asm)
    assert arm9[SITE - 0x02000000:][:4] == mod.asm(f"b {CODE:#x}", SITE) and zlib.crc32(arm9[at:at + END - CODE]) == OLD
    assert len(new) <= END - CODE, hex(len(new))
    arm9[at:at + END - CODE] = new.ljust(END - CODE, b"\0")
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
