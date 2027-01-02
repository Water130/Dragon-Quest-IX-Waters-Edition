# Building Water’s Edition

[Français](FRANCAIS.md) · [Code index](history/README.md) · [Player setup](../INSTALL.md#english)

This folder contains the mod’s own code. **To reproduce Build 174, start with the public Build 126 patch (v0.11.0) and your clean European game.** The current installer ships Build 164 as v0.11.32. The script checks that build on the way to 174.

Build 174 raises the number of enemies for a party of six in Rebal.+ and Reimagined ([more_enemies.py](more_enemies.py), [more_enemies.c](native/more_enemies.c)). The step from [party6_enemy_density.py](history/party6_enemy_density.py) still comes first. After the game has taken away what the place doesn’t allow, one enemy at a time is added to the smallest group until there are at least two more than four characters would meet. It throws no dice.

Build 173 shows the second ally of the Minstrel’s buffs and the Priest’s healing like the first, in the scenes of Kabuff and Multiheal ([second_ally.py](second_ally.py), [second_ally.c](native/second_ally.c)). In Rebal.+ and Reimagined, using a buff again when it’s already at its highest level starts its turns over, and among allies with the same raised level, the Minstrel’s second buff goes to the one whose buff ends first.

Build 172 empties the layer of the effect icons when the battle cards go ([cards_away.py](cards_away.py)). After a victory, the game shows all layers again for a moment when the EXP page and each level-up page close, and the icons were still there.

Build 171 adds the 13% chance of an instant kill to the blue lines of Pressure Pointer and Assassin’s Stab ([instant_kill.py](instant_kill.py)). It’s the same chance as Needle Shot’s, and Needle Shot already says it.

Build 170 counts the off hand in the Attack the menus show ([off_hand.py](off_hand.py), [off_hand.c](native/off_hand.c)). That’s Attributes, Tactics, Whole Party, the Equip page, shops and the skill points page. The character’s own Attack stays the same, because battles, Tactics and multiplayer messages use it. In battle, the off hand now hits with its own kind’s skill bonus instead of the main hand’s, so only pairs of different kinds change.

Build 169 fixes two windows with six characters ([menu_windows.py](menu_windows.py)). Tactics’ vocation icon is the one from the battle cards, and characters 5 and 6 have their own. Their numbers, 233 and 234, are read as negative there, and the icon’s function stopped at any negative number. The icon borrows sprite colour set 13, which nothing else uses while the window is open. In the shops, the rows under Attack and Defence are 2 pixels further down with five or six characters.

Build 168 keeps the party’s colours right after the character creator at Patty’s. With six characters the mod hands out the 3D palette memory itself ([party6_palette_pool.py](history/party6_palette_pool.py)). The creator emptied the map’s part of it, but its figure went wherever the last text box had left off, which is the party’s part. [recruit_colours.py](recruit_colours.py) puts it in the map’s part, like the Equip page does.

Build 167 gives Right as Rain and the body slam of the mad moai, the mega moai and the darkonium slime their own messages in battle back. The game stores messages with the same text only once, so the two that [abilities.py](abilities.py) uses had changed these as well. [battle_texts.py](battle_texts.py) gives them the original text in a place of their own.

Build 166 brings Ivor and Aquila back into scenes. In the base game they are party member 3, because they fight, and the mod has them as object 206 like everyone else from the story, so the party can have six. But the game’s loops over the party in a scene didn’t know 206. [scene_guests.py](scene_guests.py) adds them to these loops: when a scene starts and ends, when it moves the party, after a night at an inn, when the game heals everyone, and when a scene gets a fallen companion back on their feet.

Build 165 moves the quest bubbles over people’s heads in time with the game’s own speech bubble. Their pictures don’t change. `move` in [quest_bubbles.py](quest_bubbles.py) puts them at the height of that bubble’s picture, so all of them are at the top, one pixel lower or two pixels lower at the same moment. Before, they counted for themselves and were slower. `hide` leaves out the game’s own bubble where somebody with a marker stands, also if the game has that person there twice.

The scroll at a bookshelf with a new recipe moves the same way, and `scrolls` puts it at the top of the shelf. Recipe Markers on the Alchemy page in Modifiers turns it off, see [modifiers170.c](native/modifiers170.c). This menu is longer, and everything since Build 162 is connected to the menu. So `build.py` starts from Build 161 again and does those steps with the new one.

Build 164 integrates PR #62–#68 while keeping Build 163’s [slime_merge163.py](slime_merge163.py) fix intact: [multiplayer.py](multiplayer.py), [friends.py](friends.py)/[friends.c](native/friends.c), [together.py](together.py)/[together.c](native/together.c), [consoles.py](consoles.py)/[consoles.c](native/consoles.c), and [modifiers163.c](native/modifiers163.c) enable up to six consoles and six characters with host-synced difficulty, Modifiers, second vocations, dual wielding, Reimagined abilities, and per-build version ID `164` (`apply164` in [abilities.py](abilities.py) delays Thin Air’s damage by 300 ms); [level_ups.py](level_ups.py)/[level_ups.c](native/level_ups.c) announce spells & Reimagined abilities learned by the second vocation; [followers.py](followers.py)/[followers.c](native/followers.c) step followers multiple times with ground checks above 1x Walking Speed; [opening_clouds.py](opening_clouds.py) replaces [sky126.py](history/sky126.py) to cover both Observatory cloud textures and protect blue chest palettes; [spell_names.py](spell_names.py) syncs `str_sta.gp2` with `actdt_a/b.gp2` across all five languages (all 10 custom spells plus DE Blunt & IT Thwack); and [page_texts.py](page_texts.py)/[page_texts.c](native/page_texts.c) add descriptions, MP costs, Up/Down/touch selection, and a 2nd Spells page in `ov004`.

Build 163 adds [slime_merge163.py](slime_merge163.py) after Build 162 to fix [Issue #70](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/70): it restores exact vanilla bytes to `ov025` `0x021E75A4..0x021E778C` (repairing both script command `0x62`’s Slime merge animation and the live battle helper at `0x021E771C` used by Slime Stack / King Slime merges and monster transformations) and relocates `dual_others.py`’s 488-byte left-hand helper cleanly to the aligned end of `ov025` (`0x021F00D8..0x021F02C0`, zero extra RAM).

Build 162 adds the four difficulties: their tables come from [difficulties.py](difficulties.py) and [balance_patch.py](balance_patch.py), and [difficulty156.c](native/difficulty156.c) switches between them. [rebalance.py](rebalance.py) and [rebalance156.c](native/rebalance156.c) have the bosses, passives and AI of Rebal.+ and Reimagined, and [two_weapons.py](two_weapons.py), [two_weapons156.c](native/two_weapons156.c) and [left_hand.py](left_hand.py) two weapons or shields; [dual_others.py](dual_others.py) gives axes, hammers, wands, fans, claws and boomerangs their second blow with the left hand, each blow its own hit and number, and boomerangs and whips a step up to the enemy for the other weapon's blow. [boss_brain.py](boss_brain.py) and [boss_brain156.c](native/boss_brain156.c) have how bosses choose their moves in Rebal.+ and Reimagined. [boss_story.py](boss_story.py) has the HP and second halves of the story bosses, and [boss_endgame.py](boss_endgame.py) and [boss_endgame.c](native/boss_endgame.c) the HP of the legacy bosses. The Alchemy page in Modifiers is in [modifiers147.c](native/modifiers147.c) and [modifiers.py](modifiers.py), with its German, Italian and Spanish text in [alchemy_page.py](alchemy_page.py). The Carry Over page is there too, and [vocation_rules.py](vocation_rules.py) and [vocation_rules162.c](native/vocation_rules162.c) do what it sets: the game asks one function if someone has a skill, and that says no while the skill is off. Nothing is unlearned. Its spells are in [difficulty156.c](native/difficulty156.c). [abilities.py](abilities.py), [ability_looks.py](ability_looks.py) and [abilities.c](native/abilities.c) have the twelve new abilities of Reimagined: the first one their numbers and texts, the second one their animations, and the third one who has them, what they do in battle and when allies on tactics use them. [new_game.py](new_game.py), [new_game162.c](native/new_game162.c) and [hero_moves.py](hero_moves.py) ask for the speeds and the difficulty in a new game. The last step in [traits_page.py](traits_page.py) gives Original and Rebal. the same shorter names on the Traits page, with their own critical rates. The movements and the numbers of the original game are made from the player’s own copy when the mod is built.

Build 161 integrates PR #57–#61: [traits_page.py](traits_page.py) (Traits `+` spacing & critical `%`), [weapon_icons.py](weapon_icons.py), [armour_icons.py](armour_icons.py), [type_icons.py](type_icons.py) and [sell_list.py](sell_list.py) (778 redrawn 10×10 icons + normal shops’ sell list fix), [descriptions.py](descriptions.py) (dot-free battle blue line), [vocation_quests.py](vocation_quests.py), [modifiers.py](modifiers.py) and [modifiers161.c](native/modifiers161.c) (Vocations page in Modifiers), and [adventure_log.py](adventure_log.py) (Adventure Log icons & second vocations).

The Vocations page in Modifiers is in [vocation_quests.py](vocation_quests.py) and [modifiers147.c](native/modifiers147.c). With **All Vocations** on Story, the game’s own quest check for the six later vocations counts again, which the mod’s first build turned off. A vocation stays in the list without its quest if somebody in the party or at Patty’s has it as main or second vocation, is above level 1 in it or has used a revocation on it. With **Second Vocation** on Story, the Hero has Jack’s Knack from chapter 7 of the Abbey’s own part of the story, which is when Jack starts to change vocations, or as soon as somebody has a second vocation. Jack’s Knack from the Sage’s skills always works. In Build 162, Reimagined starts with both on Story. Both choices are the player’s own in multiplayer.

Build 160 integrates PR #52–#56: [reputation_discount.py](reputation_discount.py) and [reputation_discount160.c](native/reputation_discount160.c) (progressive 5%–25% Sellma shop discount), [ability_icons.py](ability_icons.py) and [ability_icons160.c](native/ability_icons160.c) (vocation-coloured small ability icons), [traits_page.py](traits_page.py) and [tree_icons.py](tree_icons.py) (Attributes vocation tree icons & Traits margins), [guest_save.py](guest_save.py) (guest church save fix), and [shop_members.py](shop_members.py) (characters 5 & 6 in Sellma’s shop in small parties).

Build 159 integrates PR #51: [reputation_badges.py](reputation_badges.py) and [reputation_badge_art.py](reputation_badge_art.py) (twelve 24×20 badges with their own colours in the Reputation box, stored in-place in `ov002`; the pictures are text in the second file).

Build 158 integrates PR #49: [reputation_shop.py](reputation_shop.py) and [reputation_shop158.c](native/reputation_shop158.c) (rebuilt reputation shop page in `ov004`, L/R categories, LEFT/RIGHT pages, `(-10%)` next to total under “How many?”, 4-party icons & blue/purple palette), [reputation_score.py](reputation_score.py) (main-story points everywhere), [reputation_box.py](reputation_box.py) and [reputation_box158.c](native/reputation_box158.c) (5-language Reputation box & accurate bar), and [german_pictures.py](german_pictures.py) (72 German item icons).

Build 157 integrates [battle_squares.py](battle_squares.py) (PR #45: fix 6-hero vs 7-enemy battle freeze in `ov025`), [shop_texts.py](shop_texts.py) (PR #46: expand shop text buffer to 8 KiB in `ov003` for IT/ES/DE), and [sparkle_depth.py](sparkle_depth.py) (PR #47: tighter item sparkle occlusion behind pots, furniture & low walls).

Build 156 integrates [patty.py](patty.py) (PR #40: keep second vocations at Patty’s), [new_game.py](new_game.py) / [hero_moves.py](hero_moves.py) / `native/new_game156.c` (PR #41: New Game speed & difficulty settings pages with live previews), [skill_title.py](skill_title.py) (PR #43: solid L/R title bar fill after level-ups), and [item_sparkles.py](item_sparkles.py) / `native/modifiers156.c` (PR #44: 5th Item Sparkles row on Markers page, wall occlusion & wardrobe alignment).

Build 155 integrates [quest_bubbles.py](quest_bubbles.py) and [quest_markers.py](quest_markers.py) (PR #36: NPC & map quest speech bubbles plus 4th Markers page in Modifiers via `native/modifiers155.c`), [enemy_targets.py](enemy_targets.py) (PR #38: 78 enemy AI rules extended to all 6 party members), and [party_tactics.py](party_tactics.py) (PR #39: ally Tactics AI extended to characters 5 and 6).

Build 154 integrates [ailment154.py](ailment154.py) (PR #25: centred battle ailment icons across all 12 battle bundles, zero extra RAM) and shared EU (`YDQP`) + US (`YDQE`) patch generation (PR #35 via `REGIONAL` in [build.py](build.py); you still only need the clean European game to build).

Build 153 adds [wipe153.py](wipe153.py) (52 bytes in-place, zero extra RAM) after Build 152 to revive characters 5 and 6 automatically on full party wipe (`ARM9 @ 0x02010614`) and extend battle wipeout checks to all six members (`ov023 @ 0x021ED92C`, `ov017 @ 0x021B7B18`, Issue #37).

Build 152 corrects the post-victory quest lookup and allows up to 32 entries in the battle objective list. It adds [the localisation step](euro152.py) and [translation tables](locale152.py). Append `--language de`, `--language it` or `--language es` to the command. The `en` (default) and `fr` options produce the same patch. Set firmware to match. See the [per-language hashes](../INSTALL.md#english).

Build 151 adds [journal151.py](journal151.py) after Build 150. The live list contains 32 records of 16 bytes each. Each save bank keeps eight slots in their original location. A versioned header records the total count and a CRC for the extra 24 slots when needed. Test on a separate save. Keep a backup from before the update. Builds before 151 can only read the first eight active quests, so use that backup if you go back.

The build recompiles four ARM units for dual vocations, combat, weapon affinities, the EXP display and HP/MP retention. It reapplies the changes from 127 and 128, including growth records, MP costs and spell learning. Build 129 then adds dynamic difficulty. Build 130 fixes the melonDS story-guest freeze, six-party Bounce/Cover queues, four-member battle Tactics loops, Field Tactics cursors and reordered ally textures. The `apply137` step applies Builds 132–137: the Aquila tutorial fix and `ov017` extended-heap scene pools (#7), compiling `native/alchemy136.c` into `ov006` (Craft-from-Equipped and badges), compiling `native/battle_buff_speed134.c` into `ov025` (battle buff speedup), Sizz’s 1-group camera (`sp954.bact`), and the character 5/6 Equip-exit appearance fix (#8). Build 138 integrates PR #9 (5/6-party menu colours, Divination, Whole Party / church Status / name bar layout) and fixes Zapple’s `did = 133 → 142` collision (#10). Builds 139–141 compile `native/makeover139.c` (Makeover at Patty’s Inn), `native/transmog140.c` (Wardrobe Transmog), `native/arm141.c` (Armamentalist #12 fix), and `native/overview141.c` (dual-vocation Whole Party, PR #13). Build 142 extends `autoload[7]` by `+32 KiB`, integrates PR #14’s `bar142` name bar redraw fix, and compiles `native/battle142.c` (Battle Buff HUD timing sync and 6-ally combat parity across `ov000`/`ov024`/`ov025`). Build 143 applies two 36-byte in-place patches (PR #15: battle item consumption at `ARM9 @ 0x020DDB70` and equipped usable gear in battle Items at `ov000 @ 0x02171C14` for characters 5 and 6). Build 144 applies five in-place patches totaling 140 bytes (PR #16: enemy aggro, quest kill records, AI Tactics spell weaknesses & real MP costs, and ally-blue action arrow for characters 5 and 6). Build 145 integrates PR #17 & PR #18: moving battle buff tiles away from BG2 windows, redrawing party battle cards ([battle_cards.py](battle_cards.py)) and all 12 coloured vocation icons, fixing the leader-down crash, 6-member field list & `ov023` end-of-battle loops, and replacing keystone’s `E320F000` NOPs with `mov r0, r0`. Build 146 compiles `native/effects146.c` for the SELECT page in battle and connects it to the battle files ([battle_popup.py](battle_popup.py)). Build 147 compiles `native/modifiers147.c` for the Modifiers page in Misc. and connects it to the menu, the save and the places in the game that it changes ([modifiers.py](modifiers.py)). Build 148 integrates PR #22, PR #23 & PR #24: full-width 5-member name bar & original HP/MP bars ([name_bar.py](name_bar.py)), ten more 6-member party checks ([party_checks.py](party_checks.py)), zero-flash `SELECT` rebuild (`native/effects148.c`), and the 5-member battle Equipment list fix ([battle_cards.py](battle_cards.py)). Build 149 integrates PR #26, PR #27, PR #30, PR #31 & PR #33: unique battle effect icons ([battle_icons.py](battle_icons.py), `native/battle_icons149.c`), redrawn 9×9 small vocation icons, EXP window (`native/bars110.c`) & blue L/R skill-page buttons ([mod.py](mod.py)), plain-word centred spell/ability descriptions ([descriptions.py](descriptions.py)), 12 redrawn 10×10 item icons ([item_icons.py](item_icons.py)), and 15 hair colours & 15 skin tones ([looks.py](looks.py)). Build 150 integrates PR #28, PR #29, PR #32 & PR #34: rotating battle effect icons (`native/battle_icons150.c`), rebuilt Thumb `SELECT` page with icons, Magical Mending & scrolling (`native/effects151.c`, [battle_popup.py](battle_popup.py)), three new Modifiers Battle rows (`native/modifiers150.c`, `native/modifiers151.c`, [modifiers.py](modifiers.py)), 13 redrawn spell icon families ([spell_icons.py](spell_icons.py)), and the remaining 220 redrawn 10×10 item icons ([item_icons.py](item_icons.py)). The 126 patch supplies earlier work such as the six-member engine and maps. The [historical sources](history/README.md) explain those changes. Editing that folder alone has no effect on a build.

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
| Build 168 game (EN / FR) | `3cd1d9dcb2bfe94e044f0c337e9943089a5489e85f9bae611bf51c19312c92c0` |
| Build 168 patch (EN / FR) | `9ea4193bb7d8e293d04c373a051d48cb5f38a8c81f06e7b8286083129ca4e484` |
| Build 167 game (EN / FR) | `9d00b156ba60f31b1ea62b0f6e5499c3cad2d931f77dcd2c27582798233e71d7` |
| Build 166 game (EN / FR) | `5b54fa88c864ccac86203806ac80fd99b9fad3164dc4ef7ac4a9f1cb66001b94` |
| Build 165 game (EN / FR) | `4cf5f8048bde1edfb7ebf3184173d500260d4cde6d05e2a78ad8dab7d70cb7ad` |
| Build 164 game (EN / FR) | `fbfcc43fe807875873f7ef5104538f7d6250be24b37373d577c6b0724a78dc2d` |
| Published v0.11.32 patch (EN / FR) | `3ca5b2b458c92c89c4cdcb8f65cd3ee11d3ea7d4a16c259b3fa4f278d7f85d74` |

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

Custom builds still check the inputs and patch round trip. They skip the forty-two expected output hashes for 127, 128, 129, 130, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168, 169, 170, 171, 172, 173 and 174. Apply the result **once to a clean copy** with xdelta3. Use a separate save to test your changes. The compiler does not update descriptions, migrate allocated skill points or test in-game behavior.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/my-mod.xdelta ../../work/playtest.nds
```

## Dynamic difficulty

In [mod.py](mod.py), `edits129` applies six fixed-size changes after Build 128. The six entries in `WEIGHTS = [0, 0, 0, 15, 50, 100]` set the percentage of the boost for parties of one to six. Keep the first three at zero. To adjust four- and five-member parties, edit the fourth and fifth values, then build with `--custom`. The boss numbers of Build 162 are in `rates` in [rebalance156.c](native/rebalance156.c). [Rules and multipliers](../CHANGELOG.md#enemy-balance)

## Sharing

Share your changes as a free patch with credit to **Water**. Keep game files, extracted assets and saves private. The [terms](../LICENSE.md#english) cover Water’s contributions only. The game and other third-party materials retain their own rights.
