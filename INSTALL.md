# Installation · Setup

[English](README.md)　·　[Français](FRANCAIS.md)　·　[Patch](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.4)

## Français

### DeSmuME sur Windows · Recommandé

1. [Télécharge l’assistant Windows](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.4/Waters-Edition-Setup-v0.10.0-beta.4.html). Ouvre le fichier `.html` dans Chrome ou Edge, puis choisis **FR** pour jouer en français.
2. Dépose ta copie européenne d’origine de Dragon Quest IX (`.nds`, YDQP, rév. 0) et le [ZIP de DeSmuME 0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) **sans le décompresser**. Si tu as déjà cette version, son fichier `.exe` suffit. Pour reprendre ta partie, ferme l’émulateur et ajoute aussi ton fichier `.dsv` du dossier `Battery`.
3. Clique sur **Préparer mon jeu**, puis **Télécharger Waters-Edition.zip**. Fais un clic droit sur ce nouveau ZIP → **Extraire tout** dans un nouveau dossier. Ouvre `Waters-Edition` et glisse `Water.nds` sur `DeSmuME.exe`. Si tu as importé ta sauvegarde, choisis **Continuer**.

**Extrais le ZIP avant de jouer.** Choisis un dossier permanent en dehors de `%TEMP%`. Lors de nos essais, DeSmuME a ignoré son fichier `desmume.ini` et démarré avec 4 Mio depuis le dossier temporaire de Windows.

Le patch est inclus. L’assistant vérifie les fichiers, applique le patch sur une copie et règle les 8 Mio automatiquement. Tes fichiers restent sur ton PC. Pour partager le mod, envoie le lien de l’assistant. Le ZIP créé contient ton jeu et, si tu l’as ajoutée, ta sauvegarde.

**Conserve une copie de ta sauvegarde d’origine.** Le jeu d’origine ne peut pas lire directement l’extension pour six personnages. Évite les anciens états instantanés de l’émulateur.

### melonDS FR

> [!WARNING]
> **Très expérimental · Tests uniquement.** Des blocages ou pertes de progression sont possibles. Pour ta partie principale, garde DeSmuME. Sauvegarde en jeu, ferme l’émulateur puis conserve une copie du journal dans un autre dossier.

1. Ouvre [l’assistant Windows](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.4/Waters-Edition-Setup-v0.10.0-beta.4.html) dans Chrome ou Edge et sélectionne **FR**, puis **melonDS**. Lis l’avertissement et coche la case pour continuer.
2. Choisis le jeu européen d’origine et le [ZIP officiel melonDS 1.1 pour Windows x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip). Garde le ZIP intact. L’assistant accepte aussi le `melonDS.exe` d’origine de cette archive. Il vérifie la version et modifie uniquement la copie exportée pour activer 8 Mio.
3. Pour poursuivre une partie, ajoute une **copie** de ton `.dsv` DeSmuME ou un journal `.sav` brut de 64 Kio. Laisse ce champ vide pour commencer une partie. Les fichiers d’origine restent intacts.
4. Clique sur **Préparer mon jeu**, télécharge `Waters-Edition-melonDS.zip` et extrais tout dans un nouveau dossier. Dans `Waters-Edition-melonDS`, glisse `Water.nds` sur **le melonDS.exe de ce dossier**. Garde le sous-dossier `portable`, le mode DS, le rendu logiciel et le JIT désactivé.
5. Pour reprendre ta partie, choisis **Continuer**. Le journal melonDS se trouve dans `Water.sav` à côté de `Water.nds`. Les deux émulateurs sauvegardent séparément. Si un blocage survient, reviens à DeSmuME avec ta copie de secours.

**Ce que nous avons testé.** Nouvelle partie en anglais, introduction et combat avec Aquila. En français, chargement à six, combat, gains d’EXP, sauvegarde et reprise après fermeture. La campagne et le post-jeu restent à valider intégralement. Avec le melonDS standard de 4 Mio, le groupe est resté bloqué au col de montagne. Le patch xdelta seul ne configure pas l’émulateur. Cette adaptation est indépendante du projet melonDS.

<details><summary>DeSmuME · Installation manuelle avec xdelta</summary>

1. Sauvegarde à part ta ROM d’origine et ton fichier de sauvegarde `.dsv`. Ferme l’émulateur.
2. Dans [Releases → v0.10.0-beta.4 → Assets](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.4), télécharge **`DQIX-Waters-Edition-v0.10.0-beta.4.xdelta`** et `SHA256SUMS.txt`. Les archives *Source code* contiennent les guides et leurs illustrations.
3. Vérifie que ta copie européenne non modifiée correspond à l’empreinte ci-dessous. Même pour une mise à jour, repars toujours de cette base.
4. Applique le patch sur **une copie** du jeu avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou utilise la commande xdelta3 ci-dessous. Contrôle le résultat avant de jouer.
5. Pour reprendre la configuration testée, utilise une installation séparée de **DeSmuME 0.9.13 x64**. Lance-la une première fois et ferme-la. Dans son `desmume.ini`, ajuste les deux valeurs de la section `[Emulation]` comme indiqué ci-dessous. Le mod requiert **8 Mio de RAM émulée**.
6. Ouvre la ROM modifiée. Pour continuer ta partie, place une copie de la sauvegarde dans le dossier Battery de ce profil avec le même nom de base que la ROM, par exemple `Water.dsv` pour `Water.nds`. Choisis **Continuer**. Les anciens états instantanés de l’émulateur peuvent rétablir du code de la version précédente.

</details>

**Premiers repères.** Sur le terrain, place le curseur sur **Divers → Paramètres de profil** pour lire ta réputation. Chez Vanda, refuse la connexion Wi-Fi, puis accepte la VPC hors ligne. Le stock change toutes les 20 victoires.

### Limites de la bêta

Sur DeSmuME, les tests ciblés en français et en anglais couvrent notamment les menus, les combats et les achats à six. La campagne et le contenu de fin de jeu restent à parcourir intégralement. La configuration standard de 4 Mio est insuffisante. Les autres émulateurs et la console d’origine ne sont pas validés. Deux entrées d’objet sans illustration restent sans miniature.

Pour signaler un problème, ouvre une **Issue** avec les étapes, la zone, la composition de l’équipe et ta configuration. N’envoie ni ROM, ni sauvegarde, ni données personnelles.

## English

### DeSmuME on Windows · Recommended

1. [Download the Windows setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.4/Waters-Edition-Setup-v0.10.0-beta.4.html). Open the `.html` file in Chrome or Edge and choose **EN** to play in English.
2. Drop in your original European Dragon Quest IX `.nds` (YDQP, rev 0) and the [DeSmuME 0.9.13 x64 ZIP](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip). **Leave this ZIP compressed.** If you already have this version, you can use its `.exe` instead. To keep playing an existing game, close DeSmuME and add your `.dsv` save from the `Battery` folder.
3. Click **Prepare my game**, then **Download Waters-Edition.zip**. Right-click this new ZIP → **Extract All** into a new folder. Open `Waters-Edition` and drag `Water.nds` onto `DeSmuME.exe`. If you imported a save, choose **Continue**.

**Extract the ZIP before playing.** Choose a permanent folder outside `%TEMP%`. In our tests, DeSmuME ignored its portable `desmume.ini` and started with 4 MiB when launched from the Windows temporary folder.

The patch is included. The assistant checks your files, patches a copy and configures 8 MiB automatically. Your files stay on your PC. To share the mod, send the assistant link. The generated ZIP contains your game and any save you added.

**Keep a separate backup of your original save.** The original game cannot directly load the six-member save extension. Avoid loading old emulator states.

### melonDS EN

> [!WARNING]
> **Highly experimental · Testing only.** Freezes and lost progress are possible. Use DeSmuME for your main playthrough. Save in game, close the emulator and keep a backup in another folder.

1. Open the [Windows setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.4/Waters-Edition-Setup-v0.10.0-beta.4.html) in Chrome or Edge. Select **EN**, then **melonDS**. Read the warning and tick the box to continue.
2. Select your clean European game and the [official melonDS 1.1 Windows x64 ZIP](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip). Leave the ZIP intact. The original `melonDS.exe` from that archive also works. Setup verifies the version and modifies only the exported copy to enable 8 MiB.
3. Optionally select a **copy** of a DeSmuME `.dsv` or a raw 64 KiB `.sav`. Leave this blank to start a new adventure. Your original files stay untouched.
4. Click **Prepare my game**, download `Waters-Edition-melonDS.zip` and extract everything into a new folder. In `Waters-Edition-melonDS`, drag `Water.nds` onto **the melonDS.exe in that folder**. Keep the `portable` subfolder and the supplied DS mode, software rendering and JIT-off settings.
5. Choose **Continue** to resume. The melonDS journal is `Water.sav` beside `Water.nds`. The two emulators save separately. If progress stalls, return to DeSmuME with your backup.

**What we tested.** In English, character creation, the opening and the battle with Aquila. In French, a six-member save, battle, EXP rewards, saving and reloading after a restart. The full campaign and postgame remain unverified. On stock 4 MiB melonDS, the party got stuck at the mountain pass. The xdelta patch alone cannot configure the emulator. This adaptation is independent of the melonDS project.

<details><summary>DeSmuME · Manual installation with xdelta</summary>

1. Back up your original game and your `.dsv` save separately. Close the emulator.
2. Under [Releases → v0.10.0-beta.4 → Assets](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.4), get **`DQIX-Waters-Edition-v0.10.0-beta.4.xdelta`** and `SHA256SUMS.txt`. The automatic *Source code* archives contain the guides and their illustrations.
3. Check your clean European dump against the hash below. Start from this unmodified file for every update.
4. Apply the patch to **a copy** with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the xdelta3 command below. Verify the resulting file before playing.
5. Use a separate **DeSmuME 0.9.13 x64** installation to match the tested setup. Run it once, close it and edit the two settings in the existing `[Emulation]` section of its `desmume.ini` as shown below. The mod requires **8 MiB of emulated RAM**.
6. Open the patched game. To resume, put a copy of the in-game save in the profile’s Battery folder using the same base name, e.g. `Water.dsv` for `Water.nds`. Choose **Continue**. Old emulator states may restore code from an earlier version.

</details>

**Getting started.** In the field, highlight **Misc. → Profile Settings** to check reputation. When Sellma offers a Wi-Fi connection, decline it and accept offline shopping. Stock refreshes every 20 victories.

### Beta limitations

Targeted DeSmuME tests in French and English cover menus, battles and shopping with six members. A full story and postgame playthrough is still pending. Standard 4 MiB mode is insufficient. Other emulators and original hardware are unverified. Two items have no matching illustration.

Report issues with reproduction steps, area, party and settings. Do not upload ROMs, saves or private information.

## Référence technique / Technical reference

**Europe · YDQP · Rev 0 · En, Fr, De, Es, It**

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 3386794 | `7882231bd9e11d10611999b5f33bb95d5672f358e22a77e97914f191c6b7b1be` |
| Original | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Patch | 2045069 | `9d14361ed4e8ee8b6a8a6dd73066dbb0788f732d326ff7340c526e1d6cfaf865` |
| Water's Edition | 259699848 | `898dce4bed0e4cd6739eff3f69150cd00ea6f1a7492b32d497bc64489072063b` |

**melonDS 1.1 x64** · [Upstream source / Sources du projet](https://github.com/melonDS-emu/melonDS/tree/1.1) · [License / Licence](https://github.com/melonDS-emu/melonDS/blob/1.1/LICENSE)

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.10.0-beta.4.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.10.0-beta.4.xdelta" "Water.nds"
Get-FileHash -Algorithm SHA256 -LiteralPath 'Water.nds'
```

**DeSmuME · desmume.ini**

```ini
[Emulation]
DebugConsole=1
CPUmode=0
```

## Crédits / Credits

Projet indépendant de fans sans affiliation officielle avec Square Enix, Level-5 ou Nintendo. Le jeu et l’émulateur sont à fournir séparément.

Independent fan project unaffiliated with Square Enix, Level-5 or Nintendo. Supply the game and emulator separately.

- **Water** · Water's Edition
- **Guilde des aventuriers / Adventurers’ Guild** · Compositions originales pour l’EXP / Original EXP cues
- [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) · Échantillons / Samples · CC0 1.0
- [DQIX Wiki](https://github.com/DQIX/wiki) · Documentation technique / Technical reference
