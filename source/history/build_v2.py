# Historical Water’s Edition patch source. See README.md in this directory.
"""Build the approved vocation/equipment/progression revision in reusable staging.

The installed V1 ROM is never touched. Party expansion is a separate prototype.
"""
import hashlib
import json
import shutil
import struct
from pathlib import Path
from build_mod import ROOT, ROM, SOURCE_SHA, asm, patch_images
import ndspy.rom
import ndspy.code
import ndspy.codeCompression
import ndspy.fnt
from vocation_profiles import HISTORICAL_DESIGN, load_profile

OUT = ROOT / 'build/v2'
TREE_TABLE = 0x020ee758
EQUIPMENT_PREDICATE = 0x020dd1ac
FRESH_MARKER_STUB = 0x0209accc
MIGRATION_BIT = 287  # The sole unused bit after the ROM's panels 0..286.


def progression():
    original = json.loads((ROOT/'analysis/skill_points.json').read_text())
    gains = [r['gain'] for r in original if r['gain']]
    total = 0
    result = []
    for level in range(1, 100):
        if 2 <= level <= len(gains)+1:
            total += gains[level-2]
        result.append(total*3//2)
    assert len(gains) == 64 and result[64] == result[-1] == 300
    return result


def profile_data(design_path=HISTORICAL_DESIGN):
    # Keep installed V2 reproducible; future party-six builds pass their design.
    _, rows, masks = load_profile(design_path)
    return rows, masks


def images(design_path=HISTORICAL_DESIGN):
    arm, ov3, patches = patch_images()
    rows, masks = profile_data(design_path)
    def put(address, data, why, expected=None):
        off = address-0x02000000
        old = bytes(arm[off:off+len(data)])
        if expected is not None:
            assert old == bytes.fromhex(expected), (hex(address),old.hex())
        arm[off:off+len(data)] = data
        patches.append(dict(module='arm9',address=hex(address),before=old.hex(),after=data.hex(),purpose=why))
    for v,row in rows.items():
        put(TREE_TABLE+5*v,bytes(row),f'Approved five skill trees for vocation {v}')
    # A separate permissions mask allows more equipment without inventing
    # extra skill-menu slots. The existing mastery and gender checks survive.
    code = asm('''
        sub r0,r0,#1
        cmp r0,#11
        movhi r0,#0
        bxhi lr
        cmp r1,#15
        movhs r0,#0
        bxhs lr
        adr r2,masks
        add r2,r2,r0,lsl #1
        ldrh r2,[r2]
        mov r3,#1
        tst r2,r3,lsl r1
        mov r0,#0
        movne r0,#1
        bx lr
      masks:
    ''', EQUIPMENT_PREDICATE) + struct.pack('<12H',*[masks[v] for v in range(1,13)])
    assert len(code) <= 0x64
    put(EQUIPMENT_PREDICATE,code,'Equipment permissions shared by character profiles')
    # The battle equipment list used to enumerate the four menu trees.
    # Enumerate the same permission predicate instead, then keep the native
    # owned-weapon filtering and omnivocational mastery bits.
    code = asm('''
        ldr r0,[r0,#0x950]
        and r7,r0,#0xff
        mov r5,#1
        mov r6,#1
      loop:
        mov r0,r7
        mov r1,r5
        bl 0x020dd1ac
        cmp r0,#0
        subne r1,r5,#1
        orrne r4,r4,r6,lsl r1
        add r5,r5,#1
        cmp r5,#13
        blo loop
        b 0x020dd490
    ''',0x020dd444)
    assert len(code) <= 0x4c
    put(0x020dd444,code,'Battle weapon categories include the expanded permissions')
    # Newly created characters start on this curve. Reserve the unused saved
    # proficiency bit so the one-time save converter never credits them twice.
    # This cave is in V1's replaced, unreachable spell-eligibility tail.
    code = asm('''
        ldrb ip,[r6,#0x13d]
        orr ip,ip,#0x80
        strb ip,[r6,#0x13d]
        pop {r3,r4,r5,r6,r7,r8,r9,pc}
    ''',FRESH_MARKER_STUB)
    assert FRESH_MARKER_STUB+len(code) <= 0x0209acec
    put(FRESH_MARKER_STUB,code,'Mark newly created characters as using the 300-point curve')
    put(0x0208659c,asm(f'b {FRESH_MARKER_STUB}',0x0208659c),
        'Reserve unused panel bit 287 for one-time progression migration','f883bde8')
    return arm, ov3, patches


def level_files():
    tables = json.loads((ROOT/'analysis/tables.json').read_text())
    target = progression()
    result = {}
    for vocation in range(1,13):
        name = f'level{vocation}'
        raw = bytearray((ROOT/f'analysis/{name}.bin').read_bytes())
        records = [r for r in tables[name]['records'] if r['tag']==102]
        assert len(records)==99
        for r, value in zip(records,target):
            assert len(r['values'])==11 and r['types']=='555515'
            offset = r['offset']+8+10*4
            assert struct.unpack_from('<I',raw,offset)[0] == r['values'][10]
            struct.pack_into('<I',raw,offset,value)
        result[f'data/prm/{name}.bin'] = bytes(raw)
    return result


def field_overlay():
    """Let learned healing spells contribute to Heal All in every vocation."""
    data = bytearray((ROOT/'analysis/overlay_002.bin').read_bytes())
    address = 0x02166afc
    offset = address-0x021536e0
    old = bytes(data[offset:offset+4])
    assert old == bytes.fromhex('0100a0e3')
    new = asm('mov r0,#0', address)
    data[offset:offset+4] = new
    return data, dict(module='overlay_002',address=hex(address),before=old.hex(),
        after=new.hex(),purpose='Heal All ranks retained healing spells in all vocations')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    assert shutil.disk_usage(ROOT).free > 5*1024**3+512*1024**2
    source = ROM.read_bytes()
    assert hashlib.sha256(source).hexdigest()==SOURCE_SHA
    rom = ndspy.rom.NintendoDSRom(source)
    arm,ov3,patches = images()
    overlays = rom.loadArm9Overlays()
    settings = ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress).codeSettingsOffs
    compressed = bytearray(ndspy.codeCompression.compress(bytes(arm),isArm9=True))
    struct.pack_into('<I',compressed,settings+0x14,0x02000000+len(compressed))
    rom.arm9 = compressed
    overlays[3].data = ov3
    rom.files[overlays[3].fileID] = overlays[3].save(compress=True)
    ov2, field_patch = field_overlay()
    patches.append(field_patch)
    overlays[2].data = ov2
    rom.files[overlays[2].fileID] = overlays[2].save(compress=True)
    rom.arm9OverlayTable = ndspy.code.saveOverlayTable(overlays)
    resources = level_files()
    for name,data in resources.items():
        rom.setFileByName(name,data)
    final = rom.save()
    check = ndspy.rom.NintendoDSRom(final)
    expected_arm = bytearray(arm)
    struct.pack_into('<I',expected_arm,settings+0x14,0x02000000+len(compressed))
    assert ndspy.codeCompression.decompress(check.arm9)==expected_arm
    assert check.loadArm9Overlays()[3].data==ov3
    assert check.loadArm9Overlays()[2].data==ov2
    baseline = ndspy.rom.NintendoDSRom(source)
    expected_ids = {overlays[2].fileID, overlays[3].fileID} | {rom.filenames.idOf(n) for n in resources}
    changed = {i for i,(a,b) in enumerate(zip(baseline.files,check.files)) if a!=b}
    assert changed==expected_ids and len(check.files)==len(baseline.files)
    for name,data in resources.items():
        assert check.getFileByName(name)==data
    assert check.arm7==baseline.arm7 and check.iconBanner==baseline.iconBanner
    assert ndspy.fnt.save(check.filenames)==ndspy.fnt.save(baseline.filenames)
    output = OUT/'Dragon Quest IX - Water Mod v2.nds'
    output.write_bytes(final)
    (OUT/'arm9.bin').write_bytes(expected_arm)
    (OUT/'overlay_003.bin').write_bytes(ov3)
    (OUT/'overlay_002.bin').write_bytes(ov2)
    report = dict(source_sha256=SOURCE_SHA,output=str(output),output_bytes=len(final),
        output_sha256=hashlib.sha256(final).hexdigest(),patches=patches,
        changed_file_ids=sorted(changed),unchanged_file_count=len(check.files)-len(changed),
        progression=progression(),migration_marker=dict(panel=MIGRATION_BIT,saved_offset=0x13d,bit=0x80),
        party_capacity=4,validation='Build and binary round-trip verified; native/emulator tests separate')
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('patches','progression')},indent=2))
