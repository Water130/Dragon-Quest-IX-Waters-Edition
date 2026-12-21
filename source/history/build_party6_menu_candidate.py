# Historical Water’s Edition patch source. See README.md in this directory.
"""Reusable private ROM staging: permanent equipment selector and panel.

Pinned battle savestate ROM stays byte-identical. This candidate is not the
final six-party release: other menus, guests and battle integration continue.
"""
import argparse,hashlib,json,shutil,struct
from pathlib import Path
from build_mod import ROOT
import party6_field_selectors as select
import party6_character_panel as panel
import party6_field_hud_rom as hud
import party6_field_stats as stats
import party6_stats_detail as detail
import party6_stats_overview as overview
import party6_field_inventory as inventory
import party6_item_text as item_text
import party6_field_spells as spells
import party6_field_effects as effects
import party6_heal_all as heal_all
import party6_field_tactics as tactics
import party6_walk_hud as walk
import party6_world_hud as world_hud
import party6_vocation_dialog as vocation_dialog
import party6_npc_menus as npc_menus
import party6_shop_ui as shop_ui
import party6_save_workspace as save_workspace
import party6_field_skills as skills
import party6_skill_detail as skill_detail
from build_vocation_revision import revision_delta
from vocation_profiles import CURRENT_DESIGN
import ndspy.rom,ndspy.code,ndspy.fnt

SOURCE=ROOT/'build/party6/Dragon Quest IX - Party6 experimental.nds'
SOURCE_SHA='a7d154fc534b85251ac024886e46ad83ec75c1071a134b0becf20a531696a71a'
OUT=ROOT/'build/party6/staging'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--battle',action='store_true')
    args=parser.parse_args()
    raw=SOURCE.read_bytes();assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    assert shutil.disk_usage(ROOT).free>=5*1024**3+2*len(raw),'Insufficient working disk reserve'
    rom=ndspy.rom.NintendoDSRom(raw);ovs=rom.loadArm9Overlays()
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    arm=main.sections[0].data
    _,vocation_rows,vocation_masks,_,vocation_delta=revision_delta()
    for edit in vocation_delta:
        at=int(edit['address'],16)-main.sections[0].ramAddress
        before=bytes.fromhex(edit['before']);after=bytes.fromhex(edit['after'])
        assert arm[at:at+len(before)]==before,edit
        arm[at:at+len(after)]=after
    changed=[]
    base=ovs[2].ramAddress+len(ovs[2].data)+ovs[2].bssSize
    assert base==0x0216d3c0 and base+select.SIZE<=0x021842a0
    data=bytearray(ovs[2].data)+bytes(ovs[2].bssSize)
    payload=bytearray(select.SIZE)
    codes,patches=select.build(base)
    for a,b in codes:payload[a-base:a-base+len(b)]=b
    payload[select.ORDER:select.ORDER+8]=b'\xff'*8
    payload[-16:]=select.GUARD
    data.extend(payload)
    assert ovs[2].ramAddress+len(data)==hud.BASE
    data.extend(hud.payload(rom,arm))
    for a,new,old in patches:
        off=a-ovs[2].ramAddress;assert data[off:off+len(old)]==old,hex(a)
        data[off:off+len(new)]=new
    ovs[2].data=data;ovs[2].bssSize=0;changed.append(2)
    ovs[23].data=panel.extend_overlay(ovs[23]);ovs[23].bssSize=0
    assert ovs[23].ramAddress+len(ovs[23].data)<=item_text.BASE
    ovs[23].data.extend(bytes(item_text.END-ovs[23].ramAddress-len(ovs[23].data)))
    for module,a,new,old in panel.build()[1]:
        i=int(module[7:]);data=ovs[i].data;off=a-ovs[i].ramAddress
        assert data[off:off+len(old)]==old,(module,hex(a))
        data[off:off+len(new)]=new
    changed.extend((17,23))
    reserved=main.sections[-1]
    assert reserved.ramAddress==0x23d6000
    offset=hud.RESIDENT-reserved.ramAddress
    assert reserved.data[offset:offset+hud.RESIDENT_SIZE]==bytes(hud.RESIDENT_SIZE)
    import party6_battle_positions as positions,party6_battle_records as records,party6_battle_request as request
    for module in (positions,records,request):
        assert all(a+len(b)<=hud.RESIDENT or a>=hud.RESIDENT+hud.RESIDENT_SIZE for a,b in module.compiled())
    assert positions.WORK+7*12<=hud.RESIDENT and positions.POSITIONS+7*16<=hud.RESIDENT
    relay=hud.resident(walk.DISPATCH,world_hud.DISPATCH,world_hud.OVERLAY) if args.battle else hud.resident(walk.DISPATCH)
    for a,b in relay:reserved.data[a-reserved.ramAddress:a-reserved.ramAddress+len(b)]=b
    struct.pack_into('<I',reserved.data,hud.ACTIVE-reserved.ramAddress,0xffffffff)
    for a,new,old in hud.patches():
        off=a-0x2000000;assert arm[off:off+len(old)]==old,hex(a)
        arm[off:off+len(new)]=new
    assert ovs[3].ramAddress+len(ovs[3].data)+ovs[3].bssSize==walk.BASE
    ovs[3].data=bytearray(ovs[3].data)+bytes(ovs[3].bssSize)+walk.payload(rom,arm)
    assert ovs[3].ramAddress+len(ovs[3].data)==vocation_dialog.BASE
    assert vocation_dialog.BASE+vocation_dialog.SIZE<=0x21842a0
    ovs[3].data.extend(bytes(vocation_dialog.SIZE))
    ovs[3].bssSize=0;changed.append(3)
    # Each menu owns its overlay tail. Only two tiny dispatch helpers occupy
    # already-reserved resident memory; the field heap is unchanged.
    assert ovs[2].ramAddress+len(ovs[2].data)==stats.BASE
    assert stats.BASE+stats.SIZE==overview.BASE
    assert overview.BASE+overview.SIZE==inventory.BASE
    assert inventory.BASE+inventory.SIZE==item_text.BUFFER
    assert item_text.BUFFER+item_text.SIZE==spells.BASE
    assert spells.BASE+spells.SIZE==effects.BASE
    assert effects.BASE+effects.SIZE==heal_all.BASE
    assert heal_all.BASE+heal_all.SIZE==tactics.BASE
    assert tactics.BASE+tactics.SIZE==skills.BASE
    assert skills.BASE+skills.SIZE<=0x21842a0
    ovs[2].data.extend(bytes(stats.SIZE+overview.SIZE))
    ovs[2].data.extend(bytes(inventory.SIZE))
    ovs[2].data.extend(item_text.payload())
    ovs[2].data.extend(bytes(spells.SIZE))
    ovs[2].data.extend(bytes(effects.SIZE))
    ovs[2].data.extend(bytes(heal_all.SIZE))
    ovs[2].data.extend(bytes(tactics.SIZE))
    ovs[2].data.extend(bytes(skills.SIZE))
    assert ovs[13].ramAddress+len(ovs[13].data)+ovs[13].bssSize==skill_detail.BASE
    ovs[13].data=bytearray(ovs[13].data)+bytes(ovs[13].bssSize+skill_detail.SIZE)
    ovs[13].bssSize=0;changed.append(13)
    assert skill_detail.BASE+skill_detail.SIZE<=0x218b5a0
    assert ovs[4].ramAddress+len(ovs[4].data)+ovs[4].bssSize==detail.BASE
    ovs[4].data=bytearray(ovs[4].data)+bytes(ovs[4].bssSize+detail.SIZE)
    ovs[4].bssSize=0;changed.append(4)
    assert detail.BASE+detail.SIZE<=0x21842a0
    import party6_battle_ui_storage as ui_storage
    assert ui_storage.GUARD_AFTER+16<=stats.EXTRA
    assert stats.EXTRA+0x80==detail.BUDGET and detail.BUDGET_END==0x23d9000
    assert tactics.RESIDENT+tactics.RESIDENT_SIZE<=0x23d6800
    for a,b in ui_storage.compiled():
        assert a+len(b)<=tactics.RESIDENT or a>=tactics.RESIDENT+tactics.RESIDENT_SIZE
    for module,overlay_id in ((stats,2),(overview,2),(detail,4),(inventory,2),(item_text,23),(spells,2),(effects,2),(heal_all,2),(tactics,2),(vocation_dialog,3),(npc_menus,3),(save_workspace,None),(skills,2),(skill_detail,13)):
        code,planned=module.build()
        for a,b in code:
            if reserved.ramAddress<=a<reserved.ramAddress+len(reserved.data):
                off=a-reserved.ramAddress
                assert reserved.data[off:off+len(b)]==bytes(len(b)),hex(a)
                reserved.data[off:off+len(b)]=b
            else:
                ov=ovs[overlay_id];off=a-ov.ramAddress
                assert 0<=off<=len(ov.data)-len(b)
                assert ov.data[off:off+len(b)]==bytes(len(b)),hex(a)
                ov.data[off:off+len(b)]=b
        for target,a,new,old in planned:
            target_data=arm if target=='arm9' else ovs[int(target[7:])].data
            target_base=0x2000000 if target=='arm9' else ovs[int(target[7:])].ramAddress
            off=a-target_base
            assert target_data[off:off+len(old)]==old,(target,hex(a))
            target_data[off:off+len(new)]=new
    ovs[2].data[stats.BASE+stats.SIZE-16-ovs[2].ramAddress:stats.BASE+stats.SIZE-ovs[2].ramAddress]=stats.GUARD
    battle_report=None
    if args.battle:
        import party6_battle_loader as loader,party6_battle_bundle as bundle
        import party6_battle_movement as movement
        import party6_battle_entry_probe as entry,party6_battle_formation as formation
        import party6_battle_ui_binding as binding,party6_battle_ui_selection as selection
        import party6_battle_ui_readiness as readiness,party6_battle_target_weights as weights
        import party6_battle_guest as guest
        assert world_hud.RELOCATE==loader.RELOCATE
        modules=(entry,formation,binding,selection,readiness,weights,loader,guest,world_hud)
        ovs[25].data=movement.extend_overlay(ovs[25]);ovs[25].bssSize=0
        changed.append(25)
        occupied=[]
        for module in modules:
            for a,b in module.compiled():
                off=a-reserved.ramAddress
                assert 0<=off<=len(reserved.data)-len(b),(module.__name__,hex(a))
                assert all(a+len(b)<=lo or hi<=a for lo,hi in occupied),(module.__name__,hex(a))
                assert reserved.data[off:off+len(b)]==bytes(len(b)),(module.__name__,hex(a))
                occupied.append((a,a+len(b)));reserved.data[off:off+len(b)]=b
            for target,a,new,old in module.patches() if hasattr(module,'patches') else []:
                assert target.startswith('overlay')
                i=int(target[7:]);off=a-ovs[i].ramAddress
                assert ovs[i].data[off:off+len(old)]==old,(module.__name__,target,hex(a))
                ovs[i].data[off:off+len(new)]=new
                if i not in changed:changed.append(i)
        assert not any(name=='water' for name,_ in rom.filenames.folders)
        battle_files=[(n,language,f'btl{n}_{locale}.bin') for n in range(1,7)
                      for language,locale in ((1,'en'),(2,'fr'))]
        folder=ndspy.fnt.Folder(files=[name for _,_,name in battle_files]+['walk6.bin'],firstID=len(rom.files))
        rom.filenames.folders.append(('water',folder))
        files=[]
        for count,language,name in battle_files:
            data,info=bundle.package(language,count);rom.files.append(data)
            files.append(dict(path='water/'+name,sha256=hashlib.sha256(data).hexdigest(),**info))
        data,info=world_hud.package(rom,arm);rom.files.append(data)
        files.append(dict(path='water/walk6.bin',sha256=hashlib.sha256(data).hexdigest(),**info))
        battle_report=dict(native_file_loader=True,allocated_during_battle=0x8000,
            temporary_six_member_gate=False,extended_battle_counts=list(range(1,7)),files=files,
            source_modules={m.__name__:hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest()
                              for m in (*modules,movement,bundle,bundle.lifecycle,bundle.rewards,bundle.separation,bundle.font_oam,
                                        bundle.turns,bundle.sub,bundle.targets,bundle.ui)},
            pending=['cold boot','cleanup','five-member mode','automatic combat guests','rewards'])
    assert arm[0xc861c:0xc8620]==struct.pack('<I',0x23d6000)
    rom.arm9=main.save(compress=True)
    for i in changed:rom.files[ovs[i].fileID]=ovs[i].save(compress=True)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(ovs)
    result=rom.save();parsed=ndspy.rom.NintendoDSRom(result)
    check=parsed.loadArm9Overlays()
    for i in changed:
        assert check[i].data==ovs[i].data and check[i].bssSize==ovs[i].bssSize
    original=ndspy.rom.NintendoDSRom(raw)
    assert parsed.arm7==original.arm7
    decoded=ndspy.code.MainCodeFile(parsed.arm9,parsed.arm9RamAddress)
    assert len(decoded.sections)==len(main.sections)
    for i,(actual,expected) in enumerate(zip(decoded.sections,main.sections)):
        assert actual.ramAddress==expected.ramAddress and actual.bssSize==expected.bssSize
        assert len(actual.data)==len(expected.data)
        allowed=set(range(main.codeSettingsOffs,main.codeSettingsOffs+12))|set(range(main.codeSettingsOffs+20,main.codeSettingsOffs+24)) if i==0 else set()
        assert all(a==b or off in allowed for off,(a,b) in enumerate(zip(actual.data,expected.data)))
    changed_ids={ovs[i].fileID for i in changed}
    assert all(a==b for i,(a,b) in enumerate(zip(original.files,parsed.files)) if i not in changed_ids)
    OUT.mkdir(exist_ok=True)
    path=OUT/'Dragon Quest IX - Party6 menus staging.nds'
    path.write_bytes(result)
    report=dict(experimental=True,installed=False,source_sha256=SOURCE_SHA,
                output=str(path),sha256=hashlib.sha256(result).hexdigest(),bytes=len(result),
                changed_overlays=changed,field_selector_code_base=hex(base),
                character_panel_code_base=hex(panel.BASE),native_controller_size=panel.SIZE,
                hud_code_base=hex(hud.BASE),resident_used_bytes=hud.RESIDENT_SIZE,resident_extra_bytes=0,
                statistics=dict(selector=hex(stats.BASE),detail=hex(detail.BASE),overview=hex(overview.BASE)),
                inventory=dict(code=hex(inventory.BASE),item_text_buffer=hex(item_text.BUFFER)),
                field_spells=dict(code=hex(spells.BASE),all_target_effects_expanded=True,
                                  effects_code=hex(effects.BASE),heal_all_six_sources=True,
                                  heal_all_code=hex(heal_all.BASE)),
                field_tactics=dict(code=hex(tactics.BASE),rectangle_dispatch=hex(tactics.RESIDENT)),
                exploration_bar=dict(code=hex(walk.BASE),six_native_font_names=True),
                vocation_dialog=dict(code=hex(vocation_dialog.BASE),six_member_selector=True),
                native_save_workspace=dict(code=hex(save_workspace.BASE),borrowed_bank_offset=136,bytes=save_workspace.BLOCK_SIZE),
                field_skills=dict(selector=hex(skills.BASE),detail=hex(skill_detail.BASE)),
                vocation_revision=dict(design=CURRENT_DESIGN.name,
                    design_sha256=hashlib.sha256(CURRENT_DESIGN.read_bytes()).hexdigest(),
                    delta=vocation_delta,trees=vocation_rows,equipment_masks=vocation_masks),
                battle=battle_report,
                source_modules={m.__name__:hashlib.sha256(Path(m.__file__).read_bytes()).hexdigest() for m in (select,panel,hud,stats,detail,overview,inventory,item_text,spells,effects,heal_all,tactics,walk,vocation_dialog,npc_menus,shop_ui,save_workspace,skills,skill_detail)},
                free_gib_after=round(shutil.disk_usage(ROOT).free/1024**3,2),
                pending=['cold boot and native save replay on this ROM','remaining field menus',
                         'battle integration','guest battles','latest vocation gameplay validation'])
    (OUT/'menus_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps(report,indent=2))
