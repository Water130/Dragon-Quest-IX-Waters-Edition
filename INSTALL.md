# Water’s Edition · v0.11.24 · Build 156

[English](#english) · [Français](#français) · [Deutsch](#deutsch) · [Italiano](#italiano) · [Español](#español) · [Release / Publication](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.24) · [Bug report / Signaler un bug](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/new?template=bug.md)

## English

**Windows x64 · [Download the setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html)**

**Updating an existing game?** Build 156 adds New Game speed/difficulty setup screens, an **Item Sparkles** switch with depth occlusion & wardrobe alignment, Patty’s second-vocation preservation, and the level-up skill title bar fix across all five languages and EU/US games (PR #40, #41, #43 & #44). English and French share one patch; German, Italian and Spanish each have their own. Save in game, close the emulator and import a copy of the save. Keep your backup and avoid old emulator save states. The 32-quest log stays intact.

Choose either column. Both use the same game patch and **8 MiB** of emulated RAM. The HTML file runs locally in Chrome or Edge and includes the patch. Your game and save stay on your computer.

| | DeSmuME | melonDS |
| --- | --- | --- |
| Supply one official ZIP | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Optional save to import | `.dsv` from Battery | `.dsv` or raw 64 KiB `.sav` |
| Extract the result | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Drop `Water.nds` onto | `DeSmuME.exe` | `melonDS.exe` |
| Save location | `Battery/Water.dsv` | `Water.sav` beside `Water.nds` |

1. **Open the assistant.** Download [Waters-Edition-Setup-v0.11.24.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html) and open it in Chrome or Edge. Choose **EN**, **FR**, **DE**, **IT** or **ES**, then select your emulator.
2. **Add the game and emulator.** In File Explorer, select the two ZIP files and drop them together onto the page. You can also click each box separately.
   - **Box 1 · Game** — Use your own original European (`YDQP`) or North American (`YDQE`) Dragon Quest IX (revision 0). Select either the extracted `.nds` or a standard ZIP containing exactly one `.nds`. The uncompressed game must be **256 MiB** (268,435,456 bytes).
   - **Box 2 · Emulator** — Use the official Windows x64 ZIP linked in the table or its original `.exe`. Leave the ZIP intact.
3. **Optional save** — If you are updating, save in game, close the emulator and back up your save first. Add a copy in the third box. Leave it empty for a new game.
4. **Click “Prepare my game”** and download the resulting ZIP. Right-click **this new ZIP** and choose **Extract All** into a new permanent folder. Running directly from the archive can prevent the emulator from loading the 8 MiB settings.
5. **Play.** Drag `Water.nds` onto the executable in that folder. Select **Continue** to resume a save. Avoid old emulator save states, which can restore code from a previous version. The two emulators save separately.

**If the game appears incompatible** — Select the ZIP itself from Downloads. Dragging a file out of an open WinRAR or Windows archive can leave the browser without access to it. For a password-protected archive, a ZIP with several games, a RAR or a 7z file, extract your original `.nds` to a folder first. Check the SHA-256 of the extracted file against **Original** below. Trimmed games and previously patched copies such as `Water.nds` cannot be used as input.

**melonDS** · The assistant sets up a separate Water 8 MiB copy. Keep its `portable` directory, DS mode, software renderer and JIT off. A standard 4 MiB setup cannot run the full mod. The adapter is independent of the melonDS team.

**Keep your originals.** The original game cannot directly load the six-member extension. Keep the ZIP the assistant creates private. It contains your game and any save you imported. To recommend Water’s Edition, share the [project link](README.md). You may share a modified patch for [non-commercial use only, with credit to Water](LICENSE.md#english).

Water allows you to show his contributions in [monetized installation videos and livestreams](LICENSE.md#videos-and-livestreams). Downloads of the mod and its derivatives must remain free.

<details><summary>Manual DeSmuME installation with xdelta</summary>

Pick the patch in the table below and match the firmware language in `[Firmware]`. Download the [xdelta and SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.24). For manual patching, extract the original `.nds` first. Check the original file against the table below. Patch a copy with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the PowerShell example below and check the output hash. Run a separate DeSmuME 0.9.13 x64 once and close it. Set the two options shown below in the existing `[Emulation]` section of `desmume.ini`. Put your save copy in `Battery/Water.dsv` and open `Water.nds`. For melonDS, use the assistant to prepare the emulator as well.

</details>

[Overview](README.md) · [Vocations and spells](VOCATIONS-EN.md) · [Compatibility and changes](CHANGELOG.md#english)

## Français

**Windows x64 · [Télécharger l’assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html)**

**Tu as déjà une partie en cours ?** La v156 ajoute les écrans de réglages en nouvelle partie, l’interrupteur **Scintillement** (profondeur murs et armoires corrigées), la conservation des secondes vocations chez Tulipe et le fond de la barre L/R après montée de niveau dans les cinq langues et en EU/US (PR #40, #41, #43 & #44). Le français et l’anglais partagent un patch ; l’allemand, l’italien et l’espagnol ont chacun le leur. Sauvegarde en jeu, ferme l’émulateur et importe une copie de ta partie. Garde une sauvegarde séparée et évite les anciens états instantanés. Le journal de 32 quêtes reste intact.

Les deux émulateurs utilisent le même patch et **8 Mio** de mémoire émulée. Le fichier HTML inclut le patch et fonctionne localement dans Chrome ou Edge. Ton jeu et ta sauvegarde restent sur ton PC.

| | DeSmuME | melonDS |
| --- | --- | --- |
| ZIP officiel à fournir | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Sauvegarde facultative | `.dsv` du dossier Battery | `.dsv` ou `.sav` brut de 64 Kio |
| Archive à extraire | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Glisse `Water.nds` sur | `DeSmuME.exe` | `melonDS.exe` |
| Emplacement du journal | `Battery/Water.dsv` | `Water.sav` à côté de `Water.nds` |

1. **Ouvre l’assistant.** Télécharge [Waters-Edition-Setup-v0.11.24.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html) et ouvre-le dans Chrome ou Edge. Choisis **FR**, **EN**, **DE**, **IT** ou **ES**, puis sélectionne ton émulateur.
2. **Ajoute le jeu et l’émulateur.** Dans l’Explorateur de fichiers, sélectionne les deux ZIP et glisse-les ensemble sur la page. Tu peux aussi cliquer sur chaque case séparément.
   - **Case 1 · Jeu** — Utilise ta copie d’origine européenne (`YDQP`) ou nord-américaine (`YDQE`) de Dragon Quest IX (révision 0). Sélectionne le fichier `.nds` extrait ou un ZIP standard contenant un seul `.nds`. Une fois décompressé, le jeu doit peser **256 Mio** (268 435 456 octets).
   - **Case 2 · Émulateur** — Utilise le ZIP officiel Windows x64 du tableau ou son `.exe` d’origine. Tu peux laisser le ZIP fermé.
3. **Sauvegarde facultative** — Si tu mets le mod à jour, sauvegarde en jeu, ferme l’émulateur et conserve une copie de ton journal. Ajoute une copie dans la troisième case. Laisse-la vide pour commencer une nouvelle partie.
4. **Clique sur « Préparer mon jeu »** et télécharge le ZIP obtenu. Fais un clic droit sur **ce nouveau ZIP** et choisis **Extraire tout** vers un nouveau dossier permanent. Un lancement depuis l’archive peut empêcher l’émulateur de charger ses réglages 8 Mio.
5. **Lance le jeu.** Glisse `Water.nds` sur l’exécutable de ce dossier. Choisis **Continuer** pour reprendre ta partie. Évite les anciens états instantanés de l’émulateur, qui peuvent rétablir du code de la version précédente. Chaque émulateur garde son propre journal.

**Si la ROM semble incompatible** — Sélectionne directement le ZIP dans Téléchargements. Si tu glisses le fichier depuis une archive ouverte dans WinRAR ou dans Windows, le navigateur peut perdre l’accès au fichier. Si l’archive est protégée par mot de passe, contient plusieurs jeux ou est au format RAR ou 7z, extrais d’abord le `.nds` d’origine dans un dossier. Compare son empreinte SHA-256 à la ligne **Original** ci-dessous. Les ROM réduites ou déjà modifiées comme `Water.nds` ne conviennent pas.

**melonDS** · L’assistant prépare une copie distincte de melonDS Water 8 Mio. Conserve son dossier `portable`, le mode DS, le rendu logiciel et le JIT désactivé. Les 4 Mio de la configuration standard ne suffisent pas pour l’ensemble du mod. Cette adaptation est indépendante de l’équipe de melonDS.

**Garde tes originaux.** Le jeu d’origine ne sait pas lire directement l’extension pour six personnages. Garde le ZIP créé par l’assistant en privé. Il contient ton jeu et, si tu l’as ajoutée, ta sauvegarde. Pour faire découvrir Water’s Edition, partage le [lien du projet](FRANCAIS.md). Tu peux partager un patch modifié [uniquement à des fins non commerciales, en créditant Water](LICENSE.md#français).

Water t’autorise à montrer ses contributions dans tes [tutoriels vidéo et directs monétisés](LICENSE.md#vidéos-et-diffusions-en-direct). Le téléchargement du mod et de ses versions dérivées doit rester gratuit.

<details><summary>Installation manuelle de DeSmuME avec xdelta</summary>

Choisis le patch du tableau et règle la langue correspondante dans `[Firmware]`. Télécharge [le patch xdelta et SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.24). Pour appliquer le patch manuellement, extrais d’abord le `.nds` d’origine. Vérifie l’empreinte du fichier d’origine dans le tableau ci-dessous. Applique le patch sur une copie avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou la commande PowerShell ci-dessous, puis vérifie le résultat. Lance une copie séparée de DeSmuME 0.9.13 x64 et ferme-la. Modifie les deux réglages indiqués dans la section `[Emulation]` existante de `desmume.ini`. Place une copie de ta partie dans `Battery/Water.dsv` et ouvre `Water.nds`. Pour melonDS, passe par l’assistant afin de préparer aussi l’émulateur.

</details>

[Présentation](FRANCAIS.md) · [Vocations et sorts](VOCATIONS.md) · [Compatibilité et nouveautés](CHANGELOG.md#français)

## Deutsch

1. Lade den [Installationsassistenten](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html) herunter und öffne die HTML-Datei in Chrome oder Edge unter Windows x64. Wähle **DE** und DeSmuME oder melonDS.
2. Wähle dein unverändertes europäisches (`YDQP`) oder nordamerikanisches (`YDQE`) Dragon Quest IX (Revision 0) als `.nds` oder ZIP mit genau einer `.nds` und das offizielle Emulatorarchiv über den Link im Assistenten. Du kannst auch die originale `.exe` verwenden.
3. Sichere deinen Spielstand und schließe den Emulator. Wähle bei Bedarf eine Kopie der `.dsv` oder bei melonDS auch eine 64-KiB-`.sav`. Verwende keine Emulator-Schnellspeicherstände.
4. Klicke auf **Spiel vorbereiten**, lade das ZIP herunter und entpacke es vollständig in einen neuen Ordner. Ziehe `Water.nds` auf die enthaltene Emulator-Datei. Lass bei melonDS den Software-Renderer ein- und JIT ausgeschaltet.
5. Für einen Sprachwechsel erstelle mit dem Assistenten eine neue Kopie aus dem Original und deinem Spielstand. Die Speicherstände der beiden Emulatoren werden getrennt geführt.

## Italiano

1. Scarica l’[assistente](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html) e apri il file HTML in Chrome o Edge su Windows x64. Seleziona **IT** e DeSmuME o melonDS.
2. Scegli la tua copia originale europea (`YDQP`) o nordamericana (`YDQE`) di Dragon Quest IX (revisione 0) in formato `.nds` o ZIP con un solo file `.nds`. Aggiungi lo ZIP ufficiale dell’emulatore dal collegamento nell’assistente o il file `.exe` originale.
3. Salva nel gioco, chiudi l’emulatore e conserva una copia di sicurezza. Puoi importare una copia del file `.dsv` o, per melonDS, anche un file `.sav` da 64 KiB. Evita gli stati dell’emulatore.
4. Premi **Prepara il gioco**, scarica lo ZIP ed estrailo interamente in una nuova cartella. Trascina `Water.nds` sull’eseguibile incluso. Con melonDS mantieni il rendering software attivo e il JIT disattivato.
5. Per cambiare lingua ripeti la procedura con il gioco originale e una copia del salvataggio. Gli emulatori non sincronizzano le partite.

## Español

1. Descarga el [asistente](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/Waters-Edition-Setup-v0.11.24.html) y abre el archivo HTML en Chrome o Edge para Windows x64. Selecciona **ES** y DeSmuME o melonDS.
2. Elige tu copia original europea (`YDQP`) o norteamericana (`YDQE`) de Dragon Quest IX (revisión 0) en formato `.nds` o ZIP con un único archivo `.nds`. Añade el ZIP oficial del emulador desde el enlace del asistente o el archivo `.exe` original.
3. Guarda la partida dentro del juego, cierra el emulador y conserva una copia de seguridad. Puedes importar una copia del archivo `.dsv` o, para melonDS, también un `.sav` de 64 KiB. Evita los estados del emulador.
4. Pulsa **Preparar el juego**, descarga el ZIP y extrae todo en una carpeta nueva. Arrastra `Water.nds` al ejecutable incluido. En melonDS mantén el renderizado por software activado y el JIT desactivado.
5. Para cambiar el idioma repite la instalación con el original y una copia de tu partida. Los emuladores no sincronizan los archivos de guardado.

## Référence technique / Technical reference

**Europe · YDQP · Rev 0** & **North America / Amérique du Nord · YDQE · Rev 0** · En, Fr, De, Es, It

| Language · Langue | Patch | Firmware |
|---|---|---|
| English | [DQIX-Waters-Edition-v0.11.24.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/DQIX-Waters-Edition-v0.11.24.xdelta) | `Language=1` |
| Français | [DQIX-Waters-Edition-v0.11.24.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/DQIX-Waters-Edition-v0.11.24.xdelta) | `Language=2` |
| Deutsch | [DQIX-Waters-Edition-v0.11.24-de.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/DQIX-Waters-Edition-v0.11.24-de.xdelta) | `Language=3` |
| Italiano | [DQIX-Waters-Edition-v0.11.24-it.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/DQIX-Waters-Edition-v0.11.24-it.xdelta) | `Language=4` |
| Español | [DQIX-Waters-Edition-v0.11.24-es.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.24/DQIX-Waters-Edition-v0.11.24-es.xdelta) | `Language=5` |

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 16896073 | `5221459b9fdf2b068adedf64e7ee21d5b2039b1c2b74dccdbc499b87d1e837b4` |
| Original EU (`YDQP`, rev 0) | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Original US (`YDQE`, rev 0) | 268435456 | `a5bbe96f69256d973c145d92e69bb8813b6f07edf28abfd9d69b9c2c75599b32` |
| Patch EN / FR | 3035597 | `b86481cfd3b21104427e50bb919965c616094e8aab3b7002c2eb0fd28904729d` |
| Water's Edition EN / FR | 260054472 | `2180d97c0f3fdec5b9b483317625eea48167d1b6053c153bf38ae6bf1cf2b591` |
| Patch DE | 3044588 | `34f77d12a696094a712cfe44b5d10a9c1ad217fe8340838c7c96eafd4268196e` |
| Water's Edition DE | 260062664 | `d59e442316fb61bcbd8e0b317ca82a73021b3a2c1b046faf8cb11fc081e3541c` |
| Patch IT | 3041791 | `1663642e914998aaf6604da902e0eb4dac3c9805c83791867aa2458f4669ee27` |
| Water's Edition IT | 260062664 | `cc2c061ae25759e81bc73b5ad701bdf9e73ea10328e35a427008a998d9c6615d` |
| Patch ES | 3041982 | `8ed9c0617869c1f02e56c9cd12e7c586ffc035416228410023a668d2712f3402` |
| Water's Edition ES | 260061128 | `a1eef251ff6b83b459b57a2b2c325a1ee943046e379fe435295fde8f8a615715` |

**melonDS 1.1 x64** · [Upstream source / Sources du projet](https://github.com/melonDS-emu/melonDS/tree/1.1) · [License / Licence](https://github.com/melonDS-emu/melonDS/blob/1.1/LICENSE)

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

**Example · Exemple · EN / FR**

For DE, IT or ES, use the matching filename from the table. Set `Language` to the number for your language, including `2` for French.

Pour DE, IT ou ES, reprends le nom du fichier du tableau. Règle `Language` sur le numéro de ta langue, dont `2` pour le français.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.11.24.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.11.24.xdelta" "Water.nds"
Get-FileHash -Algorithm SHA256 -LiteralPath 'Water.nds'
```

**DeSmuME · desmume.ini**

```ini
[Emulation]
DebugConsole=1
CPUmode=0

[Firmware]
Language=1
```

## Crédits / Credits

Projet indépendant de fans sans affiliation officielle avec Square Enix, Level-5 ou Nintendo. Le jeu et l’émulateur sont à fournir séparément.

Independent fan project unaffiliated with Square Enix, Level-5 or Nintendo. Supply the game and emulator separately.

- **Water** · Water's Edition
- **Sana** ([@simplysanatori](https://github.com/simplysanatori)) · Contribution — fonctionnalités, correctifs à six, interface et pixel art / Contributor — features, six-member fixes, UI and pixel art
- **Guilde des aventuriers / Adventurers’ Guild** · Compositions originales pour l’EXP / Original EXP cues
- [Versilian Studios Chamber Orchestra 2 Community Edition](https://github.com/sgossner/VSCO-2-CE/tree/440300901dfe9275fd84e0b7763af1f8443ae62e) · Échantillons / Samples · CC0 1.0
- [DQIX Wiki](https://github.com/DQIX/wiki) · Documentation technique / Technical reference
