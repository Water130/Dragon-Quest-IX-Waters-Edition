# Building Water’s Edition

[Français](FRANCAIS.md) · [Code index](history/README.md) · [Player setup](../INSTALL.md#english)

This folder contains the mod’s own code. **To reproduce Build 138, start with the public Build 126 patch (v0.11.0) and your clean European game.** The current installer ships Build 137 as v0.11.7. The script checks that build on the way to 138.

The build recompiles four ARM units for dual vocations, combat, weapon affinities, the EXP display and HP/MP retention. It reapplies the changes from 127 and 128, including growth records, MP costs and spell learning. Build 129 then adds dynamic difficulty. Build 130 fixes the melonDS story-guest freeze, six-party Bounce/Cover queues, four-member battle Tactics loops, Field Tactics cursors and reordered ally textures. The `apply137` step applies Builds 132–137: the Aquila tutorial fix and `ov017` extended-heap scene pools (#7), compiling `native/alchemy136.c` into `ov006` (Craft-from-Equipped and badges), compiling `native/battle_buff_speed134.c` into `ov025` (battle buff speedup), Sizz’s 1-group camera (`sp954.bact`), and the character 5/6 Equip-exit appearance fix (#8). Build 138 fixes wrong menu colors and the priest’s Divination in parties of five or six. It also fits the text of Whole Party and the church’s Status box inside their windows, and tidies the name bar of five or six members: the icons, the first digit of a level, the line under the name and the colors beside it. The 126 patch supplies earlier work such as the six-member engine and maps. The [historical sources](history/README.md) explain those changes. Editing that folder alone has no effect on a build.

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
| Build 137 game | `cddd61d56c72d564e7fb1a05880fdfee7f317f4ca218395135cd204856e680a9` |
| Build 138 game | `ca0da28d9dd87366260e46044dd04e25757505c551142ebb0751c8f903c9965f` |
| Published v0.11.7 patch | `6f81a6fc187d75e8e54e1dad758b9b16532df7c45344cea68e8bc01f27dce50a` |
| Build 138 patch | `7ff15765cd0120f8cb4781ae93af04f87cdcd90fb3ecf98ab9cc09326639e47a` |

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

Custom builds still check the inputs and patch round trip. They skip the six expected output hashes for 127, 128, 129, 130, 137 and 138. Apply the result **once to a clean copy** with xdelta3. Use a separate save to test your changes. The compiler does not update descriptions, migrate allocated skill points or test in-game behavior.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/my-mod.xdelta ../../work/playtest.nds
```

## Dynamic difficulty

In [mod.py](mod.py), `edits129` applies six fixed-size changes after Build 128. The six entries in `WEIGHTS = [0, 0, 0, 15, 50, 100]` set the percentage of the boost for parties of one to six. Keep the first three at zero. To adjust four- and five-member parties, edit the fourth and fifth values, then build with `--custom`. [Rules and multipliers](../CHANGELOG.md#enemy-balance)

## Sharing

Share your changes as a free patch with credit to **Water**. Keep game files, extracted assets and saves private. The [terms](../LICENSE.md#english) cover Water’s contributions only. The game and other third-party materials retain their own rights.
