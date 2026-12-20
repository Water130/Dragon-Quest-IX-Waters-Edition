# Water’s Edition · v0.11.2 · Build 128

[English](#english) · [Français](#français) · [Release / Publication](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.2) · [Bug report / Signaler un bug](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/new?template=bug.md)

## English

**Windows x64 · [Download the setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.2/Waters-Edition-Setup-v0.11.2.html)**
Choose either column. Both use the same game patch and **8 MiB** of emulated RAM. The HTML file runs locally in Chrome or Edge and includes the patch. Your game and save stay on your computer.

| | DeSmuME | melonDS |
| --- | --- | --- |
| Supply one official ZIP | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Optional save to import | `.dsv` from Battery | `.dsv` or raw 64 KiB `.sav` |
| Extract the result | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Drop `Water.nds` onto | `DeSmuME.exe` | `melonDS.exe` |
| Save location | `Battery/Water.dsv` | `Water.sav` beside `Water.nds` |

1. **Updating?** Save in game, close the emulator and make a backup of the save in another folder. Always start with your original European Dragon Quest IX file (`.nds`, YDQP, revision 0). The game applies the corrected bonuses when you load your in-game save.
2. Open the downloaded HTML file. Select **EN** and your emulator. Add your original game and the unopened ZIP above. You can also use the original emulator executable from that ZIP. Add a copy of your save if you have one.
3. Click **Prepare my game**, then download the resulting ZIP. Right-click it and choose **Extract All** into a new permanent folder. Windows’ temporary folder can prevent DeSmuME from reading its settings.
4. Drag `Water.nds` onto the executable **in that new folder**. Select **Continue** to resume a save. Old save states can restore earlier code. The two emulators save separately.

**melonDS** · The assistant sets up a separate Water 8 MiB copy. Keep its `portable` directory, DS mode, software renderer and JIT off. A standard 4 MiB setup cannot run the full mod. The adapter is independent of the melonDS team.

**Keep your originals.** The original game cannot directly load the six-member extension. Share the assistant link only. The ZIP you create contains your game and any save you imported.

<details><summary>Manual DeSmuME installation with xdelta</summary>

Download the [xdelta and SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.2). Check the original file against the table below. Patch a copy with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the PowerShell example below and check the output hash. Run a separate DeSmuME 0.9.13 x64 once and close it. Set the two options shown below in the existing `[Emulation]` section of `desmume.ini`. Put your save copy in `Battery/Water.dsv` and open `Water.nds`. For melonDS, use the assistant to prepare the emulator as well.

</details>

[Overview](README.md) · [Vocations and spells](VOCATIONS-EN.md) · [Compatibility and changes](CHANGELOG.md#english)

## Français

**Windows x64 · [Télécharger l’assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.2/Waters-Edition-Setup-v0.11.2.html)**
Les deux émulateurs utilisent le même patch et **8 Mio** de mémoire émulée. Le fichier HTML inclut le patch et fonctionne localement dans Chrome ou Edge. Ton jeu et ta sauvegarde restent sur ton PC.

| | DeSmuME | melonDS |
| --- | --- | --- |
| ZIP officiel à fournir | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Sauvegarde facultative | `.dsv` du dossier Battery | `.dsv` ou `.sav` brut de 64 Kio |
| Archive à extraire | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Glisse `Water.nds` sur | `DeSmuME.exe` | `melonDS.exe` |
| Emplacement du journal | `Battery/Water.dsv` | `Water.sav` à côté de `Water.nds` |

1. **Tu mets le mod à jour ?** Sauvegarde en jeu, ferme l’émulateur et conserve une copie du journal dans un autre dossier. Repars de ton jeu européen d’origine (`.nds`, YDQP, révision 0). Le jeu applique les bonus corrigés au chargement du journal.
2. Ouvre le fichier HTML téléchargé. Sélectionne **FR** et ton émulateur. Ajoute le jeu d’origine et le ZIP ci-dessus sans le décompresser. Tu peux aussi fournir l’exécutable d’origine de cette archive. Pour reprendre ta partie, ajoute une copie du journal.
3. Clique sur **Préparer mon jeu**, puis télécharge le ZIP proposé. Fais un clic droit sur ce ZIP et choisis **Extraire tout** vers un nouveau dossier permanent. Dans le dossier temporaire de Windows, DeSmuME peut ignorer ses réglages.
4. Glisse `Water.nds` sur l’exécutable **du nouveau dossier**. Choisis **Continuer** pour reprendre ta partie. Un ancien état instantané peut rétablir du code de la version précédente. Chaque émulateur conserve son propre journal.

**melonDS** · L’assistant prépare une copie distincte de melonDS Water 8 Mio. Conserve son dossier `portable`, le mode DS, le rendu logiciel et le JIT désactivé. Les 4 Mio de la configuration standard ne suffisent pas pour l’ensemble du mod. Cette adaptation est indépendante de l’équipe de melonDS.

**Garde tes originaux.** Le jeu d’origine ne sait pas lire directement l’extension pour six personnages. Partage uniquement le lien de l’assistant. Le ZIP créé contient ton jeu et, si tu l’as ajoutée, ta sauvegarde.

<details><summary>Installation manuelle de DeSmuME avec xdelta</summary>

Télécharge [le patch xdelta et SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.2). Vérifie l’empreinte du fichier d’origine dans le tableau ci-dessous. Applique le patch sur une copie avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou la commande PowerShell ci-dessous, puis vérifie le résultat. Lance une copie séparée de DeSmuME 0.9.13 x64 et ferme-la. Modifie les deux réglages indiqués dans la section `[Emulation]` existante de `desmume.ini`. Place une copie de ta partie dans `Battery/Water.dsv` et ouvre `Water.nds`. Pour melonDS, passe par l’assistant afin de préparer aussi l’émulateur.

</details>

[Présentation](FRANCAIS.md) · [Vocations et sorts](VOCATIONS.md) · [Compatibilité et nouveautés](CHANGELOG.md#français)

## Référence technique / Technical reference

**Europe · YDQP · Rev 0 · En, Fr, De, Es, It**

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 3855214 | `8e6b8ae68d41624ef94aa3c97dd17964884e5690fdf323c00bfd25f1d70cbf64` |
| Original | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Patch | 2397139 | `9154682d605f5dde2853cebd7cefd8ed7bb125db010ce2ffc8e43f3916eb8e40` |
| Water's Edition | 259858056 | `06b237e017dba47bbc1c891cf1a0df05cf8ebb19ce39f169c88b006386d8d731` |

**melonDS 1.1 x64** · [Upstream source / Sources du projet](https://github.com/melonDS-emu/melonDS/tree/1.1) · [License / Licence](https://github.com/melonDS-emu/melonDS/blob/1.1/LICENSE)

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.11.2.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.11.2.xdelta" "Water.nds"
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
