"""Build 176: the guests on the inn's upper floors are 3D characters like the party, and the companions can't be seen there.

The game makes a guest exactly like a member of the party while the room loads, one after the other in the same memory, takes three
pictures of the model and throws it away. A person on a map can also be a party model (+0x1c), and drawing, place, angle and talking
already handle that. So all it takes is memory for each guest, which comes from the extra memory, and the update for each picture,
which the game leaves out for them: breathing and turning to the hero, as fast as an ordinary person.

Six guests and the hero are about as heavy as the party of six. All of them together would be too much, so the companions aren't
drawn. The game has a flag for that, set while everyone stands in the hero after a door, until they walk. It stays set in the
guests' rooms, and the top map leaves out the marks of everyone who has it. The companions are loaded all the time, so nothing
has to come back when the hero leaves.

If somebody plays along, or the memory isn't there, guests are pictures and the companions are there, like in the base game."""
import os
import struct
import subprocess

from modifiers import _section
from rebalance import expand
from two_weapons import BLOCKS

CODE, END = 0x026EAC00, 0x026EBC00          # Below the code of two_weapons.py. The part the game shares out ends here now
HEAP, SIZE_AT = 0x02401000, 0x023DFDFC      # Where that part starts, and its size in the code that makes it
REGION = END - 4                            # The map's part of the texture memory, while its people are made


def _build(zig, work, source):
    folder = work / "inn-models"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin", "-std=gnu17",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-Wno-deprecated-non-prototype", "-c", source, "-o", folder / "models.o")
    (folder / "models.ld").write_text(f"""region = {REGION:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "models.ld", folder / "models.o", "-o", folder / "models.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "models.elf", folder / "models.bin")
    code = (folder / "models.bin").read_bytes()
    return code, [address - 1 for address in struct.unpack_from("<9I", code)]


def apply(source, zig, work, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    field = bytearray(ovs[17].data)
    code, (enter, block, place, keep, draw, update, unseen, leave, unmarked) = _build(zig, work, mod.NATIVE / "inn_models.c")
    size = _section(arm9, 0x023D6000) + SIZE_AT - 0x023D6000
    assert struct.unpack_from("<I", arm9, size)[0] == BLOCKS - HEAP and END == BLOCKS
    struct.pack_into("<I", arm9, size, CODE - HEAP)

    def step(text):
        nonlocal code
        place = CODE + len(code)
        code += asm(text, place)
        return place

    def patch(buffer, base, at, old, new, what):
        mod._patch_buf142(buffer, base, at, asm(old, at), asm(new, at), what)

    MAIN, FIELD = 0x02000000, ovs[17].ramAddress
    here = step(f"push {{r0,lr}}; blx {enter}; pop {{r0,lr}}; b #{0x020652C4}")
    patch(arm9, MAIN, 0x0203D050, f"bl #{0x020652C4}", f"bl {here}", "a map's people")
    code += struct.pack("<I", REGION)
    here = step(f"ldr r12,[pc,#-12]; str r11,[r12]; b #{0x0218F064}")
    patch(arm9, MAIN, 0x0203D308, f"bl #{0x0218F064}", f"bl {here}", "the map's texture memory")
    here = step(f"bne #{0x0218F0F8}; blx {block}; cmp r0,#0; beq #{0x0218F0A8}; mov r7,r0; add r6,r7,#0x1d8; add r6,r6,#0x400; b #{0x0218F1A8}")
    patch(field, FIELD, 0x0218F0A4, f"bne #{0x0218F0F8}", f"b {here}", "a guest's memory")
    here = step(f"push {{r3,lr}}; blx {place}; pop {{r3,pc}}")
    patch(field, FIELD, 0x021B3984, f"bl #{0x020543FC}", f"bl {here}", "a guest's textures")
    here = step(f"mov r0,r5; blx {keep}; cmp r0,#0; bne #{0x0203D460}; mov r0,r9; b #{0x0203D394}")
    patch(arm9, MAIN, 0x0203D390, "mov r0,r9", f"b {here}", "a guest's models")
    here = step(f"push {{r3,lr}}; mov r1,r5; blx {draw}; pop {{r3,pc}}")
    patch(arm9, MAIN, 0x020409AC, f"bl #{0x0218EAFC}", f"bl {here}", "drawing a guest")
    here = step(f"mov r0,r5; blx {update}; b #{0x02040E58}")
    patch(arm9, MAIN, 0x02040D54, f"beq #{0x02040E58}", f"beq {here}", "a guest's turning")
    here = step(f"mov r6,r0; mov r0,r7; blx {unseen}; cmp r0,#0; bne #{0x02037E04}; ldrb r1,[r7,#0x1ce]; b #{0x02037DBC}")
    patch(arm9, MAIN, 0x02037DB4, "ldrb r1,[r7,#0x1ce]", f"b {here}", "the party's members in the guests' rooms")
    here = step(f"push {{r3,lr}}; blx {leave}; pop {{r3,pc}}")
    patch(field, FIELD, 0x0218CA58, f"bl #{0x02190238}", f"bl {here}", "leaving the guests' room")
    here = step(f"tst r0,#8; beq #{0x0202396C}; mov r0,r9; blx {unmarked}; cmp r0,#0; bne #{0x0202396C}; b #{0x02023770}")
    patch(arm9, MAIN, 0x02023768, "tst r0,#8", f"b {here}", "the companions' marks on the top map")
    ovs[17].data = bytes(field)
    rom.files[ovs[17].fileID] = ovs[17].save(compress=ovs[17].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    assert len(code) <= REGION - CODE
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
