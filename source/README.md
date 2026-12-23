# Building Water’s Edition

[Français](FRANCAIS.md) · [Code index](history/README.md) · [Player setup](../INSTALL.md#english)

This folder contains the mod’s own code. **To reproduce Build 132, start with the public Build 126 patch (v0.11.0) and your clean European game.** The current installer ships Build 129 as v0.11.4. The script checks that build on the way to 132.

The build recompiles four ARM units for dual vocations, combat, weapon affinities, the EXP display and HP/MP retention. It reapplies the changes from 127 and 128, including growth records, MP costs and spell learning. Build 129 then adds dynamic difficulty. Build 130 fixes a freeze when a monster hits a story guest. Build 131 lets a fifth or sixth ally use any tactic without stopping the round. Build 132 fixes a freeze or crash when a group spell meets Bounce and a sixth ally is present. The 126 patch supplies earlier work such as the six-member engine and maps. The [historical sources](history/README.md) explain those changes. Editing that folder alone has no effect on a build.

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
| Build 129 game | `cb46efdd8df4cc66e914101937a70bed1a8068fec10de6bfd9642895b7d46d66` |
| Build 130 game | `53d0919dc049f104e8e01e7a0587dc93abbfeecce9885e41f3b6adb7b4c1a159` |
| Build 131 game | `aa7ee1cb2d1c32e3835b7b2384f9c490899451444b9ca1df1aaf3c752ec2f47b` |
| Build 132 game | `32c90e58647a636a63c94bbb877349196d7c85ffa1442291ad5d500f3eeb23b6` |
| Published v0.11.4 patch | `76f460def32873acb9052d9e6673dc726b9ce5418e0efca27eb92f12cf9527c4` |
| Build 130 patch | `33837c54bf475bb93da939664e559dbee20cc1b400c8a07816319de7e4de22ca` |
| Build 131 patch | `c1aed7e83bcbffa18e765d9cac156d0eefd5ae2bb1663ab2684f93fa2b91795e` |
| Build 132 patch | `92f981a32a411c71a54be80f072e5d03807b878b7fd42980f4fc71b0ef265dc2` |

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

Custom builds still check the inputs and patch round trip. They skip the six expected output hashes for 127, 128, 129, 130, 131 and 132. Apply the result **once to a clean copy** with xdelta3. Use a separate save to test your changes. The compiler does not update descriptions, migrate allocated skill points or test in-game behavior.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/my-mod.xdelta ../../work/playtest.nds
```

## Dynamic difficulty

In [mod.py](mod.py), `edits129` applies six fixed-size changes after Build 128. The six entries in `WEIGHTS = [0, 0, 0, 15, 50, 100]` set the percentage of the boost for parties of one to six. Keep the first three at zero. To adjust four- and five-member parties, edit the fourth and fifth values, then build with `--custom`. [Rules and multipliers](../CHANGELOG.md#enemy-balance)

## Sharing

Share your changes as a free patch with credit to **Water**. Keep game files, extracted assets and saves private. The [terms](../LICENSE.md#english) cover Water’s contributions only. The game and other third-party materials retain their own rights.
