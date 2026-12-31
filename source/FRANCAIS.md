# Compiler Water’s Edition

[English](README.md) · [Index du code](history/README.md) · [Installation pour jouer](../INSTALL.md#français)

Ce dossier contient le code du mod. **Pour reconstruire la version 161, utilise le patch public de la version 126 (v0.11.0) et ta copie européenne du jeu d’origine.** L’assistant actuel v0.11.28 distribue la version 160. Le script la vérifie avant de passer à la version 161.

La v161 ajoute les quatre difficultés : leurs tables viennent de [difficulties.py](difficulties.py) et [balance_patch.py](balance_patch.py), et [difficulty156.c](native/difficulty156.c) passe de l’une à l’autre. [rebalance.py](rebalance.py) et [rebalance156.c](native/rebalance156.c) contiennent les boss, les talents passifs et l’IA d’Équil.+ et de Reimagined, et [two_weapons.py](two_weapons.py), [two_weapons156.c](native/two_weapons156.c) et [left_hand.py](left_hand.py) les deux armes ou boucliers ; [dual_others.py](dual_others.py) donne aux haches, marteaux, baguettes, éventails, griffes et boomerangs leur second coup de la main gauche, à chaque coup son propre impact et son nombre, et, après un boomerang ou un fouet, fait avancer le personnage vers l’ennemi pour le coup de l’autre arme. [boss_brain.py](boss_brain.py) et [boss_brain156.c](native/boss_brain156.c) contiennent le choix des techniques des boss d’Équil.+ et de Reimagined, [boss_story.py](boss_story.py) les PV et la seconde moitié de combat des boss de l’histoire, et [boss_endgame.py](boss_endgame.py) et [boss_endgame.c](native/boss_endgame.c) les PV des boss venus des autres jeux. La page Alchimie des Modificateurs est dans [modifiers147.c](native/modifiers147.c) et [modifiers.py](modifiers.py), avec ses textes allemands, italiens et espagnols dans [alchemy_page.py](alchemy_page.py). [new_game.py](new_game.py), [new_game161.c](native/new_game161.c) et [hero_moves.py](hero_moves.py) demandent les vitesses et la difficulté dans une nouvelle partie. La deuxième étape de [traits_page.py](traits_page.py) donne à Origine et à Équil. les mêmes noms courts sur la page Attributs. Les mouvements et les chiffres du jeu d’origine sont créés à partir du jeu du joueur pendant la compilation.

La v161 ajoute aussi une page Vocations à Modificateurs avec [vocation_quests.py](vocation_quests.py) et [modifiers147.c](native/modifiers147.c). Avec **Toutes** sur Non, la vérification des quêtes du jeu pour les six vocations avancées compte à nouveau, alors que la toute première version du mod l’avait désactivée. Sans la quête, une vocation reste dans la liste si quelqu’un du groupe ou chez Tulipe l’a comme vocation principale ou secondaire, y dépasse le niveau 1 ou y a déjà fait une renouvocation. Avec **Secondaire** sur Abbaye, le Héros a Reconversion à partir du chapitre 7 de l’histoire propre à l’abbaye, quand le Père Blaise commence à changer les vocations, ou dès que quelqu’un a une vocation secondaire. Reconversion apprise avec les compétences de Sage marche toujours. Reimagined commence avec Non et Abbaye. En multijoueur, chacun garde ses propres choix.

La v160 intègre les PR #52 à #56 : [reputation_discount.py](reputation_discount.py) et [reputation_discount160.c](native/reputation_discount160.c) (réduction progressive de 5 % à 25 % chez Vanda), [ability_icons.py](ability_icons.py) et [ability_icons160.c](native/ability_icons160.c) (petites icônes d’aptitudes aux couleurs des vocations), [traits_page.py](traits_page.py) et [tree_icons.py](tree_icons.py) (icônes de vocations et marges sur Attributs/Aptitudes), [guest_save.py](guest_save.py) (sauvegarde à l’église en visite) et [shop_members.py](shop_members.py) (personnages 5 et 6 chez Vanda en équipe de quatre ou moins).

La v159 intègre la PR #51 : [reputation_badges.py](reputation_badges.py) et [reputation_badge_art.py](reputation_badge_art.py) (douze insignes 24×20 avec leurs propres couleurs dans la fenêtre Réputation, stockés en place dans `ov002` ; les images sont en texte dans le second fichier).

La v158 intègre la PR #49 : [reputation_shop.py](reputation_shop.py) et [reputation_shop158.c](native/reputation_shop158.c) (nouvelle page de la boutique de réputation dans `ov004`, catégories L/R, pages GAUCHE/DROITE, réduction `(-10%)` sous « Combien ? », icônes à 4 et couleurs bleu/violet), [reputation_score.py](reputation_score.py) (points de l’histoire principale partout), [reputation_box.py](reputation_box.py) et [reputation_box158.c](native/reputation_box158.c) (fenêtre Réputation complète dans les cinq langues), et [german_pictures.py](german_pictures.py) (72 icônes d’objets allemands).

La v157 intègre [battle_squares.py](battle_squares.py) (PR #45 : correction du blocage à 6 héros contre 7 ennemis dans `ov025`), [shop_texts.py](shop_texts.py) (PR #46 : tampon textes boutique élargi à 8 Kio dans `ov003` pour IT/ES/DE) et [sparkle_depth.py](sparkle_depth.py) (PR #47 : profondeur des scintillements affinée derrière les pots, meubles et murets).

La v156 intègre [patty.py](patty.py) (PR #40 : seconde vocation conservée chez Tulipe), [new_game.py](new_game.py) / [hero_moves.py](hero_moves.py) / `native/new_game156.c` (PR #41 : réglages de vitesses et difficulté au début d’une nouvelle partie avec aperçus animés), [skill_title.py](skill_title.py) (PR #43 : fond de barre de titre L/R après montée de niveau) et [item_sparkles.py](item_sparkles.py) / `native/modifiers156.c` (PR #44 : 5ᵉ ligne Scintillement dans Marqueurs, profondeur derrière les murs et alignement armoires).

La v155 intègre [quest_bubbles.py](quest_bubbles.py) et [quest_markers.py](quest_markers.py) (PR #36 : bulles de quêtes PNJ/cartes et 4ᵉ page Marqueurs dans Modificateurs via `native/modifiers155.c`), [enemy_targets.py](enemy_targets.py) (PR #38 : 78 règles d’IA ennemie étendues à 6 membres) et [party_tactics.py](party_tactics.py) (PR #39 : IA Tactique alliée étendue aux personnages 5 et 6).

La v154 intègre [ailment154.py](ailment154.py) (PR #25 : icônes d’altérations centrées sur les 12 fichiers de combat, 0 octet de RAM supplémentaire) et la génération de patchs partagés EU (`YDQP`) + US (`YDQE`, PR #35 via `REGIONAL` dans [build.py](build.py) ; seul le jeu européen reste nécessaire pour compiler).

La v153 ajoute [wipe153.py](wipe153.py) (52 octets en place, aucune mémoire supplémentaire) après la v152 pour ressusciter les personnages 5 et 6 après une défaite complète (`ARM9 @ 0x02010614`) et étendre les vérifications de défaite aux six membres (`ov023 @ 0x021ED92C`, `ov017 @ 0x021B7B18`, Issue #37).

La v152 corrige aussi la lecture du journal après une victoire et adapte à 32 entrées la liste des objectifs de combat. Elle ajoute [le module de localisation](euro152.py) et [ses traductions](locale152.py). Ajoute `--language de`, `--language it` ou `--language es` à la commande. Les options `en` (par défaut) et `fr` génèrent le même patch. Règle la langue du firmware en conséquence. Voir les [empreintes par langue](../INSTALL.md#français).

La version 151 applique [journal151.py](journal151.py) après la version 150. La liste en mémoire contient 32 entrées de 16 octets. Chaque bloc de sauvegarde conserve huit emplacements à leur position d’origine. Au-delà, un en-tête versionné indique le nombre total de quêtes actives et le CRC des 24 emplacements supplémentaires. Utilise une sauvegarde de test. Garde une copie de ta sauvegarde d’avant la mise à jour. Les versions antérieures à la v151 ne lisent que les huit premières quêtes actives. Si tu reviens en arrière, utilise cette copie.

Le script recompile quatre modules ARM pour les doubles vocations, le combat, les affinités d’armes, les barres d’EXP et la conservation des PV et PM. Il applique les changements des versions 127 et 128, dont les courbes de progression, le coût des aptitudes et l’apprentissage des sorts. La version 129 ajoute ensuite la difficulté dynamique. La version 130 corrige le freeze melonDS avec un invité du scénario, le softlock Réflexion/Couverture à six, les boucles Tactique à quatre membres, les curseurs Tactique et les textures des alliés réordonnés. La fonction `apply137` réunit les versions 132 à 137 : correctif Aquila et pools de scènes `ov017` (#7), compilation de `native/alchemy136.c` dans `ov006` (alchimie depuis l’équipé et badges), compilation de `native/battle_buff_speed134.c` dans `ov025` (accélération des buffs), caméra 1 groupe de Crame (`sp954.bact`) et correctif d’apparence d’équipement des slots 5 et 6 (#8). La version 138 intègre la PR #9 (couleurs de menus, Divination à 5/6, fenêtres « Toute l’équipe », boîte Statut de l’église et barre des noms) et corrige la collision `did = 133 → 142` de Superéclair (#10). Les versions 139 à 141 compilent `native/makeover139.c` (Relooking chez Bérangère), `native/transmog140.c` (Transmog global depuis l’Armoire), `native/arm141.c` (correctif Armagicien #12) et `native/overview141.c` (deux vocations dans « Toute l’équipe », PR #13). La version 142 étend `autoload[7]` de `+32 Kio`, intègre le correctif `bar142` de la PR #14 et compile `native/battle142.c` (synchronisation des buffs en combat et parité 6 alliés dans `ov000`/`ov024`/`ov025`). La version 143 applique deux correctifs en place de 36 octets (PR #15 : consommation d’objets de combat dans `ARM9 @ 0x020DDB70` et équipements utilisables dans le menu Objets dans `ov000 @ 0x02171C14` pour les personnages 5 et 6). La version 144 applique cinq correctifs en place de 140 octets au total (PR #16 : aggro ennemie, enregistrement des K.O. pour les quêtes, faiblesses et coût réel en PM en IA Tactique et flèche d’action bleue pour les personnages 5 et 6). La version 145 intègre les PR #17 et #18 : éloignement des icônes d’effets en VRAM, refonte des cadres de combat ([battle_cards.py](battle_cards.py)) et des 12 icônes de vocation en couleur, correctif meneur K.O./liste de terrain à 6/fin de combat `ov023`, et remplacement des NOP `E320F000` par `mov r0, r0`. La version 146 compile `native/effects146.c` pour la page SELECT en combat et la relie aux fichiers de combat ([battle_popup.py](battle_popup.py)). La version 147 compile `native/modifiers147.c` pour la page Modificateurs de Divers et la relie au menu, à la sauvegarde et aux endroits du jeu qu’elle change ([modifiers.py](modifiers.py)). La version 148 réunit les PR #22, #23 et #24 : barre des noms hors combat pleine largeur à cinq et barres PV/PM d’origine ([name_bar.py](name_bar.py)), dix vérifications étendues aux personnages 5 et 6 ([party_checks.py](party_checks.py)), recompilation sans flash de la page `SELECT` (`native/effects148.c`) et liste d’équipement à cinq ([battle_cards.py](battle_cards.py)). La version 149 réunit les PR #26, #27, #30, #31 et #33 : icônes d’effets en combat ([battle_icons.py](battle_icons.py), `native/battle_icons149.c`), petites icônes de vocation 9×9, fenêtre EXP (`native/bars110.c`) et boutons bleus L/R ([mod.py](mod.py)), descriptions bleues claires et centrées ([descriptions.py](descriptions.py)), 12 icônes d’objets 10×10 ([item_icons.py](item_icons.py)) et 15 couleurs de cheveux / 15 teintes de peau ([looks.py](looks.py)). La version 150 réunit les PR #28, #29, #32 et #34 : alternance des icônes d’effet en combat (`native/battle_icons150.c`), page `SELECT` Thumb avec icônes, Soins et défilement (`native/effects151.c`, [battle_popup.py](battle_popup.py)), trois nouvelles lignes Combat dans Modificateurs (`native/modifiers150.c`, `native/modifiers151.c`, [modifiers.py](modifiers.py)), 13 familles d’icônes de sorts redessinées ([spell_icons.py](spell_icons.py)) et les 220 icônes d’objets 10×10 restantes ([item_icons.py](item_icons.py)). Le patch 126 fournit les changements antérieurs, dont le groupe à six et les cartes. Le [code historique](history/README.md) explique ces changements. Les fichiers de ce sous-dossier ne sont pas exécutés par la compilation actuelle.

## Reproduire la version publiée

Configuration testée sous Windows x64 avec Python 3.12, [Zig 0.15.2](https://ziglang.org/download/) et [xdelta3](https://github.com/jmacd/xdelta/releases). Place `zig` et `xdelta3` dans le PATH ou indique leurs chemins complets avec `--zig` et `--xdelta`. Lance ces commandes PowerShell depuis le dossier `source`. Crée un dossier privé `work` à côté du dépôt pour tes deux fichiers. Tu peux aussi utiliser des chemins absolus.

1. Nomme ta copie européenne du jeu `clean.nds`. Il faut la révision 0 de YDQP, décompressée et sans modification.
2. Télécharge [DQIX-Waters-Edition-v0.11.0.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.0/DQIX-Waters-Edition-v0.11.0.xdelta). Laisse le script appliquer ce patch à une copie temporaire.
3. Génère le patch et compare les empreintes affichées. Choisis un nouveau nom de fichier à chaque essai.

```powershell
py -3.12 -m venv ../../work/venv
../../work/venv/Scripts/python.exe -m pip install -r requirements.txt
../../work/venv/Scripts/python.exe build.py ../../work/clean.nds ../../work/DQIX-Waters-Edition-v0.11.0.xdelta ../../work/rebuilt.xdelta
```

| SHA-256 | Valeur attendue |
| --- | --- |
| Jeu d’origine | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Jeu en version 161 (EN / FR) | `0dd5feceb7398f794c695ea148db072b0255465921a5819c258b0093ab538740` |
| Patch de la version 161 (EN / FR) | `02787fb4614161e34d40bfb41901bb7503fd0f06856548e6c11fb1a7532df372` |
| Jeu en version 160 (EN / FR) | `7c52eca52bc1922316a69c9e28de6b436ba4f3e232ff3f2a9ea275f688783bb2` |
| Patch v0.11.28 publié | `7fd621a9484e5b1b7e9e122360f35568531b1977a55d1a117cc90165df2e7cfc` |

Le script vérifie les fichiers d’entrée, les versions intermédiaires et le résultat après réapplication du patch. Un autre encodeur xdelta peut produire un patch différent pour un jeu identique. Les images temporaires restent dans le dossier de sortie ou le dossier indiqué avec `--work`, puis sont supprimées. Aucune sauvegarde ni aucun émulateur ne sont nécessaires.

## Créer ta version

Commence par **un réglage** dans [customize.py](customize.py). Par exemple, `SKILL_POINTS = 400` répartit 400 points sur 98 montées de niveau pour les douze vocations. Laisse `None` pour conserver les 450 points actuels. Relance la compilation avec `--custom` et un autre nom de fichier.

```powershell
../../work/venv/Scripts/python.exe build.py ../../work/clean.nds ../../work/DQIX-Waters-Edition-v0.11.0.xdelta ../../work/ma-version.xdelta --custom
```

| Exemple de réglage | Effet |
| --- | --- |
| `MP_COSTS = {156: 3}` | Fixe le coût de l’action 156 à 3 PM dans les cinq langues. |
| `MONSTER_XP = {3: 7000}` | Change l’EXP de base du monstre 3 en conservant ses PV. |
| `SPELL_LEVELS = {(3, 71): 12}` | Le Mage apprend le sort 71 au niveau 12, en vocation principale ou secondaire. |

Pour modifier le C, remplace le multiplicateur `5u` par `7u` dans [affinity81.inc](native/affinity81.inc) et recompile avec `--custom`. Chaque vocation compatible accorde alors sept points de pourcentage de bonus. Consulte [mod.py](mod.py) pour les appels, les adresses fixes et les routines remplacées au fil des versions. Garde les vérifications actives. Déplacer une fonction peut perturber un autre menu.

Le mode personnalisé conserve les vérifications des entrées et la réapplication du patch. Il ignore les vingt-neuf empreintes attendues des versions 127, 128, 129, 130, 137, 138, 139, 140, 141, 142, 143, 144, 145, 146, 147, 148, 149, 150, 151, 152, 153, 154, 155, 156, 157, 158, 159, 160 et 161. Applique le résultat **une seule fois sur une copie d’origine** avec xdelta3. Teste avec une sauvegarde séparée. Le script ne met pas à jour les descriptions, ne redistribue pas les points déjà investis et ne vérifie pas les effets en jeu.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/ma-version.xdelta ../../work/essai.nds
```

## Difficulté dynamique

Dans [mod.py](mod.py), `edits129` applique six modifications à taille fixe après la version 128. Les six entrées de `WEIGHTS = [0, 0, 0, 15, 50, 100]` donnent le pourcentage du bonus pour un à six membres. Les trois premières restent à zéro. Pour ajuster les paliers de quatre et cinq, modifie les entrées 4 et 5, puis compile avec `--custom`. Les chiffres des boss de la v160 sont dans `rates`, dans [rebalance156.c](native/rebalance156.c). [Règles et coefficients](../CHANGELOG.md#équilibrage-des-ennemis)

## Partager

Partage tes modifications sous forme de patch gratuit en créditant **Water**. Garde le jeu, ses ressources extraites et les sauvegardes en privé. Les [conditions](../LICENSE.md#français) couvrent uniquement les contributions de Water. Les droits des autres titulaires sur le jeu et les ressources tierces restent applicables.
