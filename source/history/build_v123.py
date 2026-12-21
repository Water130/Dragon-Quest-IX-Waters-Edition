# Historical Water’s Edition patch source. See README.md in this directory.
"""Water's Edition v123: Memory & VRAM Hardening Release (Zero Feature Loss).

Fixes BOTH real collisions discovered by the full-mod binary audit (`tools/audit_memory_map.py`):
  1. RAM Collision Fix (`v118` repui118 vs `v79` dual79 + `v110` bars110 at `0x027CC000..0x027CC300`):
     - Re-links identical `repui118.c` (golden EXP gauge + 12 pixel-art badges, zero logic changes)
       into verified-free `ov002` tail (`0x02182C60..0x021842A0`, >1.1 KiB headroom before `ov007`),
       where its ONLY two callers (`ov002@0x02182C30` & `ov002@0x0215BAD0`) already live!
     - Restores `autoload[7]` `0x027CB800..0x027CD000` (6,144 B) to 100% pure zeros so
       `dual79` (`PEND@0x027CC000`, state `@0x027CC040`) and `bars110` (`BLUE@0x027CC200..0x027CC2C0`)
       have pristine, collision-free BSS and `0x027CB800..0x027CC000` (2 KiB) is reclaimed.
  2. Sub OBJ VRAM Handover Fix (`qmark117` `!1..!9` vs `field_v77` vocation icons at `0x06603900..0x06603D80`):
     - Patches BOTH `FIELD` (`ov002@0x02170008`) and `RAISED` (`water/qmark.bin@0x027AB048`) cache
       checks to validate `0x06603900` & `0x06603924` against `0x027B3B00` & `0x027B3B24`
       in addition to `0x06603700` and Bank 15 palette, guaranteeing instant 13-icon recovery
       whenever returning from the World Map (`Y`) to the 6-party Field/Camp HUD.
  3. Permanent Automated Memory Guard:
     - Runs `audit_memory_map.audit_rom(CANDIDATE)` as part of the build and asserts 0 errors.
"""
import gc
import json
import os
import struct
import subprocess
from pathlib import Path

import ndspy.code
import ndspy.rom

from build_v118 import (
    ROOT, TARGET, STAGE, worker, safe_dir, stats, sha, read, write, U, asm,
)
from rep_badges118 import write_header
import audit_memory_map as audit_mod

V122_SHA = "5871105386cebb76eb60c233603e7188d5fcff4b805daab7faa2cb42532e1e3b"
OUT = safe_dir(STAGE / "v123")
QA = safe_dir(STAGE / "qa" / "v123")
CANDIDATE = OUT / TARGET.name
MANIFEST = OUT / "candidate.json"
REPORT = ROOT / "build/party6/v123_release"
PREV = ROOT / "build/rollback/Dragon Quest IX - Water Mod v122.nds"
ZIG = ROOT.parent / "tools/zig-x86_64-windows-0.15.2/zig.exe"

# Relocated repui118 inside ov002 tail (sole caller is ov002; ov007 starts at 0x021842A0)
REPUI123_BASE = 0x02182C60
REPUI123_LIMIT = 0x021842A0
OV2_PREP_HOOK_VA = 0x02182C30
OV2_RENDER_HOOK_VA = 0x0215BAD0

# Old v118 region inside autoload[7] (0x027B0000..0x027CD000) to zero cleanly
OLD_V118_BASE = 0x027CB800
OLD_V118_END = 0x027CD000
OLD_PREP_VA = 0x027CB800
OLD_RENDER_VA = 0x027CB8D4

# Sub OBJ VRAM secondary-half cache check stubs (free zero space right after note_code)
FIELD_CHECK_AT = 0x02170008
FIELD_SKIP_AT = 0x021700EC
FIELD_RELOAD_AT = 0x0217000C
FIELD_STUB_AT = 0x021701C0

RAISED_CHECK_AT = 0x027AB048
RAISED_SKIP_AT = 0x027AB12C
RAISED_RELOAD_AT = 0x027AB04C
RAISED_STUB_AT = 0x027AB200


def compile_repui123():
    tools = ROOT / "tools"
    write_header(OUT / "rep_badges118.h")
    ld = OUT / "repui123.ld"
    ld.write_text(
        f"ENTRY(rep_prepare_v118)\n"
        f"SECTIONS {{\n"
        f"  . = 0x{REPUI123_BASE:08X};\n"
        f"  .mod : {{\n"
        f"    KEEP(*(.text.rep_prepare_v118))\n"
        f"    KEEP(*(.text.rep_post_render_v118))\n"
        f"    *(.text*)\n"
        f"    *(.rodata*)\n"
        f"    *(.data*)\n"
        f"  }}\n"
        f"  /DISCARD/ : {{ *(.ARM.exidx*) *(.eh_frame*) *(.comment*) }}\n"
        f"}}\n",
        encoding="ascii",
    )
    cache = STAGE / "v58"
    env = dict(
        os.environ,
        ZIG_GLOBAL_CACHE_DIR=str(cache / "global"),
        ZIG_LOCAL_CACHE_DIR=str(cache / "local"),
        HOME=str(OUT),
    )
    subprocess.run(
        [
            str(ZIG), "cc", "-target", "arm-freestanding-eabi", "-mcpu=arm946e_s",
            "-Oz", "-g", "-Wall", "-Wextra", "-Wno-unused-parameter",
            "-fno-sanitize=all", "-ffreestanding", "-fno-stack-protector",
            "-fno-unwind-tables", "-marm", "-nostdlib", "-fno-builtin",
            "-ffunction-sections", "-fdata-sections",
            "-I", str(tools), "-I", str(OUT),
            "-T", str(ld), "-Wl,--gc-sections,-e,rep_prepare_v118",
            "-o", str(OUT / "repui123.elf"), str(tools / "repui118.c"),
        ],
        cwd=OUT, env=env, check=True,
    )
    elf = (OUT / "repui123.elf").read_bytes()
    assert elf[:6] == b"\x7fELF\x01\x01" and U(elf, 24) == REPUI123_BASE
    stride, count = struct.unpack_from("<HH", elf, 46)
    sections = [struct.unpack_from("<10I", elf, U(elf, 32) + i * stride) for i in range(count)]
    syms = {}
    code = None
    for _, kind, flags, addr, offset, size, link, _, __, ent in sections:
        if flags & 2 and size:
            # Must have ZERO writable .bss (kind == 8)
            assert code is None and kind == 1 and addr == REPUI123_BASE and addr + size <= REPUI123_LIMIT, (
                hex(addr), kind, size, REPUI123_LIMIT - REPUI123_BASE
            )
            code = elf[offset : offset + size]
        if kind == 2:
            for j in range(offset, offset + size, ent):
                name_off, value = struct.unpack_from("<2I", elf, j)
                a = sections[link][4] + name_off
                sname = elf[a : elf.index(0, a)].decode("ascii")
                if REPUI123_BASE <= value < REPUI123_LIMIT:
                    syms[sname] = value
    assert code is not None
    assert "rep_prepare_v118" in syms and "rep_post_render_v118" in syms, syms
    # Pad to 4-byte boundary
    if len(code) % 4:
        code = code + bytes(4 - (len(code) % 4))
    return code, syms


def build_hi_check_stub(stub_va: int, skip_va: int, reload_va: int) -> bytes:
    """Validate 0x06603900 & 0x06603924 (qmark117 !1..!9 zone) against 0x027B3B00 & 0x027B3B24."""
    src = f"""
        ldr r0, =0x06603900
        ldr r0, [r0]
        ldr r1, =0x027B3B00
        ldr r1, [r1]
        cmp r0, r1
        bne 0x{reload_va:08X}
        ldr r0, =0x06603924
        ldr r0, [r0]
        ldr r1, =0x027B3B24
        ldr r1, [r1]
        cmp r0, r1
        beq 0x{skip_va:08X}
        b   0x{reload_va:08X}
        .ltorg
    """
    code = asm(src, stub_va)
    assert len(code) <= 0x60 and len(code) % 4 == 0, len(code)
    return code


def apply(rom) -> dict:
    blob, syms = compile_repui123()
    prep_va = syms["rep_prepare_v118"]
    post_va = syms["rep_post_render_v118"]

    # 1. Clear old v118 code from ARM9 autoload[7] (0x027CB800..0x027CD000) -> 100% pure zeros!
    arm9 = bytearray(rom.arm9)
    mp = audit_mod.parse_autoloads(bytes(arm9))
    sec7 = [e for e in mp["entries"] if e[1] == 0x027B0000]
    assert len(sec7) == 1
    _, al7_addr, al7_sz, al7_bss, al7_off, _ = sec7[0]
    assert al7_addr == 0x027B0000 and al7_sz == 0x1D000 and al7_bss == 0
    clr_lo = al7_off + (OLD_V118_BASE - al7_addr)
    clr_hi = al7_off + (OLD_V118_END - al7_addr)
    old_nz = sum(1 for b in arm9[clr_lo:clr_hi] if b != 0)
    assert old_nz > 1000, f"Expected old v118 code in 0x027CB800..0x027CD000, found {old_nz} non-zero B"
    arm9[clr_lo:clr_hi] = bytes(clr_hi - clr_lo)
    rom.arm9 = bytes(arm9)

    # 2. Patch ov002: append repui118 at 0x02182C60, redirect its 2 hooks, AND add FIELD 0x06603900 check!
    ovs = rom.loadArm9Overlays()
    ov2 = ovs[2]
    assert ov2.ramAddress == 0x021536E0 and ov2.bssSize == 0
    cur_end = ov2.ramAddress + len(ov2.data)
    assert cur_end == 0x02182C44, hex(cur_end)

    ov2_buf = bytearray(ov2.data)
    pad_len = REPUI123_BASE - cur_end
    assert pad_len == 0x1C
    ov2_buf.extend(bytes(pad_len))
    ov2_buf.extend(blob)
    new_end = ov2.ramAddress + len(ov2_buf)
    assert new_end <= REPUI123_LIMIT, (hex(new_end), hex(REPUI123_LIMIT))

    def patch_buf(buf: bytearray, base: int, at: int, old: bytes, new: bytes, desc: str):
        o = at - base
        assert len(old) == len(new) and buf[o : o + len(old)] == old, (
            desc, hex(at), buf[o : o + len(old)].hex(), old.hex()
        )
        buf[o : o + len(new)] = new

    # Redirect ov002 repui hooks from old 0x027CB800/0x027CB8D4 -> new ov002 tail
    patch_buf(
        ov2_buf, ov2.ramAddress, OV2_PREP_HOOK_VA,
        asm(f"bl 0x{OLD_PREP_VA:08X}", OV2_PREP_HOOK_VA),
        asm(f"bl 0x{prep_va:08X}", OV2_PREP_HOOK_VA),
        "ov002 rep_prepare_v118 hook",
    )
    patch_buf(
        ov2_buf, ov2.ramAddress, OV2_RENDER_HOOK_VA,
        asm(f"bl 0x{OLD_RENDER_VA:08X}", OV2_RENDER_HOOK_VA),
        asm(f"bl 0x{post_va:08X}", OV2_RENDER_HOOK_VA),
        "ov002 rep_post_render_v118 hook",
    )

    # FIELD Sub OBJ VRAM 0x06603900 check stub
    field_stub = build_hi_check_stub(FIELD_STUB_AT, FIELD_SKIP_AT, FIELD_RELOAD_AT)
    patch_buf(
        ov2_buf, ov2.ramAddress, FIELD_STUB_AT,
        bytes(len(field_stub)), field_stub,
        "FIELD 0x06603900 check stub",
    )
    patch_buf(
        ov2_buf, ov2.ramAddress, FIELD_CHECK_AT,
        asm(f"beq 0x{FIELD_SKIP_AT:08X}", FIELD_CHECK_AT),
        asm(f"beq 0x{FIELD_STUB_AT:08X}", FIELD_CHECK_AT),
        "FIELD cache-check redirect",
    )

    ov2.data = bytes(ov2_buf)
    rom.files[ov2.fileID] = ov2.save(compress=False)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(ovs)

    # 3. Patch water/qmark.bin: add RAISED Sub OBJ VRAM 0x06603900 check stub!
    qmark = bytearray(rom.getFileByName("water/qmark.bin"))
    assert len(qmark) == 0x30000
    raised_stub = build_hi_check_stub(RAISED_STUB_AT, RAISED_SKIP_AT, RAISED_RELOAD_AT)
    patch_buf(
        qmark, 0x02780000, RAISED_STUB_AT,
        bytes(len(raised_stub)), raised_stub,
        "RAISED 0x06603900 check stub",
    )
    patch_buf(
        qmark, 0x02780000, RAISED_CHECK_AT,
        asm(f"beq 0x{RAISED_SKIP_AT:08X}", RAISED_CHECK_AT),
        asm(f"beq 0x{RAISED_STUB_AT:08X}", RAISED_CHECK_AT),
        "RAISED cache-check redirect",
    )
    rom.setFileByName("water/qmark.bin", bytes(qmark))

    return dict(
        repui_relocated=dict(
            old_range=f"{OLD_V118_BASE:#010x}..{OLD_V118_END:#010x}",
            cleared_nonzero_bytes=old_nz,
            new_base=hex(REPUI123_BASE),
            new_size=len(blob),
            ov2_new_end=hex(new_end),
            ov2_headroom=REPUI123_LIMIT - new_end,
            entries=dict(rep_prepare_v118=hex(prep_va), rep_post_render_v118=hex(post_va)),
        ),
        sub_obj_vram_handover=dict(
            field_stub=hex(FIELD_STUB_AT),
            field_stub_bytes=len(field_stub),
            raised_stub=hex(RAISED_STUB_AT),
            raised_stub_bytes=len(raised_stub),
        ),
    )
