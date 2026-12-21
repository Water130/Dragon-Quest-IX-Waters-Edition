# Historical Water’s Edition patch source. See README.md in this directory.
"""Incremental v9: offload all additional model arena RAM as well as scenes."""
import json,shutil,struct,hashlib,argparse
from pathlib import Path
from build_mod import ROOT,asm
import ndspy.rom,ndspy.code
import party6_campaign_memory as m
OUT=ROOT/'build/party6/campaign_memory'
ROM=OUT/'Dragon Quest IX - Party6 campaign memory.nds'
OLD='8a124382c16924f706d2dd5864d8380335e2af76232d406643c0044d6765d2c7'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--palette-pool',action='store_true');args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    active=Path(json.loads((ROOT/'build/installation.json').read_text())['installed_path'])
    source=active if sha(active)==OLD else ROOT/'build/rollback/Dragon Quest IX - Water Mod v8.nds'
    assert sha(source)==OLD and shutil.disk_usage(ROOT).free-3*source.stat().st_size>5*1024**3
    rom=ndspy.rom.NintendoDSRom(source.read_bytes());main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    patches=[]
    import party6_scripted_allies
    for at,blob in m.compiled()+party6_scripted_allies.compiled():
        s=next(s for s in main.sections if s.ramAddress<=at and at+len(blob)<=s.ramAddress+len(s.data));off=at-s.ramAddress
        old=bytes(s.data[off:off+len(blob)])
        if at==m.MODEL_ALLOC:assert old==bytes(len(old))
        if at in m.MODEL_CALLS:assert old==asm('bl 0x02012d98',at)
        if at==0x23d6ee8:assert old==asm('tst r0,#0x3000',at)
        s.data[off:off+len(blob)]=blob
        patches.append(dict(address=hex(at),before=old.hex(),after=blob.hex()))
    assert struct.unpack_from('<I',main.sections[0].data,0xc861c)[0]==0x23d6000
    if args.palette_pool:
        import party6_palette_pool as video
        import party6_guest_all_sizes as guests
        payload=bytearray(video.SIZE)
        assert all(video.BASE+video.SIZE<=s.ramAddress or video.BASE>=s.ramAddress+len(s.data)+s.bssSize for s in main.sections)
        for at,blob in video.compiled()+guests.compiled():
            assert video.BASE<=at and at+len(blob)<=video.BASE+video.SIZE
            offset=at-video.BASE
            assert not any(payload[offset:offset+len(blob)])
            payload[offset:offset+len(blob)]=blob
        main.sections.append(ndspy.code.MainCodeFile.Section(payload,video.BASE,0))
        for at,blob,expected in video.patches()+guests.patches():
            section=next(s for s in main.sections if s.ramAddress<=at<s.ramAddress+len(s.data));off=at-section.ramAddress
            old=bytes(section.data[off:off+len(blob)]);assert old==expected
            section.data[off:off+len(blob)]=blob
            patches.append(dict(address=hex(at),before=old.hex(),after=blob.hex()))
        struct.pack_into('<I',main.sections[0].data,0xc861c,video.BASE)
    from party6_priest_paladin_magic import apply
    magic=apply(rom)
    # Rebuild the existing FR/EN battle files with correct palette-zero
    # transparency. Native UI logic and the coloured job icons are retained.
    import party6_battle_bundle as bundle
    ui_files=[]
    for language,number in (('fr',2),('en',1)):
        for count in range(1,7):
            path=f'water/btl{count}_{language}.bin';fid=rom.filenames.idOf(path)
            assert fid is not None
            data,info=bundle.package(number,count)
            ui_files.append(dict(path=path,before=hashlib.sha256(rom.files[fid]).hexdigest(),after=hashlib.sha256(data).hexdigest(),**info))
            rom.files[fid]=data
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.files==rom.files and check.arm7==rom.arm7 and check.arm9OverlayTable==rom.arm9OverlayTable
    bundle_sources=('party6_battle_bundle.py','party6_battle_ui_vanilla_roomier_probe.py',
        'party6_battle_ui_vanilla_probe.py','party6_vocation_icon_colours.py','party6_arm_linker.py',
        'party6_battle_submenus.py','party6_battle_ally_targets.py','party6_battle_turns.py',
        'party6_battle_lifecycle.py','party6_battle_rewards.py','party6_battle_separation.py',
        'party6_battle_font_oam.py','party6_battle_guest.py')
    report=dict(sha256=sha(ROM),source_sha256=OLD,output=str(ROM),patches=patches,
        extra_model_bytes=2*0x116b0,root_bytes_recovered=142720-(4096 if args.palette_pool else 0),extra_low_ram_reserved=4096 if args.palette_pool else 0,
        palette_pool=args.palette_pool,
        all_original_scene_budgets_preserved=True,four_mib_fallback='v7',
        magic_progression=magic,
        battle_ui_files=ui_files,gauge_transparency_preserved=True,
        source_modules={n:sha(ROOT/'tools'/n) for n in ('party6_campaign_memory.py','build_party6_campaign_memory.py','party6_priest_paladin_magic.py','party6_scripted_allies.py',*bundle_sources,*(['party6_palette_pool.py','party6_guest_all_sizes.py','party6_battle_loader.py'] if args.palette_pool else []))})
    (OUT/'manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print('Built',sha(ROM),'root bytes recovered',142720)
