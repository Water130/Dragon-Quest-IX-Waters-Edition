# Water’s Edition · Code index / Index du code

[Build the mod](../README.md) · [Compiler le mod](../FRANCAIS.md)

## English

These files preserve earlier mod logic, including Python patch writers, inline ARM assembly and C routines. **The current build runs from the parent directory.** Build 126 already includes the older edits. This archive is for reading and porting them. A higher numbered file may change or replace an earlier hook.

The older files came from a sequence of incremental builds. Some need a prior build, generated headers, private manifests, local tooling or tables derived from the developer’s own game. They are not standalone commands. Launchers, machine paths, installation scripts and test environments have been omitted or adapted. For several input checks, [preimages.py](preimages.py) expects locally supplied data by SHA-256 instead of embedding bytes.

To port an older edit, start with the table examples in [customize.py](../customize.py). Verify the target field in Build 165, check for later edits at the same address, then yield a tuple of file offset, length and replacement bytes. Use `--custom` and test with a separate save.

## Français

Ces fichiers conservent le code des anciennes versions du mod, dont les scripts Python, les routines en assembleur ARM et les modules C. **La compilation actuelle se lance depuis le dossier parent.** La base 126 contient déjà ces changements. Cet historique sert à les comprendre et à les adapter. Une version ultérieure peut remplacer une routine ou changer son adresse.

Les versions précédentes se construisaient les unes sur les autres. Certains fichiers dépendent d’anciennes versions, d’en-têtes générés, de rapports privés, d’outils locaux ou de tables lues dans une copie personnelle du jeu. Ils ne se lancent pas séparément. Les lanceurs, chemins personnels, scripts d’installation et environnements de test ont été retirés ou adaptés. Pour plusieurs contrôles, [preimages.py](preimages.py) attend une entrée locale identifiée par son empreinte SHA-256.

Pour adapter un ancien changement, pars des exemples de [customize.py](../customize.py). Vérifie le champ dans la version 165 et cherche les modifications plus récentes à la même adresse. Renvoie ensuite un triplet avec la position dans le fichier, la longueur et les octets à écrire. Utilise `--custom` et une sauvegarde de test.

## Code

| Feature · Fonction | Starting points · Fichiers utiles |
| --- | --- |
| Six heroes · Groupe à six | [Party](party6_runtime.py) · [Order](party6_order.py) · [Formation](party6_battle_formation.py) · [Order lock](locked_order126.py) |
| Save extension · Sauvegarde | [Format](party6_save_format.py) · [Read/write](party6_save.py) · [Workspace](party6_save_workspace.py) · [Guest Save 160](../guest_save.py) |
| Guests · Invités | [Followers 164 · Ceux qui suivent](../followers.py) · [Scene Guests 165 · Dans les scènes](../scene_guests.py) · [Scripted allies](party6_scripted_allies.py) · [Guest heap](guest_heap124.py) · [Names](guest_names125.py) · [Battle buffs 134](../native/battle_buff_speed134.c) · [Builds 130–137](../mod.py) |
| Playing with friends · Jouer avec des amis | [Fixes 164 · Corrections](../multiplayer.py) · [Host’s difficulty and Modifiers 164 · Difficulté et Modificateurs de l’hôte](../friends.py) · [Six characters 164 · Six personnages](../together.py) · [Six consoles 164](../consoles.py) |
| Six-member UI · Interfaces | [Battle](party6_battle_bundle.py) · [Field](party6_field_hud.py) · [Journal](journal93.py) · [Palettes](palette_bounds124.py) · [Build 138](../mod.py) · [Makeover 139](../native/makeover139.c) · [Transmog 140](../native/transmog140.c) · [Whole Party 141](../native/overview141.c) · [Name Bar 142](../mod.py) · [Name Bar 148](../name_bar.py) · [Party Checks 148](../party_checks.py) · [Looks 149](../looks.py) · [Recruit Colours 165 · Couleurs au recrutement](../recruit_colours.py) · [Menu Windows 166 · Fenêtres](../menu_windows.py) · [Adventure Log 161](../adventure_log.py) |
| Dual vocations · Doubles vocations | [Growth and EXP](../native/dual79.c) · [Hooks](build_v79.py) · [HP/MP](../native/ratio127.c) · [Level-up lines 164 · Montées de niveau](../level_ups.py) |
| Passives · Passifs | [Combat](../native/combat79.inc) · [Armamentalist 141](../native/arm141.c) · [Affinities](../native/affinity81.inc) · [Shared healing](build_v101.py) · [Cloud](cloud104.c) |
| Weapons · Armes | [Choices](choices81.py) · [Equipment](build_v81.py) · [Automatic switching](party6_weapon_auto_swap.py) |
| Skill points · Compétences | [Progression](build_v83.py) · [Refund](refund84.c) · [Cap](build_v89.py) · [Menus](menu86.c) |
| Languages · Langues | [Build 165](../euro152.py) · [Text · Textes](../locale152.py) · [Shop Texts 157](../shop_texts.py) · [German Icons 158](../german_pictures.py) |
| Quest log · Journal des quêtes | [32 active quests · 32 quêtes actives](../journal151.py) |
| Spells · Sorts | [Charm](build_v70.py) · [Lightning](build_v96.py) · [Fire](build_v97.py) · [Learning](../mod.py) · [Descriptions 149](../descriptions.py) · [Spell Icons 150](../spell_icons.py) · [Spell Names 164 · Noms des sorts](../spell_names.py) · [Page Texts 164 · Textes des pages](../page_texts.py) |
| Dynamic difficulty · Difficulté dynamique | [Four Difficulties 162](../difficulties.py) · [Rebal.+ and Reimagined 162 · Équil.+ et Reimagined](../native/rebalance156.c) · [Two Weapons 162](../native/two_weapons156.c) · [Build 129 · edits129, WEIGHTS](../mod.py) · [EN](../../CHANGELOG.md#enemy-balance) · [FR](../../CHANGELOG.md#équilibrage-des-ennemis) |
| Modifiers · Modificateurs | [Menu and rows 147 · Menu et lignes](../native/modifiers147.c) · [Hooks · Liaisons](../modifiers.py) · [Battle Rows 150](../native/modifiers151.c) · [Markers 155](../quest_markers.py) · [Item Sparkles 156](../item_sparkles.py) · [New Game 156](../new_game.py) · [Sparkle Depth 157](../sparkle_depth.py) · [Vocations Page 161](../vocation_quests.py) · [Modifiers 161](../native/modifiers161.c) · [New Game 162](../native/new_game162.c) · [Modifiers 162](../native/modifiers162.c) · [Modifiers 164](../native/modifiers163.c) · [Recipe Markers 165](../native/modifiers170.c) |
| Battles · Combats | [Status](party6_battle_buffs.py) · [Coup de grâce](build_v105.py) · [Progress bars](../native/bars110.c) · [Build 130 · apply130](../mod.py) · [Buff Sync & 6-Ally Parity 142](../native/battle142.c) · [Battle Items 143](../mod.py) · [Party Checks 144](../mod.py) · [Weapon Change 145](../mod.py) · [Battle Cards 145](../battle_cards.py) · [SELECT Page 146](../native/effects146.c) · [SELECT Page 148](../native/effects148.c) · [Effect Icons 149](../battle_icons.py) · [Icon Turns 150](../native/battle_icons150.c) · [SELECT Page 150](../native/effects151.c) · [Wipe Revival 153](../wipe153.py) · [Ailment Icons 154](../ailment154.py) · [Enemy Targets 155](../enemy_targets.py) · [Party Tactics 155](../party_tactics.py) · [Patty’s 156](../patty.py) · [Skill Title 156](../skill_title.py) · [Battle Squares 157](../battle_squares.py) · [Slime Merge 163](../slime_merge163.py) · [Battle Texts 165 · Phrases de combat](../battle_texts.py) |
| Enemies and loot · Ennemis et butin | [Theft](build_v78.py) · [Scaling](build_v112.py) · [Metals](build_v113.py) · [Drops](drops_v114.py) |
| Offline features · Contenu hors ligne | [Reputation](reputation58.c) · [Display](repui118.c) · [Catalogue](vpc_catalogue121.py) · [Shop](vpc122.c) · [Reputation Shop 158](../reputation_shop.py) · [Reputation Score 158](../reputation_score.py) · [Reputation Box 158](../reputation_box.py) · [Reputation Badges 159](../reputation_badges.py) · [Discount 160](../reputation_discount.py) · [Shop Members 160](../shop_members.py) |
| Exploration | [Alchemy](build_v57_release.py) · [Alchemy 136](../native/alchemy136.c) · [Scene pools & Equip 132/137](../mod.py) · [Quests](qmark117.c) · [Quest Bubbles 155/165](../quest_bubbles.py) · [Opening Clouds 164 · Nuages de l’introduction](../opening_clouds.py) · [Recipes](recipes_v117.py) · [Save anywhere](party6_save_anywhere.py) |
| Icons and sound · Icônes et sons | [Spells](glyphs67.py) · [Abilities](build_v99.py) · [Equipment](miniatures64.c) · [Vocations 145](../mod.py) · [Guild cues](party6_guild_audio.py) · [EXP & Skill Icons 149](../native/bars110.c) · [Item Icons 149/150](../item_icons.py) · [Ability Icons 160](../ability_icons.py) · [Attributes Tree Icons 160](../tree_icons.py) · [Traits 160/161](../traits_page.py) · [Weapon Icons 161](../weapon_icons.py) · [Armour Icons 161](../armour_icons.py) · [Type Icons 161](../type_icons.py) · [Sell List 161](../sell_list.py) |
| Memory · Mémoire | [Runtime](party6_extended_memory.py) · [Layout checks](audit_memory_map.py) · [Relocation](build_v123.py) |
