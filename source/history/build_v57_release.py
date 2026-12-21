# Historical Water’s Edition patch source. See README.md in this directory.
"""Rebuild v57 directly from the installed v56 or its verified rollback."""
import hashlib, json, shutil, struct
from build_mod import ROOT,asm
from build_loot_rates import SOURCE,OUT,CANDIDATE
from install_party6 import sha,write
from party6_loot_rates import V56,apply
import ndspy.rom,ndspy.code,ndspy.narc
import party6_quest_markers as qm
import party6_books as books
import party6_solo as offline
import party6_skill_descriptions as sd
import extract_skill_text as est


def patch(ov,at,old,new):
    p=at-ov.ramAddress
    before=asm(old,at) if isinstance(old,str) else old
    after=asm(new,at) if isinstance(new,str) else new
    assert 0<=p and len(before)==len(after) and ov.data[p:p+len(before)]==before,(hex(at),ov.data[p:p+len(before)].hex())
    ov.data[p:p+len(after)]=after


def alchemy(rom,ovs):
    ov=ovs[2]
    at=ov.ramAddress+len(ov.data)
    assert at==0x2182be0 and ov.bssSize==0
    # Same event flag as condition 503 in the inn scripts. Trigger manager
    # is already in r5 in Divers' row enumerator. Return native bit mask.
    code=asm('''mov r0,r5; add r1,r5,#0x8c; ldr r2,=0x798
                b 0x0206dfc0; .ltorg''',at)
    patch(ov,0x2156118,'mov r0,#0',f'bl {at}')
    entry=at+len(code)
    # Mirror the adjacent Profile case, including the native X-menu teardown.
    code+=asm('''ldr r0,=0x02108760; mov r1,#1; mov r2,#0; bl 0x0205eab0
                 mov r0,r5; mov r1,#2; bl 0x021b146c; b 0x02166460; .ltorg''',entry)
    assert at+len(code)<=0x21842a0
    ov.data+=code
    patch(ov,0x2166368,'b 0x216659c',f'b {entry}')
    patch(ovs[17],0x21b180c,'cmp r0,#0; beq 0x21b182c','cmp r0,#1; bne 0x21b182c')
    # Mode 1 belongs to the suspended recipe viewer. The shortcut instead
    # needs the field display restored and its fade lock released (mode 0).
    patch(ovs[17],0x21b197c,'cmp r0,#0; beq 0x21b19c0','cmp r0,#1; bne 0x21b19c0')
    # State 6 can only be reached by modes 0 and 2. Mode 1 exits in state 5.
    # No call into the menu overlay here: it can already be unloaded!
    patch(ovs[17],0x21b1ba4,
          'cmp r0,#0; beq 0x21b1bbc; mov r0,r5; mov r1,#0; mov r2,#8; bl 0x203b238',
          'cmp r0,#2; moveq r0,#1; strbeq r0,[sl,#0x4a]; b 0x21b1bbc; nop; nop')
    patch(ovs[17],0x21b1bdc,'cmp r0,#0; mov r0,r5; beq 0x21b1bf8',
          'cmp r0,#1; mov r0,r5; bne 0x21b1bf8')
    name='data/bin/menu/str_tm.gp2'
    orig=rom.getFileByName(name)
    strings=dict(est.archive(orig)[1])
    changed={}
    for lang,label,helptext in (('fr','Alchimarmite',"Cr<'e>ez des objets avec vos ingr<'e>dients."),
                                ('en','Alchemy','Make items with your ingredients.')):
        n=f'str_tm_{lang}.nat'
        table=est.nat(strings[n])
        assert '4007' in table and '4026' not in table
        table.update({'4007':label,'4026':helptext})
        changed[n]=sd.pack_nat(table)
        assert est.nat(changed[n])==table
    rom.setFileByName(name,sd.repack_actexp_gp2(orig,changed))
    return dict(flag=0x798,entry=hex(entry),extra_bytes=ov.ramAddress+len(ov.data)-at)


def build():
    source=SOURCE if sha(SOURCE)==V56 else ROOT/'build/rollback/Dragon Quest IX - Water Mod v56.nds'
    assert sha(source)==V56
    CANDIDATE.parent.mkdir(exist_ok=True,parents=True)
    assert shutil.disk_usage(CANDIDATE.parent).free-source.stat().st_size*3>5*1024**3
    if CANDIDATE.exists():
        old=json.loads((OUT/'manifest.json').read_text(encoding='utf-8-sig'))
        assert sha(CANDIDATE)==old['candidate_sha256'] and not old.get('installed')
    rom=ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs=rom.loadArm9Overlays()
    changes=apply(ovs)
    menu=alchemy(rom,ovs)
    shelves,records=books.shelves(rom)
    original=rom.getFileByName('water/qmark.bin')
    indoor=original[0x1000:-4]
    old,oldent=qm.build_qmark_bin(indoor)
    assert old==original,'v56 marker mismatch'
    solo,content=offline.build(rom)
    payload,ent=qm.build_qmark_bin(indoor,shelves,solo)
    rom.setFileByName('water/qmark.bin',payload)
    arm=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress,rom.arm9CodeSettingsPointerAddress)
    sec=next(s for s in arm.sections if s.ramAddress==0x23d5000)
    oldrelays,oldaddr=qm.build_sec4_relays(oldent)
    relays,addr=qm.build_sec4_relays(ent)
    assert addr==oldaddr
    for a,data in relays:patch(sec,a,dict(oldrelays)[a],data)
    rom.arm9=arm.save(compress=False)
    name='data/bin/icon.nsarc'
    icons=ndspy.narc.NARC(rom.getFileByName(name))
    base=icons.getFileByName('fuki_com_q.spr')
    assert icons.getFileByName('quest_mk.spr')==qm.build_spr_bytes(base)
    icons.setFileByName('quest_mk.spr',qm.build_spr_bytes(base,True))
    rom.setFileByName(name,icons.save())
    for i in (2,17,23,24):
        ov=ovs[i]
        rom.files[ov.fileID]=ov.save(compress=False)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    OUT.mkdir(exist_ok=True,parents=True)
    rom.saveToFile(str(CANDIDATE))
    check=ndspy.rom.NintendoDSRom.fromFile(str(CANDIDATE))
    assert check.arm9==rom.arm9 and check.files==rom.files
    for i,ov in check.loadArm9Overlays().items():
        assert ov.data==ovs[i].data and ov.bssSize==ovs[i].bssSize
    write(OUT/'books.json',records)
    write(OUT/'offline.json',content)
    manifest=dict(version=57,installed=False,base_sha256=V56,candidate_rom=str(CANDIDATE),
        candidate_sha256=sha(CANDIDATE),patches=changes,alchemy=menu,shelves=len(records),
        qmark_entries=ent,bytes=CANDIDATE.stat().st_size)
    write(OUT/'manifest.json',manifest)
    print(manifest['candidate_sha256'],menu,len(records))
