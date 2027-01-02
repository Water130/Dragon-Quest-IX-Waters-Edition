# Water’s Edition · v0.11.33

[English](#english) · [Français](#français) · **Build 165** · Builds 70–165

## English

### v0.11.33 · Build 165 · Quest Bubbles & Recipe Markers, Ivor & Aquila Scenes, Battle Texts & Recruit Colour Fix (PR #69, #71–#73)

- **Synced Quest Bubbles, Bookshelf Scrolls & Recipe Markers Toggle ([PR #69](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/69), `source/quest_bubbles.py`, `source/alchemy_page.py`, `source/native/modifiers170.c`)** — Quest bubbles over NPCs bob in exact sync with the base game’s speech bubble, and the game’s own bubble no longer peeks out behind a quest bubble (even for duplicate NPCs standing at the same coordinates, such as post-game Erinn at Stornway Inn). Bookshelf recipe scrolls are positioned at the top of the shelf, bob cleanly, hide when the game shows its own `!`, and can be turned off via the new **Recipe Markers** row on **Modifiers → Alchemy** (local per player in multiplayer; localized in all five languages).
- **Ivor & Aquila Story Scene Fixes ([PR #71](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/71), `source/scene_guests.py`)** — Adds fighting story guests (object `206`, excluding non-fighting guests Dr. Phlegming, Sterling and Erinn) back into scene start/end, facing, regrouping, inn wake-up, party heal and post-scene revival loops (`0x026F8400–0x026F8600`, `ov017`, `ov001`, `ARM9 @ 0x02063B4C`).
- **Restored Battle Messages for Right as Rain & Body Slam ([PR #72](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/72), `source/battle_texts.py`)** — Restores original `data/prm/actmsg.gp2` entries `240` (Right as Rain) and `287` (Mad Moai / Mega Moai / Darkonium Slime body slam) in unshared slots across all five languages while keeping Reheal (`521`) and Fource Break (`524`) intact.
- **Party 3D Colours Preserved After Recruit a Friend & Makeover ([PR #73](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/73), `source/recruit_colours.py`)** — Resets the 3D palette cursor back into the map range (`0x027CB620–0x027CB640`, `ov003 @ 0x0217E88C`) before opening the Character Creator so recruiting or making over a character at Patty’s no longer overwrites the 6-party palette pool. Credit to [@simplysanatori](https://github.com/simplysanatori) for all four PRs! Multiplayer version ID bumped to `165`. Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.32 · Build 164 · 6-Console Multiplayer, Attributes Spell/Ability Texts & Exact Names, Level-Up & Follower Fixes (PR #62–#68)

- **Play with Friends: Up to 6 Consoles, 6 Characters & Full Mod Synced ([PR #62](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/62), `source/multiplayer.py`, `source/friends.py`, `source/together.py`, `source/consoles.py`, `source/native/{friends,together,consoles,modifiers163}.c`)** — Up to six consoles can connect at Pavo’s with up to six characters in total (host companions move to slots 5 & 6 so friends use 1–3; visitors’ own companions wait at home). Every console plays with the host’s Difficulty and Modifiers (EXP, Gold, Item Drops, Encounters, Battle/Walking Speed, Alchemy, Carry Over — locked during visits and restored afterwards), full second-vocation stats/passives/level-ups, dual wielding, the 12 *Reimagined* abilities, and boss AI/phases. Fixes door freezes, battle stalls, HP/damage desyncs, drop-in battles, and assigns Build `164` as the multiplayer version ID at Pavo’s (canvassing still matches all versions).
- **Thin Air Animation Timing ([PR #63](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/63), `source/ability_looks.py`, `source/abilities.py`)** — Adds a 0.3 s wait before damage in `sp964.bact` so the wind builds up before enemies flinch.
- **Second-Vocation Level-Up Announcements ([PR #64](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/64), `source/level_ups.py`, `source/native/level_ups.c`)** — Post-battle level-up screens now also announce spells and *Reimagined* vocation abilities newly learned by the second vocation.
- **Followers Keep Up Above 1x Walking Speed ([PR #65](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/65), `source/followers.py`, `source/native/followers.c`)** — Party followers, story guests (such as Ivor), and host companions take matched sub-steps with ground checks when Walking Speed is above 1x so they stay in line without falling under hills.
- **Opening Observatory Clouds & Blue Chest Colours ([PR #66](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/66), `source/opening_clouds.py`)** — Extends `sky126.py`’s texture-slot loan in `0x027B4800–0x027B4900` to both opening cloud textures (`cut43_cloud_n` and `ev1_c46_clo_1`), restoring the clouds over the Observatory and keeping blue chests’ palette intact afterwards.
- **Exact Battle Spell Names & Icons on Attributes → Spells ([PR #67](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/67), `source/spell_names.py`)** — Syncs `data/bin/menu/str_sta.gp2` with `actdt_a/b.gp2` across all five languages, fixing all ten added custom spells (`Zap`, `Zapple`, `Kazap`, `Sizz`, `Sizzle`, `Inferno`, `Meteor`, `Meteor Shower`, `Emerald Gale`, `Kaswooshle` — removing vanilla `DUMMY KOIRURA`, `DUMMY TOHEROSU`, `Tick-tock`, `Bazoom` leftovers and blank entries) plus German Blunt (`Flau`) and Italian Thwack (`Morte multipla`), restoring their icons automatically.
- **Descriptions, MP Costs & 2nd Spells Page in Attributes ([PR #68](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/68), `source/page_texts.py`, `source/native/page_texts.c`)** — Adds description, centred blue formula, and real MP cost (for the active/host difficulty) at the bottom of Attributes → Spells & Abilities, controlled with Up/Down or touch, and adds a second Spells page for Priests, Mages, and Sages so all spells beyond 16 (including overflow custom spells) are visible. Credit to [@simplysanatori](https://github.com/simplysanatori) for all seven PRs! Preserves Build 163’s Slime Stack / `ov025` fix. Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.31 · Build 163 · Fix Slime Stack / King Slime Merge & Monster Transformation Battle Freeze (Issue #70)

- **Fix Slime Stack, King Slime & Monster Transformation Battle Softlock ([Issue #70](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/70), `source/slime_merge163.py`)** — In Build 162 (`v0.11.30`), `dual_others.py` wrote 488 bytes of left-hand attack code into `ov025` at `0x021E75A4–0x021E778C`, overwriting both battle script command `0x62` (`0x021E75A4`, the Slime merge-and-converge animation played right after *“The— The slimes… They’re…”*) and the first 112 bytes of the live battle helper at `0x021E771C` called by command `0x63` (`0x021E7A2C`, **Slime Stack** [`aid=794`] / **King Slime** [`aid=339`]) and `0x021E7C8C` (monster split / transformation / reinforcement). Build 163 restores exact vanilla bytes to `ov025` `0x021E75A4–0x021E778C` and relocates the 488-byte left-hand helper cleanly to the aligned end of `ov025` (`0x021F00D8–0x021F02C0`, leaving `65,184 B` headroom before `ov031 @ 0x02200160`, zero extra RAM), updating both `BOTH_AT` (`0x021E3B70`) and `HITS` (`0x021ECCD0`) hooks across all five languages. Thanks to [@CelestrianIX](https://github.com/CelestrianIX) for the clear bug report! Verified with live BEFORE/AFTER reproduction on DeSmuME (EN & FR) and cold-boot melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.30 · Build 162 · Four Difficulties, Dual Wielding, 12 New Vocation Abilities, Alchemy & Carry Over (PR #50)

- **Four Switchable Difficulties ([PR #50](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/50), `source/difficulties.py`, `source/balance_patch.py`, `source/native/difficulty156.c`, `source/rebalance.py`, `source/native/rebalance156.c`)** — Choose between **Original**, **Rebalanced** (Einlanzer0 2.2 + bugfixes, 4 heroes / 1 vocation), **Rebalanced+** (new default: 6 heroes, 2 vocations, dual wielding, smarter bosses with extra turns & scaling HP), and **Reimagined** (Rebalanced+ plus stronger bosses with second phases/new move sets & 12 new vocation abilities), switchable anytime under Modifiers or in updated New Game settings (`source/new_game.py`, `source/native/new_game162.c`, `source/hero_moves.py`). Existing saves carry over onto Rebalanced+ (or Reimagined if saved on Hard).
- **Dual Wielding & Mirrored Left-Hand Animations (`source/two_weapons.py`, `source/native/two_weapons156.c`, `source/left_hand.py`, `source/dual_others.py`)** — Vocations can equip a second weapon in the shield slot (~50% off-hand damage, 100% with Thief’s new 100-pt *Dually Deadly*) or two shields for Paladins, with mirrored left-hand swing animations and weapon-type tab icons on Equip & Attributes. Note: unequip any second weapon before downgrading a save to `<= v0.11.29`.
- **Twelve New Vocation Abilities in Reimagined (`source/abilities.py`, `source/ability_looks.py`, `source/native/abilities.c`, `source/native/battle_icons162.c`)** — One new level-learned ability per vocation (*Cop Out*, *Reheal*, *Drain Magic*, *Ripple of Disruption*, *Rubblerouser*, *Soothing Song*, *Multislice*, *Fource Break*, *Thin Air*, *Absorb Magic*, *Song of Salvation*, *Backdraft*) across all five languages with animations, battle card/`SELECT` icons, and ally Tactics AI.
- **Alchemy & Carry Over Pages in Modifiers + Boss Overhaul (`source/modifiers.py`, `source/native/modifiers162.c`, `source/alchemy_page.py`, `source/vocation_rules.py`, `source/native/vocation_rules162.c`, `source/boss_brain.py`, `source/boss_story.py`, `source/boss_endgame.py`)** — Adds **Alchemy** (`Ingredients 1x–8x`, `All Recipes`) and **Carry Over** (`Abilities`/`Stats` Permanent by default, `Passives`/`Spells` Equipped by default), story & legacy boss tuning, and formatted Traits critical `%` for Original/Rebal. (`source/traits_page.py`). Credit to [@simplysanatori](https://github.com/simplysanatori) for this massive milestone! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.29 · Build 161 · Redrawn Equipment & Type Icons, Vocations Modifier Page, Traits, Descriptions & Adventure Log Polish (PR #57–#61)

- **Traits Page `+` Spacing & Critical Percentages ([PR #57](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/57), `source/traits_page.py`)** — Put a clean space before `+` (`Natural Strength +10`), added critical hit/spell rate percentages (`3%`) read from `skilltable.bin`, and tidied wider names across all five languages.
- **778 Redrawn Equipment, Weapon-Type & Mini Medal Icons + Sell List Fix ([PR #58](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/58), `source/weapon_icons.py`, `source/armour_icons.py`, `source/type_icons.py`, `source/sell_list.py`)** — Redrew 176 weapons, 587 armour/accessories, 14 weapon types (with dimmed grey versions for unusable abilities) and the mini medal at 10×10, and fixed normal shops’ sell list to keep equipment icons and true blue/purple colours (zero extra RAM).
- **Remove Stray Dots Before Battle Blue Line ([PR #59](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/59), `source/descriptions.py`)** — Replaced transparent alignment full stops with spaces across all five languages in `actexp.gp2` so battle ability descriptions have zero stray dots.
- **Vocations Page in Modifiers ([PR #60](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/60), `source/vocation_quests.py`, `source/modifiers.py`, `source/native/modifiers147.c`, `source/native/modifiers161.c`)** — Added a 5th Modifiers page with **All Vocations** (`Always` / `Story`) and **Second Vocation** (`Always` / `Story`), both defaulting to `Always` so existing gameplay is unchanged unless switched.
- **Adventure Log Vocation Icons & Second Vocation Fixes ([PR #61](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/61), `source/adventure_log.py`)** — Smaller backgroundless vocation icons aligned cleanly with names for 1–6 characters, fixed missing second vocations when allies wait at Patty’s inn, blanked out missing second vocations, and hid icons during delete confirmation across all five languages. Credit to [@simplysanatori](https://github.com/simplysanatori) for all five PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.28 · Build 160 · Progressive 5–25% Shop Discount, Coloured Ability & Tree Icons, Guest Save & Small-Party Shop Fixes (PR #52–#56)

- **Progressive Reputation Shop Discount, 5% to 25% ([PR #52](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/52), `source/reputation_discount.py`, `source/native/reputation_discount160.c`)** — Sellma’s discount now grows with your current reputation rank: 5% at ranks 3–4, 10% at ranks 5–6, 15% at ranks 7–8, 20% at ranks 9–10, and **capped at 25% at ranks 11–12** (updated [DQVC.md](DQVC.md) with all 512 standard and 25%-off prices).
- **Vocation-Coloured Small Ability Icons ([PR #53](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/53), `source/ability_icons.py`, `source/native/ability_icons160.c`)** — Redrew all twelve small ability icons in full vocation colours across Attributes → Abilities, the field Spells & Abilities menu, and battle lists (using three free palette banks with dimming support).
- **Vocation Tree Icons & Traits Page Margins ([PR #54](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/54), `source/traits_page.py`, `source/tree_icons.py`)** — Added each vocation’s icon beside its skill tree heading on Attributes → Abilities & Traits, matched Traits margins to Abilities in `status.stb`, and tidied long trait names in `sta_skl.gp2` across all five languages.
- **Fix Church Saves While Visiting a Friend ([PR #55](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/55), `source/guest_save.py`)** — Saving at a church in another player’s world now preserves characters 5 & 6 and keeps the hero as leader ID `0`; previously broken guest saves are also repaired on load.
- **Sellma’s Shop Recognizes Characters 5 & 6 in Small Parties ([PR #56](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/56), `source/shop_members.py`)** — Fixed 9 instructions in `ov004` so characters 5 and 6 appear in item counts, equipment comparisons, and carry/equip prompts even in parties of four or fewer. Credit to [@simplysanatori](https://github.com/simplysanatori) for all five PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.27 · Build 159 · Twelve New 24×20 Reputation Medals (PR #51)

- **Twelve Redrawn 24×20 Reputation Medals ([PR #51](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/51), `source/reputation_badges.py`, `source/reputation_badge_art.py`)** — Replaced Build 118’s 16×16 medals in `ov002` (`0x02182C60–0x02183E40`, zero extra RAM) with twelve larger 24×20 medals (iron/bronze/silver/gold shields, emerald/sapphire/amethyst/ruby jewels, silver & gold crowns, winged shield, winged crown), each with its own 14-colour palette (banks 12 & 13 in the Misc. menu, cleanly reset to bank 0 on all other Misc. items). Also updated the Reputation box previews (`media/en-reputation.png`, `media/fr-reputation.png`). Credit to [@simplysanatori](https://github.com/simplysanatori)! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.26 · Build 158 · Reputation Shop Fix, L/R Controls, Consistent Score & 5-Language Box (PR #49)

- **Reputation Shop Freeze Fix & Redesigned Header ([PR #49](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/49), `source/reputation_shop.py`, `source/native/reputation_shop158.c`)** — Fixed the freeze when opening Sellma’s shop list (parent window `255` instead of `1`). **L/R** now switch categories and **LEFT/RIGHT** turn pages (X/Y disabled). The 10% discount `(-10%)` appears right next to the total under “How many?”, item icons are restored with four party members, blue/purple item icon colours are fixed (`bdqas.gp2`), and categories plus “None Held” are translated cleanly across DE, IT, and ES.
- **Same Reputation Story Score Everywhere (`source/reputation_score.py`)** — Always reads main-story chapter and part (`[0x02108844]`/`[0x02108845]`) instead of area-local copies, so your score no longer shifts by up to 50 points when visiting Alltrades, Dourbridge, Gleeba, or Swinedimples.
- **5-Language Reputation Box & Accurate Bar (`source/reputation_box.py`, `source/native/reputation_box158.c`)** — Rewrote the Reputation box in-place in `ov002` (`0x02182C60–0x02183840`): the progress bar matches the numbers (`1500/2000` is exactly 3/4 full), “Rank / Rang / Rango” is used consistently everywhere, and Italian/Spanish (“Fama”) now display the medal, rank, and bar instead of text only.
- **72 More German Item Icons (`source/german_pictures.py`)** — Stripped soft-hyphen `[-]` markers from 72 German item names in `water/qmark.bin` so they match list lookups and display their icons. Credit to [@simplysanatori](https://github.com/simplysanatori)! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.25 · Build 157 · 7-Enemy Battle Fix, Multilingual Shop Fix & Sparkle Depth (PR #45, #46 & #47)

- **Fix Freeze in Battles with Seven Enemies ([PR #45](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/45), `source/battle_squares.py`)** — Relocated the combatant square list in `ov025` (`0x021E08DC`, `0x021E08F8`) from `sp+0xC0` (12 slots) to `sp+0xE4` (16 free stack bytes, zero extra RAM) so 6 heroes + 7 enemies (13 combatants) no longer overwrite the battle grid pointer and freeze Turn 1.
- **Fix Shop Buy/Sell Freezes in Italian, Spanish & German ([PR #46](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/46), `source/shop_texts.py`)** — Expanded the shopkeeper text buffer in `ov003` (`0x02180A90`) from `0x1A00` (6.5 KiB) to `0x2000` (8 KiB, using existing spare headroom inside the 162 KiB shop pool) so all Italian, Spanish, and German shop dialogue loads cleanly (up to 7.5 KiB) without freezing on purchase or closing on sale.
- **Hide Item Sparkles Behind Pots, Furniture & Low Walls ([PR #47](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/47), `source/sparkle_depth.py`)** — Refined 9 instructions in the `water/qmark.bin` sparkle loop (`0x02788800–0x02788A00`) so pots/barrels use natural room depth (`0` bias), wardrobes use `0xE00` (`0.875` unit) bias, and side-wall wardrobes place the sparkle cleanly on their top edge. Credit to [@simplysanatori](https://github.com/simplysanatori) for all three PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.24 · Build 156 · New Game Settings, Item Sparkles & Patty’s Fix (PR #40, #41, #43 & #44)

- **New Game Speeds & Difficulty Questions ([PR #41](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/41), `source/new_game.py`, `source/hero_moves.py`, `source/native/new_game156.c`)** — Right after confirming your character’s name in a new game, four touch- and D-pad-friendly pages let you choose **Battle Speed**, **Walking Speed**, **Message Speed**, and **Difficulty** (starting on normal so pressing A matches defaults, with live animated copper-sword swing, running, and message-speed previews; recruiting at Patty’s stays unchanged; code reuses dead Build 79 / pre-141 slots at `0x027B04E4` and `0x027B1AF4` with zero extra RAM).
- **Item Sparkles Switch, Wall Occlusion & Wardrobe Alignment ([PR #44](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/44), `source/item_sparkles.py`, `source/native/modifiers156.c`)** — Added a 5th row (**Item Sparkles**, on by default, saved at `0x74C8`) to the Modifiers **Markers** page across all 5 languages, while updating the sparkle renderer in-place (`0x02788800–0x02788A00`) so sparkles respect room depth (hidden behind walls and the `X Menu` button) and align cleanly onto side/floor wardrobes.
- **Keep Second Vocations at Patty’s ([PR #40](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/40), `source/patty.py`)** — Widened the 16-bit copy at `0x02086900` to 32 bits in-place so dropping off and calling back party members (including characters 5 and 6) preserves their second vocation.
- **Level-Up Skill Point Title Bar Fix ([PR #43](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/43), `source/skill_title.py`)** — Updated `PAINT149` to check the active DS graphics engine (`0x04000304`), filling the two squares behind `L`/`R` with the solid window colour after a battle level-up while keeping the field `Misc.` menu see-through. Credit to [@simplysanatori](https://github.com/simplysanatori) for all four PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.23 · Build 155 · Quest Speech Bubbles, Markers Switches & Full 6-Member AI (PR #36, #38 & #39)

- **Quest Speech Bubbles & Modifiers `Markers` Page ([PR #36](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/36), `source/quest_bubbles.py`, `source/quest_markers.py`, `source/native/modifiers155.c`)** — Redrew NPC overhead quest markers and all map quest icons as matching speech bubbles (blue `!` new, purple `?` accepted, green check ready to turn in, blue white-`!` with small `R` repeatable, visible from afar, with quest counts on the world map while keeping recipe scrolls and loot sparkles intact), and added a 4th **Markers** page to Modifiers (`World Map`, `Local Maps`, `People`, `Repeatable`, all on by default, localized in all 5 languages, persisted in `DQ9W6SV1` bytes `0x74C4–0x74C7`).
- **Enemies Target All Six Party Members ([PR #38](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/38), `source/enemy_targets.py`)** — Expanded the party target list from 4 to 6 across 78 enemy AI rules in `ov024` (`0x021EDB00–0x021F66C0`, zero extra RAM, identical behaviour for parties of 1–4) so monsters no longer ignore the two healthiest heroes on conditional moves.
- **Allies on Tactics Look After Characters 5 & 6 ([PR #39](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/39), `source/party_tactics.py`)** — Extended ally AI tactics loops and working-block HP/level arrays in `ov024` (`0x021F7424–0x021FDEB0`, with small slot-mapping stubs in `0x023D9030–0x023D90C0`, zero extra RAM) so companions on *Focus on Healing*, *Fight Wisely*, etc. now heal, revive, cure, buff, and protect characters 5 and 6 (and characters 5 & 6 heal themselves and protect allies too). Credit to [@simplysanatori](https://github.com/simplysanatori) for all three PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.22 · Build 154 · North American (YDQE) Support & Centred Battle Ailment Icons (PR #25 & #35)

- **North American (`YDQE`, rev 0) Support ([PR #35](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/35), `source/build.py`)** — Every published `.xdelta` patch and the offline setup assistant now accept **both European (`YDQP`, rev 0) and North American (`YDQE`, rev 0)** clean ROMs across all five languages (and load North American saves directly), by masking the four EU/US-specific header/code/overlay-FAT/banner ranges during encoding and proving decoding against independent noise.
- **Centred Battle Status Ailment Icons ([PR #25](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/25), `source/ailment154.py`)** — Updated the 136-byte battle-card ailment hook in all 12 `water/btl1..6_{fr,en}.bin` bundles in-place (zero extra RAM) so poison, sleep, paralysis, confusion, and other status icons appear centred under the character’s name and temporarily hide the level until cured, matching the original game. Credit to [@simplysanatori](https://github.com/simplysanatori) for both PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.21 · Build 153 · Full Party Wipe Revival Fix (Issue #37)

- **Full Party Wipe Automatic Revival (`ARM9 @ 0x02010614`, `source/wipe153.py`)** — Fixed [Issue #37](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/37) across all five European languages: when the whole party falls and returns to church, members 5 and 6 (IDs `233` and `234`) now automatically revive to full HP and MP alongside members 1–4 instead of staying dead.
- **6-Member Battle Wipeout & Defeat Checks (`ov023 @ 0x021ED92C`, `ov017 @ 0x021B7B18`)** — Extended the in-battle whole-party-dead check and post-battle defeat counter to iterate over all six party members (with multiplayer 4-member fallback via `0x023D53E8`), preventing false wipeouts when members 1–4 fall while members 5 or 6 survive (52 bytes in-place, zero extra RAM). Thanks to [@rocketzxgamer](https://github.com/rocketzxgamer) for the report! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.20 · Build 152 · Five European languages

Play in **English, French, German, Italian or Spanish**. The language you pick in the setup assistant also sets the game language. To switch later, run setup again with the clean European game and a copy of your in-game save.

Update even if you already play in English or French. Build 152 fixes a black screen after victory with a large quest log. English and French share one new patch. German, Italian and Spanish each have their own. Changing only the emulator language can mix languages.

[Overview](README.md) · [Setup](INSTALL.md#english) · [Vocations and spells](VOCATIONS-EN.md)

[Loot and stealing](LOOT.md) · [Recipes](RECIPES.md) · [DQVC](DQVC.md) · [Reputation](DQVC.md#rep) · [Special guests](DQVC.md#vip)

### v0.11.19 · Build 151 · 32 active quests

- You can now keep **32 quests active at once**, up from 8. Regular and extra quests share those slots. Your current objectives and progress carry over automatically.
- When the log is full, the game declines a 33rd quest. Turn one in to free a slot.
- [The quest log](source/journal151.py) keeps the 64 KiB save size and checks the additional records on load. Keep a backup from before the update. Older builds can only read the first eight active quests, so use that backup if you go back.

### v0.11.18 · Build 150 · Rotating Battle Effect Icons, Rebuilt SELECT Page with Icons & Scrolling, Redrawn Spell & Full Item Icons (PR #28, #29, #32 & #34)

- **Rotating Battle Effect Icons (PR #28, `source/native/battle_icons150.c` & `source/native/modifiers150.c`)** — Small battle cards keep their icons fixed when all fit and cleanly cycle buffs, debuffs, then special effects when more are active; adds **Effect Icons** (`Static / 1 sec. / 2 sec. / 3 sec.`, default `2 sec.`) and **Icon Turns** (`Each Card / Together`, default `Each Card`) to the Battle page of Modifiers (relocating Modifiers’ extra stubs into `.rest` at `0x027C0D50` so Build 149’s `looks.py` at `0x027CFD70` stays completely untouched).
- **Rebuilt Battle `SELECT` Page with Icons & Scrolling (PR #29, `source/native/effects151.c`, `source/battle_popup.py` & `source/native/modifiers151.c`)** — Recompiled `SELECT` as Thumb code inside the same `0x027D5000..0x027D8000` block (zero `autoload[7]` growth; +4 KiB battle work buffer via `0x023D5A3C` `0x1D000 -> 0x1E000`), adding battle effect icons beside headings & names on both Party and Enemies tabs, a Magical Mending column (moving Charm below), Spell/Breath Res., coups de grâce in gold first, smooth tear-free horizontal scrolling for full effect names, and **Effect Scrolling** (`Off / Slow / Normal / Fast`, default `Normal`) on the Battle page of Modifiers.
- **Thirteen Redrawn Spell List Icons (PR #32, `source/spell_icons.py`)** — Hand-redrawn 10×10 spell icons in `water/qmark.bin` for Sizz, Whack, Squelch, Tingle, Cock-a-doodle-doo, Zing, Kerplunk, Blunt, Fuddle, Snooze, Fizzle, Dazzle, and Divine Intervention (with higher tiers & French equivalents), preserving the mod’s original icons for all other spells.
- **Complete 232 Redrawn Item List Icons (PR #34, `source/item_icons.py`)** — Hand-redrawn 10×10 pixel-art icons for the remaining 220 items in `water/qmark.bin` (completing all 232 item icons alongside Build 149’s first 12), zero extra RAM. Credit to [@simplysanatori](https://github.com/simplysanatori) for all four PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.17 · Build 149 · Battle Effect Icons, Small Vocation Icons & Skill Page Polish, Plain Descriptions, Item Icons & 15 Hair/Skin Options (PR #26, #27, #30, #31 & #33)

- **Unique Battle Effect Icons (PR #26, `source/battle_icons.py` & `source/native/battle_icons149.c`)** — Replaced the old shared battle icons and superseded popup code/tiles in-place inside `water/btl1..6_{fr,en}.bin` (zero extra RAM) with position-independent Thumb drawing and unique hand-drawn 8×8 icons for every stat buff/debuff, Tension level, Fource, and special effect.
- **Redrawn Small Vocation Icons & Skill Point Page Polish (PR #27, `source/native/bars110.c` & `source/mod.py`)** — Redrew all 12 small 9×9 vocation icons in `water/qmark.bin` and recompiled `bars110.c` (`-DBUILD=149`, Thumb) so both the Experience Earned window and skill point page match the coloured field icons; centred `(Max N)` / `(Max. N)` above allocated points and replaced `L/R` with the game’s blue L and R buttons flanking the vocation title (including a field Main/Sub palette 14 & transparent-background fix in `TILES149`/`PAINT149`/`COLOURS149`).
- **Plain-Word Centred Spell & Ability Descriptions (PR #30, `source/descriptions.py`)** — Rewrote blue formula lines in `data/prm/actexp.gp2` (EN & FR) into plain words centred on line 4 and fixed formula notes for Propeller Blade, Crosscutter Throw, Miracle Moon, and Have a Ball.
- **Twelve Redrawn Item List Icons (PR #31, `source/item_icons.py`)** — Hand-redrawn 10×10 pixel-art icons in `water/qmark.bin` for Medicinal herb, Strong/Special medicine, Antidotal herb, Moonwort bulb, Yggdrasil leaf/dew, Magic/Holy water, Chimaera wing, Mini medal, and Seed of life.
- **15 Hair Colours & 15 Skin Tones (PR #33, `source/looks.py`)** — Added 5 new hair colours (black, white, light brown, ginger, light blonde) via runtime grey-palette recolouring and 7 new skin tones (1 lighter, 6 darker) via expanded colour tables and backward-compatible bit 7 in Character Creator, Patty’s recruit, and Makeover (`ARM9`, `ov009`, `ov015`, `ov023`, free `autoload[7]` gaps, `bg_cm_hc/sc.gp2`, `str_cm.gp2`). Credit to [@simplysanatori](https://github.com/simplysanatori) for all five PRs! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.16 · Build 148 · Full-Width 5-Member Name Bar, Original HP/MP Bars, 10 Party Checks & SELECT Polish (PR #22, #23 & #24)

- **Full-Width 5-Member Name Bar & Original HP/MP Bars (PR #22, `source/name_bar.py` & `source/native/name_bar148.c`)** — Unified all four non-battle name bars (`FIELD` in `ov002`, `RAISED` in `water/qmark.bin`, and the walking bars in `ov003` and `water/walk6.bin`) through shared Thumb code inside `RAISED` (zero extra memory). Five-member name cards now fill the full 256 px screen width (51/52 px each) and five/six-member HP and MP bars use the original game’s exact blue and orange palettes.
- **Ten More 6-Member Parity Fixes (PR #23, `source/party_checks.py`)** — Fixed poison/marsh/damage-floor step damage across all six members (including fixing 2–3× excess marsh damage on chars 5 & 6); fixed camp-menu heal/revive name colour and healer MP refresh (`ov002`); extended held/worn item counts, Krak Pot ingredient consumption, quest equipped-item removal, found/quest item distribution, shop & DQVC buy limits (`ov004`), and pre-emptive strike Deftness (`ov017`) to all six members; extended Alltrades Abbey Revocation level-99 checks and fixed an out-of-bounds vocation-menu write (`ov003`); and updated Zoom/Evac/chimaera wing light animations (`ov017`) so all five or six members vanish cleanly.
- **Battle `SELECT` Zero-Flash Updates & 5-Member Equipment List (PR #24, `source/native/effects148.c` & `source/battle_cards.py`)** — Switched `SELECT` redraws to direct tile diffing (`change()`) so battle menu tiles no longer flash for 1 frame; hooked `ov000 @ 0x02176458` (`new_orders()`) to restore card tiles and close `SELECT` before the next turn’s command menu writes VRAM; and centred the 5-member battle `Misc. → Equipment` list (`water/btl5_{fr,en}.bin`) so all five names fit cleanly inside the window. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #22, #23 & #24! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.15 · Build 147 · Optional Modifiers Menu in Misc. (PR #21)

- **Modifiers Menu in `Misc.` (PR #21 / Issue #20, `source/native/modifiers147.c` & `source/modifiers.py`)** — Adds an optional Modifiers page under Transmog in `Misc.`, rendered in the game’s own windows and font in English and French, with every row defaulting to Normal:
  - **Rewards**: EXP (`None`–`3x`), Gold (`None`–`3x`), Item Drops % (`None`–`Always`), Item Drops # (`None`, `1x`–`8x`).
  - **Speed**: Battle Speed (`1x`–`3x`, stepping battle phase 8 natively with zero clock/buff-sync/`SELECT` drift and instant button bailout), Walking Speed (`1x`–`3x`, player-controlled party outside cutscenes), Message Speed (`Normal` = Water’s Edition speed, `Fast`, `Instant`).
  - **Battle**: Difficulty (`Auto` = Build 129 scaling, `Original`, `Hard` = 6-member scaling), Encounters (`Normal`, `No Chase`, `Off` preserving story monsters).
- **Backward-Compatible Save & Clean Memory Footprint** — Persists all 9 choices XOR-encoded (`0 = Normal`) inside unused `DQ9W6SV1` tail bytes `0x74B8–0x74C0` (covered by the bank CRC-32, disjoint from Transmog at `0x74E4`), hides the entry and forces Normal in multiplayer, and fits entirely in existing free gaps (`autoload[7]` stays at `0x027D8000`) plus `ov002` below `ov007`. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #21! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.14 · Build 146 · Battle Menu SELECT Effects Page (PR #19)

- **Integrated Battle Menu `SELECT` Page (PR #19, `source/native/effects146.c` & `source/battle_popup.py`)** — Replaces the legacy battle `SELECT` popup with a native page rendered in the game’s own font. Party battle cards stay on screen (names, vocations, and levels remain via WIN0 clipping) while the right side displays the five main stats (`Atk.`, `Def.`, `Agi.`, `Chm.`, `Mgt.`), `Tension`, and every active effect with remaining turns in small digits, cycling cleanly if effects overflow.
- **Enemy Cards & Two-Page Support** — Switching tabs shows matching enemy cards on the battle’s wood background with official battle names (such as “Slime A”, wrapped onto two lines if long) and adds a second page (`Foes 2`) when more than six enemies are present.
- **Single-Press Mid-Round Access & Auto-Close** — `SELECT` also opens with a single press while a round plays out (with a compact header strip), reads live Build 142 non-spoiler buff data, and automatically closes when orders resume; selective VRAM tile restoration preserves any menu tiles written while open. Compiled at `0x027D5000–0x027D8000` (keeping `autoload[7] <= 0x027D8000`) with temporary tile buffers freed at battle end. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #19! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.13 · Build 145 · Battle Frames, Weapon-Change Fix, Leader-Down Crash & Vocation Icons (PR #17 & #18)

- **Battle Menu After Weapon Changes & `SELECT` Popup (PR #17)** — Copied the battle buff icons and blank tile to `0x0620B4C0–0x0620B800` so opening six windows when removing/swapping a weapon no longer overwrites the party frames, HP/MP labels, buff icons, or `SELECT` popup; delayed `SELECT` while the 7th window (“takes off” message) is open, and replaced transparent outer pixels on the `SELECT` corner tiles (removing magenta dots).
- **Original-Style Party Battle Cards & Bars (PR #17, `source/battle_cards.py`)** — Redrew all 12 `water/btl*.bin` bundles (EN & FR) with one white border and full character-colour rings: `40/72 px` (original size) for 1–4 members, `32/63 px` for 5, and `28/51 px` for 6. Restored the light top row on small 5/6-member HP/MP bars using clean cropped digit copies at `0x0660C500`, adjusted vocation icon spacing (`0x027B3560`), and restored level-label positioning for 1 vs 2 vocations.
- **Original-Style Coloured Vocation Icons (PR #18)** — Restored original shading and centring for all 12 coloured vocation icons across field (`0x027B3900`), battle bundles, and Adventure Log, re-colouring Armamentalist, Paladin, Sage, Luminary, and Ranger directly from vanilla `windata3.bncg`.
- **Leader-Down Crash, 6-Member Gaps & 64-bit ARM JIT Fix (PR #17)** — Fixed the post-victory crash when the leader is down and character 5 or 6 is next (`ARM9 @ 0x02010848`); added `FIELD145` (`140 B` at `0x027CCE00`) extending walking HP/MP recovery (12 timers), four event party checks, and Divination EXP to all six members; fixed three `ov023` end-of-battle / treasure-chest loops; and replaced all keystone `0xE320F000` NOPs with ARMv5 `mov r0, r0` (`0xE1A00000`), fixing battle crashes on melonDS’s 64-bit ARM JIT (Android). Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #17 & PR #18! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.12 · Build 144 · Five Battle Checks Fix for Characters 5 & 6 (PR #16)

- **Five Battle Parity Checks (`ov000`, `ov024`, `ov025`, 140 bytes in-place, PR #16)** — Extended five remaining `0–3` actor-ID checks to include characters 5 and 6 (`233` and `234`):
  - **Enemy Aggro Gate (`ov024 @ 0x021ED110`)**: allows characters 5 & 6’s actions to trigger enemy anger/aggro (opening the upstream gate before `0x021EB08C`).
  - **Quest Kill Records (`ov000 @ 0x021558FC`)**: records weapon type and worn equipment on kills by characters 5 & 6 so weapon and “nothing equipped” quests count them.
  - **AI Tactics Elemental Weaknesses (`ov024 @ 0x021FACB8`)**: AI tactics weigh enemy elemental weaknesses when choosing spells for characters 5 & 6.
  - **AI Tactics Real MP Cost (`ov024 @ 0x021F88A4`)**: AI tactics check real MP cost (free casting & `-25%` MP reduction passive) instead of raw base cost.
  - **Ally Blue Action Arrow (`ov025 @ 0x021DF87C`)**: renders characters 5 & 6’s target action arrow in ally blue instead of enemy red.
  Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #16! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.11 · Build 143 · Battle Items Fix for Characters 5 & 6 (PR #15)

- **Battle Consumables & Prayer Ring Break (`ARM9 @ 0x020DDB70`, PR #15)** — Patched `0x020DDB48` (36 bytes in-place) to accept actor IDs `233` and `234` (characters 5 & 6) alongside `0–3`, ensuring single-use consumables leave characters 5 & 6’s pockets after battle actions and equipped **Prayer rings** roll their normal `25%` break chance while key and non-consumable items (such as **Sage’s stone**) remain intact.
- **Equipped Usable Gear in Battle Items Menu (`ov000 @ 0x02171C14`, PR #15)** — Patched `0x02171C04` (36 bytes in-place) to read the actor ID as an unsigned byte (`and r4, r0, #255`, fixing `233 → -23`) and accept `233` and `234` alongside `0–3`, so equipped usable gear (such as **Prayer ring**) now appears in characters 5 & 6’s battle **Items** list. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #15! Verified on DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.10 · Build 142 · Battle Buff HUD Sync, 6-Ally Combat Parity & Name Bar Fix

- **Battle Buff HUD Timing Sync (Build 142)** — Extended `autoload[7]` by `+32 KiB` (`0x027B0000..0x027D5000`, keeping `44 KiB` free reserve) and compiled `native/battle142.c` (`0x027CD000..0x027CF1E0`, BSS `0x027D0000..0x027D4D58`) with 4 in-place relocated `BL` redirects inside all 12 `water/btl{1..6}_{fr,en}.bin` bundles. Mirrors pre-round actor status into `disp_snap[16][0x80]`, records sparse diffs per `ResultNode` (`ov000@0x0215CCBC`) and per action end (`ov000@0x02157E10`), and commits each visual update at `ov025` impact (`0x021DAD9C`) and action advance (`0x021DEF38`) — eliminating premature buff/debuff/Tension/Fource spoilers in both the BG3 micro-icons and the `SELECT` Buff Inspector.
- **Comprehensive 6-Ally Battle Parity Fixes (Build 142)** — Patched `101` remaining `cmp #3` sites plus `12` dedicated hooks across `ov000`, `ov024`, and `ov025` (all `+0 B` overlay growth): Forbearance/Whipping Boy cover, Co-op Coups de Grâce (`>= 4` living allies & Ally 5/6 initiator), Coup de Grâce procs & active-ready count, Back Atcha/Deflect/Mist Me/Passive Counter OOB fix, Charm expiry guard, MP ≥ 255 / MP-cost reduction / Gold / consumable fixes, weapon/equipment/scroll passives (Falcon Blade, Miracle Sword, Shield Scroll, Wand MP absorb, Spiked Armour, AoE falloff, first-strike, gold-on-hit, rider accuracy), Electro Light full-party level sum, multi-hit death redirects, urgency-prioritised zero-overflow Tactics/Guest AI wrapper, and `ov025` SFX/motions/plural grammar.
- **Name Bar Redraw Fix (Build 142, PR #14)** — Installed `bar142` (`0x027CCD00` + branch at `0x02020AB0`) so returning from Whole Party, item inspection, Equipment, Attributes, Battle Records, or Transmog cleanly redraws all 2–6 top-screen name cards without scrambling. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #14! Verified on both DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.9 · Builds 139–141 · Makeover, Wardrobe Transmog, Whole Party dual vocations & Armamentalist fix

- **Whole Party dual vocations — Layout 3 (Build 141, PR #13)** — Compiled `native/overview141.c` into `ov002` (`0x021763C0..0x021773C0`, zero BSS, exact overlay size preserved) so each column displays both primary and secondary vocations, their levels, and revocation marks separated by a bar in the character’s colour (English and French), with dynamic 8/6/5-tile column widths. Credit to [@simplysanatori](https://github.com/simplysanatori) for #11 and PR #13!
- **Armamentalist passive on 0-damage hits (Build 141, #12)** — Compiled `native/arm141.c` into `autoload[7]` (`0x027C0A80..0x027C0F80`, zero BSS) wrapping `impact()` at `0x027C8264` so landed physical hits that roll `0` base damage against high Defence still receive the Armamentalist’s `+20%` Magical Might bonus, while misses, dodges, blocks, parries, invulnerability, failed Thunder Thrust / Hatchet Man rolls, Metal enemies, and elemental immunities remain `0`. Credit to [@simplysanatori](https://github.com/simplysanatori) for reporting #12!
- **Global Wardrobe-Based Transmog (Build 140)** — Compiled `native/transmog140.c` across `autoload[7]` and `ov005`, hooking `ov002` (**Misc. → Transmog**), `ov005` (**START** toggle + rotatable 3D try-on grid + Hide Helmet / Clear Slot / Clear All), `ov017`, `ov023`, and `ov025` for global 3D rendering across Field, Inn, Cutscenes, Battle, and Menus, persisted in a backward-compatible `DQ9WTMG1` save trailer at `+0x74E4`.
- **Makeover at Patty’s Inn (Build 139)** — Compiled `native/makeover139.c` across `autoload[7]` and `ov009`, adding a bilingual **Makeover** / **Relooking** menu option in `data/bin/menu/bm_lui.gp2` for all 1–6 active party members with full 3D Character Creator editing and safe auto-unequip of gender-incompatible gear. Verified on both DeSmuME and melonDS 1.1 (8 MiB, JIT off). [Setup guide](INSTALL.md#english)

### v0.11.8 · Build 138 · Zapple damage fix, 5/6-party menu colours, Divination & layout

- **Zapple / Superéclair damage fix (#10)** — Reassigned Zapple (`aid = 947`) from `did = 133` to free `did = 142` across all five `actdt_b_*.nat` tables and relocated its record (`95–340 ± 12`, `MMig 110–999`) to the end of `actdamage_b.nat` (exact file size preserved, strictly sorted). Previously, `0x02079EF0` searched `actdamage_a.nat` first and matched Yggdrasil dew (`did = 133`, fixed `999–999`), causing every Zapple cast to deal ~999 base damage. Verified all other custom spells (`946`, `948–955`) have zero collisions with `actdamage_a.nat`. Credit to [@yungcesco](https://github.com/yungcesco) for reporting Issue #10.
- **5/6-party menu colours & Priest Divination (PR #9)** — Integrated `edits138` (`COLORS138` at `0x027CCC00`, 172 B): per-row HP warning colours in the name bar, unsigned `233`/`234` frame colours in Equipment and Attributes, `ACTOR_RGB` borders in Whole Party (`ov002`) and Skill Points (`ov013`, exact compressed size preserved), and Priest Divination (`ov003`) reading the 6-member church list.
- **5/6-party window & text fit (PR #9)** — Integrated `windows138` (`ICON138` at `0x027CCCB0`, `LAYOUT138` at `0x02175530`): taller church Status box, dynamic 6-tile/5-tile Whole Party columns with clean 6-column close, hide-before-draw and wrapped long English vocations, plus 5/6-member name bar icon alignment, English level first-digit fix, white underline and second-vocation digit spacing. Verified on both DeSmuME and melonDS 1.1 (8 MiB, JIT off). Huge credit to [@simplysanatori](https://github.com/simplysanatori) for PR #9! [Setup guide](INSTALL.md#english)

### v0.11.7 · Builds 133–137 · Character 5/6 equip appearances, Craft-from-Equipped & buff speedup

- **Equipment appearances for characters 5 & 6 (Build 137, #8)** — Extended both Equipment-menu exit loops (`ov017 @ 0x021A1738` calling `0x0218F5A4` and `ARM9 @ 0x020732CC` calling `0x02073250`) via two 16-byte `CODE2` steppers (`0x027CC960` / `0x027CC970`) so physical actors `233` and `234` immediately refresh their 3D equipment models and hair/skin/eye palettes upon closing the Equip screen. Verified across simultaneous 6-party edits, solo parties, real keypad inputs, and 0-byte leaks on both DeSmuME and melonDS 1.1. Credit to [@Gamerdude535](https://github.com/Gamerdude535) for Issue #8.
- **Alchemy Craft-from-Equipped & UI polish (Builds 133, 134, 136)** — Rebuilt `ov006` (`native/alchemy136.c`) to allow crafting by recipe using non-cursed equipment worn by any of the 6 active party members, with a bilingual Yes/No confirmation prompt and automatic re-equip when the result fits the unequipped member. Cleaned up Window 9 rows (vanilla alignment, green `■` for Bag + 6-party stock) and Window 13 top banner (blue `E:N`, green `Stock:M`, gold `Unique` strictly for alchemy-exclusive recipes computed from all ROM sources).
- **6-party battle buff / debuff / expiration speedup (Build 134)** — Extended `ov025` (`native/battle_buff_speed134.c`) to speed up multi-target party buffs, debuffs, and buff expirations ~3×–4× while keeping DQ9’s sequential task scheduler and all attacks, damage spells, heals, revives, Flee, and story scripts 100% vanilla.
- **Sizz / Crame 1-group camera framing (Build 135)** — Inserted the three vanilla 1-group target-isolation opcodes into `data/skill/actspl.nsarc/sp954.bact` so Sizz frames only the targeted enemy group on its damage cut-in camera. [Setup guide](INSTALL.md#english)

### v0.11.6 · Builds 131–132 · New-game Aquila fix, extended-heap scene pools & Alchemy badges

- **New-game Aquila tutorial softlock (Build 132, urgent hotfix for v0.11.5)** — Updated `GET_PARTY_LIST` (`0x023D53E8` → `0x027CC900`) to fall back to the native party list whenever `native_count > SIDE_count`, so scripted temporary allies such as Aquila (actor 1) receive their AI ready flag in the opening battle. Verified from character creation through the Observatory in both English and French.
- **Extended-heap scene pools (Build 132, #7)** — Redirected all six `ov017` scene-mode pool allocators (`0x021A065C`, `0x021A0820`, `0x021A09F4`, `0x021A0C38`, `0x021A0DFC`, `0x021A0FD0`, 492 KiB each) from the root heap to `MODEL_ALLOC` (`0x023DC2C0`) in the 3,068 KiB extended 8 MiB heap, with automatic 4 MiB fallback. Verified across all six scene modes (`0..5`), Oubliette B4 (root-heap headroom raised from 3.5 KiB to 623 KiB), and 0-byte leaks on both DeSmuME and melonDS 1.1. Credit to [@brschlegel](https://github.com/brschlegel) for Issue #7.
- **Alchemy indicators & 6-party consistency (Build 131)** — Extended `ov006` with `native/alchemy131.c` to display crafted (`★`), equipped (gold `E`), and pocket-held (sky-blue `■`) badges across all six allies, a bilingual Window 13 status bar (`★Made`/`New`, `E:N Held:N Bag:N`), and full six-party equipped/pocket ingredient counting and consumption. [Setup guide](INSTALL.md#english)

### v0.11.5 · Build 130 · Battle, tactics and texture fixes

- **Story guest battle freeze (#3, PR #5)** — Guarded the NULL monster-table lookup in block and evasion rolls when an enemy physically hits a story guest (actor 206), fixing the melonDS 1.1 ARM9 MPU freeze. Credit to [@simplysanatori](https://github.com/simplysanatori) for PR #5.
- **Bounce / Reverse Cycle AoE softlock (#4)** — Relocated the Bounce and Cover reflection queues and actor arrays to 16-entry buffers in resident RAM (removing the collision with `saved_task`), added bounds guards, and fixed 12 remaining four-ally checks in `ov024` and `ov025`.
- **5th and 6th party members on Tactics (#6)** — Fixed nine legacy four-member battle order and Tactics loops in `ov000` so slots 5 and 6 execute cleanly on any tactic and reset cleanly on cancel.
- **Field Tactics cursors & reordered textures (#6)** — Fixed Field Tactics cursor positioning for cells 18–20 (rows 5–6 Colour and Confirm, EN and FR) and fixed `ov017` VRAM descriptors so allies 233/234 render cleanly when moved into slots 1–3.
- **Dual-emulator verification standard** — Build 130 is verified on both **DeSmuME** and **melonDS 1.1 (8 MiB, JIT off)** across reordered six-member parties, story guest combat, and reflected area spells. [Setup guide](INSTALL.md#english)

### v0.11.4 · Build 129 · Dynamic difficulty

- Enemy stats now depend on how many permanent members enter battle. [Tiers and examples](#enemy-balance)
- The save format stays compatible. Update from your original game and resume from the in-game journal. [Setup guide](INSTALL.md#english)
- Guided checks on DeSmuME and melonDS covered 56 maps and 15 late-game quest locations. The latter used a test save with the ending unlocked artificially. A full post-game playthrough remains unverified.

### v0.11.3 · ZIP support in the setup assistant

- Choose an original European `.nds` or a ZIP containing a single `.nds`. Drop the game ZIP and official emulator ZIP together or select them separately.
- The assistant explains how to recover if it cannot read the archive. It still checks the full game file before applying the patch.
- This installer-only release kept **Build 128**. [Setup guide](INSTALL.md#english)

### Build 128 · Secondary spells and MP costs

- A Sage secondary learns Meteor Shower at level 46 and Meteor at 72. A Mage secondary learns Inferno at 66, and a Priest secondary learns Emerald Gale at 68. Equip the relevant vocation as a secondary to catch up on a previous save. Learned spells carry over.
- Wizard Ward costs 5 MP, Fire Fource 4, Hot Lick and Soothe Sayer 2 each, and Clap Trap 1. Half-Inch and Jack’s Knack remain free. Autograph still costs gold.

### Build 127 · Vocation fixes

- **Secondary magic bonuses** now go to the right stats. A level 99 Mage in the secondary slot contributes 110 Magical Might. Existing saves use the corrected values on load.
- **Jack’s Knack** keeps the precise HP and MP proportions when you change either vocation. Switching back no longer costs points through repeated rounding. This works across saves. Points already lost in older versions stay spent.
- **Checks** covered all 1,188 vocation and level combinations, a six-member battle and level-ups in DeSmuME, and a journal saved in DeSmuME and reloaded in melonDS.

### Dual vocations

**Six characters can now train all twelve vocations together.** Each member can level two jobs at once, use both passives and choose between two coups de grâce. The offline DQVC keeps items unlocked as your reputation grows.

**Updating from an earlier build** · Apply the new patch once to your unmodified European game. Back up your in-game save and load it from the title screen. Old emulator states may restore code from a previous build.

### Compatibility

**melonDS 1.1 Water for Windows x64** is supported with the **8 MiB** profile, software rendering and JIT disabled. A guided run on this profile covered 61 visits across 56 maps and 122 menu cycles. Checks also included DeSmuME. This coverage leaves some story sequences, quest combinations and generated grottoes untested.

### Changes since v0.10.0-beta.4

| Build | Changes |
| --- | --- |
| 185 | When a Fource is for the whole party, the battle shows every ally again, one after another. Since Build 134, only the first one was in the picture. |
| 184 | In *Rebal.+* and *Reimagined*, bare hands get 1 more Attack for each level of the current vocation. |
| 184 | In the same two difficulties, each of Crushed Ice’s four hits does 50% of an Attack instead of 30%. |
| 183 | In *Rebal.+* and *Reimagined*, Minstrels, Armamentalists and Luminaries can use two whips. Everyone who can use claws can use two of them, for 75% of the damage with each hand. Claws don’t go together with other weapons any more. If someone has both on, the second one goes back in the bag. |
| 182 | With a boomerang in each hand, the second one flies off as soon as the left arm swings forward, and goes through the enemies from right to left. |
| 181 | In *Rebal.+* and *Reimagined*, moves that use Attack but only hit with the main weapon, like Multislice, Miracle Slash and Fan Dango, also get the second weapon’s share. That’s up to 50% more damage, or up to twice as much with Dually Deadly. In moves with several hits, every second one has the second weapon’s effects. Multislice also has Falcon Slash’s movement now. |
| 180 | Voice of Experience, the Armamentalist’s coup de grâce, also works in the fight now. In *Rebal.+* and *Reimagined*, each Fource of the Armamentalist who used it is for the whole party for the next three turns. The extra EXP stays. A new line in the battle text announces the three turns. |
| 179 | Itemised Kill, the Thief’s coup de grâce, also works in the fight now. In *Rebal.+* and *Reimagined*, the Thief who used it gets past all immunities for the next three turns, bosses included. An enemy that normally resists sleep, confusion, paralysis or stun more than half the time only gets each of them once, for one turn. The item stays certain, and instant death still doesn’t work on bosses. A new line in the battle text announces the three turns. |
| 179 | In *Rebal.+* and *Reimagined*, a Thief’s 15% better chance for ailments and lowered stats now counts for abilities too, like Toxic Dagger. It only worked for spells. |
| 179 | With two weapons, Victimiser and Persecutter hit with both in *Rebal.+* and *Reimagined*, and extra hits from equipment count. |
| 178 | In Rebal.+ and Reimagined, Corvus (in his second battle), Tyrannosaurus Wrecks, Greygnarl, Mortamor, Rhapthorne and Nokturnus no longer hit the wrong character, or even themselves, in a round where they go on to other moves. |
| 177 | In Reimagined, the Priest can also use Divination in battle, for 4 MP. It tells what an enemy will do next turn. |
| 176 | The guests at the inn in Stornway are 3D characters like your party, and your companions stay out of sight in their rooms. Men and women have fitting names and titles, with capitals in English. |
| 175 | In Reimagined, each of the first five story bosses has [a trick that needs an answer](#the-first-five-story-bosses-in-reimagined), and new numbers to go with it. The Master of Nu’un changes between the stances of six vocations, with a message and a colour for each. Nothing changes in the other three difficulties. |
| 174 | In 20 rooms of the inn in Stornway, Attributes, Equip and Transmog no longer freeze the game. |
| 173 | In French, Spanish and Italian, Tactics no longer has white lines all over it with a larger party. |
| 172 | The burst behind the damage glows when a hit does at least 50% more because of the enemy’s family or its weakness to an element, in all four difficulties. |
| 171 | In Rebal.+ and Reimagined, six characters meet more enemies in normal battles: at least two more than four would, and seven at most. Bosses and chest monsters stay the same, and there are no extra metal slimes. |
| 170 | In Rebal.+ and Reimagined, the second ally reached by a Minstrel’s buff or a Priest’s healing is now shown like the first. Using a buff again when it’s already at its highest level starts its turns over. Among allies with the same raised level, the Minstrel’s second buff goes to the one whose buff ends first. |
| 169 | The effect icons no longer stay on the lower screen after a battle. They go away together with the battle cards. |
| 168 | The descriptions of Pressure Pointer and Assassin’s Stab show their 13% chance of an instant kill, like Needle Shot’s does. |
| 167 | With two weapons, the Attack shown in menus and shops also counts the off hand. A shield instead of it shows less Attack and more Defence. In battle, each weapon now uses its own kind’s skill bonus. |
| 166 | Tactics shows the right vocation icon for the fifth and sixth member to join, wherever they stand in line, and the icons are in colour. In shops, the line under Attack and Defence no longer cuts off the first name with five or six characters. |
| 165 | Recruiting a friend at Patty’s or a makeover no longer mixes up the party’s colours. Faces, helmets, shields and weapons could turn black or take on someone else’s colours. |
| 165 | Right as Rain has its own line in battle again. Since v0.11.30 it showed the one for the end of Reheal. |
| 165 | So does the attack where a mad moai, a mega moai or a darkonium slime squishes the party. It showed Fource Break’s line. |
| 165 | Ivor and Aquila take part in scenes again. Ivor looked the wrong way in some of them, like in the mayor’s house, and could stay behind when a scene moved the party. |
| 165 | Ivor and Aquila get their HP back again when the game heals the party. If they fell in battle, scenes can get them back on their feet again. |
| 165 | The quest bubbles over people’s heads bob in time with the game’s own speech bubble. |
| 165 | The scroll at a bookshelf with a new recipe is at the top of the shelf and bobs the same way. Recipe Markers on the Alchemy page in Modifiers turns it off. |
| 165 | The game’s own speech bubble no longer shows behind a quest bubble. |
| 164 | In Attributes, the Spells and Abilities pages say what each one does and how much MP it costs. Up and Down or a tap choose the line, so they don’t zoom there any more. Priests, Mages and Sages have a second page of spells. |
| 164 | All ten added spells (including Zap, Zapple, Kazap, Sizz, Sizzle, Inferno, Meteor, Meteor Shower, Emerald Gale and Kaswooshle) plus German Blunt and Italian Thwack have their exact battle names and icons on the Spells page in Attributes across all five languages. |
| 164 | The clouds aren’t white squares anymore when you fly over the Observatory in the opening, and blue chests aren’t white after it. |
| 164 | Everyone who follows you keeps up when Walking Speed is above 1x, also people from the story like Ivor and the host’s companions when you visit. They could get stuck under the ground. |
| 164 | Level-ups also say which spells the second vocation learns, and its ability in Reimagined. |
| 164 | Thin Air’s damage comes after the wind now. |
| 164 | Up to six consoles can play together with room for six characters in all. The host’s difficulty and Modifiers count for everyone (locked while connected, restored after the visit), second vocations and all mod features work together, door/battle freezes and desyncs are fixed, and all consoles must run the same build. |
| 163 | Fixed the v0.11.30 battle softlock when Slimes merge into a Slime Stack or King Slime and during monster splits/transformations (`ov025 @ 0x021E771C`, Issue #70) by restoring vanilla `ov025` `0x021E75A4–0x021E778C` and relocating `dual_others.py`’s 488-byte left-hand helper to `0x021F00D8–0x021F02C0` (zero extra RAM, all five languages). |
| 162 | Difficulty in Modifiers has four choices: Original, Rebal. (Rebalanced), Rebal.+ (Rebalanced+) and Reimag. (Reimagined). Older saves are on Rebal.+, also if they had Original, or on Reimag. if they had Hard. You can switch any time. [What each one does](#four-difficulties) |
| 162 | Rebal. is the DQ9 Balance Update Patch (2.2) by Einlanzer0, with a few of its errors corrected, like Paladins learning Buff at level 50. It’s for up to four members with one vocation each. |
| 162 | Rebal.+ starts from that patch too and has Water’s weapons, skill points, EXP, drops, passives and ten new spells on top, for six members with two vocations. Natural stats, most MP costs, some skills and the levels of most spells are the patch’s. Minstrels and Luminaries have more Strength than there. Treasure Eye Land comes at 42 points in Acquisitiveness instead of Nose for Treasure. |
| 162 | Characters have less max. MP than in v0.11.29 in all four difficulties. It’s the base game’s in Original and the patch’s in the others. |
| 162 | Bosses in Rebal.+ have improved stats with four or more members (but not Attack), extra turns and improved AI. The first five have [numbers of their own](#story-bosses-in-rebal-and-reimagined) and can hit harder. Allies on tactics have improved AI too. |
| 162 | Reimag. is Rebal.+ with stronger bosses. Most have 15 to 25% more Attack and Defence, also against one to three members. Six story bosses have other moves and a second half: Garth Goyle, the Dreadmaster, Goreham-Hogg, King Godwyn, Barbarus and Corvus. The first five only have other numbers so far. |
| 162 | Some [passives](VOCATIONS-EN.md#passives) are different: Warriors take hits for allies in danger, Gladiators deal and take 10% more damage, and a Minstrel’s buffs reach a second ally. |
| 162 | In Reimagined, each vocation learns a new ability at a certain level. [All twelve](VOCATIONS-EN.md#twelve-new-abilities-in-reimagined) |
| 162 | Dual wielding in Rebal.+ and Reimagined: a second weapon goes in the shield’s place and hits too, for about half the damage. Thieves learn Dually Deadly at 100 points in Acquisitiveness, which makes that full damage while Thief is one of their two vocations. A save with a second weapon equipped doesn’t load in older versions, so take it off before going back. |
| 162 | Two shields in Rebal.+ and Reimagined: a Paladin can hold a second one instead of a weapon. |
| 162 | On the Equip and Attributes screens, the first icon shows the kind of weapon someone holds, like a knife, a fan or a bow, instead of always a sword. The shield icon does the same while a second weapon is there. The 11 icons are all new. |
| 162 | When the difficulty changes, everything someone can’t use any more goes in the bag. |
| 162 | The settings of a new game have the new Difficulty choices, and the character shows two swords for Rebal.+ and Reimagined. |
| 162 | The first page of those settings, Battle Speed, says what your choice does as soon as it opens, not only after a change. |
| 162 | Modifiers has an Alchemy page. Ingredients is how many items a twinkly spot gives: 1x, 2x, 4x or 8x. The bag still holds up to 99 of each. |
| 162 | All Recipes on the same page lets the Krak Pot use every recipe, even ones you don’t know. With Off you only have your own again, and the ones you made. |
| 162 | On the Vocations page in Modifiers, Reimagined starts with **All Vocations** and **Second Vocation** both on Story. The later vocations are then only available once their quest is completed, and Jack’s Knack and a second vocation unlock at Alltrades Abbey. Vocations that are already in use stay available. |
| 162 | Modifiers has a Carry Over page for Rebal.+ and Reimagined: Abilities, Stats, Passives and Spells can each be Permanent or Equipped. [What that changes](VOCATIONS-EN.md#what-stays-after-a-change-of-vocation) |
| 162 | In Attributes, spells, abilities and traits that don’t count are grey. |
| 162 | In Rebal., Rebal.+ and Reimagined, the names of traits have the right numbers, like Natural Magical Mending +60 instead of +100. The Luminary’s trait at 32 points raises max. MP there, not max. HP. |
| 162 | Four switchable difficulties (*Original*, *Rebalanced*, *Rebalanced+*, *Reimagined*), dual wielding & two shields for Paladins with mirrored left-hand animations, twelve new vocation abilities in *Reimagined* across all five languages, Modifiers **Alchemy** & **Carry Over** pages, updated New Game settings, and boss AI/phase overhaul (PR #50). |
| 161 | Redrawn 10×10 icons for all 778 weapons, armour, accessories, weapon types & mini medal + normal shops’ sell-list fix (PR #58), new Vocations page in Modifiers (`Always`/`Story`, PR #60), Traits `+` spacing & critical `%` (PR #57), dot-free battle blue lines (PR #59), and upgraded Adventure Log icons & second vocations (PR #61). |
| 160 | Progressive Sellma shop discount from 5% (ranks 3–4) up to 25% cap (ranks 11–12, PR #52), vocation-coloured small ability icons (PR #53), Attributes vocation tree icons & Traits margins (PR #54), safe church saves while visiting a friend (PR #55), and characters 5 & 6 shown in Sellma’s shop in parties of four or fewer (PR #56). |
| 159 | The twelve ranks have new medals in the Reputation box, bigger (24×20) and with their own colours (PR #51). |
| 158 | Fixed the freeze when the list in Sellma’s shop opens. L and R change the category there, and LEFT and RIGHT turn the page. The 10% discount is next to the total under “How many?”. Item pictures are back with four party members, and the categories are in German, Italian and Spanish too. Your reputation score no longer depends on where you are, the bar fits the numbers, and it says “Rank” everywhere. The Reputation box is complete in Italian and Spanish. In German, 72 more items have their picture (PR #49). |
| 157 | Fixed freeze in 6-hero vs 7-enemy battles (PR #45), expanded shop text buffer to 8 KiB fixing IT/ES/DE shop buy/sell freezes (PR #46), and refined item sparkle depth behind pots, furniture & low walls (PR #47). |
| 156 | New Game speed & difficulty pages with live previews (PR #41), Item Sparkles toggle + wall occlusion & wardrobe alignment (PR #44), second vocations kept at Patty’s (PR #40), and level-up L/R skill title bar fill (PR #43). |
| 155 | Quest speech bubbles on NPCs & maps + Modifiers Markers page (PR #36), enemies choosing across all 6 heroes (PR #38), and allies on Tactics caring for characters 5 & 6 (PR #39). |
| 154 | North American (`YDQE`) ROM support in patches and setup assistant (PR #35) and centred battle ailment icons hiding level until cured (PR #25). |
| 153 | Full party wipe church revival and battle defeat checks fixed for members 5 and 6 across all five languages (Issue #37). |
| 152 | Five languages and a fix for post-battle freezes with more than eight quests. |
| 151 | Up to 32 simultaneous quests with automatic support for existing saves. |
| 150 | Integrated PR #28, PR #29, PR #32 & PR #34 (`@simplysanatori`): rotating small-card battle effect icons when they don’t all fit (`source/native/battle_icons150.c`), rebuilt Thumb `SELECT` page with effect icons, Magical Mending column, full scrolling names & Enemies tab (`source/native/effects151.c`, `source/battle_popup.py`), three new Modifiers Battle rows (`Effect Icons`, `Icon Turns`, `Effect Scrolling` in `source/modifiers.py`, `source/native/modifiers150.c`, `source/native/modifiers151.c`), 13 redrawn spell icon families (`source/spell_icons.py`), and remaining 220 redrawn 10×10 item list icons completing all 232 (`source/item_icons.py`). |
| 149 | Integrated PR #26, PR #27, PR #30, PR #31 & PR #33 (`@simplysanatori`): unique 8×8 battle effect icons on cards (`source/battle_icons.py`, `source/native/battle_icons149.c`), redrawn 9×9 small vocation icons on Experience Earned & skill point page with `(Max N)` and blue L/R buttons + field palette 14 fix (`source/native/bars110.c`, `source/mod.py`), plain-word centred line-4 EN/FR spell/ability descriptions & 4 formula fixes (`source/descriptions.py`), 12 redrawn 10×10 common item icons (`source/item_icons.py`), and 15 hair colours & 15 skin tones in Character Creator & Makeover (`source/looks.py`). |
| 148 | Integrated PR #22, PR #23 & PR #24 (`@simplysanatori`): full-width 5-member field/menu/raised name bar & original blue/orange HP/MP bars (`source/name_bar.py`, `source/native/name_bar148.c`), 10 more 6-member parity fixes across floors/camp heal/Krak Pot/shops/DQVC/quests/pre-emptive/Abbey/Zoom & Evac (`source/party_checks.py`), zero-flash `SELECT` updates & clean round-end close (`source/native/effects148.c`), and 5-member battle Equipment list height (`source/battle_cards.py`). |
| 147 | Integrated PR #21 (`@simplysanatori`): added optional, defaults-to-Normal Modifiers menu under Transmog in `Misc.` (`source/native/modifiers147.c`, `source/modifiers.py`) for Rewards (EXP/Gold/Drops %/#), Speed (Battle 1x–3x, Walking, Messages), and Battle (Difficulty Auto/Original/Hard, Encounters), persisted in `DQ9W6SV1` `0x74B8–0x74C0`, hidden/normal in multiplayer, zero `autoload[7]` growth. |
| 146 | Integrated PR #19 (`@simplysanatori`): turned the battle `SELECT` page into part of the battle menu in the game’s own font (`source/native/effects146.c`, `source/battle_popup.py`), keeping party cards in place with stats, Tension & small-digit turns, adding enemy cards on wood background (and `Foes 2` over six), and adding single-press mid-round open with auto-close when orders resume. |
| 145 | Integrated PR #17 & PR #18 (`@simplysanatori`): fixed battle menu & `SELECT` after weapon changes, redrew party battle frames (`source/battle_cards.py`, original 40/72 px up to 4) & all 12 coloured vocation icons, fixed post-victory leader-down crash (`0x02010848`), extended walking recovery/events/Divination/chest messages to 6 members (`FIELD145`), and replaced `0xE320F000` NOPs with `mov r0, r0` for 64-bit ARM JIT. |
| 144 | Integrated PR #16 (`@simplysanatori`): fixed five battle checks for characters 5 & 6 — enemy aggro (`ov024 @ 0x021ED110`), quest weapon/gear kill records (`ov000 @ 0x021558FC`), AI Tactics elemental weaknesses (`ov024 @ 0x021FACB8`) & real MP costs (`ov024 @ 0x021F88A4`), and ally-blue action arrow (`ov025 @ 0x021DF87C`). |
| 143 | Integrated PR #15 (`@simplysanatori`): fixed battle consumable removal, Prayer ring break checks (`ARM9 @ 0x020DDB70`), and equipped usable gear in the battle Items menu (`ov000 @ 0x02171C14`) for characters 5 & 6. |
| 142 | Synchronised Battle Buff HUD with real `ov025` impact/action timing (zero premature spoilers), fixed all remaining 4→6 ally combat parity gaps across `ov000`/`ov024`/`ov025` (Forbearance, Co-op/regular CdG, Back Atcha OOB, MP ≥ 255, weapon/scroll passives, Tactics AI), and integrated PR #14 (top-screen name bar redraw fix). |
| 141 | Fixed Armamentalist’s `+20%` Magical Might passive being dropped on landed 0-damage hits (#12) and integrated PR #13 (Whole Party Layout 3 showing both vocations, levels, and revocations). |
| 140 | Added Global Wardrobe-Based Transmog (**Misc. → Transmog** and **START** in Equip, Hide Helmet, Clear/Clear All, global 3D field/battle/menu rendering, backward-compatible save trailer). |
| 139 | Added **Makeover** / **Relooking** at Patty’s Inn for all 1–6 active party members using the native 3D Character Creator with safe gender-gear auto-unequip. |
| 138 | Fixed Zapple’s `did = 133` collision with Yggdrasil dew (`999–999` → `95–340 ± 12`, #10) and integrated PR #9 (5/6-party menu colours, Priest Divination, Whole Party / church Status / name bar layout). |
| 137 | Fixed character 5 & 6 3D equipment appearance and palette refresh when exiting the Equip menu (#8). |
| 136 | Refined Alchemy recipe list (`■` green stock badge, no `E` row clutter) and Window 13 banner colors (blue `E:N`, green `Stock:M`, gold `Unique`). |
| 135 | Fixed Sizz / Crame (`sp954.bact`) battle damage camera to frame only the targeted enemy group. |
| 134 | Added Alchemy Craft-from-Equipped (with confirmation & auto-re-equip across 6 allies) and ~3×–4× 6-party battle buff/debuff/expiration speedup in `ov025`. |
| 133 | Unified Alchemy Stock counter (Bag + 6-party pockets), strict ROM-computed Alchemy-Exclusive `Unique`/`Inédit` tagging, and cleaner layout. |
| 132 | Fixed the v0.11.5 new-game Aquila tutorial softlock and moved all six `ov017` scene pools (492 KiB) into the 8 MiB extended heap (#7). |
| 131 | Added bilingual Alchemy crafted/equipped/held badges (`★`, `E`/`É`, `■`), Window 13 status bar, and 6-party ingredient consistency in `ov006`. |
| 130 | Fixed story-guest melonDS battle freeze, six-party Bounce AoE softlocks, 5th/6th member Tactics loops, Field Tactics cursors and reordered ally textures. |
| 129 | Enemy stats now scale with party size. A full party of six retains Build 128 difficulty. |
| 128 | Both vocations teach their full spell lists. Five skills return to their original MP costs. |
| 127 | Fixed secondary magic bonuses and HP/MP rounding on vocation changes. |
| 125–126 | Battle formation updates preserve the fifth and sixth slots. Dismissing a member and inviting them back at the inn now preserves the party order after saving and reloading. Fixed a stall with a sleeping guest, story guest names, party card borders and white squares in the Observatory sky. |
| 123–124 | Reputation and EXP bars now use separate memory. Vocation icons return after closing the world map. Added bounds checks for inn visitors and palette transfers, plus repairs for previously generated visitors. |
| 118–122 | Reputation gets a gold gauge and twelve badges. The offline DQVC unlocks **512 permanent listings** across twelve ranks, with 10% off from rank 11. Use **X/Y** to filter categories and **L/R** to turn pages. Prices, gold and quantities remain visible when buying gear. |
| 116–117 | Markers for the 184 side quests check story progress, prerequisites, NPC availability, levels and skills. The world map groups quests by visited location. Bookshelves offer recipes earlier or later to match progression, and rereading teaches missing recipes. Fixed visitor colours and party palettes after leaving menus. |
| 115 | Fixed a battle stall when monsters call for help or transform. Targets in slots 5 and 6 show their names. The bestiary reflects updated loot and base EXP. Several recipes are available earlier. |
| 112–114 | Enemy scaling now persists in dungeons, grottoes and reloaded saves. Bosses hit harder. Individual battle EXP rises to **×2**. Metal slimes keep their original HP and grant **50% more base EXP**. Added 103 regional alchemy material drops and fixed palette issues in the Observatory and Starflight Express. |
| 107–111 | Adventure log icons load earlier. Battle and alchemy transitions are faster, and black rectangles no longer cover the alchemy screen. Both EXP bars show each level crossed, the vocation icon, starting level and gain. Psyche Up and Egg On cost 0 MP. |
| 105–106 | One charge lets you choose either vocation’s coup de grâce. The command turns blue when ready. Ability pages show up to seven entries. Updated Luminary, Woosh and Egg On icons. Monsters ignore the party during alchemy. Fixed church revival display and reduced regular monster HP. |
| 99–104 | Ranger, Sage and Luminary skills show their correct icons. Whipping Boy, Blockenspiel and Pincushion gain priority. The battle log identifies Martial Artist counters. The Priest’s shared heal names the second recipient and displays their recovered HP in the animated bubble. |
| 96–98 | Zam and Zap spells scale with Magical Might. Learning levels, costs and damage have changed. Mage takes over Sizz at level 10 and Sizzle at 34 from Armamentalist. Crackle gains more power as Magical Might rises. Previously learned spells stay learned. |
| 93–95 | Both vocations grant equipment and manual access. Secondary level-ups show the character’s actual stat gains. The adventure log shows both vocations and levels. Offensive spells come first, followed by debuffs, healing and buffs. Zam gets a purple icon and Luminary a gold star. |
| 87–92 | Use **L/R** to switch vocation pages before spending points. Each tree’s limit follows the displayed level, from 28 points at level 10 to 100 at level 50. A message explains the limit. Updated icons, cards and descriptions show both jobs and weapon affinities. |
| 82–86 | Each vocation earns **450 skill points** from level 2 through 99. Jack’s Knack and Alltrades Abbey let you swap roles, set a secondary and refund one tree for free. Priest, Sage and Mage gain Strength. Enemy scaling begins at Stornway. |
| 79–81 | Each character can pair two vocations. The primary keeps full EXP. The secondary earns an extra 50% and adds 25% of its natural stats. Both passives apply. Each vocation teaches three weapons, each weapon has three teachers, and matching +5% affinities stack. Armamentalist reaches 385 Strength at level 99. |
| 76–78 | Thief gains Agility and Ranger gains Strength. Half-Inch tries both items in one action. Each eligible regular monster defeated keeps its drop roll even after a theft. Fixed poison and party card colours. |
| 72–75 | Updated MP growth for all twelve vocations and the Minstrel’s and Luminary’s stats. Minstrel and Luminary teach wind spells. Fixed the Divine Dagger’s appearance, treasure map titles, all six names in dialogue, KO display, church windows and the alchemy fade. |
| 70–71 | Hot Lick and Disco Stew now use 110% of Charm. Autograph, Have a Ball and Gold Rush keep their build 69 formulas. |

### Enemy balance

These are the numbers of Rebal.+ and Reimagined. The [other two difficulties](#four-difficulties) don’t change enemies with the party size.

**Difficulty adjusts to your party at the start of each battle.** In affected areas, enemies use their normal stats against one to three party members and get stronger from four on. Scaling is automatic.

- The game counts the hero and permanent party members taking part in the fight, including fallen allies. Story guests are excluded. Four permanent members plus a guest still use the four-member tier.
- With friends, everyone who’s in the battle when it begins counts. Someone who joins later doesn’t change the tier.
- A knockout or revival leaves the tier in place. Summoned enemies and transformed bosses use that same tier. Change your lineup and the next battle uses the new party size.
- Scaling starts in the Stornway region and applies in dungeons and after reloading. The opening, Angel Falls, its surrounding region and the Hexagon keep their normal values, even on return visits. Only the Hexagoon has numbers of his own there. Grottoes use their own maps wherever the entrance lies.

**Take a boss with 1,000 HP.** It has **2,000 HP against four members**, **2,600 against five** and **3,200 against six**, before the usual HP variation.

| Party size | Enemy | HP | Attack | Defence | Spell base | Agility | Finite MP |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1–3 | All | ×1 | ×1 | ×1 | ×1 | ×1 | ×1 |
| 4 | Regular | ×1.075 | ×1.06 | ×1.0375 | ×1.06 | ×1.045 | ×1.03 |
| 4 | Boss | ×2 | ×1 | ×1 | ×1 | ×1.045 | ×1.03 |
| 5 | Regular | ×1.25 | ×1.2 | ×1.125 | ×1.2 | ×1.15 | ×1.1 |
| 5 | Boss | ×2.6 | ×1 | ×1.05 | ×1 | ×1.15 | ×1.1 |
| 6 | Regular | ×1.5 | ×1.4 | ×1.25 | ×1.4 | ×1.3 | ×1.2 |
| 6 | Boss | ×3.2 | ×1 | ×1.1 | ×1 | ×1.3 | ×1.2 |

The first five story bosses and Corvus have [their own numbers](#story-bosses-in-rebal-and-reimagined), and some [legacy bosses](#legacy-bosses-in-rebal-and-reimagined) have less HP.

**In Reimagined, bosses have more Attack and Defence on top.** It’s 15% with one to four members, 20% with five and 25% with six. The first five story bosses don’t get this, their own numbers are higher instead. It doesn’t count in Angel Falls, its region and the Hexagon.

18 of the strongest monsters in the grottoes have 1.2 times the HP of the table with four members, 1.3 times with five and 1.4 times with six.

Multipliers apply to the values of the Balance Update Patch, which has a few enemies changed. Stats are rounded once and the game’s caps still apply. The spell column scales base damage for eligible spells. Final damage also depends on the target. Unlimited MP stays unlimited.

**All eleven metal slime entries keep their original HP.** The new tiers leave loot rates and EXP multipliers unchanged. Metal slimes still give roughly **3× EXP** for the same party split, counting their higher base EXP and the individual battle multiplier.

### Four difficulties

They’re under Difficulty in Modifiers, and a new game asks for one. All four keep the quality-of-life features.

| | Original | Rebal. | Rebal.+ | Reimag. |
| --- | --- | --- | --- | --- |
| What it is | The original game | The DQ9 Balance Update Patch (2.2) by Einlanzer0, with a few of its errors corrected | The patch with Water’s changes, balanced for six members and dual vocations | Rebal.+ with stronger bosses, six of them with other moves and a second half |
| Party | Up to 6 | Up to 4 | Up to 6 | Up to 6 |
| Dual vocations | Yes | No | Yes | Yes |
| The ten new spells | No | No | Yes | Yes |
| New vocation abilities | No | No | No | Yes |
| Skill points per vocation at level 99 | 200 | 200 | 450 | 450 |
| EXP and drops | Original | Original | Water’s | Water’s |
| Abilities and stats from skill points | Always stay | Always stay | Always stay, or only with their vocation | The same |
| Learned spells | Stay with their vocation | Stay with their vocation | Stay with their vocation, or always | The same |
| Critical spells, Spry in a Crisis and lower MP costs | Always count | Always count | Only with that vocation, or always from 100 points | The same |
| Passives | None | None | [Water’s](VOCATIONS-EN.md#passives) | Water’s |
| Dual wielding | No | No | Yes | Yes |
| Bosses with 4 or more | Original | The patch’s | [More HP](#enemy-balance) and [extra turns](#bosses-and-allies-in-rebal-and-reimagined) | More Attack and Defence too |

With Rebal., members in places 5 and 6 go to Patty in Stornway and second vocations are hidden. Their levels, EXP and skill points stay and come back with another difficulty.

Equip a vocation again and its spells are back. In Rebal.+ and Reimagined, the [Carry Over page](VOCATIONS-EN.md#what-stays-after-a-change-of-vocation) in Modifiers sets what stays.

#### Bosses and allies in Rebal.+ and Reimagined

| Party size | Extra turns in 12 rounds |
| ---: | --- |
| 1–3 | 0 to 3 |
| 4 | 0 to 4 |
| 5 | 4 to 6 |
| 6 | 6 to 9 |

The extra turns are a chance, so these are averages. The first number is for a party without second vocations, the last one for a party where everyone has one. Bosses that already have three turns can get a fourth.

- Most bosses don’t use Disruptive Wave when there’s nothing to remove, don’t put the whole party to sleep or stun it two rounds in a row, and mix their moves more below half of their HP.
- Most of them hurt the whole party only once in a round, don’t use the same special move twice in a row, and don’t waste tension. When the party has raised a lot of stats they use Disruptive Wave more often.
- Allies on tactics go for enemies they can knock out, and raise Attack and Defence to the second stage against bosses.

#### Story bosses in Rebal.+ and Reimagined

- Morag, the Ragin’ Contagion, the Master of Nu’un, Lleviathan, Garth Goyle, Gadrongo, Goresby-Purrvis, Barbarus, and King Godwyn and Corvus in their second battles have a lower base HP than in Rebal. The Hexagoon, the Wight Knight, and King Godwyn in his first battle have more. The party size still multiplies it, as in the table above. For Corvus in his second battle it’s ×2, ×2.3 and ×2.6.
- The first five have numbers of their own for each party size:

  | Boss | Base HP | Difficulty | HP with 1–3, 4, 5 and 6 | How hard they hit | Rounds of 12 with two turns |
  | --- | ---: | --- | --- | --- | --- |
  | Hexagoon | 230 | Rebal.+ | ×1 | 100% | 0 |
  | | 270 | Reimag. | ×1 | 100% | 0 |
  | Wight Knight | 400 | Rebal.+ | ×1, ×2.8, ×3.45, ×4.1 | 92%, then 94% | 0, 7, 10, 12 |
  | | 400 | Reimag. | ×1.2, ×3.4, ×4.4, ×5.4 | 92%, then 100, 100 and 102% | 2, 6, 10, 12 |
  | Morag | 440 | Rebal.+ | ×1, ×3, ×4.1, ×5.2 | 100%, then 116% | 0, 10, 11, 12 |
  | | 456 | Reimag. | ×1.1, ×3.1, ×4.4, ×5.05 | 92%, then 100% | 0, 8, 10, 12 |
  | Ragin’ Contagion | 540 | Rebal.+ | ×1, ×3.6, ×4.75, ×5.9 | 100%, then 114% | 12 |
  | | 668 | Reimag. | ×1, ×3, ×3.85, ×4.85 | 92%, then 100, 102 and 109% | 12 |
  | Master of Nu’un | 560 | Rebal.+ | ×1, ×3.4, ×4.1, ×4.9 | 100%, then 132% | 6, then 9.5 |
  | | 796 | Reimag. | ×1.2, ×4.5, ×5.8, ×8.4 | 92%, then 132, 132 and 136% | 7, 10, 11, 12 |

  “Then” is for four members and more, and the rounds are averages. The Hexagoon fights the Hero alone, so the party size doesn’t matter. Apart from him they have more Defence than in Rebal., and lowering it works twice as often. The Hexagoon has more Attack and the Master of Nu’un less. Morag’s evil eyes paralyse 15% of the time instead of 25%. Their moves are the same as in Rebal. This paragraph is about Rebal.+, [Reimagined has its own numbers and moves](#the-first-five-story-bosses-in-reimagined).
- Only in Reimagined, Garth Goyle, the Dreadmaster, Goreham-Hogg, King Godwyn in his second battle, Barbarus and Corvus in his second battle have other moves, and a second half. At half of their HP or less they go on to another list of moves. Five of them psyche up first, and Corvus only gets to Magic Burst there. All of these moves are already in the game.

#### The first five story bosses in Reimagined

Each of them has a trick that needs an answer. The first four do their six moves in the same order every time, so it helps to count them.

| Boss | Attack | Defence | Six moves in order | Takes more from |
| --- | ---: | ---: | --- | --- |
| Hexagoon | 43 | 42 | Buff, attack, attack, rubble, Psyche Up, attack | ice, 150% |
| Wight Knight | 88 | 84 | attack, attack, attack, Bolt Cutter, Multithrust, Multithrust | fire, 175%, and wind, 150% |
| Morag | 104 | 110 | attack, Crack, evil eyes, Victimiser, HP Hoover, puff-puff | wind, 175%, and blast, 150% |
| Ragin’ Contagion | 132 | 124 | Poison Breath, attack, attack on the ill, Kasap, attack on the ill, Sweet Breath | fire, 175% |
| Master of Nu’un | 130 | 150 | depends on his stance | depends on his stance |

- **Hexagoon:** its Buff raises its Defence by two stages. The rubble breaks its armour, and its Defence is back to normal. The rubble also does about 14 damage instead of 6, and its plain attacks are weaker than in Rebal.+.
- **Wight Knight:** when a plain attack hurts someone, he only goes for them for his next three turns. He prefers someone whose Defence is lower than his Attack. Defend, Buff and Whipping Boy help.
- **Morag:** her evil eyes paralyse 35% of the time, but never more than half of the party. Victimiser comes in the next round and does twice as much to someone who is still paralysed. If nobody is, she uses HP Hoover instead. Moonwort bulbs help.
- **Ragin’ Contagion:** Poison Breath poisons 50% of the time instead of 25%. Then it goes for those who are still poisoned or have lowered Defence. The poisoned take two and a half times the damage, the others one and a half times. If nobody is, it just attacks. Antidotal herbs, Squelch and Buff help.
- **Master of Nu’un:** he takes the stance of each of the six starting vocations for three rounds. The Warrior comes first, then the others in any order, and none comes back before all six had their turn. A message and a colour show which one it is:

  | Stance | What he does | What helps |
  | --- | --- | --- |
  | Warrior, red | 50% more Attack. Weapons do half, spells twice as much. | Spells |
  | Priest, blue | Moreheal. Spells and weapons do 75% more. | Everything you have |
  | Mage, yellow | Bounce, Frizzle, Crackle and lightning. Spells do half, weapons twice as much. | Weapons |
  | Martial Artist, orange | Builds up tension for two rounds. In the third he attacks with all of it. If he hits twice, both hits have the full tension and go to two different people. | War Cry in the third round. It always works in this stance, and he loses his tension. Or Defend. |
  | Thief, green | Acts first and drains MP, six times as much from someone slower than him. | Deceleratle |
  | Minstrel, pink | Buff and Swoosh. | Sap |

#### Legacy bosses in Rebal.+ and Reimagined

- Some have less HP between level 75 and 99 than in the table above. At level 99 with four it’s ×1.48 for Zoma, ×1.75 for Psaro, ×1.81 for Dragonlord and ×1.99 for Malroth. With five it’s ×1.9 for Dragonlord, ×2.47 for Nimzo and ×2.49 for Rhapthorne. With six it’s ×2 for Dragonlord, ×2.38 for Nimzo, ×2.66 for Rhapthorne and ×3.11 for Dhoulmagus.

#### Dual wielding in Rebal.+ and Reimagined

- The main hand holds a weapon the vocation has a skill tree for. The off hand can hold the same kind if it suits the vocation, or any other kind they have 100 points in. Claws only go with other claws. Someone with two vocations has the weapons of both. Spears, staves and bows can’t be dual wielded.

  | Two of | Vocations |
  | --- | --- |
  | Swords | Minstrel |
  | Knives | Thief |
  | Axes, hammers | Gladiator |
  | Wands | Priest, Sage |
  | Fans | Minstrel, Luminary |
  | Boomerangs | Ranger, Luminary |
  | Whips | Minstrel, Armamentalist, Luminary |
  | Claws | Everyone who can use them |

- The off hand hits with its own Attack and its own weapon skill’s bonus for about half the damage, and never more than half of what the main hand does. With Dually Deadly, and Thief as the main or second vocation, it does full damage, but never more than the main hand.
- With two claws, each hand does 75% of a normal hit, also with Dually Deadly. Their moves that use Attack do 150% in total too.
- Each weapon’s effects only count for its own hits. A Falcon blade in each hand makes four hits.
- Moves that use Attack but only hit with the main weapon, like Multislice or Miracle Slash, do that much more damage instead, with the same number of hits. Whip moves, boomerang throws, Assassin’s Stab and Whopper Chop don’t.
- With two swords or knives, both hands cut in turns, with a cut for every hit.
- Behind a boomerang or a whip, most off-hand weapons only hit the first enemy.
- Only Paladins can hold two shields, with Paladin as the main or second vocation. Both count in full for Defence and Block Chance, and shield skills give twice as much Block Chance. Normal attacks only have Strength then, and hit once.
- Blockenspiel uses a Paladin’s Defence instead of Attack. It does three quarters of a normal hit with one shield and a full one with two.

#### Vocations

| Vocation | Rebal. | Rebal.+ and Reimagined on top |
| --- | --- | --- |
| Warrior | Less Strength and Resilience | 35% chance to take a hit for an ally below a quarter of their HP |
| Priest | More Magical Mending, learns Kazing | A healing spell on one ally also heals a second one for a third. Learns Zap, Zapple, Kazap and Emerald Gale |
| Mage | More Magical Might, learns Magic Burst | 10% chance for 50% more spell damage, stronger Magic Burst. Learns Sizz, Sizzle and Inferno |
| Martial Artist | Less Strength, more MP | Can counter after a dodge |
| Thief | More Deftness and Charm, no spells | Ailments land more often, Persecutter uses Deftness, Squelch at level 4 and Evac at 12 |
| Minstrel | Learns Acceleratle, Multiheal and Kacrack | More Strength, Buff at level 6 and Oomph at 40, and buffs for one ally reach a second one |
| Gladiator | Less Strength and Resilience, more Agility | Deals and takes 10% more damage |
| Armamentalist | Learns Bang, Boom and Kaboom, loses most ailment spells | Physical attacks add 20% of Magical Might. Learns Kasap at level 22 and Oomph at 34 |
| Paladin | Less Resilience, more Magical Mending | The party takes 15% less damage from area spells and breath |
| Sage | More Magical Might and Mending, Caster Sugar for the whole party, no Magic Burst | Half the risk of fizzle and confusion. Learns Meteor Shower and Meteor |
| Luminary | A lot more Magical Might and a lot less Magical Mending, learns Multiheal, Omniheal and ailment spells, loses Heal and Midheal | More Strength, more attraction with Charm. Learns Multiheal at level 38 instead of 22, and Water’s Kaswooshle at 64 |
| Ranger | Learns most spells earlier | 20% more damage to enemies with an ailment or a lowered stat |

<details>
<summary>Archive · v0.10.0-beta.4 and earlier · builds 57–69</summary>

This archive describes earlier releases. See the current compatibility notes and permanent catalogue above.

| Build | Changes |
| --- | --- |
| 69 | Bookshelf scrolls disappear once every recipe in the book is known, including on existing saves. Fixed battle movement and EXP rewards. The installer added a melonDS 1.1 option. |
| 68 | Quest 001 shows a red R after its first clear. All ten custom spells have icons. Fisticuffs and Martial Artist have distinct symbols. Party slots 5 and 6 and story guests count toward combos. The multiplier caps at ×2. |
| 67 | The adventure log shows all six members. HP is visible when taking marsh damage. Spells and vocation skills gain icons. |
| 65–66 | The title screen shows Water’s Edition. Normal dialogue text appears twice as fast. |

### Previous builds · 57 to 64

| Build | Changes |
| --- | --- |
| 64 | Color thumbnails before item names in inventories, battles, shops and DQVC lists. Unavailable skills stay gray. |
| 63 | Holy water and Vanish now affect all six members at the cost of one bottle or a single cast. |
| 62 | A sparkle marks uncollected loot in pots, barrels and wardrobes. Two original cues play during EXP gain and level-ups. |
| 61 | From builds 61 to 127 the first active skill in each unique tree cost 0 MP. Gold costs still apply. Companions must learn Jack’s Knack. |
| 59–60 | The DQVC preview and post-purchase equipment prompt support all six members. |
| 58 | Reputation counts existing progress. A visitor arrives every 15 points without recruitment. The DQVC refreshes every 20 wins. |
| 57 | Solo access to extra quests, offline DQVC and an Alchemy shortcut. Recipe markers and a red R for previously completed quests that can be repeated. Eligible drop and steal rolls doubled. The Half-Inch cap rose to 100%. |

**Testing.** The patch reproduced build 64 byte for byte. French and English menu tests included buying an item and equipping it on the sixth party member. Individual quests, guests and endgame scenarios still need wider testing.

</details>

## Français

### v0.11.33 · Version 165 · Bulles de quête et Marqueurs, scènes d’Ivor et Aquila, phrases de combat et couleurs chez Bérangère (PR #69, #71 à #73)

- **Bulles de quête synchronisées, parchemin des bibliothèques et option Marqueurs ([PR #69](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/69), `source/quest_bubbles.py`, `source/alchemy_page.py`, `source/native/modifiers170.c`)** — Les bulles de quête au-dessus des PNJ bougent au même rythme que la bulle du jeu, qui ne s’affiche plus derrière (même lorsque le jeu place deux fois le même personnage au même endroit, comme Tulipe à l’auberge d’Ablithia après la fin). Le parchemin d’une bibliothèque avec une nouvelle recette est placé en haut du meuble, bouge de la même façon, disparaît quand le jeu affiche son propre `!` et se désactive via la nouvelle ligne **Marqueurs** de **Modificateurs → Alchimie** (réglage personnel en multijoueur, traduit dans les cinq langues).
- **Ivor et Aquila dans les scènes de l’histoire ([PR #71](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/71), `source/scene_guests.py`)** — Réintègre les invités combattants du scénario (objet `206`, sans inclure les invités non combattants comme Dr Phlegme, Sterling ou Tulipe) dans les boucles de début/fin de scène, d’orientation, de regroupement, de réveil à l’auberge, de soin complet et de résurrection (`0x026F8400–0x026F8600`, `ov017`, `ov001`, `ARM9 @ 0x02063B4C`).
- **Phrases de combat rétablies pour Pluie bénéfique et l’écrasement ([PR #72](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/72), `source/battle_texts.py`)** — Restaure les entrées d’origine `240` (Pluie bénéfique) et `287` (écrasement des Moaï mutant, Moaïaïaï et Gluant ténérium) dans `data/prm/actmsg.gp2` sur des emplacements séparés dans les cinq langues tout en conservant Soins réguliers (`521`) et Brise-force (`524`).
- **Couleurs 3D du groupe préservées après Recruter un ami et Relooking ([PR #73](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/73), `source/recruit_colours.py`)** — Replace le curseur d’allocation des palettes 3D dans la plage de la carte (`0x027CB620–0x027CB640`, `ov003 @ 0x0217E88C`) avant l’ouverture du créateur de personnage pour éviter d’écraser la plage du groupe de 6. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces quatre PR ! Identifiant multijoueur passé à `165`. Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.32 · Version 164 · Multijoueur 6 consoles, descriptions/PM et noms exacts dans Caractéristiques, montées de niveau et suivi (PR #62 à #68)

- **Jouer avec des amis : jusqu’à 6 consoles, 6 personnages et tout le mod synchronisé ([PR #62](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/62), `source/multiplayer.py`, `source/friends.py`, `source/together.py`, `source/consoles.py`, `source/native/{friends,together,consoles,modifiers163}.c`)** — Jusqu’à six consoles peuvent se connecter chez Paona avec six personnages au total (les équipiers de l’hôte passent en 5 et 6 pour laisser 1 à 3 aux amis ; les équipiers d’un visiteur attendent chez lui). Tout le monde joue avec la difficulté et les Modificateurs de l’hôte (Exp., Or, Objets, Rencontres, Combat/Marche, Alchimie, Acquis — verrouillés pendant la visite puis restitués), les secondes vocations, les deux armes, les 12 aptitudes *Reimagined* et l’IA des boss. Corrige les blocages aux portes, les combats figés et les désynchronisations, et fixe l’identifiant de version multijoueur `164` chez Paona (le démarchage reste compatible toutes versions).
- **Timing d’animation de Trou d’air ([PR #63](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/63), `source/ability_looks.py`, `source/abilities.py`)** — Ajoute une attente de 0,3 s avant les dégâts dans `sp964.bact` pour que le tourbillon se forme avant l’impact.
- **Annonces de montée de niveau de la seconde vocation ([PR #64](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/64), `source/level_ups.py`, `source/native/level_ups.c`)** — L’écran de montée de niveau annonce désormais aussi les sorts et l’aptitude *Reimagined* nouvellement appris par la seconde vocation.
- **Suivi en vitesse de marche au-dessus de 1x ([PR #65](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/65), `source/followers.py`, `source/native/followers.c`)** — Les équipiers, les invités du scénario (comme Ivor) et les compagnons de l’hôte effectuent des sous-pas avec détection du sol au-dessus de 1x pour rester alignés sans passer sous le relief.
- **Nuages de l’Observatoire dans l’introduction et coffres bleus ([PR #66](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/66), `source/opening_clouds.py`)** — Étend le prêt de texture de `sky126.py` (`0x027B4800–0x027B4900`) aux deux nuages de l’introduction (`cut43_cloud_n` et `ev1_c46_clo_1`), supprimant les carrés blancs et préservant la palette des coffres bleus.
- **Noms et icônes exacts des sorts sur Caractéristiques → Sorts ([PR #67](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/67), `source/spell_names.py`)** — Synchronise `data/bin/menu/str_sta.gp2` avec `actdt_a/b.gp2` dans les cinq langues, corrigeant les dix sorts ajoutés (`Éclair`, `Superéclair`, `Mégaéclair`, `Crame`, `Supercrame`, `Fournaise`, `Météore`, `Pluie de météorites`, `Vent émeraude`, `Ultratornade` — suppression des restes `DUMMY KOIRURA`, `DUMMY TOHEROSU`, `Tic-tac`, `Propulsort` et des lignes vides) ainsi que l’allemand `Flau` et l’italien `Morte multipla`, avec leurs icônes.
- **Descriptions, coûts en PM et 2ᵉ page de sorts dans Caractéristiques ([PR #68](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/68), `source/page_texts.py`, `source/native/page_texts.c`)** — Ajoute la description, la ligne bleue centrée et le coût réel en PM (selon la difficulté active/hôte) en bas des pages Sorts et Aptitudes des Caractéristiques avec choix par Haut/Bas ou tactile, ainsi qu’une 2ᵉ page de sorts pour le Prêtre, le Mage et le Sage afin d’afficher tous les sorts au-delà du 16ᵉ. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces sept PR ! Conserve le correctif Aggluantin (`ov025`) de la v163. Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.31 · Version 163 · Correctif du blocage Aggluantin / Roi gluant et transformations de monstres (Issue #70)

- **Correction du blocage en combat lors de la fusion des gluants et transformations de monstres ([Issue #70](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/70), `source/slime_merge163.py`)** — Dans la v162 (`v0.11.30`), `dual_others.py` écrivait 488 octets d’animation main gauche dans `ov025` en `0x021E75A4–0x021E778C`, écrasant à la fois la commande de script `0x62` (`0x021E75A4`, l’animation de regroupement des gluants jouée juste après *« Les… les gluants… ils… »*) et les 112 premiers octets de la routine active en `0x021E771C` appelée par la commande `0x63` (`0x021E7A2C`, **Aggluantin** [`aid=794`] ou **Roi gluant** [`aid=339`]) et `0x021E7C8C` (séparation / transformation / renfort de monstre). La v163 restaure les octets d’origine exacts en `0x021E75A4–0x021E778C` et déplace proprement la routine de 488 octets en fin d’`ov025` (`0x021F00D8–0x021F02C0`, laissant `65 184 o` de marge avant `ov031 @ 0x02200160`, 0 octet de RAM supplémentaire), avec mise à jour des deux branchements `BOTH_AT` (`0x021E3B70`) et `HITS` (`0x021ECCD0`) dans les cinq langues. Merci à [@CelestrianIX](https://github.com/CelestrianIX) pour le signalement précis ! Vérifié par reproduction AVANT/APRÈS sur DeSmuME (EN et FR) et démarrage à froid melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.30 · Version 162 · Quatre difficultés, deux armes, 12 nouvelles aptitudes, pages Alchimie & Acquis et refonte des boss (PR #50)

- **Quatre difficultés au choix ([PR #50](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/50), `source/difficulties.py`, `source/balance_patch.py`, `source/native/difficulty156.c`, `source/rebalance.py`, `source/native/rebalance156.c`)** — Choisis entre **Origine**, **Équilibré** (patch 2.2 d’Einlanzer0 corrigé, 4 héros / 1 vocation), **Équilibré+** (nouveau défaut : 6 héros, 2 vocations, deux armes, boss plus malins avec tours bonus et PV évolutifs) et **Reimagined** (Équilibré+ avec des boss plus forts aux nouvelles techniques/secondes phases et 12 nouvelles aptitudes), réglable à tout moment dans Modificateurs ou en nouvelle partie (`source/new_game.py`, `source/native/new_game162.c`, `source/hero_moves.py`). Les sauvegardes existantes passent en Équilibré+ (ou Reimagined si elles étaient sur Difficile).
- **Deux armes et animations main gauche en miroir (`source/two_weapons.py`, `source/native/two_weapons156.c`, `source/left_hand.py`, `source/dual_others.py`)** — Équipe une deuxième arme à la place du bouclier (~50 % des dégâts, 100 % avec *Ambidextrie* du Voleur à 100 pts) ou deux boucliers pour le Paladin, avec animations main gauche en miroir et icônes de type d’arme sur Équipement et Caractéristiques. Attention : retire toute deuxième arme avant de revenir vers une version `<= v0.11.29`.
- **Douze nouvelles aptitudes de vocation en Reimagined (`source/abilities.py`, `source/ability_looks.py`, `source/native/abilities.c`, `source/native/battle_icons162.c`)** — Une nouvelle aptitude apprise par niveau pour chaque vocation (*Patate chaude*, *Soins réguliers*, *Aspirmagie*, *Vague déstabilisatrice*, *Cascaillasse*, *Guéritournelle*, *Multicoupe*, *Brise-force*, *Trou d’air*, *Absormagie*, *Chant du salut*, *Riposte*) dans les cinq langues avec animations, icônes en combat/`SELECT` et IA Tactique.
- **Pages Alchimie & Acquis dans Modificateurs + refonte des boss (`source/modifiers.py`, `source/native/modifiers162.c`, `source/alchemy_page.py`, `source/vocation_rules.py`, `source/native/vocation_rules162.c`, `source/boss_brain.py`, `source/boss_story.py`, `source/boss_endgame.py`)** — Nouvelles pages **Alchimie** (`Ingrédients 1x–8x`, `Ttes recettes`) et **Acquis** (`Aptitudes`/`Stats` sur Permanent par défaut, `Passifs`/`Sorts` sur Équipé par défaut), équilibrage des boss d’histoire/cartes au trésor et formatage des `%` critiques sur Origine/Équil. (`source/traits_page.py`). Un immense merci à [@simplysanatori](https://github.com/simplysanatori) ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.29 · Version 161 · Icônes d’équipements et types d’armes, page Vocations, Attributs, descriptions et Journal d’aventure (PR #57–#61)

- **Espace avant le `+` et pourcentages critiques sur Attributs ([PR #57](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/57), `source/traits_page.py`)** — Espace propre avant le `+` (`Force naturelle +10`), affichage du bonus des coups et sorts critiques (`3 %`) lu depuis `skilltable.bin` et abréviations ajustées dans les cinq langues.
- **778 icônes d’équipements, types d’armes et mini médaille + liste de vente ([PR #58](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/58), `source/weapon_icons.py`, `source/armour_icons.py`, `source/type_icons.py`, `source/sell_list.py`)** — 176 armes, 587 armures/accessoires, 14 types d’armes (avec variante grisée pour les aptitudes indisponibles) et mini médaille redessinés en 10×10, plus correctif de la liste de vente des boutiques (icônes conservées et vraies couleurs bleu/violet, 0 octet de RAM ajouté).
- **Suppression des points devant la ligne bleue en combat ([PR #59](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/59), `source/descriptions.py`)** — Remplacement des points transparents par un espace dans `actexp.gp2` dans les cinq langues.
- **Page Vocations dans Modificateurs ([PR #60](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/60), `source/vocation_quests.py`, `source/modifiers.py`, `source/native/modifiers147.c`, `source/native/modifiers161.c`)** — Nouvelle 5e page avec **Toutes** (`Toujours` / `Histoire`) et **Secondaire** (`Toujours` / `Histoire`), réglées sur `Toujours` par défaut.
- **Icônes et vocations secondaires du Journal d’aventure ([PR #61](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/61), `source/adventure_log.py`)** — Icônes de vocations plus petites sans fond et alignées aux noms (1 à 6 persos), affichage complet des vocations secondaires même avec des alliés à l’auberge, champ vide sans seconde vocation et masquage des icônes lors de la confirmation de suppression dans les cinq langues. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces cinq PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.28 · Version 160 · Réduction 5–25 %, icônes d’aptitudes et de vocations, sauvegarde invité et boutique à 4 (PR #52–#56)

- **Réduction progressive chez Vanda de 5 % à 25 % ([PR #52](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/52), `source/reputation_discount.py`, `source/native/reputation_discount160.c`)** — La réduction suit désormais le rang actuel : 5 % aux rangs 3–4, 10 % aux rangs 5–6, 15 % aux rangs 7–8, 20 % aux rangs 9–10 et **plafonnée à 25 % aux rangs 11–12** ([VPC.md](VPC.md) mis à jour avec les 512 prix normaux et à -25 %).
- **Petites icônes d’aptitudes aux couleurs des vocations ([PR #53](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/53), `source/ability_icons.py`, `source/native/ability_icons160.c`)** — Les douze petites icônes d’aptitudes reprennent les couleurs des icônes de vocation dans Caractéristiques → Aptitudes, le menu et les combats (avec assombrissement géré).
- **Icônes de vocation et marges dans Caractéristiques ([PR #54](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/54), `source/traits_page.py`, `source/tree_icons.py`)** — Icône de chaque vocation à côté du nom de sa compétence sur Aptitudes et Attributs, marges d’Attributs alignées dans `status.stb`, et abréviation des noms trop longs dans `sta_skl.gp2` dans les cinq langues.
- **Correctif des sauvegardes à l’église chez un ami ([PR #55](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/55), `source/guest_save.py`)** — Sauvegarder en visite conserve désormais les personnages 5 et 6 ainsi que le meneur en ID `0`, et répare au chargement les sauvegardes déjà touchées.
- **Personnages 5 et 6 reconnus chez Vanda à 4 ou moins ([PR #56](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/56), `source/shop_members.py`)** — Correction de 9 instructions dans `ov004` pour afficher, comparer et équiper les personnages 5 et 6 même dans une équipe de quatre ou moins. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces cinq PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.27 · Version 159 · Douze nouveaux insignes de réputation 24×20 (PR #51)

- **Douze insignes de réputation 24×20 redessinés ([PR #51](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/51), `source/reputation_badges.py`, `source/reputation_badge_art.py`)** — Remplacement des médailles 16×16 de la v118 dans `ov002` (`0x02182C60–0x02183E40`, 0 octet de RAM supplémentaire) par douze insignes 24×20 (écus fer/bronze/argent/or, joyaux émeraude/saphir/améthyste/rubis, couronnes d’argent et d’or, écu ailé, couronne ailée), chacun avec sa propre palette de 14 couleurs (banques 12 et 13 dans Divers, rétablies en banque 0 pour toutes les autres lignes). Aperçus `media/en-reputation.png` et `media/fr-reputation.png` mis à jour. Merci à [@simplysanatori](https://github.com/simplysanatori) ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.26 · Version 158 · Boutique de réputation, boutons L/R, score constant et fenêtre 5 langues (PR #49)

- **Correctif du gel de la boutique de Vanda et nouvel en-tête ([PR #49](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/49), `source/reputation_shop.py`, `source/native/reputation_shop158.c`)** — Correction du blocage à l’ouverture de la liste de Vanda (fenêtre parente `255` au lieu de `1`). **L/R** changent désormais de catégorie et **GAUCHE/DROITE** de page (X/Y désactivés). La réduction `(-10%)` s’affiche à côté du total sous « Combien ? », les images des objets reviennent à quatre, les couleurs bleu/violet des icônes sont corrigées (`bdqas.gp2`), et les catégories ainsi que « Aucun » sont traduits en DE, IT et ES.
- **Score de réputation identique partout (`source/reputation_score.py`)** — Lecture systématique du chapitre et de la partie de l’histoire principale (`[0x02108844]`/`[0x02108845]`), évitant les écarts jusqu’à 50 points à l’Abbaye des Vocations, Pontaudy, Ouadi ou Finefleur.
- **Fenêtre Réputation en 5 langues et jauge exacte (`source/reputation_box.py`, `source/native/reputation_box158.c`)** — Réécriture en place dans `ov002` (`0x02182C60–0x02183840`) : la jauge correspond exactement aux chiffres (`1500/2000` rempli aux trois quarts), le mot « Rang / Rank / Rango » est utilisé partout, et l’italien comme l’espagnol (« Fama ») affichent enfin la médaille, le rang et la jauge.
- **72 icônes d’objets allemands rétablies (`source/german_pictures.py`)** — Suppression des coupures `[-]` sur 72 noms d’objets allemands dans `water/qmark.bin` pour rétablir leurs icônes dans les listes. Merci à [@simplysanatori](https://github.com/simplysanatori) ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.25 · Version 157 · Correctif 7 ennemis, boutiques IT/ES/DE et profondeur des scintillements (PR #45, #46 & #47)

- **Correction du gel en combat contre sept ennemis ([PR #45](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/45), `source/battle_squares.py`)** — Déplacement de la liste des cases occupées dans `ov025` (`0x021E08DC`, `0x021E08F8`) de `sp+0xC0` (12 places) vers `sp+0xE4` (16 octets libres sur la pile, aucune RAM supplémentaire) pour que 6 héros + 7 ennemis (13 combattants) n’écrasent plus le pointeur de grille au tour 1.
- **Correction des blocages en boutique en italien, espagnol et allemand ([PR #46](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/46), `source/shop_texts.py`)** — Agrandissement du tampon des textes marchands dans `ov003` (`0x02180A90`) de `0x1A00` (6,5 Kio) à `0x2000` (8 Kio, dans la marge libre du pool boutique de 162 Kio) afin que tous les textes italiens, espagnols et allemands (jusqu’à 7,5 Kio) se chargent sans bloquer l’achat ni fermer la vente.
- **Scintillements masqués derrière les pots, meubles et murets ([PR #47](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/47), `source/sparkle_depth.py`)** — Ajustement de 9 instructions dans la boucle de scintillement de `water/qmark.bin` (`0x02788800–0x02788A00`) : profondeur naturelle (`0`) pour les pots/tonneaux, décalage réduit à `0xE00` (`0,875` unité) pour les armoires, et placement plus haut sur le bord supérieur des armoires contre un mur latéral. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces trois PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.24 · Version 156 · Réglages nouvelle partie, Scintillement et correctif chez Tulipe (PR #40, #41, #43 & #44)

- **Réglages de vitesses et difficulté en nouvelle partie ([PR #41](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/41), `source/new_game.py`, `source/hero_moves.py`, `source/native/new_game156.c`)** — Juste après le nom du personnage en nouvelle partie, quatre écrans (tactile et croix) permettent de choisir **Vitesse des combats**, **Vitesse de marche**, **Vitesse des messages** et **Difficulté** (tout sur normal par défaut, avec aperçus animés d’attaque à l’épée, de course et de vitesse du texte ; le recrutement chez Tulipe reste inchangé ; le code réutilise d’anciennes zones mortes en `0x027B04E4` et `0x027B1AF4` sans RAM supplémentaire).
- **Ligne Scintillement, profondeur derrière les murs et alignement des armoires ([PR #44](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/44), `source/item_sparkles.py`, `source/native/modifiers156.c`)** — Ajout d’une 5ᵉ ligne (**Scintillement**, activée par défaut, enregistrée à `0x74C8`) sur la page **Marqueurs** des Modificateurs dans les 5 langues, avec mise à jour sur place (`0x02788800–0x02788A00`) pour masquer le scintillement derrière les murs et le bouton `X Menu` et le centrer correctement sur les armoires.
- **Secondes vocations conservées chez Tulipe ([PR #40](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/40), `source/patty.py`)** — Passage en 32 bits sur place de la copie en `0x02086900` pour que les personnages (y compris 5 et 6) gardent leur seconde vocation lorsqu’on les dépose et rappelle chez Tulipe.
- **Fond de barre de titre L/R après montée de niveau ([PR #43](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/43), `source/skill_title.py`)** — Mise à jour de `PAINT149` pour vérifier le moteur graphique actif (`0x04000304`), remplissant les deux carrés derrière `L`/`R` après un combat tout en gardant la transparence du menu `Divers`. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces quatre PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.23 · Version 155 · Bulles de quêtes, page Marqueurs et IA complète à 6 membres (PR #36, #38 & #39)

- **Bulles de quêtes et page `Marqueurs` dans Modificateurs ([PR #36](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/36), `source/quest_bubbles.py`, `source/quest_markers.py`, `source/native/modifiers155.c`)** — Remplacement des marqueurs au-dessus des PNJ et sur toutes les cartes par des bulles assorties (bleue `!` nouvelle, violette `?` acceptée, verte cochée à rendre, bleue `!` blanc avec petit `R` répétable, visibles de loin, avec compteur sur la carte du monde tout en laissant intacts les parchemins et scintillements) et ajout d’une 4ᵉ page **Marqueurs** dans Modificateurs (`Carte du monde`, `Cartes locales`, `Personnages`, `À refaire`, tout activé par défaut, dans les 5 langues, enregistré dans `0x74C4–0x74C7` de `DQ9W6SV1`).
- **Les ennemis choisissent parmi les six personnages ([PR #38](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/38), `source/enemy_targets.py`)** — Extension de la liste de cibles de 4 à 6 dans les 78 règles d’IA ennemie d’`ov024` (`0x021EDB00–0x021F66C0`, aucune RAM supplémentaire, comportement identique à 1–4 membres) pour que les monstres n’ignorent plus les deux héros les plus en forme.
- **Les alliés en Tactique s’occupent aussi des personnages 5 et 6 ([PR #39](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/39), `source/party_tactics.py`)** — Extension des boucles de Tactique alliée et des tableaux PV/niveau dans `ov024` (`0x021F7424–0x021FDEB0` + stubs dans `0x023D9030–0x023D90C0`, aucune RAM supplémentaire) afin que les alliés en *Soins avant tout*, *Agir avec sagesse*, etc. soignent, ressuscitent, guérissent, renforcent et protègent les personnages 5 et 6 (et que 5 et 6 se soignent et protègent le groupe). Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces trois PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.22 · Version 154 · Compatibilité nord-américaine (YDQE) et icônes d’altérations centrées en combat (PR #25 & #35)

- **Compatibilité nord-américaine (`YDQE`, rév. 0) ([PR #35](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/35), `source/build.py`)** — Chaque patch `.xdelta` publié ainsi que l’assistant hors ligne acceptent désormais **à la fois la ROM européenne (`YDQP`, rév. 0) et la ROM nord-américaine (`YDQE`, rév. 0)** dans les cinq langues (avec reprise directe des sauvegardes US), en masquant les quatre zones spécifiques EU/US lors de l’encodage et en vérifiant le décodage sur un bruit indépendant.
- **Icônes d’altérations d’état centrées en combat ([PR #25](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/pull/25), `source/ailment154.py`)** — Mise à jour en place (136 octets dans les 12 fichiers `water/btl1..6_{fr,en}.bin`, aucune mémoire supplémentaire) pour centrer l’icône de poison, sommeil, paralysie ou confusion sous le nom et masquer temporairement le niveau jusqu’à guérison, comme dans le jeu d’origine. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces deux PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.21 · Version 153 · Résurrection après défaite complète (Issue #37)

- **Résurrection automatique des personnages 5 et 6 à l’église (`ARM9 @ 0x02010614`, `source/wipe153.py`)** — Correction de l’[issue #37](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/37) dans les cinq langues européennes : après une défaite complète du groupe, les membres 5 et 6 (ID `233` et `234`) ressuscitent désormais automatiquement avec tous leurs PV et PM comme les membres 1 à 4.
- **Vérifications de défaite à 6 membres (`ov023 @ 0x021ED92C`, `ov017 @ 0x021B7B18`)** — Extension de la vérification de groupe K.O. en combat et du compteur de défaites après combat aux six membres (avec repli à 4 membres en multijoueur via `0x023D53E8`), évitant toute fausse défaite si les membres 1 à 4 tombent alors que 5 ou 6 survivent (52 octets en place, aucune mémoire supplémentaire). Merci à [@rocketzxgamer](https://github.com/rocketzxgamer) pour le signalement ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.20 · Version 152 · Cinq langues européennes

Joue en **français, anglais, allemand, italien ou espagnol**. La langue choisie dans l’assistant détermine aussi celle du jeu. Pour en changer, relance l’assistant avec le jeu européen d’origine et une copie de ta sauvegarde en jeu.

Mets le jeu à jour même si tu joues déjà en français ou en anglais. La v152 corrige un écran noir après la victoire quand le journal contient beaucoup de quêtes. Le français et l’anglais partagent un nouveau patch. Les trois autres langues ont chacune le leur. Changer uniquement la langue de l’émulateur risque de mélanger les langues.

[Accueil](FRANCAIS.md) · [Installation](INSTALL.md#français) · [Vocations et sorts](VOCATIONS.md)

[Butins et vol](BUTIN.md) · [Recettes](RECETTES.md) · [Boutique VPC](VPC.md) · [Réputation](VPC.md#rep) · [Invités](VPC.md#vip)

### v0.11.19 · Version 151 · 32 quêtes actives

- Tu peux désormais suivre **32 quêtes à la fois** au lieu de 8. Les quêtes normales et additionnelles partagent ces places. Tu gardes tes quêtes en cours et leur progression.
- Quand le journal est plein, le jeu refuse la 33ᵉ quête. Rends une quête pour libérer une place.
- [Le journal](source/journal151.py) conserve le format de 64 Kio et vérifie les données supplémentaires au chargement. Garde une copie de ta sauvegarde d’avant la mise à jour. Les anciennes versions ne lisent que les huit premières quêtes actives. Si tu reviens en arrière, utilise cette copie.

### v0.11.18 · Version 150 · Alternance des icônes en combat, page SELECT avec icônes & défilement, 13 icônes de sorts et 232 icônes d’objets (PR #28, #29, #32 & #34)

- **Alternance des icônes d’effet en combat (PR #28, `source/native/battle_icons150.c` et `source/native/modifiers150.c`)** — Les petits cadres gardent leurs icônes fixes si elles tiennent toutes et alternent proprement (bonus, malus, effets spéciaux) au-delà ; ajoute **Icônes d’effet** (`Fixes / 1 s / 2 s / 3 s`, `2 s` par défaut) et **Alternance** (`Par cadre / Ensemble`, `Par cadre` par défaut) à la page Combat des Modificateurs (avec section `.rest` à `0x027C0D50` préservant intégralement `looks.py` à `0x027CFD70`).
- **Page `SELECT` enrichie avec icônes et défilement (PR #29, `source/native/effects151.c`, `source/battle_popup.py` et `source/native/modifiers151.c`)** — Recompilation Thumb de la page `SELECT` dans le même bloc `0x027D5000..0x027D8000` (aucune croissance d’`autoload[7]` ; +4 Kio dans le tampon de combat via `0x023D5A3C` `0x1D000 -> 0x1E000`), ajoutant les icônes devant chaque colonne et effet (Équipe et Ennemis), une colonne Soins magiques (Charme dessous), les coups de grâce en or en premier, le défilement horizontal fluide sans déchirure des noms complets et **Défilement** (`Non / Lent / Normal / Rapide`, `Normal` par défaut) dans Modificateurs.
- **Treize familles d’icônes de sorts redessinées (PR #32, `source/spell_icons.py`)** — Icônes 10×10 redessinées dans `water/qmark.bin` pour Crame, Kill, Antipoison, Stimulation, Cocorico, Rappel, Mégaprotection, Altération, Confusion, Torpeur, Antimagie, Illusion et Intervention divine (variantes supérieures et anglaises incluses), en conservant les icônes originales du mod pour tous les autres sorts.
- **Ensemble complet des 232 icônes d’objets 10×10 redessinées (PR #34, `source/item_icons.py`)** — Icônes 10×10 redessinées pixel par pixel pour les 220 objets restants dans `water/qmark.bin` (complétant les 12 premières de la version 149), sans mémoire supplémentaire. Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces quatre PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.17 · Version 149 · Icônes d’effets en combat, petites icônes de vocation & boutons L/R, descriptions claires, 12 icônes d’objets et 15 cheveux/peaux (PR #26, #27, #30, #31 & #33)

- **Icônes dédiées à chaque effet en combat (PR #26, `source/battle_icons.py` et `source/native/battle_icons149.c`)** — Remplacement en place dans `water/btl1..6_{fr,en}.bin` (sans mémoire supplémentaire) par un rendu Thumb indépendant de la position et des icônes 8×8 dessinées pixel par pixel pour chaque bonus/malus, niveau de Tension, Force et effet spécial.
- **Petites icônes de vocation redessinées et finition de la page Compétences (PR #27, `source/native/bars110.c` et `source/mod.py`)** — Refonte des 12 petites icônes 9×9 dans `water/qmark.bin` et recompilation Thumb de `bars110.c` (`-DBUILD=149`) pour la fenêtre « Expérience acquise » et la page des points de compétence ; déplacement de « (Max. N) » / « (Max N) » au-dessus des points attribués et remplacement de « L/R » par les boutons bleus L et R du jeu autour de la vocation (avec correctif de palette 14 Main/Sub et fond transparent dans `TILES149`/`PAINT149`/`COLOURS149`).
- **Descriptions bleues claires et centrées pour les sorts et aptitudes (PR #30, `source/descriptions.py`)** — Reformulation en texte clair centré sur la 4e ligne dans `data/prm/actexp.gp2` (FR et EN) et correction des formules de Lame du vent, Tir croisé, Lame miraculeuse et Coup du sort.
- **Douze icônes d’objets courants redessinées (PR #31, `source/item_icons.py`)** — Icônes 10×10 redessinées pixel par pixel dans `water/qmark.bin` (Herbe médicinale, Remède puissant/spécial, Herbe curative, Herbe de lune, Feuille/Rosée d’Yggdrasil, Eau magique/sacrée, Aile de chimère, Mini médaille et Graine de vie).
- **15 couleurs de cheveux et 15 teintes de peau (PR #33, `source/looks.py`)** — Ajout de 5 couleurs de cheveux (noir, blanc, châtain clair, roux, blond clair) par recoloration dynamique de la palette grise et de 7 teintes de peau (1 plus claire, 6 plus foncées) via tables étendues et bit 7 rétrocompatible dans la création, chez Tulipe et dans le Relooking (`ARM9`, `ov009`, `ov015`, `ov023`, espaces libres d’`autoload[7]`, `bg_cm_hc/sc.gp2`, `str_cm.gp2`). Merci à [@simplysanatori](https://github.com/simplysanatori) pour ces cinq PR ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.16 · Version 148 · Barre des noms à 5, barres PV/PM d’origine, 10 correctifs 5/6 et finition SELECT (PR #22, #23 & #24)

- **Barre des noms pleine largeur à 5 et barres PV/PM d’origine (PR #22, `source/name_bar.py` et `source/native/name_bar148.c`)** — Unification des quatre barres hors combat (`FIELD` dans `ov002`, `RAISED` dans `water/qmark.bin`, et les petites barres dans `ov003` et `water/walk6.bin`) via un code Thumb partagé dans `RAISED` (sans mémoire supplémentaire). Les cinq cartes remplissent toute la largeur de `256 px` (`51/52 px` chacune) et les barres PV/PM à cinq et six reprennent exactement les couleurs bleu/orange du jeu d’origine.
- **Dix nouveaux correctifs de parité à 6 membres (PR #23, `source/party_checks.py`)** — Correction des dégâts de poison, marais et sols blessants pour tous les membres (dont la correction des dégâts doublés/triplés en marais sur les personnages 5 et 6) ; rafraîchissement immédiat de la couleur du nom et des PM après un soin/rappel en menu (`ov002`) ; extension du comptage d’objets portés/équipés, consommation à l’Alchimarmite, retrait d’équipement de quête, distribution des objets, limites d’achat boutiques/VPC (`ov004`) et Adresse d’attaque préemptive (`ov017`) aux six héros ; détection du niveau 99 pour la renouvocation et correctif hors limites à l’Abbaye (`ov003`) ; et disparition dans la lumière de tout le groupe avec Téléportation, Évac’ et Ailes de chimère (`ov017`).
- **Page `SELECT` sans flash et liste Équipement à 5 (PR #24, `source/native/effects148.c` et `source/battle_cards.py`)** — Mise à jour différentielle directe des tuiles (`change()`) supprimant le flash d’une image sur les transitions ; liaison `ov000 @ 0x02176458` (`new_orders()`) fermant proprement `SELECT` et restaurant les cartes avant le tracé du menu d’ordres suivant ; et centrage de la liste `Divers → Équipement` en combat à cinq (`water/btl5_{fr,en}.bin`) pour que les cinq noms tiennent dans la fenêtre. Merci à [@simplysanatori](https://github.com/simplysanatori) pour les PR #22, #23 et #24 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.15 · Version 147 · Menu Modificateurs optionnel dans Divers (PR #21)

- **Menu Modificateurs dans `Divers` (PR #21 / Issue #20, `source/native/modifiers147.c` et `source/modifiers.py`)** — Ajoute sous Transmog dans `Divers` une page Modificateurs optionnelle dans les fenêtres et la police du jeu (FR & EN), avec toutes les lignes sur Normal par défaut :
  - **Gains** : Exp. (`Rien`–`3x`), Or (`Rien`–`3x`), Objets % (`Rien`–`Tout`), Objets # (`Rien`, `1x`–`8x`).
  - **Vitesse** : Combat (`1x`–`3x`, en exécutant la phase 8 nativement sans dérégler les horloges, `v134`/`v142` ni `SELECT`, avec arrêt immédiat si un bouton est pressé), Marche (`1x`–`3x`, hors cinématiques sous contrôle du joueur), Messages (`Normal` = vitesse Water’s Edition, `Rapide`, `Direct`).
  - **Combat** : Difficulté (`Auto` = équilibrage v129, `Origine`, `Difficile` = niveau 6 membres), Rencontres (`Normal`, `Calme`, `Non` en préservant les monstres d’histoire).
- **Sauvegarde rétrocompatible et empreinte mémoire propre** — Enregistre les 9 choix (`0 = Normal`) dans les octets libres `0x74B8–0x74C0` de `DQ9W6SV1` (couverts par le CRC-32 existant, séparés de Transmog en `0x74E4`), masque l’entrée et force Normal en multijoueur, et se loge dans les espaces libres existants (`autoload[7]` inchangé à `0x027D8000`) ainsi que `ov002` avant `ov007`. Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #21 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.14 · Version 146 · Page d’effets SELECT intégrée au menu de combat (PR #19)

- **Page `SELECT` intégrée au menu de combat (PR #19, `source/native/effects146.c` et `source/battle_popup.py`)** — Remplace l’ancienne fenêtre `SELECT` par une page dessinée dans la police du jeu. Les cadres de l’équipe restent à l’écran (noms, vocations et niveaux préservés par découpe WIN0) tandis que la partie droite affiche les cinq statistiques (`Atq.`, `Déf.`, `Agi.`, `Chm.`, `PMg.`), la `Tension` et chaque effet actif avec les tours restants en petits chiffres, en alternant proprement si les effets dépassent une ligne.
- **Cadres ennemis et deuxième page** — Changer d’onglet affiche des cadres ennemis assortis sur le fond bois du combat avec les vrais noms du combat (comme « Gluant A », coupés sur deux lignes si longs) et ajoute une deuxième page (`Ennemis 2`) lorsqu’il y a plus de six ennemis.
- **Ouverture en une pression pendant le tour et fermeture auto** — `SELECT` s’ouvre aussi d’une seule pression pendant le déroulement d’un tour (avec un bandeau supérieur), reste synchronisé en direct sans spoiler via la v142 et se ferme automatiquement au retour des ordres ; la restauration sélective VRAM préserve les tuiles mises à jour entre-temps. Compilé à `0x027D5000–0x027D8000` (`autoload[7] <= 0x027D8000`) avec tampons libérés en fin de combat. Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #19 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.13 · Version 145 · Cadres de combat, changement d’arme, crash meneur K.O. et icônes de vocation (PR #17 & #18)

- **Menu de combat après changement d’arme et fenêtre `SELECT` (PR #17)** — Copie des icônes d’effets et de la tuile vide vers `0x0620B4C0–0x0620B800` pour que l’ouverture de six fenêtres lors d’un retrait/changement d’arme n’écrase plus les cadres, libellés PV/PM, icônes ou la fenêtre `SELECT` ; attente de la fermeture du message de retrait avant `SELECT` et suppression des points magenta aux coins de la fenêtre.
- **Cadres d’équipe en combat et barres fidèles à l’original (PR #17, `source/battle_cards.py`)** — Refonte des 12 bundles `water/btl*.bin` (FR et EN) avec un seul contour blanc et le tour coloré complet : `40/72 px` (taille d’origine) de 1 à 4 membres, `32/63 px` à 5 et `28/51 px` à 6. Restauration de la ligne claire en haut des barres PV/PM sur petites cartes (chiffres recadrés à `0x0660C500`), espacement des icônes de vocation (`0x027B3560`) et placement du niveau pour 1 ou 2 vocations.
- **Icônes de vocation fidèles à l’original (PR #18)** — Restauration des nuances et du centrage des 12 icônes de vocation en couleur sur le terrain (`0x027B3900`), en combat et dans le Journal d’aventure, avec recoloration d’Armagicien, Paladin, Sage, Sommité et Ranger depuis `windata3.bncg`.
- **Plantage meneur K.O., oublis à 6 membres et JIT ARM 64 bits (PR #17)** — Correction du plantage après victoire quand le meneur est K.O. et que le personnage 5 ou 6 suit (`ARM9 @ 0x02010848`) ; ajout de `FIELD145` (`140 o` à `0x027CCE00`) étendant la récupération PV/PM en marchant (12 compteurs), quatre conditions d’événements et l’EXP de Divination aux six membres ; correction des trois boucles `ov023` de fin de combat et de coffre ; remplacement de tous les `0xE320F000` de keystone par `mov r0, r0` (`0xE1A00000`), corrigeant les plantages sous le JIT ARM 64 bits de melonDS (Android). Merci à [@simplysanatori](https://github.com/simplysanatori) pour les PR #17 et #18 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.12 · Version 144 · Cinq correctifs de combat pour les personnages 5 et 6 (PR #16)

- **Cinq vérifications de combat (`ov000`, `ov024`, `ov025`, 140 octets en place, PR #16)** — Extension de cinq contrôles limités à `0–3` pour inclure les personnages 5 et 6 (`233` et `234`) :
  - **Aggro / colère ennemie (`ov024 @ 0x021ED110`)** : les actions des personnages 5 et 6 peuvent déclencher l’aggro ennemie (porte amont devant `0x021EB08C`).
  - **Enregistrement des K.O. pour les quêtes (`ov000 @ 0x021558FC`)** : enregistre le type d’arme et l’équipement porté lors des K.O. des personnages 5 et 6 pour les quêtes d’arme / « sans équipement ».
  - **IA Tactique — faiblesses élémentaires (`ov024 @ 0x021FACB8`)** : l’IA Tactique pondère les sorts selon la faiblesse élémentaire de la cible pour les personnages 5 et 6.
  - **IA Tactique — coût réel en PM (`ov024 @ 0x021F88A4`)** : l’IA Tactique vérifie le vrai coût en PM (lancement gratuit et réduction `-25 %`) au lieu du coût de base.
  - **Flèche d’action bleue (`ov025 @ 0x021DF87C`)** : affiche la flèche d’action des personnages 5 et 6 en bleu allié au lieu du rouge ennemi.
  Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #16 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.11 · Version 143 · Correctif des objets de combat pour les personnages 5 et 6 (PR #15)

- **Consommables de combat et casse de la Bague de prière (`ARM9 @ 0x020DDB70`, PR #15)** — Correctif en place de 36 octets dans `0x020DDB48` acceptant les identifiants `233` et `234` (personnages 5 et 6) en plus de `0–3`, afin que les consommables utilisés en combat quittent bien leurs poches et que la **Bague de prière** équipée applique son risque normal de casse (`25 %`), tout en laissant intacts les objets clés et réutilisables (comme la **Pierre philosophale**).
- **Équipements utilisables dans le menu Objets en combat (`ov000 @ 0x02171C14`, PR #15)** — Correctif en place de 36 octets dans `0x02171C04` lisant l’identifiant d’acteur en octet non signé (`and r4, r0, #255`, corrigeant `233 → -23`) et acceptant `233` et `234` en plus de `0–3`, pour afficher les équipements utilisables équipés (comme la **Bague de prière**) dans le menu **Objets** en combat des personnages 5 et 6. Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #15 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.10 · Version 142 · Synchronisation des buffs en combat, parité 6 alliés et barre des noms

- **Synchronisation des buffs en combat (Version 142)** — Extension d’`autoload[7]` de `+32 Kio` (`0x027B0000..0x027D5000`, `44 Kio` de réserve libre conservés) et compilation de `native/battle142.c` (`0x027CD000..0x027CF1E0`, BSS `0x027D0000..0x027D4D58`) avec redirection en place de 4 `BL` dans les 12 bundles `water/btl{1..6}_{fr,en}.bin`. Le miroir `disp_snap[16][0x80]` fige l’état de début de tour, enregistre les différences par `ResultNode` (`ov000@0x0215CCBC`) et fin d’action (`ov000@0x02157E10`) et ne les applique qu’au moment de l’impact (`ov025@0x021DAD9C`) ou du passage à l’action suivante (`ov025@0x021DEF38`), supprimant les spoilers dans les micro-icônes et l’inspecteur `SELECT`.
- **Parité complète des alliés 5 et 6 en combat (Version 142)** — Correction de `101` tests `cmp #3` restants et `12` hooks dédiés dans `ov000`, `ov024` et `ov025` (`+0 o` sur les overlays) : Abnégation/Souffre-douleur, Coups de grâce coopératifs et individuels, correctif hors limites Contre/Déflexion/Écran de brume/Riposte, expiration du Charme, gestion des PM ≥ 255 / réduction de coût / Or / consommables, passifs d’armes/équipement/parchemins, somme des niveaux pour Éclair électro, redirection multi-coups après K.O., enveloppe IA Tactique/invités prioritaire sans débordement de pile, et sons/animations/pluriels `ov025`.
- **Correction de la barre des noms (Version 142, PR #14)** — Ajout de `bar142` (`0x027CCD00` + branchement à `0x02020AB0`) réinitialisant la barre des noms de l’écran du haut au retour de « Toute l’équipe », Équipement, Caractéristiques, Résultats des combats ou Transmog. Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #14 ! Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.9 · Versions 139–141 · Relooking, Transmog global, deux vocations dans « Toute l’équipe » et correctif Armagicien

- **Deux vocations dans « Toute l’équipe » — Layout 3 (Version 141, PR #13)** — Compilation de `native/overview141.c` dans `ov002` (`0x021763C0..0x021773C0`, zéro BSS, taille d’overlay inchangée) affichant vocation principale et secondaire, niveaux et réincarnations séparés par une barre de la couleur du personnage (FR/EN), avec largeurs dynamiques 8/6/5 tuiles. Merci à [@simplysanatori](https://github.com/simplysanatori) pour #11 et la PR #13 !
- **Passif Armagicien sur les coups à 0 dégât (Version 141, #12)** — Compilation de `native/arm141.c` dans `autoload[7]` (`0x027C0A80..0x027C0F80`, zéro BSS) autour de `impact()` (`0x027C8264`) afin d’appliquer les `+20 %` de Puissance magique même sur un coup physique touché à `0` dégât de base face à une forte Défense, tout en laissant à `0` les ratés, esquives, parades, invulnérabilités, *Tonnerre divin* / *Coupe claire* manqués, ennemis de métal et immunités élémentaires. Merci à [@simplysanatori](https://github.com/simplysanatori) pour #12 !
- **Transmog global depuis l’Armoire (Version 140)** — Compilation de `native/transmog140.c` dans `autoload[7]` et `ov005`, ajoutant **Divers → Transmog**, la bascule **START** dans Équiper, l’aperçu 3D rotatif, **Masquer le casque / Retirer transmog / Tout retirer**, le rendu 3D global (terrain, auberge, cinématiques, combat, menus) et la sauvegarde rétrocompatible `DQ9WTMG1` (`+0x74E4`).
- **Relooking chez Bérangère (Version 139)** — Compilation de `native/makeover139.c` dans `autoload[7]` et `ov009`, ajoutant l’option bilingue **Relooking** / **Makeover** dans `data/bin/menu/bm_lui.gp2` pour les 1 à 6 personnages actifs avec l’éditeur 3D complet et le déséquipement automatique des pièces incompatibles avec le sexe choisi. Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). [Guide d’installation](INSTALL.md#français)

### v0.11.8 · Version 138 · Correctif Superéclair, couleurs de menus, Divination et fenêtres 5/6

- **Correctif des dégâts de Superéclair / Zapple (#10)** — Déplacement de Superéclair (`aid = 947`) de `did = 133` vers l’identifiant libre `did = 142` dans les cinq tables `actdt_b_*.nat` et relocalisation de sa fiche (`95–340 ± 12`, `PMag 110–999`) en fin de `actdamage_b.nat` (taille exacte conservée, table strictement triée). Auparavant, `0x02079EF0` consultait `actdamage_a.nat` en premier et tombait sur Rosée d’Yggdrasil (`did = 133`, `999–999` fixe). Aucun autre sort custom (`946`, `948–955`) n’était en collision. Merci à [@yungcesco](https://github.com/yungcesco) pour l’Issue #10.
- **Couleurs de menus et Divination à 5–6 membres (PR #9)** — Intégration de `edits138` (`COLORS138` en `0x027CCC00`, 172 o) : couleurs de PV par ligne dans la barre des noms, cadres `233`/`234` dans Équipement et Attributs, bordures `ACTOR_RGB` dans Toute l’équipe (`ov002`) et Points de compétence (`ov013`, même taille compressée), et Divination du prêtre (`ov003`) lisant la liste à 6 membres de l’église.
- **Fenêtres et textes ajustés à 5–6 membres (PR #9)** — Intégration de `windows138` (`ICON138` en `0x027CCCB0`, `LAYOUT138` en `0x02175530`) : boîte Statut de l’église agrandie, colonnes dynamiques 6/5 tuiles de Toute l’équipe avec fermeture propre des 6 colonnes et découpe anglaise propre, plus barre des noms à 5/6 (icônes, 1er chiffre du niveau en anglais, ligne blanche et espacement de la 2e vocation). Vérifié sur DeSmuME et melonDS 1.1 (8 Mio, JIT désactivé). Un grand merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #9 ! [Guide d’installation](INSTALL.md#français)

### v0.11.7 · Versions 133–137 · Apparence d’équipement 5/6, alchimie depuis l’équipé et buffs rapides

- **Apparence d’équipement des personnages 5 et 6 (v137, #8)** — Extension des deux boucles de sortie du menu Équipement (`ov017 @ 0x021A1738` appelant `0x0218F5A4` et `ARM9 @ 0x020732CC` appelant `0x02073250`) via deux steppers de 16 octets dans `CODE2` (`0x027CC960` / `0x027CC970`) afin que les acteurs `233` et `234` reconstruisent immédiatement leurs modèles 3D et rafraîchissent leurs palettes peau/cheveux/yeux à la fermeture du menu Équipement. Vérifié sur DeSmuME et melonDS 1.1 (changement simultané des 6 persos, solo, touches réelles, 0 octet de fuite). Merci à [@Gamerdude535](https://github.com/Gamerdude535) pour l’Issue #8.
- **Alchimie depuis l’équipement porté et finition UI (v133, v134, v136)** — Reconstruction d’`ov006` (`native/alchemy136.c`) permettant d’alchimiser par recette un équipement non maudit porté par l’un des 6 personnages actifs, avec fenêtre de confirmation Oui/Non bilingue et ré-équipement automatique si l’objet créé est compatible. Liste des recettes épurée (alignement vanilla, `■` vert pour le Stock Sac + poches des 6 alliés) et bandeau en fenêtre 13 (`É:N` bleu, `Stock:M` vert, `Inédit` doré strictement réservé aux recettes exclusives à l’alchimie).
- **Accélération des buffs, débuffs et expirations à 6 en combat (v134)** — Extension d’`ov025` (`native/battle_buff_speed134.c`) accélérant d’environ 3× à 4× les buffs, débuffs et expirations tout en conservant le planificateur séquentiel natif et des attaques, sorts offensifs, soins, résurrections, Fuite et scripts d’histoire 100 % d’origine.
- **Caméra 1 groupe de Crame / Sizz (v135)** — Insertion des trois opcodes d’isolation d’un groupe dans `data/skill/actspl.nsarc/sp954.bact` pour cadrer uniquement le groupe ciblé lors des dégâts de Crame. [Guide d’installation](INSTALL.md#français)

### v0.11.6 · Versions 131–132 · Correctif nouvelle partie Aquila, pools en heap étendu et badges d’alchimie

- **Softlock du combat tutoriel avec Aquila (v132, correctif urgent de la v0.11.5)** — Mise à jour de `GET_PARTY_LIST` (`0x023D53E8` → `0x027CC900`) pour utiliser la liste native dès que `native_count > SIDE_count`, afin que les alliés temporaires scénarisés comme Aquila (acteur 1) reçoivent leur `OK!` au premier combat. Vérifié de la création du héros jusqu’à l’Observatoire en français et en anglais.
- **Pools de scènes dans le heap étendu (v132, #7)** — Redirection des six allocateurs de pools de scènes d’`ov017` (`0x021A065C`, `0x021A0820`, `0x021A09F4`, `0x021A0C38`, `0x021A0DFC`, `0x021A0FD0`, 492 Kio) vers `MODEL_ALLOC` (`0x023DC2C0`) dans le heap étendu 8 Mio de 3 068 Kio, avec repli automatique en 4 Mio. Vérifié sur les 6 modes de scènes (`0..5`), l’Oubliette N-4 (marge libre du *root heap* passée de 3,5 Kio à 623 Kio) et 0 octet de fuite sur DeSmuME et melonDS 1.1. Merci à [@brschlegel](https://github.com/brschlegel) pour l’Issue #7.
- **Indicateurs d’alchimie et cohérence 6 personnages (v131)** — Extension d’`ov006` via `native/alchemy131.c` : badges déjà créé (`★`), équipé (`É` doré) et en poche (`■` bleu ciel) sur les 6 alliés, bandeau bilingue en fenêtre 13 (`★Créé`/`Inédit`, `É:N Inv:N Sac:N`), et comptage/consommation des ingrédients sur les 6 membres actifs. [Guide d’installation](INSTALL.md#français)

### v0.11.5 · Version 130 · Correctifs combats, tactiques et textures

- **Freeze en combat avec un invité du scénario (#3, PR #5)** — Protection contre le déréférencement `NULL` dans les jets de parade et d’esquive lorsqu’un monstre attaque physiquement un invité (acteur 206), corrigeant le freeze sous melonDS 1.1. Merci à [@simplysanatori](https://github.com/simplysanatori) pour la PR #5.
- **Softlock Réflexion (*Bounce*) / *Reverse Cycle* en zone (#4)** — Déplacement des files et listes d’acteurs Réflexion et Couverture vers des tampons de 16 entrées en mémoire résidente (fin de la collision avec `saved_task`), ajout de bornes et correction de 12 contrôles d’alliés oubliés dans `ov024` et `ov025`.
- **5e et 6e alliés sous Tactique en combat (#6)** — Correction de neuf boucles héritées à quatre membres dans `ov000` afin que les 5e et 6e personnages agissent proprement sous toutes les tactiques et se réinitialisent à l’annulation.
- **Curseurs Tactique et textures réordonnées (#6)** — Alignement exact des curseurs sur les cellules 18 à 20 (boutons Couleur lignes 5–6 et Confirmer, FR et EN) et correction des descripteurs VRAM dans `ov017` pour les alliés 233/234 placés en emplacements 1 à 3.
- **Standard double émulateur** — La v130 est vérifiée sur **DeSmuME** et **melonDS 1.1 (8 Mio, JIT désactivé)** avec équipe réordonnée à six, combat avec invité scénario et sorts de zone réfléchis. [Guide d’installation](INSTALL.md#français)

### v0.11.4 · Version 129 · Difficulté dynamique

- Les statistiques des ennemis dépendent désormais du nombre de membres permanents au début du combat. [Paliers et exemples](#équilibrage-des-ennemis)
- Le format des sauvegardes reste compatible. Installe la mise à jour à partir du jeu d’origine et reprends ta partie depuis le journal. [Guide d’installation](INSTALL.md#français)
- Sur DeSmuME et melonDS, les essais guidés ont couvert 56 cartes et 15 lieux de quêtes de fin de jeu. Ces derniers utilisaient une fin débloquée artificiellement. Le scénario après le générique reste à vérifier de bout en bout.

### v0.11.3 · Prise en charge des ZIP dans l’assistant

- Choisis le jeu européen d’origine au format `.nds` ou un ZIP contenant un seul `.nds`. Tu peux déposer le ZIP du jeu et celui de l’émulateur officiel ensemble ou les sélectionner séparément.
- Si l’archive est illisible, l’assistant explique comment procéder. Il vérifie toujours le jeu complet avant d’appliquer le patch.
- Cette mise à jour de l’assistant conservait la **version 128**. [Guide d’installation](INSTALL.md#français)

### Version 128 · Sorts en secondaire et coûts en PM

- En secondaire, le Sage apprend Pluie de météorites au niveau 46 et Météore au niveau 72, le Mage apprend Fournaise au niveau 66 et le Prêtre apprend Vent émeraude au niveau 68. Équipe la vocation concernée en secondaire pour rattraper les sorts manqués. Les sorts acquis restent disponibles.
- Antisort coûte 5 PM, Pyroforce 4, Solo d’enfer et Mot juste 2 chacun, Grosse claque 1. Fauche et Reconversion restent gratuites. Autographe conserve son coût en or.

### Version 127 · Correctifs des vocations

- La **vocation secondaire** attribue désormais les bons bonus à la puissance magique et aux soins magiques. Un Mage de niveau 99 en secondaire apporte désormais 110 points de puissance magique. Le jeu recalcule les bonus dès le chargement d’un journal existant.
- **Reconversion** conserve la proportion exacte de PV et de PM lors d’un changement de principale ou de secondaire. Les allers-retours ne coûtent plus de points à cause des arrondis, même après une sauvegarde. Les pertes des anciennes versions restent à récupérer en jeu.
- Les **tests** ont couvert les 1 188 combinaisons de vocation et de niveau, un combat à six avec montées de niveau sous DeSmuME et la reprise du journal de DeSmuME sous melonDS.

### Doubles vocations

**Six personnages peuvent désormais progresser ensemble dans les douze vocations.** Chacun peut monter deux vocations à la fois, profiter de leurs deux passifs et choisir entre deux coups de grâce. Les articles débloqués à la VPC hors ligne restent disponibles à mesure que ta réputation augmente.

**Mise à jour depuis une version précédente** · Applique le nouveau patch une seule fois à ta copie européenne d’origine. Fais une copie de ta sauvegarde en jeu et charge-la depuis l’écran titre. Un ancien état instantané de l’émulateur peut rétablir le code d’une version précédente.

### Compatibilité

**melonDS 1.1 Water pour Windows x64** est pris en charge avec le profil **8 Mio**, le rendu logiciel et le JIT désactivé. Un parcours guidé sur ce profil a couvert 61 visites sur 56 cartes et 122 cycles d’ouverture et de fermeture du menu. Les vérifications ont aussi porté sur DeSmuME. Certaines séquences du scénario, combinaisons de quêtes et variantes d’antres restent à tester.

### Nouveautés depuis la v0.10.0-beta.4

| Version | Changements |
| --- | --- |
| 185 | Quand une Force (comme Pyroforce) va à tout le groupe, le combat montre de nouveau chaque allié, l’un après l’autre. Depuis la version 134, on ne voyait que le premier. |
| 184 | En *Équil.+* et *Reimagined*, les mains nues ont 1 point d’attaque en plus par niveau de la vocation actuelle. |
| 184 | Dans ces deux difficultés, chacun des quatre coups de Glace pilée fait 50 % des dégâts d’une attaque au lieu de 30 %. |
| 183 | En *Équil.+* et *Reimagined*, les Troubadours, Armagiciens et Sommités peuvent utiliser deux fouets. Tous ceux qui peuvent utiliser des griffes peuvent en utiliser deux, avec 75 % des dégâts par main. Les griffes ne vont plus avec d’autres armes. Si quelqu’un a les deux, la seconde arme retourne dans le sac. |
| 182 | Avec un boomerang dans chaque main, le second part dès que le bras gauche se lance vers l’avant, et traverse les ennemis de droite à gauche. |
| 181 | En *Équil.+* et *Reimagined*, les techniques qui utilisent l’attaque mais ne frappent qu’avec l’arme principale, comme Multicoupe, Coup miraculeux et Danse de l’éventail, profitent aussi de la deuxième arme. Elles font jusqu’à 50 % de dégâts en plus, ou jusqu’au double avec Ambidextrie. Quand une technique frappe plusieurs fois, un coup sur deux a les effets de la deuxième arme. Multicoupe a aussi le mouvement d’Attaque du faucon maintenant. |
| 180 | Expervescence, le coup de grâce de l’Armagicien, sert maintenant aussi pendant le combat. En *Équil.+* et *Reimagined*, chaque Force (comme Pyroforce) de l’Armagicien qui l’a utilisé va à tout le groupe pendant les trois tours suivants. Le bonus d’expérience reste. Un nouveau message en combat annonce ces trois tours. |
| 179 | Pille-dépouille, le coup de grâce du Voleur, sert maintenant aussi pendant le combat. En *Équil.+* et *Reimagined*, le Voleur qui l’a utilisé ignore toutes les immunités pendant les trois tours suivants, même celles des boss. Un ennemi qui évite normalement le sommeil, la confusion, la paralysie ou l’étourdissement plus d’une fois sur deux ne les subit qu’une fois chacun, pendant un tour. L’objet reste garanti, et la mort instantanée ne marche toujours pas sur les boss. Un nouveau message en combat annonce ces trois tours. |
| 179 | En *Équil.+* et *Reimagined*, les 15 % de chances en plus du Voleur pour les altérations et les baisses de statistiques comptent aussi pour les aptitudes, comme Dague toxique. Elles ne comptaient que pour les sorts. |
| 179 | Avec deux armes, Coupe franche et Persécutter frappent avec les deux en *Équil.+* et *Reimagined*, et les coups en plus de l’équipement comptent. |
| 178 | En Équil.+ et Reimagined, Corvus (à son second combat), Tyrannomort, Grizius, Mortamor, Rhapthorne et Nokturnus ne frappent plus le mauvais personnage, ni eux-mêmes, quand ils passent à d’autres techniques pendant un tour. |
| 177 | Dans Reimagined, le Prêtre peut aussi utiliser Divination en combat, pour 4 PM. Elle révèle ce que fera un ennemi au prochain tour. |
| 176 | Les clients de l’auberge d’Ablithia sont des personnages en 3D comme ton équipe, et tes compagnons ne sont pas visibles dans leurs chambres. Hommes et femmes ont des noms et des titres qui leur vont, avec des majuscules en anglais. |
| 175 | Dans Reimagined, chacun des cinq premiers boss de l’histoire a [une tactique qui demande une réponse](#les-cinq-premiers-boss-de-lhistoire-dans-reimagined), et de nouveaux chiffres. Blaisephème passe entre les postures de six vocations, avec un message et une couleur pour chacune. Rien ne change dans les trois autres difficultés. |
| 174 | Dans 20 pièces de l’auberge d’Ablithia, Caractéristiques, Équiper et Transmog ne bloquent plus le jeu. |
| 173 | En français, en espagnol et en italien, la page Tactique n’est plus couverte de lignes blanches avec une grande équipe. |
| 172 | L’éclat derrière les dégâts brille quand un coup fait au moins 50 % de dégâts en plus à cause de la famille de l’ennemi ou de sa faiblesse à un élément, dans les quatre difficultés. |
| 171 | En Équil.+ et Reimagined, six personnages rencontrent plus d’ennemis dans les combats normaux : au moins deux de plus qu’à quatre, et sept au maximum. Les boss et les coffres-monstres ne changent pas, et il n’y a pas plus de gluants métalliques. |
| 170 | En Équil.+ et Reimagined, le second allié touché par un bonus du Troubadour ou un soin du Prêtre est maintenant montré comme le premier. Un bonus sur un allié qui l’a déjà au niveau maximal fait repartir sa durée du début. Entre alliés au même niveau augmenté, le second bonus du Troubadour va à celui dont le bonus se termine en premier. |
| 169 | Les icônes d’effet ne restent plus sur l’écran du bas après un combat. Elles disparaissent en même temps que les cadres. |
| 168 | Les descriptions de Porte et pique et de Coup de l’assassin indiquent leurs 13 % de mort instantanée, comme celle de Flèche magique. |
| 167 | Avec deux armes, l’attaque montrée dans les menus et les boutiques compte aussi la deuxième. Un bouclier à sa place montre moins d’attaque et plus de défense. En combat, chaque arme utilise maintenant le bonus d’aptitude de son propre type. |
| 166 | La page Tactique montre la bonne icône de vocation pour le cinquième et le sixième membre à rejoindre l’équipe, quelle que soit leur place, et les icônes sont en couleur. Dans les boutiques, la ligne sous Attaque et Défense ne coupe plus le premier nom avec cinq ou six personnages. |
| 165 | Recruter quelqu’un chez Bérangère ou faire un relooking ne mélange plus les couleurs du groupe. Des visages, casques, boucliers et armes pouvaient devenir noirs ou prendre les couleurs de quelqu’un d’autre. |
| 165 | Pluie bénéfique a de nouveau sa propre phrase en combat. Depuis la v0.11.30, c’était celle de la fin de Soins réguliers. |
| 165 | L’attaque où un moaï mutant, un moaïaïaï ou un gluant ténérium écrase l’équipe a aussi de nouveau la sienne. C’était celle de Brise-force. |
| 165 | Les personnages de l’histoire qui se battent à tes côtés participent de nouveau aux scènes. Ils regardaient parfois du mauvais côté, comme dans la maison du maire, et pouvaient rester en arrière quand une scène déplaçait le groupe. |
| 165 | Ils récupèrent de nouveau leurs PV quand le jeu soigne le groupe. S’ils sont tombés au combat, une scène peut de nouveau les relever. |
| 165 | Les bulles de quêtes au-dessus des gens bougent au même rythme que la bulle du jeu. |
| 165 | Le parchemin d’une bibliothèque avec une nouvelle recette est en haut du meuble et bouge de la même façon. Marqueurs, à la page Alchimie des Modificateurs, le désactive. |
| 165 | La bulle du jeu ne se voit plus derrière une bulle de quête. |
| 164 | Dans les Caractéristiques, les pages Sorts et Aptitudes disent ce que fait chaque ligne et combien de PM elle coûte. Tu choisis avec Haut et Bas ou en touchant une ligne, donc le zoom n’y marche plus. Le Prêtre, le Mage et le Sage ont une deuxième page de sorts. |
| 164 | Les dix sorts ajoutés (Éclair, Superéclair, Mégaéclair, Crame, Supercrame, Fournaise, Météore, Pluie de météorites, Vent émeraude et Ultratornade) ainsi que Flau (DE) et Morte multipla (IT) affichent leurs noms et icônes exacts sur la page Sorts des Caractéristiques dans les cinq langues. |
| 164 | Les nuages ne sont plus des carrés blancs quand tu survoles l’Observatoire dans l’introduction, et les coffres bleus ne sont plus blancs ensuite. |
| 164 | Tous ceux qui te suivent gardent le rythme quand Marche est au-dessus de 1x, aussi les personnages de l’histoire et les équipiers de l’hôte pendant une visite. Ils pouvaient rester coincés sous le sol. |
| 164 | Les montées de niveau annoncent aussi les sorts que la seconde vocation apprend, et son aptitude dans Reimagined. |
| 164 | Les dégâts de Trou d’air arrivent maintenant après le vent. |
| 164 | Jusqu’à six consoles peuvent jouer ensemble avec six personnages en tout. La difficulté et les Modificateurs de l’hôte comptent pour tout le monde (bloqués pendant la visite puis restitués), les secondes vocations et tout le mod fonctionnent ensemble, les blocages/désynchronisations sont corrigés et toutes les consoles doivent avoir la même version. |
| 163 | Correction du blocage en combat de la v0.11.30 lors de la fusion en Aggluantin / Roi gluant et des transformations de monstres (`ov025 @ 0x021E75A4–0x021E778C`, Issue #70) en restaurant `ov025` `0x021E75A4–0x021E778C` et en déplaçant la routine main gauche de `dual_others.py` (488 o) vers `0x021F00D8–0x021F02C0` (0 octet de RAM supplémentaire, cinq langues). |
| 162 | La difficulté des Modificateurs a quatre choix : Origine, Équil. (Équilibré), Équil.+ (Équilibré+) et Reimag. (Reimagined). Les anciennes sauvegardes sont sur Équil.+, même si elles étaient sur Origine, ou sur Reimag. si elles étaient sur Difficile. On peut changer à tout moment. [Ce que fait chacun](#quatre-difficultés) |
| 162 | Équil. est le DQ9 Balance Update Patch (2.2) d’Einlanzer0, sans quelques erreurs, comme Protection au niveau 50 pour les paladins. Il est fait pour quatre héros au plus avec une seule vocation. |
| 162 | Équil.+ part aussi de ce patch, avec en plus les armes, les points de compétence, l’EXP, les butins, les talents passifs et les dix nouveaux sorts de Water, pour six héros avec deux vocations. Les statistiques naturelles, la plupart des coûts en PM, certaines aptitudes et le niveau de la plupart des sorts sont ceux du patch. Le troubadour et la sommité ont plus de force que dans celui-ci. Marque-magot s’apprend avec 42 points dans l’arbre du voleur, à la place de Détectrésor. |
| 162 | Les héros ont moins de PM max. que dans la v0.11.29, dans les quatre difficultés. Ce sont ceux du jeu de base dans Origine et ceux du patch dans les autres. |
| 162 | Les boss d’Équil.+ ont de meilleures stats dès quatre héros (sauf l’attaque), des tours en plus et une IA améliorée. Les cinq premiers ont [leurs propres chiffres](#les-boss-de-lhistoire-dans-équil-et-reimagined) et peuvent frapper plus fort. Les alliés qui suivent une tactique ont aussi une meilleure IA. |
| 162 | Reimag. est Équil.+ avec des boss plus forts. La plupart ont 15 à 25 % d’attaque et de défense en plus, même face à un, deux ou trois héros. Six boss de l’histoire ont d’autres techniques et une seconde moitié de combat : le garde Gouille, le Directueur, le général Mac Assin, le roi Govin, Barbarus et Corvus. Les cinq premiers n’ont pour l’instant que d’autres chiffres. |
| 162 | Certains [talents passifs](VOCATIONS.md#passifs) changent : le guerrier encaisse des coups pour un allié en danger, le gladiateur inflige et subit 10 % de dégâts en plus, et les bonus du troubadour touchent un deuxième allié. |
| 162 | Dans Reimagined, chaque vocation apprend une nouvelle aptitude à un certain niveau. [Les douze](VOCATIONS.md#douze-nouvelles-aptitudes-dans-reimagined) |
| 162 | Deux armes dans Équil.+ et Reimagined : la deuxième prend la place du bouclier et frappe aussi, pour environ la moitié des dégâts. Les voleurs apprennent Ambidextrie avec 100 points dans leur propre aptitude. La deuxième fait alors tous ses dégâts tant que voleur est l’une de leurs deux vocations. Une sauvegarde avec une deuxième arme équipée ne se charge pas dans les anciennes versions. Retire-la avant d’y revenir. |
| 162 | Deux boucliers dans Équil.+ et Reimagined : un paladin peut en tenir un deuxième à la place de l’arme. |
| 162 | Dans les écrans Équiper et Caractéristiques, la première icône montre le type d’arme tenue, comme un poignard, un éventail ou un arc, au lieu de toujours une épée. L’icône du bouclier fait de même tant qu’une deuxième arme est à cette place. Les 11 icônes sont toutes nouvelles. |
| 162 | Quand la difficulté change, tout ce qu’un héros ne peut plus porter va dans le sac. |
| 162 | Les réglages d’une nouvelle partie ont les nouveaux choix de difficulté, et le personnage montre deux épées pour Équil.+ et Reimagined. |
| 162 | La première page de ces réglages, Vitesse des combats, explique le choix dès son ouverture, et plus seulement après un changement. |
| 162 | Les Modificateurs ont une page Alchimie. Ingrédients règle combien d’objets donne un endroit lumineux : 1x, 2x, 4x ou 8x. Le sac contient toujours 99 exemplaires au plus. |
| 162 | Ttes recettes, sur la même page, permet d’utiliser toutes les recettes dans l’Alchimarmite, même inconnues. Avec Non, on retrouve seulement les siennes et celles qu’on a faites. |
| 162 | Sur la page Vocations des Modificateurs, Reimagined commence avec **Toutes** et **Secondaire** sur Histoire. Les vocations avancées ne sont alors disponibles qu’une fois leur quête terminée, et Reconversion et une vocation secondaire se débloquent à l’abbaye des Vocations. Les vocations déjà utilisées restent disponibles. |
| 162 | Les Modificateurs ont une page Acquis pour Équil.+ et Reimagined : Aptitudes, Stats, Passifs et Sorts y sont chacun sur Permanent ou Équipé. [Ce que ça change](VOCATIONS.md#ce-qui-reste-après-un-changement-de-vocation) |
| 162 | Dans Caractéristiques, les sorts, aptitudes et attributs qui ne comptent pas sont en gris. |
| 162 | Dans Équil., Équil.+ et Reimagined, les noms des attributs ont les bons chiffres, comme Soins magiques naturels + 60 au lieu de + 100. L’attribut de la sommité à 32 points y augmente les PM max., pas les PV max. |
| 162 | Quatre difficultés au choix (*Origine*, *Équilibré*, *Équilibré+*, *Reimagined*), deux armes et deux boucliers pour le Paladin avec animations main gauche, douze nouvelles aptitudes en *Reimagined* dans les cinq langues, pages Modificateurs **Alchimie** & **Acquis**, nouveaux réglages de début de partie et refonte IA/phases des boss (PR #50). |
| 161 | 778 icônes 10×10 redessinées (armes, armures, accessoires, types d’armes et mini médaille) + correctif liste de vente (PR #58), page Vocations dans Modificateurs (`Toujours`/`Histoire`, PR #60), espace `+` et `%` critiques sur Attributs (PR #57), ligne bleue sans points en combat (PR #59) et Journal d’aventure amélioré (PR #61). |
| 160 | Réduction progressive chez Vanda de 5 % (rangs 3–4) jusqu’à 25 % max (rangs 11–12, PR #52), petites icônes d’aptitudes en couleurs (PR #53), icônes de vocations et marges sur Attributs (PR #54), sauvegarde à l’église en visite réparée (PR #55) et personnages 5 et 6 reconnus chez Vanda à 4 ou moins (PR #56). |
| 159 | Les douze rangs ont de nouveaux insignes dans la fenêtre Réputation, plus grands (24×20) et avec leurs propres couleurs (PR #51). |
| 158 | La liste de la boutique de Vanda ne bloque plus le jeu à l’ouverture. L et R y changent la catégorie, GAUCHE et DROITE la page. Les 10 % de réduction sont à côté du total, sous « Combien ? ». Les images des objets sont de retour à quatre, et les catégories sont aussi en allemand, en italien et en espagnol. Ton score de réputation ne dépend plus de l’endroit où tu es, la jauge correspond aux chiffres, et le mot « Rang » est utilisé partout. La fenêtre Réputation est complète en italien et en espagnol. En allemand, 72 objets de plus ont leur image (PR #49). |
| 157 | Correction du blocage à 6 contre 7 ennemis (PR #45), tampon textes boutiques élargi à 8 Kio corrigeant achats/ventes en IT/ES/DE (PR #46) et scintillements cachés derrière pots, meubles et murets (PR #47). |
| 156 | Écrans de réglages en nouvelle partie avec aperçus animés (PR #41), option Scintillement + profondeur murs et armoires (PR #44), secondes vocations gardées chez Tulipe (PR #40) et barre L/R remplie après niveau (PR #43). |
| 155 | Bulles de quêtes PNJ/cartes + page Marqueurs dans Modificateurs (PR #36), cibles ennemies sur les 6 héros (PR #38) et Tactiques alliées pour les personnages 5 et 6 (PR #39). |
| 154 | Compatibilité nord-américaine (`YDQE`) dans les patchs et l’assistant (PR #35) et icônes d’altérations centrées en combat (PR #25). |
| 153 | Résurrection automatique à l’église après défaite complète et vérifications de défaite corrigées pour les membres 5 et 6 dans les cinq langues (Issue #37). |
| 152 | Jeu et assistant en cinq langues et correction du blocage après un combat avec plus de huit quêtes. |
| 151 | Jusqu’à 32 quêtes simultanées avec reprise automatique des sauvegardes existantes. |
| 150 | Intégration des PR #28, #29, #32 et #34 (`@simplysanatori`) : alternance des icônes d’effet des petits cadres lorsqu’elles ne tiennent pas toutes (`source/native/battle_icons150.c`), refonte Thumb de la page `SELECT` avec icônes, colonne Soins, noms complets défilants et onglet Ennemis (`source/native/effects151.c`, `source/battle_popup.py`), trois nouvelles lignes Combat dans Modificateurs (`Icônes d’effet`, `Alternance`, `Défilement` dans `source/modifiers.py`, `source/native/modifiers150.c`, `source/native/modifiers151.c`), 13 familles d’icônes de sorts redessinées (`source/spell_icons.py`) et les 220 icônes d’objets 10×10 restantes complétant l’ensemble des 232 (`source/item_icons.py`). |
| 149 | Intégration des PR #26, #27, #30, #31 et #33 (`@simplysanatori`) : icônes 8×8 dédiées à chaque effet en combat (`source/battle_icons.py`, `source/native/battle_icons149.c`), petites icônes de vocation 9×9 redessinées sur la fenêtre EXP et la page compétences avec `(Max. N)` et boutons bleus L/R + correctif palette 14 terrain (`source/native/bars110.c`, `source/mod.py`), descriptions bleues claires et centrées en 4e ligne FR/EN + 4 formules corrigées (`source/descriptions.py`), 12 icônes d’objets courants 10×10 redessinées (`source/item_icons.py`) et 15 couleurs de cheveux & 15 teintes de peau en création et Relooking (`source/looks.py`). |
| 148 | Intégration des PR #22, #23 et #24 (`@simplysanatori`) : barre des noms pleine largeur à 5 et barres PV/PM bleu/orange d’origine (`source/name_bar.py`, `source/native/name_bar148.c`), 10 nouveaux correctifs à 6 membres sur sols/soins en menu/Alchimarmite/boutiques/VPC/quêtes/attaque préemptive/Abbaye/Téléportation & Évac’ (`source/party_checks.py`), page `SELECT` sans flash avec fermeture propre en fin de tour (`source/native/effects148.c`) et hauteur de la liste Équipement à cinq (`source/battle_cards.py`). |
| 147 | Intégration de la PR #21 (`@simplysanatori`) : ajout du menu optionnel Modificateurs (Normal par défaut) sous Transmog dans `Divers` (`source/native/modifiers147.c`, `source/modifiers.py`) pour les Gains (Exp./Or/Objets %/#), la Vitesse (Combat 1x–3x, Marche, Messages) et le Combat (Difficulté Auto/Origine/Difficile, Rencontres), sauvegardé dans `DQ9W6SV1` `0x74B8–0x74C0`, masqué/normal en multijoueur, sans agrandir `autoload[7]`. |
| 146 | Intégration de la PR #19 (`@simplysanatori`) : intégration de la page `SELECT` au menu de combat dans la police du jeu (`source/native/effects146.c`, `source/battle_popup.py`), cadres d’équipe conservés avec statistiques, Tension et tours en petits chiffres, cadres ennemis sur fond bois (et `Ennemis 2` au-delà de six), ouverture en une pression pendant le tour et fermeture automatique aux ordres suivants. |
| 145 | Intégration des PR #17 et #18 (`@simplysanatori`) : correction du menu de combat et de `SELECT` après changement d’arme, refonte des cadres de combat (`source/battle_cards.py`, taille d’origine jusqu’à 4) et des 12 icônes de vocation en couleur, correction du plantage post-victoire meneur K.O. (`0x02010848`), récupération en marchant/événements/Divination/coffre à 6 (`FIELD145`) et remplacement des NOP `0xE320F000` par `mov r0, r0` pour le JIT ARM 64 bits. |
| 144 | Intégration de la PR #16 (`@simplysanatori`) : correction de cinq vérifications en combat pour les personnages 5 et 6 — aggro ennemie (`ov024 @ 0x021ED110`), enregistrement arme/équipement pour les quêtes (`ov000 @ 0x021558FC`), faiblesses élémentaires (`ov024 @ 0x021FACB8`) et coût réel en PM (`ov024 @ 0x021F88A4`) en IA Tactique, et flèche d’action bleue (`ov025 @ 0x021DF87C`). |
| 143 | Intégration de la PR #15 (`@simplysanatori`) : correction de la consommation des objets de combat, de la casse de la Bague de prière (`ARM9 @ 0x020DDB70`) et de l’affichage des équipements utilisables dans le menu Objets en combat (`ov000 @ 0x02171C14`) pour les personnages 5 et 6. |
| 142 | Synchronisation de l’affichage des buffs en combat avec l’impact réel `ov025` (zéro spoiler), correction complète de la parité 4→6 alliés dans `ov000`/`ov024`/`ov025` (Abnégation, Coups de grâce, Contre/Déflexion, PM ≥ 255, passifs d’armes, IA Tactique) et intégration de la PR #14 (barre des noms). |
| 141 | Correction du passif `+20 %` PMag de l’Armagicien perdu sur les coups touchés à 0 dégât (#12) et intégration de la PR #13 (Layout 3 « Toute l’équipe » avec les deux vocations, niveaux et réincarnations). |
| 140 | Ajout du Transmog global basé sur l’Armoire (**Divers → Transmog** et **START** dans Équiper, Masquer le casque, Retirer/Tout retirer, rendu 3D global, sauvegarde rétrocompatible). |
| 139 | Ajout du **Relooking** chez Bérangère pour les 1 à 6 membres actifs via l’éditeur 3D natif avec déséquipement auto des pièces incompatibles avec le sexe. |
| 138 | Correction de la collision `did = 133` de Superéclair avec Rosée d’Yggdrasil (`999–999` → `95–340 ± 12`, #10) et intégration de la PR #9 (couleurs de menus 5/6, Divination, fenêtres Toute l’équipe / église / barre des noms). |
| 137 | Correction de la mise à jour des modèles 3D et palettes des personnages 5 et 6 à la sortie du menu Équipement (#8). |
| 136 | Finition visuelle de l’Alchimie (`■` vert en liste, `É:N` bleu, `Stock:M` vert et `Inédit` doré dans le bandeau). |
| 135 | Correction de la caméra de dégâts de Crame / Sizz (`sp954.bact`) pour ne cadrer que le groupe ciblé. |
| 134 | Ajout de l’alchimie depuis l’équipement porté (confirmation + ré-équipement auto sur 6 alliés) et accélération ~3×–4× des buffs/débuffs/expirations en combat (`ov025`). |
| 133 | Unification du compteur Stock (Sac + poches des 6 alliés) et marquage `Inédit`/`Unique` strictement calculé sur les sources de la ROM. |
| 132 | Correction du blocage en nouvelle partie avec Aquila et déplacement des six pools de scènes `ov017` (492 Kio) vers le heap étendu 8 Mio (#7). |
| 131 | Ajout des badges d’alchimie bilingues (`★`, `É`/`E`, `■`), du bandeau d’état en fenêtre 13 et de la cohérence des ingrédients sur 6 personnages dans `ov006`. |
| 130 | Correction du freeze melonDS avec un invité du scénario, du softlock Réflexion en zone à six, des tactiques des 5e et 6e alliés, des curseurs Tactique et des textures réordonnées. |
| 129 | Les statistiques des ennemis évoluent avec l’effectif. À six, la difficulté de la v128 est conservée. |
| 128 | Apprentissage complet des sorts en secondaire et retour des coûts en PM. |
| 127 | Correction des bonus magiques de la secondaire et des arrondis de PV et PM lors des changements de vocation. |
| 125–126 | Les combats conservent les cinquième et sixième places lors d’une mise à jour de la formation. L’ordre de l’équipe survit au départ et au retour d’un compagnon chez Tulipe, puis au rechargement. Correction d’un blocage avec un invité endormi, du nom des invités, des bordures des fiches et des nuages blancs de l’Observatoire. |
| 123–124 | La réputation et les barres d’EXP utilisent des zones mémoire séparées. Les icônes de vocation reviennent après la carte du monde. Correction des visiteurs générés à l’auberge et contrôle des limites de mémoire lors des transferts de couleurs. |
| 118–122 | La réputation gagne une jauge dorée et douze insignes. La VPC ouvre progressivement un catalogue permanent de **512 articles** sur douze rangs, avec 10 % de réduction dès le rang 11. Utilise **X/Y** pour filtrer les catégories et **L/R** pour tourner les pages. Prix, or et quantités restent lisibles lors des achats. |
| 116–117 | Les marqueurs des 184 quêtes annexes tiennent compte du scénario, des prérequis, de la présence du PNJ et des conditions de niveau ou de compétence. La carte du monde regroupe les quêtes des lieux visités. Les bibliothèques proposent les recettes au bon moment et une relecture enseigne les recettes manquantes. Correction des couleurs des voyageurs et du groupe après les menus. |
| 115 | Correction d’un blocage lors des renforts et transformations de monstres. Le combat affiche la cible aux places 5 et 6. Le bestiaire reprend les nouveaux butins et les valeurs d’EXP de base. Des recettes sont disponibles plus tôt. |
| 112–114 | Le renforcement des ennemis persiste en donjon, dans les antres et après rechargement. Les boss frappent plus fort. L’EXP individuelle de combat passe à **×2**. Les gluants métalliques gardent leurs PV d’origine et rapportent **50 % d’EXP de base en plus**. Ajout de 103 butins régionaux d’alchimie et corrections de couleurs à l’Observatoire et dans l’Orion Express. |
| 107–111 | Les icônes du journal apparaissent plus tôt. Les transitions du combat et de l’Alchimarmite sont plus rapides. Les rectangles noirs à l’ouverture disparaissent. Les deux barres d’EXP montrent chaque niveau franchi, l’icône, le niveau de départ et le gain. Tension et Accompagnement coûtent 0 PM. |
| 105–106 | Un seul déclenchement permet de choisir l’un des deux coups de grâce. La commande disponible apparaît en bleu. Les aptitudes affichent jusqu’à sept entrées par page. Icônes revues pour la Sommité, Tornade et Accompagnement. Les monstres ignorent le groupe pendant l’alchimie. Correction de la résurrection à l’église et réduction des PV des ennemis ordinaires. |
| 99–104 | Les aptitudes du Ranger, du Sage et de la Sommité affichent la bonne icône. Bouclier humain, Contre-offensive et Hérixe gagnent en priorité. Le journal signale la riposte de l’Artiste martial. Le soin partagé du Prêtre affiche son second bénéficiaire et le montant rendu dans le nuage animé. |
| 96–98 | Les familles Élec et Éclair utilisent la magie offensive. Leurs niveaux, coûts et dégâts sont revus. Le Mage remplace l’Armagicien pour Crame au niveau 10 et Supercrame au niveau 34. Superglace gagne en puissance face à Crame. Les sorts déjà appris restent acquis. |
| 93–95 | Les deux vocations donnent leurs droits d’équipement et leurs manuels. Les gains de la secondaire apparaissent sur la fiche de statistiques du personnage. Le journal indique les deux vocations et leurs niveaux. Les sorts offensifs précèdent les malus, les soins et les bonus. Élec devient violet et l’étoile de la Sommité dorée. |
| 87–92 | **L/R** change de page de vocation avant la répartition des points. Le plafond de chaque arbre suit le niveau affiché, de 28 points au niveau 10 à 100 au niveau 50. Un message signale la limite. Les icônes, fiches et descriptions précisent les deux vocations et les affinités. |
| 82–86 | Chaque vocation rapporte **450 points de compétence** du niveau 2 au niveau 99. Reconversion et l’Abbaye permettent de permuter les vocations, de choisir la secondaire et de réinitialiser gratuitement un arbre. Le Prêtre, le Sage et le Mage gagnent en force. Le renforcement des ennemis commence à Ablithia. |
| 79–81 | Chaque membre peut associer deux vocations. La principale garde toute son EXP. La secondaire en reçoit la moitié en supplément et apporte 25 % de ses statistiques naturelles. Les deux passifs sont actifs. Trois arbres d’armes par vocation, trois vocations par arme et affinités cumulables de +5 %. L’Armagicien atteint 385 de force au niveau 99. |
| 76–78 | Le Voleur gagne en agilité et le Ranger en force. Fauche tente les deux objets en une action. Chaque monstre ordinaire éligible vaincu garde son tirage de butin même après un vol. Correction des couleurs du poison et des fiches du groupe. |
| 72–75 | Les courbes de PM des douze vocations et les statistiques du Troubadour et de la Sommité évoluent. Le Troubadour et la Sommité enseignent les sorts de vent. Corrections de la Dague divine, des cartes au trésor, des six noms en dialogue, du statut KO, des fenêtres de l’église et du fondu d’alchimie. |
| 70–71 | Solo d’enfer et Soirée disco utilisent désormais 110 % du charme. Autographe, Roi de la jongle et Ruée vers l’or conservent leurs formules de la version 69. |

### Équilibrage des ennemis

Ce sont les chiffres d’Équil.+ et de Reimagined. Dans les [deux autres difficultés](#quatre-difficultés), les ennemis ne changent pas avec l’effectif.

**La difficulté s’adapte à ton groupe au début de chaque combat.** Dans les zones concernées, les ennemis gardent leurs statistiques normales face à un groupe d’un à trois personnages et deviennent plus forts dès quatre. Aucune option à activer.

- Le jeu compte le héros et les équipiers permanents qui participent au combat, même K.O. Les invités du scénario sont exclus. Un groupe de quatre accompagné d’un invité reste donc au palier de quatre.
- Avec des amis, tous ceux qui participent au combat quand il commence comptent. Si quelqu’un arrive plus tard, le palier ne change pas.
- Si un personnage tombe ou revient à la vie, le palier reste le même. Les ennemis invoqués et les transformations gardent aussi ce palier. Une modification du groupe prend effet au combat suivant.
- Le renforcement commence dans la région d’Ablithia et reste actif dans les donjons et après rechargement. L’introduction, Chérubelle, sa région et l’Hexatère conservent leurs valeurs normales, même au retour. Seul l’hexacorne y a ses propres chiffres. Chaque antre utilise sa propre carte, quel que soit l’emplacement de son entrée.

**Exemple pour un boss de 1 000 PV.** Il a **2 000 PV à quatre**, **2 600 à cinq** et **3 200 à six**, avant la variation habituelle des PV.

| Effectif | Ennemi | PV | Attaque | Défense | Base des sorts | Agilité | PM limités |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 à 3 | Tous | ×1 | ×1 | ×1 | ×1 | ×1 | ×1 |
| 4 | Ordinaire | ×1,075 | ×1,06 | ×1,0375 | ×1,06 | ×1,045 | ×1,03 |
| 4 | Boss | ×2 | ×1 | ×1 | ×1 | ×1,045 | ×1,03 |
| 5 | Ordinaire | ×1,25 | ×1,2 | ×1,125 | ×1,2 | ×1,15 | ×1,1 |
| 5 | Boss | ×2,6 | ×1 | ×1,05 | ×1 | ×1,15 | ×1,1 |
| 6 | Ordinaire | ×1,5 | ×1,4 | ×1,25 | ×1,4 | ×1,3 | ×1,2 |
| 6 | Boss | ×3,2 | ×1 | ×1,1 | ×1 | ×1,3 | ×1,2 |

Les cinq premiers boss de l’histoire et Corvus ont [leurs propres chiffres](#les-boss-de-lhistoire-dans-équil-et-reimagined), et certains [boss des cartes aux trésors](#les-boss-des-cartes-aux-trésors-dans-équil-et-reimagined) ont moins de PV.

**Dans Reimagined, les boss ont en plus davantage d’attaque et de défense.** C’est 15 % d’un à quatre héros, 20 % à cinq et 25 % à six. Les cinq premiers boss de l’histoire n’ont pas ce bonus, leurs propres chiffres sont plus élevés à la place. Il ne compte pas à Chérubelle, dans sa région et dans l’Hexatère.

18 des monstres les plus forts des antres ont 1,2 fois les PV du tableau à quatre héros, 1,3 fois à cinq et 1,4 fois à six.

Le tableau donne les multiplicateurs appliqués aux valeurs du Balance Update Patch, qui change quelques ennemis. Le jeu arrondit les caractéristiques une fois et respecte les plafonds du moteur. La colonne « Base des sorts » indique le multiplicateur des dégâts de base pour les sorts qui bénéficient du bonus. Les dégâts finaux dépendent aussi de la cible. Les PM illimités restent illimités.

**Les onze fiches de gluants métalliques gardent leurs PV d’origine.** Ces paliers ne modifient ni les taux de butin ni les multiplicateurs d’EXP. À partage identique, le bonus de base des gluants métalliques et le multiplicateur individuel de combat donnent toujours environ **×3 d’EXP**.

### Quatre difficultés

Elles sont sous Difficulté dans Modificateurs, et une nouvelle partie en demande une. Les quatre gardent tout ce qui rend le jeu plus confortable.

| | Origine | Équil. | Équil.+ | Reimag. |
| --- | --- | --- | --- | --- |
| Ce que c’est | Le jeu d’origine | Le DQ9 Balance Update Patch (2.2) d’Einlanzer0, sans quelques erreurs | Ce patch avec les changements de Water, équilibré pour six héros et deux vocations | Équil.+ avec des boss plus forts, dont six avec d’autres techniques et une seconde moitié de combat |
| Groupe | Jusqu’à 6 | Jusqu’à 4 | Jusqu’à 6 | Jusqu’à 6 |
| Deux vocations | Oui | Non | Oui | Oui |
| Les dix nouveaux sorts | Non | Non | Oui | Oui |
| Nouvelles aptitudes des vocations | Non | Non | Non | Oui |
| Points de compétence par vocation au niveau 99 | 200 | 200 | 450 | 450 |
| EXP et butins | D’origine | D’origine | Ceux de Water | Ceux de Water |
| Aptitudes et stats des points de compétence | Restent toujours | Restent toujours | Restent toujours, ou seulement avec leur vocation | Comme Équil.+ |
| Sorts appris | Liés à leur vocation | Liés à leur vocation | Liés à leur vocation, ou toujours | Comme Équil.+ |
| Sorts critiques, Vivacité du désespoir et PM réduits | Comptent toujours | Comptent toujours | Seulement avec cette vocation, ou toujours dès 100 points | Comme Équil.+ |
| Talents passifs | Aucun | Aucun | [Ceux de Water](VOCATIONS.md#passifs) | Ceux de Water |
| Deux armes | Non | Non | Oui | Oui |
| Boss à 4 ou plus | D’origine | Ceux du patch | [Plus de PV](#équilibrage-des-ennemis) et [des tours de plus](#boss-et-alliés-dans-équil-et-reimagined) | Aussi plus d’attaque et de défense |

Avec Équil., les héros 5 et 6 vont chez Tulipe à Ablithia et les vocations secondaires sont masquées. Leurs niveaux, leur expérience et leurs points restent et reviennent avec une autre difficulté.

Les sorts d’une vocation reviennent quand on la reprend. Dans Équil.+ et Reimagined, la [page Acquis](VOCATIONS.md#ce-qui-reste-après-un-changement-de-vocation) des Modificateurs règle ce qui reste.

#### Boss et alliés dans Équil.+ et Reimagined

| Effectif | Tours de plus en 12 tours |
| ---: | --- |
| 1 à 3 | 0 à 3 |
| 4 | 0 à 4 |
| 5 | 4 à 6 |
| 6 | 6 à 9 |

Ces tours sont une probabilité, donc une moyenne. Le premier chiffre vaut pour un groupe sans vocation secondaire, le dernier pour un groupe où tout le monde en a une. Les boss qui jouent déjà trois fois peuvent jouer une quatrième fois.

- La plupart des boss n’utilisent pas Perturbonde quand il n’y a rien à enlever, n’endorment ou n’étourdissent pas tout le groupe deux tours de suite, et varient plus leurs techniques sous la moitié de leurs PV.
- La plupart ne blessent tout le groupe qu’une fois par tour, n’utilisent pas deux fois de suite la même technique spéciale et ne gaspillent pas leur tension. Quand le groupe a beaucoup augmenté ses statistiques, ils utilisent plus souvent Perturbonde.
- Les alliés qui suivent une tactique visent les ennemis qu’ils peuvent achever, et montent l’attaque et la défense jusqu’au deuxième niveau contre les boss.

#### Les boss de l’histoire dans Équil.+ et Reimagined

- Sylvane, l’Épidémon, Blaisephème, Moby Pick, le garde Gouille, Gadrongo, le général Mac Léo, Barbarus, ainsi que le roi Govin et Corvus à leur second combat ont moins de PV de base qu’avec Équil. L’hexacorne, le chevalier Karbon et le roi Govin à son premier combat en ont plus. L’effectif les multiplie toujours, comme dans le tableau plus haut. Pour Corvus à son second combat, c’est ×2, ×2,3 et ×2,6.
- Les cinq premiers ont leurs propres chiffres pour chaque effectif :

  | Boss | PV de base | Difficulté | PV à 1–3, 4, 5 et 6 | Force des coups | Tours sur 12 avec deux actions |
  | --- | ---: | --- | --- | --- | --- |
  | Hexacorne | 230 | Équil.+ | ×1 | 100 % | 0 |
  | | 270 | Reimag. | ×1 | 100 % | 0 |
  | Chevalier Karbon | 400 | Équil.+ | ×1 ; ×2,8 ; ×3,45 ; ×4,1 | 92 %, puis 94 % | 0, 7, 10, 12 |
  | | 400 | Reimag. | ×1,2 ; ×3,4 ; ×4,4 ; ×5,4 | 92 %, puis 100, 100 et 102 % | 2, 6, 10, 12 |
  | Sylvane | 440 | Équil.+ | ×1 ; ×3 ; ×4,1 ; ×5,2 | 100 %, puis 116 % | 0, 10, 11, 12 |
  | | 456 | Reimag. | ×1,1 ; ×3,1 ; ×4,4 ; ×5,05 | 92 %, puis 100 % | 0, 8, 10, 12 |
  | Épidémon | 540 | Équil.+ | ×1 ; ×3,6 ; ×4,75 ; ×5,9 | 100 %, puis 114 % | 12 |
  | | 668 | Reimag. | ×1 ; ×3 ; ×3,85 ; ×4,85 | 92 %, puis 100, 102 et 109 % | 12 |
  | Blaisephème | 560 | Équil.+ | ×1 ; ×3,4 ; ×4,1 ; ×4,9 | 100 %, puis 132 % | 6, puis 9,5 |
  | | 796 | Reimag. | ×1,2 ; ×4,5 ; ×5,8 ; ×8,4 | 92 %, puis 132, 132 et 136 % | 7, 10, 11, 12 |

  « Puis » vaut dès quatre héros, et les tours sont des moyennes. L’hexacorne affronte le héros seul, donc l’effectif ne compte pas. À part lui, ils ont plus de défense qu’avec Équil., et la réduire réussit deux fois plus souvent. L’hexacorne a plus d’attaque et Blaisephème moins. Le regard maléfique de Sylvane paralyse dans 15 % des cas au lieu de 25 %. Leurs techniques sont les mêmes qu’avec Équil. Ce paragraphe concerne Équil.+, [Reimagined a ses propres chiffres et techniques](#les-cinq-premiers-boss-de-lhistoire-dans-reimagined).
- Seulement dans Reimagined, le garde Gouille, le Directueur, le général Mac Assin, le roi Govin à son second combat, Barbarus et Corvus à son second combat ont d’autres techniques et une seconde moitié de combat. À la moitié de leurs PV ou moins, ils passent à une autre liste de techniques. Cinq d’entre eux font d’abord grimper leur tension, et Corvus n’arrive à l’Explosion magique qu’à ce moment-là. Toutes ces techniques existent déjà dans le jeu.

#### Les cinq premiers boss de l’histoire dans Reimagined

Chacun a une tactique qui demande une réponse. Les quatre premiers utilisent toujours leurs six techniques dans le même ordre, donc ça aide de les compter.

| Boss | Attaque | Défense | Six techniques dans l’ordre | Craint |
| --- | ---: | ---: | --- | --- |
| Hexacorne | 43 | 42 | Protection, attaque, attaque, décombres, Tension, attaque | glace, 150 % |
| Chevalier Karbon | 88 | 84 | attaque, attaque, attaque, Coup de foudre, Multicoup, Multicoup | feu, 175 %, et vent, 150 % |
| Sylvane | 104 | 110 | attaque, Glace, regard maléfique, Coupe franche, Aspi-PV, puff-puff | vent, 175 %, et explosion, 150 % |
| Épidémon | 132 | 124 | Haleine empoisonnée, attaque, attaque sur les malades, Mégaltération, attaque sur les malades, Haleine fraîche | feu, 175 % |
| Blaisephème | 130 | 150 | dépend de sa posture | dépend de sa posture |

- **Hexacorne :** sa Protection monte sa défense de deux niveaux. Les décombres brisent son armure, et sa défense redevient normale. Ils font aussi environ 14 dégâts au lieu de 6, et ses attaques simples sont plus faibles qu’avec Équil.+.
- **Chevalier Karbon :** quand une attaque simple blesse quelqu’un, il ne vise plus que cette personne pendant ses trois actions suivantes. Il préfère quelqu’un dont la défense est plus basse que son attaque. Défense, Protection et Bouclier humain aident.
- **Sylvane :** son regard maléfique paralyse dans 35 % des cas, mais jamais plus de la moitié du groupe. Coupe franche arrive au tour suivant et fait deux fois plus de dégâts à quelqu’un qui est encore paralysé. Si personne ne l’est, elle utilise Aspi-PV à la place. Les botryches lunaires aident.
- **Épidémon :** Haleine empoisonnée empoisonne dans 50 % des cas au lieu de 25 %. Ensuite, il vise ceux qui sont encore empoisonnés ou dont la défense est réduite. Les empoisonnés subissent deux fois et demie les dégâts, les autres une fois et demie. Si personne ne l’est, il attaque simplement. Les herbes curatives, Antipoison et Protection aident.
- **Blaisephème :** il prend la posture de chacune des six vocations de départ pendant trois tours. Le guerrier vient en premier, puis les autres dans n’importe quel ordre, et aucune ne revient avant que les six soient passées. Un message et une couleur montrent laquelle c’est :

  | Posture | Ce qu’il fait | Ce qui aide |
  | --- | --- | --- |
  | Guerrier, rouge | 50 % d’attaque en plus. Les armes font la moitié, les sorts le double. | Les sorts |
  | Prêtre, bleu | Soins avancés. Les sorts et les armes font 75 % de plus. | Tout ce que tu as |
  | Mage, jaune | Réflexion, Superflamme, Superglace et éclairs. Les sorts font la moitié, les armes le double. | Les armes |
  | Artiste martial, orange | Fait monter sa tension pendant deux tours. Au troisième, il attaque avec toute sa tension. S’il frappe deux fois, les deux coups en profitent pleinement et visent deux héros différents. | Cri de guerre au troisième tour. Il réussit toujours dans cette posture, et Blaisephème perd sa tension. Ou Défense. |
  | Voleur, vert | Agit en premier et draine des PM, six fois plus à quelqu’un de plus lent que lui. | Superdécéléro |
  | Troubadour, rose | Protection et Supertornade. | Altération |

#### Les boss des cartes aux trésors dans Équil.+ et Reimagined

- Entre les niveaux 75 et 99, certains ont moins de PV que dans le tableau plus haut. Au niveau 99, à quatre, c’est ×1,48 pour Zoma, ×1,75 pour Psaro, ×1,81 pour Lordragon et ×1,99 pour Malroth. À cinq, c’est ×1,9 pour Lordragon, ×2,47 pour Nimzo et ×2,49 pour Rhapthorne. À six, c’est ×2 pour Lordragon, ×2,38 pour Nimzo, ×2,66 pour Rhapthorne et ×3,11 pour Dhoulmagus.

#### Deux armes dans Équil.+ et Reimagined

- La main principale tient une arme dont la vocation a l’arbre. L’autre peut tenir le même type si cela convient à la vocation, ou tout autre type avec 100 points. Les griffes ne vont qu’avec d’autres griffes. Un héros avec deux vocations a les armes des deux. Les lances, les bâtons et les arcs ne vont pas par deux.

  | Deux | Vocations |
  | --- | --- |
  | Épées | Troubadour |
  | Poignards | Voleur |
  | Haches, marteaux | Gladiateur |
  | Baguettes | Prêtre, sage |
  | Éventails | Troubadour, sommité |
  | Boomerangs | Ranger, sommité |
  | Fouets | Troubadour, armagicien, sommité |
  | Griffes | Tous ceux qui peuvent en utiliser |

- L’autre main frappe avec sa propre attaque et le bonus de sa propre aptitude d’arme pour environ la moitié des dégâts, et jamais plus de la moitié de ceux de la main principale. Avec Ambidextrie, et voleur comme vocation principale ou secondaire, elle fait tous ses dégâts, mais jamais plus que la main principale.
- Avec deux griffes, chaque main fait 75 % d’un coup normal, même avec Ambidextrie. Leurs techniques qui utilisent l’attaque font aussi 150 % en tout.
- Les effets d’une arme ne comptent que pour ses propres coups. Une lame du Faucon dans chaque main frappe quatre fois.
- Les techniques qui utilisent l’attaque mais ne frappent qu’avec l’arme principale, comme Multicoupe ou Coup miraculeux, font ces dégâts en plus avec le même nombre de coups. Pas les techniques de fouet et de boomerang, Coup de l’assassin et Hacharnement.
- Avec deux épées ou deux poignards, les deux mains frappent tour à tour, avec un coup visible pour chaque dégât.
- Derrière un boomerang ou un fouet, la plupart des deuxièmes armes ne touchent que le premier ennemi.
- Seuls les paladins peuvent tenir deux boucliers, que ce soit leur vocation principale ou secondaire. Les deux comptent entièrement pour la défense et le taux de parade, et les aptitudes de bouclier donnent deux fois plus de taux de parade. Les attaques normales n’ont alors que la force et ne touchent qu’une fois.
- Contre-offensive utilise la défense du paladin au lieu de l’attaque. Elle fait les trois quarts d’un coup normal avec un bouclier et un coup entier avec deux.

#### Vocations

| Vocation | Équil. | Équil.+ et Reimagined en plus |
| --- | --- | --- |
| Guerrier | Moins de force et de vitalité | 35 % de chances d’encaisser un coup pour un allié sous le quart de ses PV |
| Prêtre | Plus de soins magiques, apprend Résurrection | Un soin sur un allié en soigne aussi un deuxième, d’un tiers. Apprend Éclair, Superéclair, Mégaéclair et Vent émeraude |
| Mage | Plus de puissance magique, apprend Explosion magique | 10 % de chances d’un sort à 50 % de dégâts en plus, Explosion magique plus forte. Apprend Crame, Supercrame et Fournaise |
| Artiste martial | Moins de force, plus de PM | Peut riposter après une esquive |
| Voleur | Plus d’adresse et de charme, aucun sort | Ses altérations réussissent plus souvent, Persécutter utilise l’adresse, Antipoison au niveau 4 et Évac’ au 12 |
| Troubadour | Apprend Superaccéléro, Multisoin et Mégaglace | Plus de force, Protection au niveau 6 et Décuplo au 40, et ses bonus pour un allié en touchent un deuxième |
| Gladiateur | Moins de force et de vitalité, plus d’agilité | Inflige et subit 10 % de dégâts en plus |
| Armagicien | Apprend Bang, Superbang et Mégabang, perd la plupart des sorts d’altération | Ses attaques physiques ajoutent 20 % de la puissance magique. Apprend Mégaltération au niveau 22 et Décuplo au 34 |
| Paladin | Moins de vitalité, plus de soins magiques | Le groupe subit 15 % de dégâts en moins des sorts et souffles de zone |
| Sage | Plus de puissance magique et de soins magiques, Médecine douce pour tout le groupe, plus d’Explosion magique | Risque d’Antimagie et de Confusion divisé par deux. Apprend Pluie de météorites et Météore |
| Sommité | Beaucoup plus de puissance magique et beaucoup moins de soins magiques, apprend Multisoin, Omnisoin et des sorts d’altération, perd Premiers secours et Soins partiels | Plus de force, plus de séduction avec le charme. Apprend Multisoin au niveau 38 au lieu de 22, et Ultratornade au 64 |
| Ranger | Apprend la plupart de ses sorts plus tôt | 20 % de dégâts en plus aux ennemis avec une altération ou une statistique réduite |

<details>
<summary>Archives · v0.10.0-beta.4 et versions antérieures · versions 57 à 69</summary>

Ces archives décrivent les anciennes versions. La compatibilité actuelle et le catalogue permanent sont présentés plus haut.

| Build | Changements |
| --- | --- |
| 69 | Les parchemins disparaissent une fois toutes les recettes du livre apprises, y compris sur une partie existante. Corrections des déplacements en combat et des gains d’EXP. Ajout de l’option melonDS 1.1 dans l’assistant. |
| 68 | Le R rouge de la quête 001 apparaît après sa première réussite. Les dix sorts ajoutés ont une icône. Les mains nues se distinguent de l’Artiste martial. Les places 5 et 6 et les invités comptent dans les enchaînements, plafonnés à ×2. |
| 67 | Le journal affiche les six personnages. Les PV s’affichent lors des dégâts dans les marais. Ajout d’icônes aux sorts et aptitudes de vocation. |
| 65–66 | Mention Water’s Edition sur l’écran titre et affichage deux fois plus rapide des dialogues à vitesse normale. |

### Historique · builds 57 à 64

| Build | Changements |
| --- | --- |
| 64 | Miniatures colorées à gauche des noms dans les inventaires, en combat, en boutique et à la VPC. Les aptitudes indisponibles restent grises. |
| 63 | L’Eau sacrée et Invisibilité s’appliquent aux six personnages. Une seule fiole ou une seule dépense de PM suffit. |
| 62 | Une étincelle signale le butin restant dans les pots, tonneaux et armoires. Deux compositions originales accompagnent l’EXP et les montées de niveau. |
| 61 | De la v61 à la v127, la première aptitude active de chaque arbre de vocation coûtait 0 PM. Autographe coûte toujours de l’or. Les compagnons doivent apprendre Reconversion. |
| 59–60 | Les six membres figurent dans les comparaisons de la VPC et quand le jeu propose d’équiper l’article acheté. |
| 58 | La réputation tient compte de la progression existante. Un voyageur arrive tous les 15 points sans devoir être recruté. La VPC renouvelle son stock toutes les 20 victoires. |
| 57 | Ajout des quêtes additionnelles en solo, de la VPC hors ligne et du raccourci Alchimarmite. Les recettes ont leur repère et un R rouge identifie les quêtes de nouveau disponibles après réussite. Les jets admissibles de butin et de vol doublent et le plafond de Fauche passe à 100 %. |

**Vérifications.** Le patch a reproduit la build 64 octet pour octet. Les essais de menus en français et en anglais incluent un achat suivi de l’équipement du sixième membre. Les quêtes, invités et situations de fin de jeu n’ont pas tous été testés individuellement.

</details>
