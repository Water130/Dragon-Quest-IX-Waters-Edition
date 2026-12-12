# Installation · Setup

[English](README.md)　·　[Français](FRANCAIS.md)　·　[Patch](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.1)

## Français

### Installation sur Windows

1. [Télécharge l’assistant Windows](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.1/Waters-Edition-Setup-v0.10.0-beta.1.html). Ouvre le fichier `.html` dans Chrome ou Edge, puis choisis **FR** pour jouer en français.
2. Dépose ta copie européenne d’origine de Dragon Quest IX (`.nds`, YDQP, rév. 0) et le [ZIP de DeSmuME 0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) **sans le décompresser**. Si tu as déjà cette version, son fichier `.exe` suffit. Pour reprendre ta partie, ferme l’émulateur et ajoute aussi ton fichier `.dsv` du dossier `Battery`.
3. Clique sur **Préparer mon jeu**, puis **Télécharger Waters-Edition.zip**. Fais un clic droit sur ce nouveau ZIP → **Extraire tout** dans un nouveau dossier. Ouvre `Waters-Edition` et glisse `Water.nds` sur `DeSmuME.exe`. Si tu as importé ta sauvegarde, choisis **Continuer**.

Le patch est inclus. L’assistant vérifie les fichiers, applique le patch sur une copie et règle les 8 Mio automatiquement. Tes fichiers restent sur ton PC. Pour partager le mod, envoie le lien de l’assistant. Le ZIP créé contient ton jeu et, si tu l’as ajoutée, ta sauvegarde.

**Conserve une copie de ta sauvegarde d’origine.** Le jeu d’origine ne peut pas lire directement l’extension pour six personnages. Évite les anciens états instantanés de l’émulateur.

<details><summary>Installation manuelle avec xdelta</summary>

1. Sauvegarde à part ta ROM d’origine et ton fichier de sauvegarde `.dsv`. Ferme l’émulateur.
2. Dans [Releases → v0.10.0-beta.1 → Assets](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.1), télécharge **`DQIX-Waters-Edition-v0.10.0-beta.1.xdelta`** et `SHA256SUMS.txt`. Les archives *Source code* contiennent les guides et leurs illustrations.
3. Vérifie que ta copie européenne non modifiée correspond à l’empreinte ci-dessous. Même pour une mise à jour, repars toujours de cette base.
4. Applique le patch sur **une copie** du jeu avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou utilise la commande xdelta3 ci-dessous. Contrôle le résultat avant de jouer.
5. Pour reprendre la configuration testée, utilise une installation séparée de **DeSmuME 0.9.13 x64**. Lance-la une première fois et ferme-la. Dans son `desmume.ini`, ajuste les deux valeurs de la section `[Emulation]` comme indiqué ci-dessous. Le mod requiert **8 Mio de RAM émulée**.
6. Ouvre la ROM modifiée. Pour continuer ta partie, place une copie de la sauvegarde dans le dossier Battery de ce profil avec le même nom de base que la ROM, par exemple `Water.dsv` pour `Water.nds`. Choisis **Continuer**. Les anciens états instantanés de l’émulateur peuvent rétablir du code de la version précédente.

</details>

**Premiers repères.** Sur le terrain, place le curseur sur **Divers → Paramètres de profil** pour lire ta réputation. Chez Vanda, refuse la connexion Wi-Fi, puis accepte la VPC hors ligne. Le stock change toutes les 20 victoires.

### Limites de la bêta

Les tests ciblés en français et en anglais couvrent notamment les menus, les combats et les achats à six. La campagne et le contenu de fin de jeu restent à parcourir intégralement. La configuration standard de 4 Mio est insuffisante. Les autres émulateurs et la console d’origine ne sont pas validés. Deux entrées d’objet sans illustration restent sans miniature.

Pour signaler un problème, ouvre une **Issue** avec les étapes, la zone, la composition de l’équipe et ta configuration. N’envoie ni ROM, ni sauvegarde, ni données personnelles.

## English

### Windows setup

1. [Download the Windows setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.10.0-beta.1/Waters-Edition-Setup-v0.10.0-beta.1.html). Open the `.html` file in Chrome or Edge and choose **EN** to play in English.
2. Drop in your original European Dragon Quest IX `.nds` (YDQP, rev 0) and the [DeSmuME 0.9.13 x64 ZIP](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip). **Leave this ZIP compressed.** If you already have this version, you can use its `.exe` instead. To keep playing an existing game, close DeSmuME and add your `.dsv` save from the `Battery` folder.
3. Click **Prepare my game**, then **Download Waters-Edition.zip**. Right-click this new ZIP → **Extract All** into a new folder. Open `Waters-Edition` and drag `Water.nds` onto `DeSmuME.exe`. If you imported a save, choose **Continue**.

The patch is included. The assistant checks your files, patches a copy and configures 8 MiB automatically. Your files stay on your PC. To share the mod, send the assistant link. The generated ZIP contains your game and any save you added.

**Keep a separate backup of your original save.** The original game cannot directly load the six-member save extension. Avoid loading old emulator states.

<details><summary>Manual installation with xdelta</summary>

1. Back up your original game and your `.dsv` save separately. Close the emulator.
2. Under [Releases → v0.10.0-beta.1 → Assets](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.10.0-beta.1), get **`DQIX-Waters-Edition-v0.10.0-beta.1.xdelta`** and `SHA256SUMS.txt`. The automatic *Source code* archives contain the guides and their illustrations.
3. Check your clean European dump against the hash below. Start from this unmodified file for every update.
4. Apply the patch to **a copy** with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the xdelta3 command below. Verify the resulting file before playing.
5. Use a separate **DeSmuME 0.9.13 x64** installation to match the tested setup. Run it once, close it and edit the two settings in the existing `[Emulation]` section of its `desmume.ini` as shown below. The mod requires **8 MiB of emulated RAM**.
6. Open the patched game. To resume, put a copy of the in-game save in the profile’s Battery folder using the same base name, e.g. `Water.dsv` for `Water.nds`. Choose **Continue**. Old emulator states may restore code from an earlier version.

</details>

**Getting started.** In the field, highlight **Misc. → Profile Settings** to check reputation. When Sellma offers a Wi-Fi connection, decline it and accept offline shopping. Stock refreshes every 20 victories.

### Beta limitations

Targeted French and English tests cover menus, battles and shopping with six members. A full story and postgame playthrough is still pending. Standard 4 MiB mode is insufficient. Other emulators and original hardware are unverified. Two items have no matching illustration.

Report issues with reproduction steps, area, party and settings. Do not upload ROMs, saves or private information.

## Référence technique / Technical reference

**Europe · YDQP · Rev 0 · En, Fr, De, Es, It**

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 3106582 | `7f101521312aa34b377436fb438a13605401ca247b364756f1b21c186799c029` |
| Original | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Patch | 1841502 | `81b1732a9405c1e454a9f3c50e96070b108bc026b3e82a4830e59d18a3819e23` |
| Water's Edition | 259700872 | `5ebe05389798fdca1684abf4dfda64b3ec82fbdc75a94f5668c0fd350af29c11` |

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.10.0-beta.1.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.10.0-beta.1.xdelta" "Water.nds"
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
