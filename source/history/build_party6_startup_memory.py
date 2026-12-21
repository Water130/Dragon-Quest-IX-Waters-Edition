# Historical Water’s Edition patch source. See README.md in this directory.
"""Reproducible v7 candidate: a single resident startup resource gate."""
import hashlib,json,shutil,struct
from pathlib import Path
from build_mod import ROOT
import party6_startup_memory as fix
from party6_runtime import BASE,CODE_BASE,ENTRY,compile_runtime,asm
import ndspy.rom,ndspy.code

OLD='28c275af8eed16ac2972a421153b14865fd4e8afb2f605e8a23d01d614eaa65a'
OUT=ROOT/'build/party6/startup_memory'
ROM=OUT/'Dragon Quest IX - Party6 startup memory.nds'

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    OUT.mkdir(exist_ok=True)
    installed=json.loads((ROOT/'build/installation.json').read_text())
    source=Path(installed['installed_path'])
    if sha(source)!=OLD:source=ROOT/'build/rollback/Dragon Quest IX - Water Mod v6.nds'
    assert sha(source)==OLD
    free=shutil.disk_usage(ROOT).free
    assert free-3*source.stat().st_size>=5*1024**3
    rom=ndspy.rom.NintendoDSRom(source.read_bytes())
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    saved=[(s.ramAddress,bytes(s.data),s.bssSize) for s in main.sections]
    s=next(s for s in main.sections if s.ramAddress==0x23d6000)
    payload,segments=compile_runtime();patches=[]
    # Stay in the original resident section: even 4 KiB less root memory
    # prevents the six-member field menu's native allocation from succeeding.
    sizes=dict(init=0x200,failure=0x58,free_block=0x90,by_index=0x6c,init_tail=0x40)
    edits=[(name,ENTRY[name],bytes(payload[ENTRY[name]-CODE_BASE:ENTRY[name]-CODE_BASE+size]))
           for name,size in sizes.items()]
    inventory=json.loads((ROOT/'analysis/party6_resident_inventory.json').read_text())
    import party6_battle_guest
    inventory += [dict(start=hex(a),end=hex(a+len(blob)),name='party6_battle_guest')
                  for a,blob in party6_battle_guest.compiled()]
    for name in ('init','ensure_ready','failure','free_block','by_index','init_tail'):
        at=ENTRY[name];size=next(n for label,a,n in segments if label==name)
        for item in inventory:
            if item['name'] in sizes:continue
            lo,hi=int(item['start'],16),int(item['end'],16)
            assert at+size<=lo or hi<=at,(name,item)
    for name,at,after in edits:
        p=at-s.ramAddress;before=bytes(s.data[p:p+len(after)])
        if name=='init_tail':assert before==fix.original().ljust(len(after),b'\0')
        if name=='failure':assert before==bytes(len(after))
        s.data[p:p+len(after)]=after
        patches.append(dict(name=name,address=at,before=before.hex(),after=after.hex()))
    arm=main.sections[0].data
    assert struct.unpack_from('<I',arm,0xc861c)[0]==0x23d6000
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.files==rom.files and check.arm7==rom.arm7
    assert check.arm9OverlayTable==rom.arm9OverlayTable
    sections=ndspy.code.MainCodeFile(check.arm9,check.arm9RamAddress).sections
    assert len(sections)==len(saved)
    for (at,data,bss),section in zip(saved,sections):
        expected=bytearray(data)
        if at==s.ramAddress:
            for patch in patches:
                off=patch['address']-at;blob=bytes.fromhex(patch['after'])
                expected[off:off+len(blob)]=blob
        if at==rom.arm9RamAddress:
            # ndspy refreshes the SDK autoload-table pointers and compressed end.
            expected[main.codeSettingsOffs:main.codeSettingsOffs+12]=section.data[main.codeSettingsOffs:main.codeSettingsOffs+12]
            struct.pack_into('<I',expected,main.codeSettingsOffs+0x14,at+len(check.arm9))
        assert section.ramAddress==at and section.bssSize==bss and section.data==expected
    report=dict(output=str(ROM),sha256=sha(ROM),bytes=ROM.stat().st_size,
        source=str(source),source_sha256=OLD,patches=patches,changed_rom_resources=[],
        scope='Reserve VRAM before maps; defer new-game extra actor RAM until first access',
        new_owned_code_page=None,extra_resident_bytes=0,root_heap_end='0x23d6000',
        source_modules={name:sha(ROOT/'tools'/name) for name in
            ('party6_startup_memory.py','party6_runtime.py','build_party6_startup_memory.py')},
        free_bytes_at_projected_peak=free-3*source.stat().st_size)
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
