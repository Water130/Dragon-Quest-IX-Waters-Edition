# Historical Water’s Edition patch source. See README.md in this directory.
"""Build a private six-slot engine candidate, preserving the installed V2."""
import hashlib,json,shutil,struct
from build_v2 import ROOT,ROM,SOURCE_SHA,images,level_files,field_overlay
from vocation_profiles import CURRENT_DESIGN
from party6_runtime import BASE,CODE_BASE,END,STATE,ENTRY,compile_runtime,patch
import party6_object_probe as objects
import party6_field as field
import party6_order as order
import party6_map as maps
import party6_recruit as recruit
import party6_save as saves
import party6_release as release
import party6_event_heap as event_heap
import party6_battle_records as battle_records
import party6_battle_positions as battle_positions
import party6_battle_request as battle_request
import party6_battle_list as battle_list
import party6_battle_ui_storage as battle_ui_storage
import party6_battle_target_weights as battle_target_weights
import ndspy.rom,ndspy.code,ndspy.fnt

OUT=ROOT/'build/party6'
def main():
    OUT.mkdir(exist_ok=True)
    assert shutil.disk_usage(ROOT).free>5*1024**3+512*1024**2
    raw=ROM.read_bytes();assert hashlib.sha256(raw).hexdigest()==SOURCE_SHA
    rom=ndspy.rom.NintendoDSRom(raw)
    arm,ov3,patches=images(CURRENT_DESIGN);ov2,p2=field_overlay();patches.append(p2)
    overlays=rom.loadArm9Overlays()
    ov0=bytearray(overlays[0].data)
    ov1=bytearray(overlays[1].data)
    ov17=bytearray(overlays[17].data)
    extra_overlays={i:bytearray(overlays[i].data) for i in (24,25,26)}
    patches+=patch(arm,ov17,overlays[17].ramAddress)
    # Keep all existing addresses stable. The new page holds seven disjoint
    # combat records; participant activation remains a separate change.
    reserve=min(battle_ui_storage.BASE,CODE_BASE)
    assert arm[0xc861c:0xc8620]==struct.pack('<I',BASE)
    arm[0xc861c:0xc8620]=struct.pack('<I',reserve)
    patches.append(dict(address='0x020c861c',module='arm9',before=struct.pack('<I',BASE).hex(),
        after=struct.pack('<I',reserve).hex(),purpose='Reserve formation, save and combat-record pages'))
    modules=(objects,field,order,maps,recruit,saves,release,event_heap,
             battle_records,battle_positions,battle_request,battle_list,battle_ui_storage,
             battle_target_weights)
    targets={'arm9':(arm,0x02000000),'overlay3':(ov3,overlays[3].ramAddress),
             'overlay17':(ov17,overlays[17].ramAddress),
             'overlay1':(ov1,overlays[1].ramAddress),
             'overlay0':(ov0,overlays[0].ramAddress)}
    targets.update({f'overlay{i}':(data,overlays[i].ramAddress) for i,data in extra_overlays.items()})
    for module in modules:
        for item in module.patches():
            if len(item)==4:target,a,new,old=item
            else:
                a,new,old=item
                target='arm9' if a<overlays[17].ramAddress else 'overlay17'
            data,base=targets[target]
            off=a-base;assert bytes(data[off:off+len(old)])==old,(module.__name__,hex(a))
            data[off:off+len(new)]=new
            patches.append(dict(address=hex(a),module=target,
                before=old.hex(),after=new.hex(),purpose=module.__name__))
    maincode=ndspy.code.MainCodeFile(arm,rom.arm9RamAddress)
    payload,segments=compile_runtime()
    payload=bytearray(CODE_BASE-reserve)+payload
    occupied=[(a,a+n,name) for name,a,n in segments]
    for module in modules:
        for a,data in module.compiled():
            assert reserve<=a and a+len(data)<=END
            assert all(a+len(data)<=lo or hi<=a for lo,hi,_ in occupied),(module.__name__,hex(a),occupied)
            occupied.append((a,a+len(data),module.__name__))
            payload[a-reserve:a-reserve+len(data)]=data
    for p in objects.LIVES:struct.pack_into('<h',payload,p-reserve+0x568,-1)
    maincode.sections.append(ndspy.code.MainCodeFile.Section(payload,reserve,0))
    rom.arm9=maincode.save(compress=True)
    all_overlays=[(0,ov0),(1,ov1),(2,ov2),(3,ov3),(17,ov17),*extra_overlays.items()]
    for i,data in all_overlays:
        overlays[i].data=data
        rom.files[overlays[i].fileID]=overlays[i].save(compress=True)
    rom.arm9OverlayTable=ndspy.code.saveOverlayTable(overlays)
    for name,data in level_files().items():rom.setFileByName(name,data)
    final=rom.save();check=ndspy.rom.NintendoDSRom(final)
    parsed=ndspy.code.MainCodeFile(check.arm9,check.arm9RamAddress)
    assert parsed.sections[-1].ramAddress==reserve and parsed.sections[-1].data==payload
    assert check.arm7==rom.arm7
    for i,data in all_overlays:assert check.loadArm9Overlays()[i].data==data
    output=OUT/'Dragon Quest IX - Party6 experimental.nds'
    output.write_bytes(final)
    (OUT/'runtime.bin').write_bytes(payload)
    report=dict(experimental=True,installed=False,output=str(output),sha256=hashlib.sha256(final).hexdigest(),
        vocation_design=str(CURRENT_DESIGN),vocation_design_sha256=hashlib.sha256(CURRENT_DESIGN.read_bytes()).hexdigest(),
        source_sha256=SOURCE_SHA,ram_reserved=[hex(reserve),hex(END)],state=hex(STATE),
        native_hooks={k:hex(v) for k,v in ENTRY.items()},patches=patches,
        implemented='Isolated objects/resources; six-entry field engine; separate field guests at all party sizes; native Patty recruitment and paginated release; measured Patty-event heap; extended native save banks; seven isolated battle records, return positions, action states and command-menu records; sparse-ID participant mask and bounded ally-list foundation. Extra battle participants and command navigation are not enabled.',
        legacy_party_capacity=4,field_formation_capacity=6,battle_record_capacity=7,
        battle_participant_capacity=4,
        command_record_capacity=7,command_navigation_capacity=4,
        pending=['full guest/party-size and story-event validation',
                 'church saves and backup-bank recovery',
                 'battle, story guests in battle, rewards and targeting',
                 'remaining member selectors and interfaces FR/EN'])
    (OUT/'candidate_manifest.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k not in ('patches','native_hooks')},indent=2))
