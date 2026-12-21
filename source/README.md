# Building Water’s Edition

[Français](FRANCAIS.md) · [Code index](history/README.md) · [Player setup](../INSTALL.md#english)

This folder contains the mod’s own code. **To reproduce Build 128, start with the public Build 126 patch (v0.11.0) and your clean European game.** The current installer ships Build 128 as v0.11.3. Its patch is the result to compare against.

The build recompiles four ARM units for dual vocations, combat, weapon affinities, the EXP display and HP/MP retention. It reapplies the changes from 127 and 128, including growth records, MP costs and spell learning. The 126 patch supplies earlier work such as the six-member engine and maps. The [historical sources](history/README.md) explain those changes. Editing that folder alone has no effect on a build.

## Reproduce the release

The tested setup is Windows x64 with Python 3.12, [Zig 0.15.2](https://ziglang.org/download/) and [xdelta3](https://github.com/jmacd/xdelta/releases). Put `zig` and `xdelta3` on PATH or pass their full paths with `--zig` and `--xdelta`. Run these PowerShell commands in this folder. Keep the two inputs in a private folder named `work` beside the repository. You can also use absolute paths.

1. Use a clean, uncompressed European dump, YDQP revision 0, named `clean.nds`.
2. Download [DQIX-Waters-Edition-v0.11.0.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.0/DQIX-Waters-Edition-v0.11.0.xdelta). The game must still be unpatched when you run the command.
3. Build a patch and check the printed hashes. Use a new output name for every run.

```powershell
py -3.12 -m venv ../../work/venv
../../work/venv/Scripts/python.exe -m pip install -r requirements.txt
../../work/venv/Scripts/python.exe build.py ../../work/clean.nds ../../work/DQIX-Waters-Edition-v0.11.0.xdelta ../../work/rebuilt.xdelta
```

| SHA-256 | Expected value |
| --- | --- |
| Clean game | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Build 128 game | `06b237e017dba47bbc1c891cf1a0df05cf8ebb19ce39f169c88b006386d8d731` |
| Published v0.11.3 patch | `9154682d605f5dde2853cebd7cefd8ed7bb125db010ce2ffc8e43f3916eb8e40` |

The builder checks the clean input, the base patch, each standard build and the final patch round trip. A different xdelta encoder can produce a different patch file for the same game hash. Temporary images stay in the output directory or the directory given with `--work` and are removed after the build. No save or emulator is required.

## Make your own version

Change **one setting** in [customize.py](customize.py) to start. For example, set `SKILL_POINTS = 400` to spread 400 points over 98 level-ups for all 12 vocations. The default 450 remains unchanged when you leave it at `None`. Then run the same command with `--custom` and a new filename.

```powershell
../../work/venv/Scripts/python.exe build.py ../../work/clean.nds ../../work/DQIX-Waters-Edition-v0.11.0.xdelta ../../work/my-mod.xdelta --custom
```

| Example setting | Effect |
| --- | --- |
| `MP_COSTS = {156: 3}` | Sets action 156 to 3 MP across the five language tables. |
| `MONSTER_XP = {3: 7000}` | Changes base EXP for monster 3 and leaves its HP alone. |
| `SPELL_LEVELS = {(3, 71): 12}` | Teaches spell 71 at Mage level 12 in both vocation slots. |

For a C example, change the multiplier in [affinity81.inc](native/affinity81.inc) from `5u` to `7u` to grant seven percentage points per matching vocation, then rebuild with `--custom`. See [mod.py](mod.py) for the call sites, the entry points that must stay fixed and the later changes that supersede older routines. Keep the checks enabled. A moved function can break an unrelated menu.

Custom builds still check the inputs and patch round trip. They skip the two expected output hashes for 127 and 128. Apply the result **once to a clean copy** with xdelta3. Use a separate save to test your changes. The compiler does not update descriptions, migrate allocated skill points or test in-game behavior.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/my-mod.xdelta ../../work/playtest.nds
```

## Sharing

Share your changes as a free patch with credit to **Water**. Keep game files, extracted assets and saves private. The [terms](../LICENSE.md#english) cover Water’s contributions only. The game and other third-party materials retain their own rights.
