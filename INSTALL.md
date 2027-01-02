# Water’s Edition · v0.11.33 · Build 165

[English](#english) · [Français](#français) · [Deutsch](#deutsch) · [Italiano](#italiano) · [Español](#español) · [Release / Publication](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.33) · [Bug report / Signaler un bug](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/issues/new?template=bug.md)

## English

**Windows x64 · [Download the setup assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html)** · **[Linux and by hand](#melonds-by-hand-on-windows-or-linux)**

**Updating an existing game?** Build 165 syncs quest bubbles and bookshelf recipe scrolls (adding a **Recipe Markers** toggle under **Modifiers → Alchemy**), fixes Ivor and Aquila in story scenes, restores Right as Rain and Moai/Darkonium Slime body slam battle messages across all five languages, and fixes party 3D colours after Recruit a Friend or Makeover at Patty’s (PR #69, #71–#73), while keeping all Build 164 multiplayer and UI improvements intact. Fully compatible with v0.11.30–v0.11.32 saves (all consoles must run v0.11.33 in multiplayer; unequip any second weapon before downgrading to `<= v0.11.29`). English and French share one patch; German, Italian and Spanish each have their own. Save in game, close the emulator and import a copy of the save. Keep your backup and avoid old emulator save states. The 32-quest log stays intact.

Choose either column. Both use the same game patch and **8 MiB** of emulated RAM. The HTML file runs locally in Chrome or Edge and includes the patch. Your game and save stay on your computer.

| | DeSmuME | melonDS |
| --- | --- | --- |
| Supply one official ZIP | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Optional save to import | `.dsv` from Battery | `.dsv` or raw 64 KiB `.sav` |
| Extract the result | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Drop `Water.nds` onto | `DeSmuME.exe` | `melonDS.exe` |
| Save location | `Battery/Water.dsv` | `Water.sav` beside `Water.nds` |

1. **Open the assistant.** Download [Waters-Edition-Setup-v0.11.33.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html) and open it in Chrome or Edge. Choose **EN**, **FR**, **DE**, **IT** or **ES**, then select your emulator.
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

Pick the patch in the table below and match the firmware language in `[Firmware]`. Download the [xdelta and SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.33). For manual patching, extract the original `.nds` first. Check the original file against the table below. Patch a copy with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the PowerShell example below and check the output hash. Run a separate DeSmuME 0.9.13 x64 once and close it. Set the two options shown below in the existing `[Emulation]` section of `desmume.ini`. Put your save copy in `Battery/Water.dsv` and open `Water.nds`. For melonDS, use the assistant or follow [melonDS by hand](#melonds-by-hand-on-windows-or-linux).

</details>

### melonDS by hand, on Windows or Linux

This is the way without the setup assistant, on Windows x64 or on Linux with an x86_64 processor. You need your original European (`YDQP`) or North American (`YDQE`) game (revision 0) as an `.nds`, the patch for your language from the [v0.11.33 release](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.33), and `melonDS-1.1-windows-x86_64.zip` or `melonDS-1.1-appimage-x86_64.zip` from the official [melonDS 1.1 release](https://github.com/melonDS-emu/melonDS/releases/tag/1.1).

| Game language | Patch | Language in melonDS |
| --- | --- | --- |
| English | `DQIX-Waters-Edition-v0.11.33.xdelta` | English |
| French | `DQIX-Waters-Edition-v0.11.33.xdelta` | French |
| German | `DQIX-Waters-Edition-v0.11.33-de.xdelta` | German |
| Italian | `DQIX-Waters-Edition-v0.11.33-it.xdelta` | Italian |
| Spanish | `DQIX-Waters-Edition-v0.11.33-es.xdelta` | Spanish |

melonDS has 4 MiB of DS memory fixed in the program, with no setting for it, and the mod needs 8 MiB. So you change one byte in your own copy.

**Linux** (needs `xdelta3` and `unzip`). Put the three files in `~/Downloads`, name your game `game.nds` and use the name of your patch. Then run these lines one by one.

```sh
mkdir ~/Waters-Edition
cd ~/Waters-Edition
xdelta3 -d -s ~/Downloads/game.nds ~/Downloads/DQIX-Waters-Edition-v0.11.33.xdelta Water.nds
sha256sum Water.nds
unzip ~/Downloads/melonDS-1.1-appimage-x86_64.zip
./melonDS-x86_64.AppImage --appimage-extract
mkdir squashfs-root/usr/bin/portable
sha256sum squashfs-root/usr/bin/melonDS
printf '\177' | dd of=squashfs-root/usr/bin/melonDS bs=1 seek=1925045 conv=notrunc
sha256sum squashfs-root/usr/bin/melonDS
./squashfs-root/AppRun
```

**Windows**

1. Patch a copy of your game with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) or the [PowerShell example](#référence-technique--technical-reference) further down, and name the result `Water.nds`.
2. Extract the melonDS ZIP into a new folder of its own and move `Water.nds` there.
3. Open PowerShell in that folder and run these lines, then start `melonDS.exe`.

```powershell
Get-FileHash melonDS.exe
$b = [IO.File]::ReadAllBytes("$PWD\melonDS.exe"); $b[0x84A84] = 0x7F; [IO.File]::WriteAllBytes("$PWD\melonDS.exe", $b)
Get-FileHash melonDS.exe
```

**Check** `Water.nds` against the [table below](#référence-technique--technical-reference). The melonDS program has to match these before and after the change. If the first one is different, stop.

| melonDS 1.1 program | SHA-256 |
| --- | --- |
| Linux `melonDS`, before | `0cf922ca9066230816d83ecdf2d0f786641536238141cd5d384d9a742517f891` |
| Linux `melonDS`, after | `c8a62083a113184002e2f20bfbfdbc353b18e2250679937bc90bae0602be7edd` |
| Windows `melonDS.exe`, before | `04738277ba1d7ea0b7408608755d746193a68a9bfa628e2759140a9f2d5ab109` |
| Windows `melonDS.exe`, after | `b4db1215010f3e72b1a6be852631ad691659964e8b371a339d1ee6ee2c7b8237` |

**Settings.** Set these two before you open the game.

- **Buttons:** a new copy has none. Set them under **Config → Input and hotkeys**, for the keyboard or a controller.
- **Language:** under **Config → Firmware settings**, choose the **Language** of your patch.

Then pick `Water.nds` with **File → Open ROM...**. On Linux you can also start it later with `cd ~/Waters-Edition` and `./squashfs-root/AppRun Water.nds`.

Your save is `Water.sav` next to `Water.nds`. To continue a save, put a copy of your 64 KiB `.sav` there under that name before you open the game. Leave **Save files path** under **Config → Path settings** empty, and save in the game rather than with save states.

A new copy already has console type **DS**, **Boot game directly**, JIT off and the software renderer, which is what the setup assistant uses. These two can be changed:

| Setting | Same as the setup assistant | Optional |
| --- | --- | --- |
| **Config → Emu settings → CPU emulation → Enable JIT recompiler** | Off | On, for more speed |
| **Config → Video settings → 3D renderer** | Software | **OpenGL (Classic)** or **OpenGL (Compute shader)**, with a 4x **Internal resolution** for sharper 3D |

The optional ones were only tried on Linux, with a software OpenGL driver instead of a graphics card. If something goes wrong, go back to the middle column.

[Overview](README.md) · [Vocations and spells](VOCATIONS-EN.md) · [Compatibility and changes](CHANGELOG.md#english)

## Français

**Windows x64 · [Télécharger l’assistant](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html)** · **[Linux et à la main](#melonds-à-la-main-sous-windows-ou-linux)**

**Tu as déjà une partie en cours ?** La v165 synchronise les bulles de quête et le parchemin des bibliothèques (avec l’option **Marqueurs** dans **Modificateurs → Alchimie**), corrige la participation d’Ivor et Aquila dans les scènes, rétablit les phrases de combat de Pluie bénéfique et de l’écrasement des Moaï / Gluant ténérium dans les cinq langues, et corrige les couleurs 3D du groupe après Recruter un ami ou Relooking chez Bérangère (PR #69, #71 à #73), tout en conservant l’ensemble des nouveautés de la v164. 100 % compatible avec les sauvegardes v0.11.30 à v0.11.32 (toutes les consoles doivent être en v0.11.33 en multijoueur ; retire toute deuxième arme avant de revenir en `<= v0.11.29`). Le français et l’anglais partagent un patch ; l’allemand, l’italien et l’espagnol ont chacun le leur. Sauvegarde en jeu, ferme l’émulateur et importe une copie de ta partie. Garde une sauvegarde séparée et évite les anciens états instantanés. Le journal de 32 quêtes reste intact.

Les deux émulateurs utilisent le même patch et **8 Mio** de mémoire émulée. Le fichier HTML inclut le patch et fonctionne localement dans Chrome ou Edge. Ton jeu et ta sauvegarde restent sur ton PC.

| | DeSmuME | melonDS |
| --- | --- | --- |
| ZIP officiel à fournir | [0.9.13 x64](https://github.com/TASEmulators/desmume/releases/download/release_0_9_13/desmume-0.9.13-win64.zip) | [1.1 x64](https://github.com/melonDS-emu/melonDS/releases/download/1.1/melonDS-1.1-windows-x86_64.zip) |
| Sauvegarde facultative | `.dsv` du dossier Battery | `.dsv` ou `.sav` brut de 64 Kio |
| Archive à extraire | `Waters-Edition.zip` | `Waters-Edition-melonDS.zip` |
| Glisse `Water.nds` sur | `DeSmuME.exe` | `melonDS.exe` |
| Emplacement du journal | `Battery/Water.dsv` | `Water.sav` à côté de `Water.nds` |

1. **Ouvre l’assistant.** Télécharge [Waters-Edition-Setup-v0.11.33.html](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html) et ouvre-le dans Chrome ou Edge. Choisis **FR**, **EN**, **DE**, **IT** ou **ES**, puis sélectionne ton émulateur.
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

Choisis le patch du tableau et règle la langue correspondante dans `[Firmware]`. Télécharge [le patch xdelta et SHA256SUMS.txt](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.33). Pour appliquer le patch manuellement, extrais d’abord le `.nds` d’origine. Vérifie l’empreinte du fichier d’origine dans le tableau ci-dessous. Applique le patch sur une copie avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou la commande PowerShell ci-dessous, puis vérifie le résultat. Lance une copie séparée de DeSmuME 0.9.13 x64 et ferme-la. Modifie les deux réglages indiqués dans la section `[Emulation]` existante de `desmume.ini`. Place une copie de ta partie dans `Battery/Water.dsv` et ouvre `Water.nds`. Pour melonDS, passe par l’assistant ou suis [melonDS à la main](#melonds-à-la-main-sous-windows-ou-linux).

</details>

### melonDS à la main, sous Windows ou Linux

C’est la méthode sans l’assistant, sous Windows x64 ou sous Linux avec un processeur x86_64. Il te faut ta copie d’origine européenne (`YDQP`) ou nord-américaine (`YDQE`) du jeu (révision 0) en `.nds`, le patch de ta langue depuis la [version v0.11.33](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/tag/v0.11.33), et `melonDS-1.1-windows-x86_64.zip` ou `melonDS-1.1-appimage-x86_64.zip` depuis la [version 1.1 officielle de melonDS](https://github.com/melonDS-emu/melonDS/releases/tag/1.1).

| Langue du jeu | Patch | Langue dans melonDS |
| --- | --- | --- |
| Anglais | `DQIX-Waters-Edition-v0.11.33.xdelta` | English |
| Français | `DQIX-Waters-Edition-v0.11.33.xdelta` | French |
| Allemand | `DQIX-Waters-Edition-v0.11.33-de.xdelta` | German |
| Italien | `DQIX-Waters-Edition-v0.11.33-it.xdelta` | Italian |
| Espagnol | `DQIX-Waters-Edition-v0.11.33-es.xdelta` | Spanish |

La mémoire DS est fixée à 4 Mio dans le programme de melonDS, sans réglage pour la changer, et le mod en demande 8. Tu modifies donc un octet dans ta propre copie.

**Linux** (il faut `xdelta3` et `unzip`). Mets les trois fichiers dans `~/Téléchargements`, nomme ton jeu `game.nds` et reprends le nom de ton patch. Lance ensuite ces lignes une par une.

```sh
mkdir ~/Waters-Edition
cd ~/Waters-Edition
xdelta3 -d -s ~/Téléchargements/game.nds ~/Téléchargements/DQIX-Waters-Edition-v0.11.33.xdelta Water.nds
sha256sum Water.nds
unzip ~/Téléchargements/melonDS-1.1-appimage-x86_64.zip
./melonDS-x86_64.AppImage --appimage-extract
mkdir squashfs-root/usr/bin/portable
sha256sum squashfs-root/usr/bin/melonDS
printf '\177' | dd of=squashfs-root/usr/bin/melonDS bs=1 seek=1925045 conv=notrunc
sha256sum squashfs-root/usr/bin/melonDS
./squashfs-root/AppRun
```

**Windows**

1. Applique le patch sur une copie de ton jeu avec [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher/releases) ou l’[exemple PowerShell](#référence-technique--technical-reference) plus bas, et nomme le résultat `Water.nds`.
2. Extrais le ZIP de melonDS dans un nouveau dossier à lui et mets-y `Water.nds`.
3. Ouvre PowerShell dans ce dossier, lance ces lignes, puis démarre `melonDS.exe`.

```powershell
Get-FileHash melonDS.exe
$b = [IO.File]::ReadAllBytes("$PWD\melonDS.exe"); $b[0x84A84] = 0x7F; [IO.File]::WriteAllBytes("$PWD\melonDS.exe", $b)
Get-FileHash melonDS.exe
```

**Vérifie** `Water.nds` avec le [tableau plus bas](#référence-technique--technical-reference). Le programme de melonDS doit correspondre à ces empreintes avant et après la modification. Si la première est différente, arrête-toi.

| Programme melonDS 1.1 | SHA-256 |
| --- | --- |
| Linux `melonDS`, avant | `0cf922ca9066230816d83ecdf2d0f786641536238141cd5d384d9a742517f891` |
| Linux `melonDS`, après | `c8a62083a113184002e2f20bfbfdbc353b18e2250679937bc90bae0602be7edd` |
| Windows `melonDS.exe`, avant | `04738277ba1d7ea0b7408608755d746193a68a9bfa628e2759140a9f2d5ab109` |
| Windows `melonDS.exe`, après | `b4db1215010f3e72b1a6be852631ad691659964e8b371a339d1ee6ee2c7b8237` |

**Réglages.** Règle ces deux points avant d’ouvrir le jeu.

- **Boutons :** une copie neuve n’en a aucun. Attribue-les dans **Config → Input and hotkeys**, pour le clavier ou une manette.
- **Langue :** dans **Config → Firmware settings**, choisis dans **Language** la langue de ton patch.

Ouvre ensuite `Water.nds` avec **File → Open ROM...**. Sous Linux, tu peux aussi le relancer plus tard avec `cd ~/Waters-Edition` puis `./squashfs-root/AppRun Water.nds`.

Ta sauvegarde est `Water.sav` à côté de `Water.nds`. Pour reprendre une partie, mets-y une copie de ton `.sav` de 64 Kio sous ce nom avant d’ouvrir le jeu. Laisse **Save files path** vide dans **Config → Path settings**, et sauvegarde en jeu plutôt qu’avec des états instantanés.

Une copie neuve a déjà le type de console **DS**, **Boot game directly**, le JIT désactivé et le rendu logiciel, comme avec l’assistant. Ces deux réglages peuvent changer :

| Réglage | Comme l’assistant | Facultatif |
| --- | --- | --- |
| **Config → Emu settings → CPU emulation → Enable JIT recompiler** | Désactivé | Activé, pour plus de vitesse |
| **Config → Video settings → 3D renderer** | Software | **OpenGL (Classic)** ou **OpenGL (Compute shader)**, avec une **Internal resolution** 4x pour une 3D plus nette |

Les réglages facultatifs ont seulement été essayés sous Linux, avec un pilote OpenGL logiciel à la place d’une carte graphique. Si quelque chose cloche, reviens à la colonne du milieu.

[Présentation](FRANCAIS.md) · [Vocations et sorts](VOCATIONS.md) · [Compatibilité et nouveautés](CHANGELOG.md#français)

## Deutsch

1. Lade den [Installationsassistenten](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html) herunter und öffne die HTML-Datei in Chrome oder Edge unter Windows x64. Wähle **DE** und DeSmuME oder melonDS.
2. Wähle dein unverändertes europäisches (`YDQP`) oder nordamerikanisches (`YDQE`) Dragon Quest IX (Revision 0) als `.nds` oder ZIP mit genau einer `.nds` und das offizielle Emulatorarchiv über den Link im Assistenten. Du kannst auch die originale `.exe` verwenden.
3. Sichere deinen Spielstand und schließe den Emulator. Wähle bei Bedarf eine Kopie der `.dsv` oder bei melonDS auch eine 64-KiB-`.sav`. Verwende keine Emulator-Schnellspeicherstände.
4. Klicke auf **Spiel vorbereiten**, lade das ZIP herunter und entpacke es vollständig in einen neuen Ordner. Ziehe `Water.nds` auf die enthaltene Emulator-Datei. Lass bei melonDS den Software-Renderer ein- und JIT ausgeschaltet.
5. Für einen Sprachwechsel erstelle mit dem Assistenten eine neue Kopie aus dem Original und deinem Spielstand. Die Speicherstände der beiden Emulatoren werden getrennt geführt.

Der Mod läuft auch unter Linux. Wie du melonDS unter Windows oder Linux von Hand einrichtest, steht in der [englischen Anleitung](#melonds-by-hand-on-windows-or-linux). Für die deutsche Version sieht der Patch-Befehl unter Linux so aus, und in melonDS wählst du unter **Config → Firmware settings** die Sprache **German**. Eine neue Kopie hat keine Tasten belegt, das machst du unter **Config → Input and hotkeys**.

```sh
xdelta3 -d -s ~/Downloads/game.nds ~/Downloads/DQIX-Waters-Edition-v0.11.33-de.xdelta Water.nds
```

## Italiano

1. Scarica l’[assistente](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html) e apri il file HTML in Chrome o Edge su Windows x64. Seleziona **IT** e DeSmuME o melonDS.
2. Scegli la tua copia originale europea (`YDQP`) o nordamericana (`YDQE`) di Dragon Quest IX (revisione 0) in formato `.nds` o ZIP con un solo file `.nds`. Aggiungi lo ZIP ufficiale dell’emulatore dal collegamento nell’assistente o il file `.exe` originale.
3. Salva nel gioco, chiudi l’emulatore e conserva una copia di sicurezza. Puoi importare una copia del file `.dsv` o, per melonDS, anche un file `.sav` da 64 KiB. Evita gli stati dell’emulatore.
4. Premi **Prepara il gioco**, scarica lo ZIP ed estrailo interamente in una nuova cartella. Trascina `Water.nds` sull’eseguibile incluso. Con melonDS mantieni il rendering software attivo e il JIT disattivato.
5. Per cambiare lingua ripeti la procedura con il gioco originale e una copia del salvataggio. Gli emulatori non sincronizzano le partite.

Il mod funziona anche su Linux. Per configurare melonDS a mano su Windows o Linux segui la [guida in inglese](#melonds-by-hand-on-windows-or-linux). Per la versione italiana su Linux il comando della patch è questo, e in melonDS scegli **Italian** in **Config → Firmware settings**. Una copia nuova non ha nessun tasto assegnato, li imposti in **Config → Input and hotkeys**.

```sh
xdelta3 -d -s ~/Downloads/game.nds ~/Downloads/DQIX-Waters-Edition-v0.11.33-it.xdelta Water.nds
```

## Español

1. Descarga el [asistente](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/Waters-Edition-Setup-v0.11.33.html) y abre el archivo HTML en Chrome o Edge para Windows x64. Selecciona **ES** y DeSmuME o melonDS.
2. Elige tu copia original europea (`YDQP`) o norteamericana (`YDQE`) de Dragon Quest IX (revisión 0) en formato `.nds` o ZIP con un único archivo `.nds`. Añade el ZIP oficial del emulador desde el enlace del asistente o el archivo `.exe` original.
3. Guarda la partida dentro del juego, cierra el emulador y conserva una copia de seguridad. Puedes importar una copia del archivo `.dsv` o, para melonDS, también un `.sav` de 64 KiB. Evita los estados del emulador.
4. Pulsa **Preparar el juego**, descarga el ZIP y extrae todo en una carpeta nueva. Arrastra `Water.nds` al ejecutable incluido. En melonDS mantén el renderizado por software activado y el JIT desactivado.
5. Para cambiar el idioma repite la instalación con el original y una copia de tu partida. Los emuladores no sincronizan los archivos de guardado.

El mod también funciona en Linux. Para configurar melonDS a mano en Windows o Linux, sigue la [guía en inglés](#melonds-by-hand-on-windows-or-linux). Para la versión en español, este es el comando del parche en Linux, y en melonDS elige **Spanish** en **Config → Firmware settings**. Una copia nueva no tiene botones asignados, se configuran en **Config → Input and hotkeys**.

```sh
xdelta3 -d -s ~/Downloads/game.nds ~/Downloads/DQIX-Waters-Edition-v0.11.33-es.xdelta Water.nds
```

## Référence technique / Technical reference

**Europe · YDQP · Rev 0** & **North America / Amérique du Nord · YDQE · Rev 0** · En, Fr, De, Es, It

| Language · Langue | Patch | Firmware |
|---|---|---|
| English | [DQIX-Waters-Edition-v0.11.33.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/DQIX-Waters-Edition-v0.11.33.xdelta) | `Language=1` |
| Français | [DQIX-Waters-Edition-v0.11.33.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/DQIX-Waters-Edition-v0.11.33.xdelta) | `Language=2` |
| Deutsch | [DQIX-Waters-Edition-v0.11.33-de.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/DQIX-Waters-Edition-v0.11.33-de.xdelta) | `Language=3` |
| Italiano | [DQIX-Waters-Edition-v0.11.33-it.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/DQIX-Waters-Edition-v0.11.33-it.xdelta) | `Language=4` |
| Español | [DQIX-Waters-Edition-v0.11.33-es.xdelta](https://github.com/Water130/Dragon-Quest-IX-Waters-Edition/releases/download/v0.11.33/DQIX-Waters-Edition-v0.11.33-es.xdelta) | `Language=5` |

| Fichier / File | Octets / Bytes | SHA-256 |
| --- | ---: | --- |
| Assistant / Setup HTML | 18909665 | `9c4ee127826734244938ceec0537f79c2b8a53bfeb9c9ae261116c5fae5e07b4` |
| Original EU (`YDQP`, rev 0) | 268435456 | `f305494b1059b2bea0b253777f660018b4cc5e74c43ac422732de6bbe7a63b1f` |
| Original US (`YDQE`, rev 0) | 268435456 | `a5bbe96f69256d973c145d92e69bb8813b6f07edf28abfd9d69b9c2c75599b32` |
| Patch EN / FR | 3408457 | `43b48271c3faa7bc7d60e07a7b937db5f8241729efe8bd6c647fd436199102db` |
| Water's Edition EN / FR | 261806568 | `615c76010f141a313eb9a0423196e6fb42ebae3b35ffc2370eedb5de259995b3` |
| Patch DE | 3429663 | `1066fbddfaf97ee075eef5ff71298473430c33aee0989deba5e2476adbba3bea` |
| Water's Edition DE | 261814248 | `8766a362d0f65620f942bacd01470f313acae07c7fac50a1da35ed0fe794aff3` |
| Patch IT | 3419457 | `b928f538946715cfd36f91281e89df50ff68f310fad27690d624f395c1db41dc` |
| Water's Edition IT | 261814248 | `2968b3510aaa4aa42159412e7896c0ff7f58dd1664ab51a22dcf6634c70be68b` |
| Patch ES | 3416576 | `0b2711c8622c1ef8d947366f0dcc1b04eff2a73295c55b2bfb5e8abb4ae7e593` |
| Water's Edition ES | 261812712 | `3cf051a79ff7f2ef6e571e6003c5e21d22bc96ce495737bb9cde25d8f9852354` |

**melonDS 1.1 x64** · [Upstream source / Sources du projet](https://github.com/melonDS-emu/melonDS/tree/1.1) · [License / Licence](https://github.com/melonDS-emu/melonDS/blob/1.1/LICENSE)

**PowerShell** · Remplacer les noms de fichiers au besoin / Substitute filenames as needed.

**Example · Exemple · EN / FR**

For DE, IT or ES, use the matching filename from the table. Set `Language` to the number for your language, including `2` for French.

Pour DE, IT ou ES, reprends le nom du fichier du tableau. Règle `Language` sur le numéro de ta langue, dont `2` pour le français.

```powershell
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-EU.nds'
Get-FileHash -Algorithm SHA256 -LiteralPath 'DQIX-Waters-Edition-v0.11.33.xdelta'
xdelta3 -d -s "DQIX-EU.nds" "DQIX-Waters-Edition-v0.11.33.xdelta" "Water.nds"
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
