# Historical Water’s Edition patch source. See README.md in this directory.
"""Automated Memory, Overlay, Autoload, VRAM, Palette, and Hook Integrity Auditor for DQ9 Water's Edition.

Run against any candidate or installed ROM BEFORE installing to catch:
  1. Runtime-writable BSS/state buffers overwritten by ROM-initialized code/data (e.g. v118 vs dual79/bars110).
  2. Pairwise collisions between ANY declared custom RAM / autoload / qmark.bin / pool intervals.
  3. Overlay-to-overlay RAM collisions or non-zero bytes inside materialized vanilla .bss.
  4. Broken / zero / out-of-range in-place B/BL hook targets across ARM9 and all modified overlays.
  5. ARM7 corruption, Main Arena Hi / 8 MiB MPU misconfiguration, or missing v114/v117 palette guards.
  6. Sub OBJ VRAM handover bug (FIELD/RAISED must check 0x06603900 against qmark117 !1..!9 tiles).
  7. auction.stb window VRAM overlap (> 32,768 B or shared tiles in 6p/4p).

Usage:
  python -B tools/audit_memory_map.py [--rom <path>] [--quiet]
"""
import argparse
import json
import os
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'))
import ndspy.code,ndspy.fnt
import ndspy.codeCompression
import ndspy.rom

DEFAULT_TARGET = Path(json.loads((ROOT/'build/installation.json').read_text(encoding='utf8'))['installed_path'])

class LayoutRom:
    """Read the binaries used by this audit without loading two full cartridges."""
    def __init__(self, path):
        self.path=Path(path)
        head=self._read(0,0x60)
        word=lambda p:struct.unpack_from('<I',head,p)[0]
        self.arm9=self._read(word(0x20),word(0x2c))
        self.arm7=self._read(word(0x30),word(0x3c))
        self.files=ndspy.fnt.load(self._read(word(0x40),word(0x44)))
        self.fat=self._read(word(0x48),word(0x4c))
        self.ov=self._read(word(0x50),word(0x54))

    def _read(self,at,size):
        with self.path.open('rb') as f:
            f.seek(at)
            data=f.read(size)
        assert len(data)==size
        return data

    def _file(self,id):
        lo,hi=struct.unpack_from('<II',self.fat,8*id)
        assert 0<=lo<=hi<=self.path.stat().st_size
        return self._read(lo,hi-lo)

    def getFileByName(self,name):
        return self._file(self.files.idOf(name))

    def loadArm9Overlays(self):
        return ndspy.code.loadOverlayTable(self.ov,lambda overlay,file:self._file(file))


def vanilla_path() -> Path:
    inv = json.loads((ROOT / "analysis/rom_inventory.json").read_text(encoding="utf-8"))
    return Path(inv["path"])


# Authoritative registry of ALL zero-initialized runtime-writable RAM buffers inside loaded images.
# Any non-zero byte inside these ranges in the ROM image is a CRITICAL COLLISION!
RUNTIME_ZERO_BUFFERS = [
    # autoload[6] (0x023D1000..0x023D2000)
    ("autoload[6] v20 runtime state",       0x023D1DE0, 0x023D1E80),
    # autoload[5] (0x023D2000..0x023D3000)
    ("autoload[5] dual79/v20 slots",        0x023D2CE0, 0x023D2FEE),
    # autoload[4] (0x023D3000..0x023D5000)
    ("autoload[4] GREEN gauges (6x32B)",    0x023D4710, 0x023D4800),
    # autoload[2] (0x023D6000..0x023E0000)
    ("autoload[2] party6 side/IDs",         0x023DBF00, 0x023DBFC0),
    ("autoload[2] held field heaps v124",    0x023DC8D0, 0x023DC8F0),
    ("autoload[2] party6 extra actor ptrs", 0x023DFA00, 0x023DFB00),
    # water/qmark.bin (0x02780000..0x027B0000)
    ("qmark.bin RT_DOOR_CACHE",             0x02780EC0, 0x02781000),
    ("qmark.bin RepReport (reputation58)",  0x0278F000, 0x0278F200),
    ("qmark.bin RAISED DESC/OAM",           0x027AB400, 0x027AB7C0),
    ("qmark.bin RAISED CURRENT",            0x027ABB00, 0x027ABB10),
    ("qmark.bin RAISED PACKED textures",    0x027AC400, 0x027AE800),
    # autoload[7] (0x027B0000..0x027CD000)
    ("autoload[7] panels92 ACTIVE92",       0x027B5780, 0x027B5800),
    ("autoload[7] menu86/vocations87 RAM",  0x027BB200, 0x027BBB00),
    ("autoload[7] refund84 Quote",          0x027BBB00, 0x027BC000),
    ("autoload[7] v107 FONT_MEM",           0x027C3900, 0x027C3C00),
    ("autoload[7] v107 RECIPE_MEM",         0x027C3C00, 0x027C4100),
    ("autoload[7] v107 SORT_MEM",           0x027C4100, 0x027C4900),
    ("autoload[7] v107 VALID (968 B)",      0x027C4900, 0x027C4CC8),
    ("autoload[7] bars110 META",            0x027C5F00, 0x027C5F40),
    ("autoload[7] levels93 CH93/JSTR",      0x027C7000, 0x027C8000),
    ("autoload[7] v101 state",              0x027C8900, 0x027C8A00),
    ("autoload[7] cloud104 state+raster",   0x027C9500, 0x027C9A00),
    ("autoload[7] dual79 PEND + state",     0x027CC000, 0x027CC100),
    ("autoload[7] dual79/v108 scratch",     0x027CC100, 0x027CC200),
    ("autoload[7] bars110 BLUE (6x32B)",    0x027CC200, 0x027CC300),
    ("autoload[7] v127 vocation fractions", 0x027CCF00, 0x027CCF40),
]

# Known non-zero writable slots (sentinel-initialized -1 / 0xFFFF or mutable string path).
ALLOWLIST_NONZERO_WRITES = {
    0x023D56E0,  # -1 sentinel
    0x023D6AB0,  # mutable "water/btl6_en.bin" path buffer
    0x023D9FFC,  # -1 screen/mode sentinel
    0x023DE968,  # 0xFFFF sentinel
    0x023DF368,  # 0xFFFF sentinel
    0x02780E80,  # qmark RT_CACHE -1 sentinel
    0x027AB900,  # RAISED CACHE -1 sentinel
    0x027B3900,  # read-only icon source (false-positive from LDR+nearby STR)
    0x0216DFC0,  # ov002 -1 sentinel
    0x021708C0,  # ov002 FIELD CACHE -1 sentinel
    0x02184200,  # ov003 -1 sentinel
    0x02182080,  # ov003 -1 sentinel
    0x02184040,  # ov003 -1 sentinel
}

# Fixed 8 MiB memory partition table (must be strictly pairwise disjoint).
FIXED_PARTITIONS = [
    ("ARM9 static + BSS",           0x02000000, 0x021536E0),
    ("Overlays + Main Arena",       0x021536E0, 0x023D1000),
    ("autoload[6]",                 0x023D1000, 0x023D2000),
    ("autoload[5]",                 0x023D2000, 0x023D3000),
    ("autoload[4]",                 0x023D3000, 0x023D5000),
    ("autoload[3]",                 0x023D5000, 0x023D6000),
    ("autoload[2]",                 0x023D6000, 0x023E0000),
    ("4 MiB shared/guard",          0x023E0000, 0x02400000),
    ("8 MiB extra heap header",     0x02400000, 0x02401000),
    ("8 MiB extra heap (3068 KiB)", 0x02401000, 0x02700000),
    ("Guard page",                  0x02700000, 0x02701000),
    ("3D TexPltt palette pool",     0x02701000, 0x02705020),
    ("v107 ROM sector cache",       0x02706000, 0x0277F000),
    ("Guard page",                  0x0277F000, 0x02780000),
    ("water/qmark.bin (192 KiB)",   0x02780000, 0x027B0000),
    ("autoload[7] (116 KiB)",       0x027B0000, 0x027CD000),
    ("Free 8 MiB reserve (76 KiB)", 0x027CD000, 0x027E0000),
    ("DTCM + NDS shared/BIOS",      0x027E0000, 0x02800000),
]


def parse_autoloads(arm9_blob: bytes):
    idx = arm9_blob.find(struct.pack("<I", 0xDEC00621))
    assert idx >= 0x1C, "moduleParams magic not found"
    mp_off = idx - 0x1C
    al_start, al_end, al_data, bss_start, bss_end, comp_end = struct.unpack_from("<6I", arm9_blob, mp_off)
    cur = al_data - 0x02000000
    entries = []
    for i in range((al_end - al_start) // 12):
        addr, sz, bss = struct.unpack_from("<3I", arm9_blob, (al_start - 0x02000000) + i * 12)
        entries.append((i, addr, sz, bss, cur, arm9_blob[cur : cur + sz]))
        cur += sz
    return dict(al_start=al_start, al_end=al_end, al_data=al_data,
                bss_start=bss_start, bss_end=bss_end, comp_end=comp_end, entries=entries)


def audit_rom(rom_path: Path, verbose: bool = True) -> list[str]:
    errors: list[str] = []
    warnings: list[str] = []

    def fail(msg: str):
        errors.append(msg)

    def warn(msg: str):
        warnings.append(msg)

    r_van = LayoutRom(vanilla_path())
    r_mod = LayoutRom(rom_path)

    # 1. ARM7 integrity
    if bytes(r_van.arm7) != bytes(r_mod.arm7):
        fail("ARM7 binary differs from vanilla!")

    arm9_van = bytes(ndspy.codeCompression.decompress(r_van.arm9))
    arm9_mod = bytes(r_mod.arm9)
    qmark = bytes(r_mod.getFileByName("water/qmark.bin"))
    ov_van = r_van.loadArm9Overlays()
    ov_mod = r_mod.loadArm9Overlays()

    # 2. Check fixed partition table disjointness
    for (n1, s1, e1), (n2, s2, e2) in zip(FIXED_PARTITIONS, FIXED_PARTITIONS[1:]):
        if s1 >= e1 or e1 > s2:
            fail(f"Partition overlap: {n1} [{s1:#x}..{e1:#x}) vs {n2} [{s2:#x}..{e2:#x})")

    # 3. Check Arena Hi & 8 MiB MPU settings in ARM9
    mpu_r4 = struct.unpack_from("<I", arm9_mod, 0x020C8528 - 0x02000000)[0]
    mpu_r5 = struct.unpack_from("<I", arm9_mod, 0x020C852C - 0x02000000)[0]
    arena_hi = struct.unpack_from("<I", arm9_mod, 0x020C861C - 0x02000000)[0]
    if mpu_r4 != 0x0200002D:
        fail(f"MPU region 4 @ 0x020C8528 = {mpu_r4:#010x}, expected 0x0200002D (8 MiB)")
    if mpu_r5 != 0x027E0021:
        fail(f"MPU region 5 @ 0x020C852C = {mpu_r5:#010x}, expected 0x027E0021 (DTCM/shared)")
    if arena_hi > 0x023D1000:
        fail(f"Main Arena Hi @ 0x020C861C = {arena_hi:#010x} > 0x023D1000!")

    # 4. Autoload table integrity
    mp = parse_autoloads(arm9_mod)
    al_ram_ranges = []
    loaded_regions = [
        ("itcm", 0x01FF8000, arm9_mod[0x0F2E60 : 0x0F2E60 + 0x1740]),
        ("arm9", 0x02000000, arm9_mod[:0x0F2E60]),
        ("qmark.bin", 0x02780000, qmark),
    ]
    for i, addr, sz, bss, _, chunk in mp["entries"]:
        if i >= 2:
            al_ram_ranges.append((addr, addr + sz + bss, f"autoload[{i}]"))
            loaded_regions.append((f"autoload[{i}]", addr, chunk))
            if addr < 0x02400000 and addr < arena_hi:
                fail(f"autoload[{i}] @ {addr:#010x} overlaps Main Arena (hi={arena_hi:#010x})!")
            if addr >= 0x02400000 and addr + sz + bss > 0x027E0000:
                fail(f"autoload[{i}] end {addr+sz+bss:#010x} overlaps DTCM (>=0x027E0000)!")
    al_ram_ranges.sort()
    for (s1, e1, n1), (s2, e2, n2) in zip(al_ram_ranges, al_ram_ranges[1:]):
        if e1 > s2:
            fail(f"Autoload RAM overlap: {n1} [{s1:#x}..{e1:#x}) vs {n2} [{s2:#x}..{e2:#x})")

    def read_loaded(addr: int, size: int):
        for name, base, data in loaded_regions:
            if base <= addr and addr + size <= base + len(data):
                return name, data[addr - base : addr - base + size]
        return None, None

    # 5. Check ALL declared runtime-writable zero buffers are 100% zero in ROM!
    for label, lo, hi in RUNTIME_ZERO_BUFFERS:
        reg, chunk = read_loaded(lo, hi - lo)
        if reg is None:
            fail(f"Runtime buffer '{label}' [{lo:#010x}..{hi:#010x}) not mapped in loaded regions!")
            continue
        nz = sum(1 for b in chunk if b != 0)
        if nz != 0:
            fail(f"COLLISION in {label} [{lo:#010x}..{hi:#010x}): {nz}/{len(chunk)} non-zero bytes in ROM!")

    # Pairwise check RUNTIME_ZERO_BUFFERS disjointness
    rz_sorted = sorted(RUNTIME_ZERO_BUFFERS, key=lambda x: x[1])
    for (n1, s1, e1), (n2, s2, e2) in zip(rz_sorted, rz_sorted[1:]):
        if e1 > s2:
            fail(f"Runtime buffer overlap: '{n1}' [{s1:#x}..{e1:#x}) vs '{n2}' [{s2:#x}..{e2:#x})")

    # 6. Dynamic scan for LDR [pc] writes into non-zero ROM bytes (0x023D0000..0x02800000)
    def scan_writes(name: str, base: int, data: bytes, only_offs=None):
        n = len(data)
        for o in range(0, n - 3, 4):
            if only_offs is not None and o not in only_offs:
                continue
            w = struct.unpack_from("<I", data, o)[0]
            if (w & 0x0F7F0000) == 0x051F0000:
                up = (w >> 23) & 1
                imm = w & 0xFFF
                rd = (w >> 12) & 0xF
                lit = o + 8 + (imm if up else -imm)
                if 0 <= lit <= n - 4:
                    val = struct.unpack_from("<I", data, lit)[0]
                    if 0x023D0000 <= val < 0x02800000 and val not in ALLOWLIST_NONZERO_WRITES:
                        writes = False
                        for k in range(1, 7):
                            if o + 4 * k + 4 <= n:
                                nw = struct.unpack_from("<I", data, o + 4 * k)[0]
                                if (((nw & 0x0C100000) == 0x04000000)
                                        or ((nw & 0x0E1000F0) == 0x000000B0)
                                        or ((nw & 0x0E100000) == 0x08000000)) and (((nw >> 16) & 0xF) == rd):
                                    writes = True
                                    break
                        if writes:
                            reg, raw4 = read_loaded(val & ~3, 4)
                            if reg is not None:
                                w_at = struct.unpack_from("<I", raw4, 0)[0]
                                if w_at != 0:
                                    fail(f"Write-to-nonzero: {name}@{base+o:#010x} writes {val:#010x} in {reg} (ROM word={w_at:#010x})")

    for name, base, data in loaded_regions:
        if name not in ("itcm", "arm9"):
            scan_writes(name, base, data)

    # 7. Overlays: zero new collisions, zero corrupted vanilla .bss, headroom audit
    mod_oids = []
    ov_report = []
    for oid in sorted(ov_mod.keys()):
        ovv, ovm = ov_van[oid], ov_mod[oid]
        if ovv.data != ovm.data or ovv.bssSize != ovm.bssSize or ovv.ramAddress != ovm.ramAddress:
            mod_oids.append(oid)
            van_end = ovv.ramAddress + len(ovv.data) + ovv.bssSize
            mod_end = ovm.ramAddress + len(ovm.data) + ovm.bssSize
            # Check vanilla .bss materialized into .data is all zero
            if ovv.bssSize > 0 and len(ovm.data) >= len(ovv.data) + ovv.bssSize:
                bss_slice = ovm.data[len(ovv.data) : len(ovv.data) + ovv.bssSize]
                nz = sum(1 for b in bss_slice if b != 0)
                if nz:
                    fail(f"ov{oid:03d} vanilla .bss corrupted ({nz} non-zero bytes)!")
            # Check against every other overlay that didn't overlap vanilla
            next_addr = arena_hi
            next_oid = -1
            for k, other in ov_mod.items():
                if k == oid:
                    continue
                if other.ramAddress >= van_end:
                    if other.ramAddress < next_addr:
                        next_addr = other.ramAddress
                        next_oid = k
                    if mod_end > other.ramAddress:
                        fail(f"ov{oid:03d} end {mod_end:#010x} OVERLAPS ov{k:03d}@{other.ramAddress:#010x}!")
            if mod_end > arena_hi:
                fail(f"ov{oid:03d} end {mod_end:#010x} exceeds Main Arena Hi {arena_hi:#010x}!")
            headroom = next_addr - mod_end
            ov_report.append((oid, ovm.ramAddress, van_end, mod_end, next_oid, next_addr, headroom))
            if headroom < 256 and mod_end > van_end:
                warn(f"ov{oid:03d} tight headroom: {headroom} B before ov{next_oid:03d}@{next_addr:#010x}")
            # Scan modified overlay bytes for writes into 0x023D..0x0280
            diff_offs = {o for o in range(0, len(ovm.data) - 3, 4)
                         if o + 4 > len(ovv.data) or ovm.data[o : o + 4] != ovv.data[o : o + 4]}
            scan_writes(f"ov{oid:03d}", ovm.ramAddress, ovm.data, diff_offs)

    # 8. In-place B/BL hook target verification across ARM9 + all modified overlays
    def read_word(addr: int, self_oid=None):
        for name, base, data in loaded_regions:
            if base <= addr and addr + 4 <= base + len(data):
                return name, struct.unpack_from("<I", data, addr - base)[0]
        if self_oid is not None:
            ov = ov_mod[self_oid]
            if ov.ramAddress <= addr and addr + 4 <= ov.ramAddress + len(ov.data):
                return f"ov{self_oid:03d}", struct.unpack_from("<I", ov.data, addr - ov.ramAddress)[0]
        for oid2, ov in ov_mod.items():
            if ov.ramAddress <= addr and addr + 4 <= ov.ramAddress + len(ov.data):
                return f"ov{oid2:03d}", struct.unpack_from("<I", ov.data, addr - ov.ramAddress)[0]
        return None, None

    # Known non-code byte-table spans in static ARM9
    ARM9_DATA_SPANS = [(0x0209AB84, 0x0209AC68), (0x020EE75C, 0x020EE798)]
    hook_count = 0

    def check_branches(name: str, base: int, dv: bytes, dm: bytes, self_oid=None):
        nonlocal hook_count
        n = min(len(dv), len(dm))
        for o in range(0, n - 3, 4):
            if dv[o : o + 4] == dm[o : o + 4]:
                continue
            addr = base + o
            if self_oid is None and any(lo <= addr < hi for lo, hi in ARM9_DATA_SPANS):
                continue
            w = struct.unpack_from("<I", dm, o)[0]
            cond = (w >> 28) & 0xF
            if cond != 0xF and ((w >> 25) & 7) == 5:
                imm24 = w & 0xFFFFFF
                if imm24 & 0x800000:
                    imm24 -= 0x1000000
                target = addr + 8 + (imm24 << 2)
                hook_count += 1
                tr, tw = read_word(target, self_oid)
                if tr is None or tw == 0:
                    fail(f"Broken hook {name}@{addr:#010x} -> {target:#010x} (reg={tr}, word={tw})")

    check_branches("arm9", 0x02000000, arm9_van[:0x0F2E60], arm9_mod[:0x0F2E60], None)
    for oid in mod_oids:
        check_branches(f"ov{oid:03d}", ov_mod[oid].ramAddress, ov_van[oid].data, ov_mod[oid].data, oid)

    # 9. v114 / v117 palette pool guards intact
    expected_guard_sites = [0x020BB93C, 0x0203FFF0, 0x0203F0F4, 0x020D6FAC, 0x02026308]
    for site in expected_guard_sites:
        w = struct.unpack_from("<I", arm9_mod, site - 0x02000000)[0]
        if ((w >> 25) & 7) != 5:
            fail(f"Palette/WorldMap guard hook missing at {site:#010x} (word={w:#010x})")

    # 10. Sub OBJ VRAM handover check: BOTH FIELD (ov002@0x02170008) & RAISED (qmark@0x027AB048)
    #     must validate 0x06603900 (qmark117 !1..!9 zone) instead of blindly skipping upload!
    ov2 = ov_mod[2]
    for label, blob, base, check_va, skip_va in [
        ("FIELD (ov002)", ov2.data, ov2.ramAddress, 0x02170008, 0x021700EC),
        ("RAISED (qmark.bin)", qmark, 0x02780000, 0x027AB048, 0x027AB12C),
    ]:
        w = struct.unpack_from("<I", blob, check_va - base)[0]
        imm24 = w & 0xFFFFFF
        if imm24 & 0x800000:
            imm24 -= 0x1000000
        target = check_va + 8 + (imm24 << 2)
        if target == skip_va:
            fail(f"Sub OBJ VRAM handover collision in {label}@{check_va:#010x}: skips icon reload without checking 0x06603900!")
        else:
            # Verify target stub references 0x06603900
            stub = blob[target - base : target - base + 0x60]
            if struct.pack("<I", 0x06603900) not in stub or struct.pack("<I", 0x027B3B00) not in stub:
                fail(f"{label} cache-check stub @ {target:#010x} does not validate 0x06603900 vs 0x027B3B00!")

    # 11. auction.stb window VRAM disjointness (6p + 4p, <= 32,768 B)
    sys.path.insert(0, str(ROOT / "tools"))
    import build_v122 as bv122
    stb = bytes(r_mod.getFileByName("data/menu/auction.stb"))
    for off, _, new_val in bv122.AUCTION_STB_PATCHES:
        cur = struct.unpack_from("<I", stb, off + 8)[0]
        if cur != new_val:
            fail(f"auction.stb @ {off+8:#x} = {cur}, expected v122 disjoint VRAM value {new_val}")

    if verbose:
        print(f"=== DQ9 Memory Map Integrity Audit: {rom_path.name} ===")
        print(f"  ARM7: OK (vanilla) | ArenaHi: {arena_hi:#010x} | MPU: {mpu_r4:#010x}/{mpu_r5:#010x}")
        print(f"  Autoloads: {len(mp['entries'])} | Runtime zero buffers verified: {len(RUNTIME_ZERO_BUFFERS)}")
        print(f"  Modified overlays ({len(mod_oids)}): {[f'ov{o:03d}' for o in mod_oids]}")
        for oid, base, ve, me, noid, naddr, hr in ov_report:
            if me > ve:
                print(f"    ov{oid:03d}: {base:#010x}..{me:#010x} (+{me-ve:6d} B) | headroom={hr:6d} B before ov{noid:03d}@{naddr:#010x}")
        print(f"  In-place B/BL hooks verified: {hook_count}")
        if warnings:
            print(f"  WARNINGS ({len(warnings)}):")
            for w in warnings:
                print(f"    [WARN] {w}")
        if errors:
            print(f"  ERRORS ({len(errors)}):")
            for e in errors:
                print(f"    [FAIL] {e}")
        else:
            print("  RESULT: no violations detected by these static checks")

    return errors
