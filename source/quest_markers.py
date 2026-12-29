"""Build 155: a page in the Modifiers menu that turns the quest markers off on the world map, on the maps of
towns and other places, over people's heads, and everywhere for quests you can do again, see
native/modifiers155.c. This puts the longer menu in the place of Build 151's, with its German, Italian and
Spanish text, and connects the four rows to the markers."""
import modifiers
from euro152 import col
from modifiers import CODE, LOADER, NAMES, OLD, OLD_END, REST, REST_END, STATE, _section

QMARK, FILE = 0x02780000, "water/qmark.bin"
WORLD_MAP, LOCAL_MAPS, PEOPLE, REPEATABLE = 12, 13, 14, 15    # The rows' numbers in modifiers147.c
# The page's title, its rows and choices, and a description for each choice
TEXT = {
    "en": ("Markers|World Map|On|Off|Local Maps|On|Off|People|On|Off|Repeatable|On|Off",
           "The world map shows quest markers.|The world map doesn<1>t show quest markers.|"
           "Local maps show quest markers.|Local maps don<1>t show quest markers.|"
           "Quest markers appear over people<1>s heads.|Quest markers don<1>t appear over people<1>s heads.|"
           "Quests you can do again have markers.|Quests you can do again don<1>t have markers."),
    "de": ("Symbole|Weltkarte|An|Aus|Ortskarten|An|Aus|Personen|An|Aus|Wiederholbar|An|Aus",
           "Missionssymbole auf der Weltkarte.|Keine Missionssymbole auf der Weltkarte.|"
           "Missionssymbole auf Karten von Orten.|Keine Missionssymbole auf Karten von Orten.|"
           "Missionssymbole über Personen.|Keine Missionssymbole über Personen.|"
           "Wiederholbare Missionen haben Symbole.|Wiederholbare Missionen ohne Symbole."),
    "it": ("Simboli|Mondo|Sì|No|Mappe locali|Sì|No|Persone|Sì|No|Ripetibili|Sì|No",
           "La mappa del mondo mostra le missioni.|La mappa del mondo non mostra le missioni.|"
           "Le mappe locali mostrano le missioni.|Le mappe locali non mostrano le missioni.|"
           "Le persone hanno un simbolo.|Le persone non hanno un simbolo.|"
           "Le missioni ripetibili hanno un simbolo.|Le missioni ripetibili non hanno simboli."),
    "es": ("Símbolos|Mapa del mundo|Sí|No|Mapas locales|Sí|No|Personas|Sí|No|Repetibles|Sí|No",
           "El mapa del mundo muestra las misiones.|El mapa del mundo no muestra las misiones.|"
           "Los mapas locales muestran las misiones.|Los mapas locales no muestran las misiones.|"
           "Hay símbolos sobre las personas.|No hay símbolos sobre las personas.|"
           "Hay símbolos en misiones repetibles.|No hay símbolos en misiones repetibles."),
}


# The first and last string of each text that Build 152 translated in the menu, and where it is
TRANSLATED = ((("menu", NAMES), "Modifiers", "Fast"), (("resident", CODE), "Battles give no EXP.", "Effects scroll faster on the SELECT page."),
              (("menu", NAMES), "Allows you to change settings such as EXP, speed and difficulty.", None))


def _texts(rom, written, language):
    """Puts the text of Build 152 into what Build 151 wrote, and returns the new menu's texts in English and in this
    language."""
    names, tips = (col(part.split("|")) for part in TEXT[language])
    title, rows = names.split(b"\0", 1)
    arm9, menu = bytes(rom.arm9), rom.loadArm9Overlays([2])[2]
    data = {"resident": (arm9, LOADER - _section(arm9, LOADER)), "menu": (menu.data, menu.ramAddress)}
    english_names, english_tips = (col(part.split("|")) for part in TEXT["en"])
    pairs = [(english_tips, tips)]
    for (where, at), first, last in TRANSLATED:
        block, (now, base) = written[where, at], data[where]
        start = block.index(first.encode() + b"\0")
        end = block.rindex((last or first).encode() + b"\0") + len(last or first) + 1
        old, new = block[start:end], bytes(now[at - base + start:at - base + end])
        written[where, at] = block[:start] + new + block[end:]
        new = new.rstrip(b"\0") + b"\0"
        if first == "Modifiers":    # The title goes behind the other pages' titles, the rows to the end
            english_title, english_rows = english_names.split(b"\0", 1)
            old, new = (b"\0".join((*text.split(b"\0")[:5], a, *text.split(b"\0")[5:])) + b
                        for text, a, b in ((old, english_title, english_rows), (new, title, rows)))
        pairs.append((old, new))
    return pairs


def translator(pairs, language):
    """A function that puts the texts of a language into a part of the menu."""
    def translate(part):
        for old, new in pairs:
            if old in part:
                assert part.count(old) == 1 and len(new) <= len(old), (language, len(old), len(new), old[:20])
                part = part.replace(old, new.ljust(len(old), b"\0"))
        return part
    return translate


def apply(source, zig, work, mod, written, language):
    load = mod.ndspy.rom.NintendoDSRom.fromFile
    written, pairs = dict(written), []
    if language in ("de", "it", "es"):
        pairs = _texts(load(str(source)), written, language)
    written = modifiers.apply(source, zig, work, mod, 155, written, translator(pairs, language))
    written["texts"] = pairs
    return connect(source, mod, written)


def connect(source, mod, written, earlier=None):
    """The small steps between the menu's rows and the markers. `earlier` is what the menu before this one wrote."""
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, markers = bytearray(rom.arm9), bytearray(rom.getFileByName(FILE))
    resident, steps = LOADER - _section(arm9, LOADER), {}
    room = {start: start + len(written["resident", start]) for start in (OLD, REST)}    # Behind the menu's own parts
    for name, text in {
        # How many people have a marker. The game's own speech bubble comes back if it's none.
        "bubble": f"ldr r2,[r3,#8]; ldr r1,rows; ldrb r1,[r1,#{PEOPLE}]; cmp r1,#1; moveq r2,#0; bx lr; rows: .word {STATE:#x}",
        "people": "mov r3,r11; push {r3,lr}; bl BUBBLE; mov r4,r2; pop {r3,pc}",
        # How many markers a local map has, r0 at its doors and r5 at its people
        "local": f"ldr r1,rows; ldrb r1,[r1,#{LOCAL_MAPS}]; cmp r1,#1; moveq r0,#0; addsne r0,r0,r5; bx lr; rows: .word {STATE:#x}",
        # A quest that can be done again counts as none if they're off, for all three
        "again": f"ldr r1,rows; ldrb r1,[r1,#{REPEATABLE}]; cmp r1,#1; movne r7,#4; moveq r7,#0; bx lr; rows: .word {STATE:#x}",
        "world": f"ldr r2,rows; ldrb r2,[r2,#{WORLD_MAP}]; cmp r2,#1; bxeq lr; b 0x027899a4; rows: .word {STATE:#x}",
    }.items():
        place = OLD if name in ("bubble", "people", "again") else REST
        at = steps[name] = room[place]
        code = asm(text.replace("BUBBLE", str(steps["bubble"])), at)
        room[place] += len(code)
        assert room[OLD] <= OLD_END and room[REST] <= REST_END
        arm9[at - resident:at - resident + len(code)] = code
    for data, base, place, old, new in ((markers, QMARK, 0x02780760, "ldr r2,[r3,#8]", "bubble"),
                                        (markers, QMARK, 0x0278083C, "ldr r4,[r11,#8]", "people"),
                                        (markers, QMARK, 0x02780A08, "adds r0,r0,r5", "local"),
                                        (markers, QMARK, 0x0278A030, "mov r7,#4", "again"),
                                        (arm9, resident, 0x027CB6D8, "bl 0x027899a4", "world")):
        mod._patch_buf142(data, base, place, asm(f"bl {earlier['markers'][new]}" if earlier else old, place),
                          asm(f"bl {steps[new]}", place), f"quest markers {new}")
    rom.setFileByName(FILE, bytes(markers))
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    # Another menu in this one's place has to find the steps too
    for start in (OLD, REST):
        written["resident", start] = bytes(arm9[start - resident:room[start] - resident])
    written["markers"] = steps
    return written
