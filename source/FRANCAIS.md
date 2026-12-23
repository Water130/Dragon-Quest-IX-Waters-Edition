# Compiler Water’s Edition

[English](README.md) · [Index du code](history/README.md) · [Installation pour jouer](../INSTALL.md#français)

Ce dossier contient le code du mod. **Pour reconstruire la version 132, utilise le patch public de la version 126 (v0.11.0) et ta copie européenne du jeu d’origine.** L’assistant actuel v0.11.4 distribue la version 129. Le script la vérifie avant de passer à la version 132.

Le script recompile quatre modules ARM pour les doubles vocations, le combat, les affinités d’armes, les barres d’EXP et la conservation des PV et PM. Il applique les changements des versions 127 et 128, dont les courbes de progression, le coût des aptitudes et l’apprentissage des sorts. La version 129 ajoute ensuite la difficulté dynamique. La version 130 corrige un blocage quand un monstre frappe un invité. La version 131 permet aux cinquième et sixième alliés d’utiliser toutes les tactiques sans bloquer le tour. La version 132 corrige un blocage ou un plantage quand un sort de groupe touche un groupe à six dont un membre utilise Réflexion. Le patch 126 fournit les changements antérieurs, dont le groupe à six et les cartes. Le [code historique](history/README.md) explique ces changements. Les fichiers de ce sous-dossier ne sont pas exécutés par la compilation actuelle.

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
| Jeu en version 129 | `cb46efdd8df4cc66e914101937a70bed1a8068fec10de6bfd9642895b7d46d66` |
| Jeu en version 130 | `53d0919dc049f104e8e01e7a0587dc93abbfeecce9885e41f3b6adb7b4c1a159` |
| Jeu en version 131 | `aa7ee1cb2d1c32e3835b7b2384f9c490899451444b9ca1df1aaf3c752ec2f47b` |
| Jeu en version 132 | `32c90e58647a636a63c94bbb877349196d7c85ffa1442291ad5d500f3eeb23b6` |
| Patch v0.11.4 publié | `76f460def32873acb9052d9e6673dc726b9ce5418e0efca27eb92f12cf9527c4` |
| Patch de la version 130 | `33837c54bf475bb93da939664e559dbee20cc1b400c8a07816319de7e4de22ca` |
| Patch de la version 131 | `c1aed7e83bcbffa18e765d9cac156d0eefd5ae2bb1663ab2684f93fa2b91795e` |
| Patch de la version 132 | `92f981a32a411c71a54be80f072e5d03807b878b7fd42980f4fc71b0ef265dc2` |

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

Le mode personnalisé conserve les vérifications des entrées et la réapplication du patch. Il ignore les six empreintes attendues des versions 127, 128, 129, 130, 131 et 132. Applique le résultat **une seule fois sur une copie d’origine** avec xdelta3. Teste avec une sauvegarde séparée. Le script ne met pas à jour les descriptions, ne redistribue pas les points déjà investis et ne vérifie pas les effets en jeu.

```powershell
xdelta3 -d -s ../../work/clean.nds ../../work/ma-version.xdelta ../../work/essai.nds
```

## Difficulté dynamique

Dans [mod.py](mod.py), `edits129` applique six modifications à taille fixe après la version 128. Les six entrées de `WEIGHTS = [0, 0, 0, 15, 50, 100]` donnent le pourcentage du bonus pour un à six membres. Les trois premières restent à zéro. Pour ajuster les paliers de quatre et cinq, modifie les entrées 4 et 5, puis compile avec `--custom`. [Règles et coefficients](../CHANGELOG.md#équilibrage-des-ennemis)

## Partager

Partage tes modifications sous forme de patch gratuit en créditant **Water**. Garde le jeu, ses ressources extraites et les sauvegardes en privé. Les [conditions](../LICENSE.md#français) couvrent uniquement les contributions de Water. Les droits des autres titulaires sur le jeu et les ressources tierces restent applicables.
