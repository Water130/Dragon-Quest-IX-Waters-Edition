# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible, source-hash-locked EU DQIX patch. Never changes the source ROM."""
import sys,json,hashlib,struct,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'vendor'))
import ndspy.rom,ndspy.code,ndspy.codeCompression,ndspy.fnt
from keystone import Ks,KS_ARCH_ARM,KS_MODE_ARM
from inspect_rom import ROM
SOURCE_SHA='f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f'
ks=Ks(KS_ARCH_ARM,KS_MODE_ARM)
def asm(source,address):return bytes(ks.asm(source,addr=address)[0])

def patch_images():
    original=(ROOT/'analysis/arm9.bin').read_bytes()
    arm=bytearray(original)
    ov=bytearray((ROOT/'analysis/overlay_003.bin').read_bytes())
    meta=json.loads((ROOT/'analysis/rom_inventory.json').read_text())
    ovbase=next(x['ramAddress'] for x in meta['overlays'] if x['id']==3)
    patches=[]
    def put(image,base,address,new,description,expected=None):
        off=address-base;old=bytes(image[off:off+len(new)])
        assert len(old)==len(new)
        if expected is not None:assert old==bytes.fromhex(expected),(hex(address),old.hex())
        image[off:off+len(new)]=new
        patches.append(dict(module='arm9' if image is arm else 'overlay_003',address=hex(address),before=old.hex(),after=new.hex(),purpose=description))
    # Both field and combat lists already reserve >=66 spell indices. Enumerate
    # the existing saved learned-spell bitmap, with an explicit 0..65 bound.
    address=0x0209ab8c
    code=asm('''
        push {r4,r5,r6,r7,r8,lr}
        mov r4,r2
        mov r0,r1
        bl 0x02053c7c
        cmp r0,#0
        popeq {r4,r5,r6,r7,r8,pc}
        mov r5,r0
        mov r6,#0
        mov r7,#0
      loop:
        mov r2,r6,lsr #3
        add r2,r5,r2
        ldrb r2,[r2,#0x910]
        and r1,r6,#7
        mov r3,#1
        tst r2,r3,lsl r1
        strbne r6,[r4,r7]
        addne r7,r7,#1
        add r6,r6,#1
        cmp r6,#66
        blo loop
        mov r0,r7
        pop {r4,r5,r6,r7,r8,pc}
    ''',address)
    assert len(code)<=0xac
    put(arm,0x02000000,address,code,'Field/combat spell list uses saved learned bits, independently of vocation')
    address=0x0209ac38
    code=asm('''
        push {r4,lr}
        mov r4,r2
        mov r0,r1
        bl 0x02053c7c
        cmp r0,#0
        popeq {r4,pc}
        cmp r4,#66
        movhs r0,#0
        pophs {r4,pc}
        mov r1,r4
        pop {r4,lr}
        b 0x02083bd0
    ''',address)
    assert address+len(code)<=0x0209ac90
    put(arm,0x02000000,address,code,'AI spell eligibility uses the same learned bitmap')
    # Reuse the now-unreachable tail of the replaced eligibility function.
    # Preserve the original accessor exactly for every other skill and Guardian.
    address=0x0209ac90
    code=asm('''
        cmp r1,#254
        bne original
        ldr r2,[r0,#0x950]
        cmp r2,#0
        beq original
        cmp r2,#12
        movls r0,#1
        bxls lr
      original:
        asr r2,r1,#2
        b 0x02083b14
    ''',address)
    assert address+len(code)<=0x0209acec
    put(arm,0x02000000,address,code,"Jack's Knack available for playable vocations 1..12; Guardian prologue untouched")
    put(arm,0x02000000,0x02083b10,asm('b 0x0209ac90',0x02083b10),'Route skill ownership through early-vocation access hook','4121a0e1')
    put(ov,ovbase,0x021560b0,asm('mov r0,#1',0x021560b0),'All six advanced vocations appear in the existing 12-vocation menu','c25ffceb')
    return arm,ov,patches

def main():
    output=ROOT/'build/Dragon Quest IX - Water Mod.nds'
    output.parent.mkdir(exist_ok=True)
    assert shutil.disk_usage(ROOT).free>5*1024**3+512*1024**2,'Insufficient disk reserve'
    source=ROM.read_bytes()
    assert hashlib.sha256(source).hexdigest()==SOURCE_SHA,'Wrong source ROM'
    rom=ndspy.rom.NintendoDSRom(source)
    assert ndspy.codeCompression.decompress(rom.arm9)==(ROOT/'analysis/arm9.bin').read_bytes()
    assert rom.loadArm9Overlays()[3].data==(ROOT/'analysis/overlay_003.bin').read_bytes()
    arm,overlay,patches=patch_images()
    settings=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress).codeSettingsOffs
    assert settings is not None and settings+0x18<0x4000
    # Preserve the original decompressed layout and autoload table verbatim.
    compressed=bytearray(ndspy.codeCompression.compress(bytes(arm),isArm9=True))
    struct.pack_into('<I',compressed,settings+0x14,0x02000000+len(compressed))
    rom.arm9=compressed
    overlays=rom.loadArm9Overlays()
    overlays[3].data=overlay
    rom.files[overlays[3].fileID]=overlays[3].save(compress=True)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(overlays)
    final=rom.save()
    # Round-trip all unchanged resources and the full two edited code images.
    check=ndspy.rom.NintendoDSRom(final)
    decoded=bytearray(ndspy.codeCompression.decompress(check.arm9))
    struct.pack_into('<I',arm,settings+0x14,0x02000000+len(compressed))
    assert decoded==arm
    assert check.loadArm9Overlays()[3].data==overlay
    baseline=ndspy.rom.NintendoDSRom(source)
    changed=[i for i,(a,b) in enumerate(zip(baseline.files,check.files)) if a!=b]
    assert len(check.files)==len(baseline.files) and changed==[overlays[3].fileID]
    assert check.arm7==baseline.arm7
    assert check.iconBanner==baseline.iconBanner
    assert ndspy.fnt.save(check.filenames)==ndspy.fnt.save(baseline.filenames)
    output.write_bytes(final)
    (ROOT/'build/arm9.patched.bin').write_bytes(arm)
    (ROOT/'build/overlay_003.patched.bin').write_bytes(overlay)
    report=dict(source=str(ROM),source_sha256=SOURCE_SHA,output=str(output),output_bytes=len(final),output_sha256=hashlib.sha256(final).hexdigest(),arm9_settings=hex(settings),patches=patches,unchanged_resource_count=len(check.files)-1,changed_file_ids=changed,validation='Binary round-trip passed; runtime tests separate')
    (ROOT/'build/manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='patches'},indent=2))
