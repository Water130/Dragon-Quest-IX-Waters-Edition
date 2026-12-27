# Water’s Edition · v0.11.18 · Build 150

[English](#english) · [Français](#français) · [Release / Publication](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.18) · [Bug report / Signaler un bug](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/new?template=bug.md)

## English

**Windows x64 · [Download the setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.18/Waters-Edition-Setup-v0.11.18.html)**

**Updating from Build 149 or earlier?** Build 150 integrates PR #28, PR #29, PR #32, and PR #34 to rotate small battle card effect icons when they don’t all fit, rebuild the battle `SELECT` page with icons, Magical Mending & full scrolling names (plus three new Modifiers Battle rows), redraw 13 chosen spell icon families, and finish all 232 hand-redrawn 10×10 item list icons ([details](CHANGELOG.md#english)). Start with your original European game, import a backup of your in-game save and extract into a new folder. Choose **Continue** to pick up where you left off.

Choose either column. Both use the same game patch and **8 MiB** of emulated RAM. The HTML file runs locally in Chrome or Edge and includes the patch. Your game and save stay on your computer.

| | DeSmuME | melonDS |
| --- | --- | --- |
| Supply one official ZIP | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Optional save to import | `.dsv` from Battery | `.dsv` or raw 64 KiB `.sav` |
| Extract the result | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Drop `Water.nds` onto | `DeSmuME.exe` | `melonDS.exe` |
| Save location | `Battery/Water.dsv` | `Water.sav` beside `Water.nds` |

1. **Open the assistant.** Download [Waters-Edition-Setup-v0.11.18.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.18/Waters-Edition-Setup-v0.11.18.html) and open it in Chrome or Edge. Choose **EN** for English or **FR** for French, then select your emulator.
2. **Add the game and emulator.** In File Explorer, select the two ZIP files and drop them together onto the page. You can also click each box separately.
   - **Box 1 · Game** — Use your own original European Dragon Quest IX (YDQP, revision 0). Select either the extracted `.nds` or a standard ZIP containing exactly one `.nds`. The uncompressed game must be **256 MiB** (268,435,456 bytes).
   - **Box 2 · Emulator** — Use the official Windows x64 ZIP linked in the table or its original `.exe`. Leave the ZIP intact.
3. **Optional save** — If you are updating, save in game, close the emulator and back up your save first. Add a copy in the third box. Leave it empty for a new game.
4. **Click “Prepare my game”** and download the resulting ZIP. Right-click **this new ZIP** and choose **Extract All** into a new permanent folder. Running directly from the archive can prevent the emulator from loading the 8 MiB settings.
5. **Play.** Drag `Water.nds` onto the executable in that folder. Select **Continue** to resume a save. Avoid old emulator save states, which can restore code from a previous version. The two emulators save separately.

**If the game appears incompatible** — Select the ZIP itself from Downloads. Dragging a file out of an open WinRAR or Windows archive can leave the browser without access to it. For a password-protected archive, a ZIP with several games, a RAR or a 7z file, extract your original `.nds` to a folder first. Check the SHA-256 of the extracted file against **Original** below. Trimmed games and previously patched copies such as `Water.nds` cannot be used as input.

**melonDS** · The assistant sets up a separate Water 8 MiB copy. Keep its `portable` directory, DS mode, software renderer and JIT off. A standard 4 MiB setup cannot run the full mod. The adapter is independent of the melonDS team.

**Keep your originals.** The original game cannot directly load the six-member extension. Keep the ZIP the assistant creates private. It contains your game and any save you imported. To recommend Water’s Edition, share the [project link](README.md). You may share a modified patch for [non-commercial use only, with credit to Water](LICENSE.md#english).

Water allows you to show his contributions in [monetized installation videos and livestreams](LICENSE.md#videos-and-livestreams). Downloads of the mod and its derivatives must remain free.

<details><summary>Manual DeSmuME installation with xdelta</summary>

Download the [xdelta and SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.18). For manual patching, extract the original `.nds` first. v0.11.18 needs the European game. Later patches also work on the original North American version (YDQE, revision 0), but the assistant only takes the European one. Check the original file against the table below. Patch a copy with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the PowerShell example below and check the output hash. Run a separate DeSmuME 0.9.13 x64 once and close it. Set the two options shown below in the existing `[Emulation]` section of `desmume.ini`. Put your save copy in `Battery/Water.dsv` and open `Water.nds`. For melonDS, use the assistant to prepare the emulator as well.

</details>

[Overview](README.md) · [Vocations and spells](VOCATIONS-EN.md) · [Compatibility and changes](CHANGELOG.md#english)

## Français

**Windows x64 · [Télécharger l’assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.18/Waters-Edition-Setup-v0.11.18.html)**

**Tu viens de la v149 ou d’une version antérieure ?** La v150 intègre les PR #28, #29, #32 et #34 pour faire alterner les icônes d’effet des petits cadres lorsqu’elles ne tiennent pas toutes, enrichir la page `SELECT` avec icônes, colonne Soins et noms complets défilants (plus trois réglages Combat dans Modificateurs), redessiner 13 familles d’icônes de sorts et achever les 232 icônes d’objets 10×10 redessinées ([détails](CHANGELOG.md#français)). Repars du jeu européen d’origine, importe une copie de ton journal et extrais le résultat dans un nouveau dossier. Choisis **Continuer** pour reprendre ta partie.

Les deux émulateurs utilisent le même patch et **8 Mio** de mémoire émulée. Le fichier HTML inclut le patch et fonctionne localement dans Chrome ou Edge. Ton jeu et ta sauvegarde restent sur ton PC.

| | DeSmuME | melonDS |
| --- | --- | --- |
| ZIP officiel à fournir | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Sauvegarde facultative | `.dsv` du dossier Battery | `.dsv` ou `.sav` brut de 64 Kio |
| Archive à extraire | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Glisse `Water.nds` sur | `DeSmuME.exe` | `melonDS.exe` |
| Emplacement du journal | `Battery/Water.dsv` | `Water.sav` à côté de `Water.nds` |

1. **Ouvre l’assistant.** Télécharge [Waters-Edition-Setup-v0.11.18.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.18/Waters-Edition-Setup-v0.11.18.html) et ouvre-le dans Chrome ou Edge. Choisis **FR** pour jouer en français ou **EN** pour jouer en anglais, puis sélectionne ton émulateur.
2. **Ajoute le jeu et l’émulateur.** Dans l’Explorateur de fichiers, sélectionne les deux ZIP et glisse-les ensemble sur la page. Tu peux aussi cliquer sur chaque case séparément.
   - **Case 1 · Jeu** — Utilise ta copie européenne d’origine de Dragon Quest IX (YDQP, révision 0). Sélectionne le fichier `.nds` extrait ou un ZIP standard contenant un seul `.nds`. Une fois décompressé, le jeu doit peser **256 Mio** (268 435 456 octets).
   - **Case 2 · Émulateur** — Utilise le ZIP officiel Windows x64 du tableau ou son `.exe` d’origine. Tu peux laisser le ZIP fermé.
3. **Sauvegarde facultative** — Si tu mets le mod à jour, sauvegarde en jeu, ferme l’émulateur et conserve une copie de ton journal. Ajoute une copie dans la troisième case. Laisse-la vide pour commencer une nouvelle partie.
4. **Clique sur « Préparer mon jeu »** et télécharge le ZIP obtenu. Fais un clic droit sur **ce nouveau ZIP** et choisis **Extraire tout** vers un nouveau dossier permanent. Un lancement depuis l’archive peut empêcher l’émulateur de charger ses réglages 8 Mio.
5. **Lance le jeu.** Glisse `Water.nds` sur l’exécutable de ce dossier. Choisis **Continuer** pour reprendre ta partie. Évite les anciens états instantanés de l’émulateur, qui peuvent rétablir du code de la version précédente. Chaque émulateur garde son propre journal.

**Si la ROM semble incompatible** — Sélectionne directement le ZIP dans Téléchargements. Si tu glisses le fichier depuis une archive ouverte dans WinRAR ou dans Windows, le navigateur peut perdre l’accès au fichier. Si l’archive est protégée par mot de passe, contient plusieurs jeux ou est au format RAR ou 7z, extrais d’abord le `.nds` d’origine dans un dossier. Compare son empreinte SHA-256 à la ligne **Original** ci-dessous. Les ROM réduites ou déjà modifiées comme `Water.nds` ne conviennent pas.

**melonDS** · L’assistant prépare une copie distincte de melonDS Water 8 Mio. Conserve son dossier `portable`, le mode DS, le rendu logiciel et le JIT désactivé. Les 4 Mio de la configuration standard ne suffisent pas pour l’ensemble du mod. Cette adaptation est indépendante de l’équipe de melonDS.

**Garde tes originaux.** Le jeu d’origine ne sait pas lire directement l’extension pour six personnages. Garde le ZIP créé par l’assistant en privé. Il contient ton jeu et, si tu l’as ajoutée, ta sauvegarde. Pour faire découvrir Water’s Edition, partage le [lien du projet](FRANCAIS.md). Tu peux partager un patch modifié [uniquement à des fins non commerciales, en créditant Water](LICENSE.md#français).

Water t’autorise à montrer ses contributions dans tes [tutoriels vidéo et directs monétisés](LICENSE.md#vidéos-et-diffusions-en-direct). Le téléchargement du mod et de ses versions dérivées doit rester gratuit.

<details><summary>Installation manuelle de DeSmuME avec xdelta</summary>

Télécharge [le patch xdelta et SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.18). Pour appliquer le patch manuellement, extrais d’abord le `.nds` d’origine. La v0.11.18 demande le jeu européen. Les patchs suivants fonctionnent aussi avec la version nord-américaine d’origine (YDQE, révision 0), mais l’assistant n’accepte que le jeu européen. Vérifie l’empreinte du fichier d’origine dans le tableau ci-dessous. Applique le patch sur une copie avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou la commande PowerShell ci-dessous, puis vérifie le résultat. Lance une copie séparée de DeSmuME 0.9.13 x64 et ferme-la. Modifie les deux réglages indiqués dans la section `[Emulation]` existante de `desmume.ini`. Place une copie de ta partie dans `Battery/Water.dsv` et ouvre `Water.nds`. Pour melonDS, passe par l’assistant afin de préparer aussi l’émulateur.

</details>

[Présentation](FRANCAIS.md) · [Vocations et sorts](VOCATIONS.md) · [Compatibilité et nouveautés](CHANGELOG.md#français)

## Référence technique / Technical reference

**Europe · YDQP · Rev 0 · En, Fr, De, Es, It**

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 4109042 | `19fc6cc3c4a5da0edde011d4f1b7414c255e75d13c8dfab0606db6714bf1429a` |
| Original | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Original (North America / Amérique du Nord, YDQE, after / après v0.11.18) | 268435456 | `a5bbe96f69256d973c145d92e69bb8813b6f07edf28abfd9d69b9c2c75599b32` |
| Patch | 2584220 | `d0299be12305ea4acc96cc1ccf23132a39c72dc4536564da33513e98b6f87e71` |
| Water's Edition | 259955336 | `ea0e01c2a3d385b1d16e4027b190824a9f90407c8ac4a8ac58b7a842403d7630` |

**melonDS 1.1 x64** · [Upstream source / Sources du projet](https://github.com/melonDS-emu/melonDS/tree/1.1) · [License / Licence](https://github.com/melonDS-emu/melonDS/blob/1.1/LICENSE)

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.11.18.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.11.18.xdelta" "Water.nds"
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
- **Sana** ([@simplysanatori](https://github.com/simplysanatori)) · Contribution — fonctionnalités, correctifs à six, interface et pixel art / Contributor — features, six-member fixes, UI and pixel art
- **Guilde des aventuriers / Adventurers’ Guild** · Compositions originales pour l’EXP / Original EXP cues
- [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) · Échantillons / Samples · CC0 1.0
- [DQIX Wiki](https://github.com/DQIX/wiki) · Documentation technique / Technical reference
