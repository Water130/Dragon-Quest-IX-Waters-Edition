# Historical Water’s Edition patch source. See README.md in this directory.
"""Add optional gauge beeps to the verified v13 resident EXP renderer only."""
import shutil,hashlib,struct
from build_mod import ROOT
from install_party6 import TARGET,sha,write
import ndspy.rom,ndspy.code
import party6_exp_gauges as bars
import party6_exp_sound as sound

OLD='9ffab889e20601e627d86a223662523e4fe1bea3d0b6b011630d5d3b93466e80'
OUT=ROOT/'build/party6/exp_sound'
ROM=OUT/'Dragon Quest IX - EXP sound.nds'


def main():
    assert sha(TARGET)==OLD
    assert shutil.disk_usage(ROOT).free-2*TARGET.stat().st_size>=5*1024**3
    OUT.mkdir(exist_ok=True)
    source=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    rom=ndspy.rom.NintendoDSRom(TARGET.read_bytes())
    main=ndspy.code.MainCodeFile(rom.arm9,rom.arm9RamAddress)
    previous=[(s.ramAddress,bytes(s.data),s.bssSize) for s in main.sections]
    section=next(s for s in main.sections if s.ramAddress==bars.BASE)
    assert bytes(section.data)==bars.image()
    section.data=bytearray(sound.image())
    rom.arm9=main.save(compress=True);rom.saveToFile(ROM)
    check=ndspy.rom.NintendoDSRom(ROM.read_bytes())
    assert check.arm7==source.arm7 and check.files==source.files
    assert check.arm9OverlayTable==source.arm9OverlayTable
    after=ndspy.code.MainCodeFile(check.arm9,check.arm9RamAddress)
    # Nitro's code settings store the compressed ARM9 end. Recompression
    # changes this metadata pointer even though resident gameplay is unchanged.
    settings=main.codeSettingsOffs+0x14
    expected=bytearray(previous[0][1])
    assert struct.unpack_from('<I',expected,settings)[0]==source.arm9RamAddress+len(source.arm9)
    struct.pack_into('<I',expected,settings,check.arm9RamAddress+len(check.arm9))
    previous[0]=(previous[0][0],bytes(expected),previous[0][2])
    assert [(s.ramAddress,bytes(s.data),s.bssSize) for s in after.sections if s.ramAddress!=bars.BASE]==[s for s in previous if s[0]!=bars.BASE]
    assert next(bytes(s.data) for s in after.sections if s.ramAddress==bars.BASE)==sound.image()
    sources=('party6_exp_sound.py','party6_exp_gauges.py','build_exp_sound.py')
    write(OUT/'manifest.json',dict(sha256=sha(ROM),source_sha256=OLD,renderer_sha256=hashlib.sha256(sound.image()).hexdigest(),
        native_effect='SE_SY001_pi',native_banks=[100,101],
        code_range=[hex(sound.STEP),hex(bars.ADVANCE)],additional_reserved_bytes=0,
        animation_and_xp_unchanged=True,one_shared_beep_for_all_six=True,
        previous_crash_fix_unchanged=True,all_nitrofs_files_unchanged=True,
        source_modules={n:sha(ROOT/'tools'/n) for n in sources}))
    print('BUILT',sha(ROM),'no new RAM or sound bank',flush=True)
