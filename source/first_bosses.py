"""Build 178: the first five bosses of the story in Reimagined, for levels 8, 12, 15, 18 and 21. Each of them has a trick that
needs an answer, see native/first_bosses.c. The other three difficulties keep their numbers, moves and choices.

Everything different is in Reimagined's own folder (water/b), in its half of a table in rebalance156.c, and in code that asks for
the difficulty first. That code is in its own 5 KB of the extra memory, which two_weapons.py keeps free, and comes before what
boss_brain.py, rebalance.py and abilities.py have at the same places.

Each stance of the Master of Nu'un starts with a move of its own (902 to 907) that only shows a message (905 to 910): he sits
down and gathers himself, with a glow in the stance's colour. The glow is a copy of the game's own effect with other colours in
data/g."""
import os
import struct
import subprocess

import boss_brain
from boss_story import moves, stats
from difficulties import _on_map
from euro152 import nat, pack, repack
from formats import archive
from modifiers import LOADER, SCALING, _section
from rebalance import CODE as REBALANCE, ENEMY_RULE, expand
from two_weapons import BLOCKS, SOME

CODE, END = 0x026EBC00, 0x026ED000
API = "first choose chosen pick aim struck hurt waits begin shows again outline spends stance look mix".split()
GO_ON = 0x1000                                # choose() in first_bosses.c: boss_brain.py's rule comes next
FOLDER = "water/b/"

ORDER = dict(pattern=3, ai=2)                 # The six moves one after the other, and each one is chosen when the turn comes
WHISTLE = 0x10003211                          # Reason 0x11 is Whistle, always
# {row in mon_btldata.nat: what's different}. The Master of Nu'un gets his moves from his stances.
BOSSES = {
    282: dict(hp=270, attack=43, defence=42, ice=150, moves=(41, 1, 1, 546, 161, 1), **ORDER),                          # Hexagoon
    283: dict(hp=400, attack=88, defence=84, fire=175, wind=150, rage=WHISTLE, moves=(1, 1, 1, 249, 73, 73), **ORDER),  # Wight Knight
    284: dict(hp=456, attack=104, defence=110, wind=175, blast=150, moves=(1, 12, 251, 77, 79, 250), **ORDER),          # Morag
    285: dict(hp=668, attack=132, defence=124, fire=175, moves=(229, 1, 275, 44, 275, 228), **ORDER),                   # Ragin' Contagion
    286: dict(hp=796, attack=130, defence=150, ai=2),                                                                   # Master of Nu'un
}
# The Hexagoon's rubble (546) has a record of its own in the table of fixed damage, 6 with a spread of 1 in the other three
RUBBLE, AMOUNT = (109, 1, 6), (109, 1, 14)
EYES = {251: {5: 0x30000000 | 35 * 0x4081}}   # How often Morag's evil eyes paralyse. Nobody else has them
# Reimagined's half of the table `first` in rebalance156.c: HP in 1/20 of the above, how hard they hit in percent, and how many
# more turns they get in 12 rounds, for one to three members, four, five and six
BEFORE = (((23, 108, 0),) * 4, ((24, 94, 2), (72, 94, 8), (92, 94, 11), (112, 94, 12)),
          ((22, 100, 0), (68, 116, 10), (96, 116, 11), (122, 116, 12)), ((24, 112, 0), (100, 132, 0), (130, 132, 0), (156, 132, 0)),
          ((24, 112, 2), (94, 136, 7), (118, 136, 7), (144, 136, 7)))
NUMBERS = (((20, 100, 0),) * 4, ((24, 92, 2), (68, 100, 6), (88, 100, 10), (108, 102, 12)),
           ((22, 92, 0), (62, 100, 8), (88, 100, 10), (101, 100, 12)), ((20, 92, 0), (60, 100, 0), (77, 102, 0), (97, 109, 0)),
           ((24, 92, 2), (90, 132, 8), (116, 132, 10), (168, 136, 12)))

MOVES, MESSAGES = 902, 905
LIKE, GLOW = 185, "effect/et2830.chr"        # The move that has the animation, and its effect
COPY = "effect/../g/{}.chr"                   # Just as long. The game only loads names that start with effect/
COLOURS = [(1, .1, .05), (.1, .45, 1), (1, .8, 0), (1, .45, 0), (.05, .9, .2), (1, .35, .65)]

# Drafts. Warrior, Priest, Mage, Martial Artist, Thief, Minstrel
_HE = "<Cap><DEF_ART_ACTOR>"
TEXTS = {
    "en": [f"{_HE} looks deep within himself and finds a warrior<1>s rage!",
           f"{_HE} adopts an ominously priestly disposition.",
           f"{_HE} mutters under his breath and musters a mage<1>s might!",
           f"{_HE} falls silent and finds a martial artist<1>s focus.",
           f"{_HE}<1>s eyes gleam with a thief<1>s greed.",
           f"{_HE} strikes a pose with a minstrel<1>s panache!"],
    "fr": [f"{_HE} puise au fond de lui-m<^e>me la rage d<1>un guerrier<!>",
           f"{_HE} prend un air de pr<^e>tre qui n<1>annonce rien de bon.",
           f"{_HE} marmonne dans sa barbe et rassemble la puissance d<1>un mage<!>",
           f"{_HE} se tait et trouve la concentration d<1>un artiste martial.",
           f"{_HE} a soudain le regard avide d<1>un voleur.",
           f"{_HE} prend la pose avec le panache d<1>un troubadour<!>"],
    "de": [f"{_HE} blickt tief in sein Inneres und findet den Zorn eines Kriegers!",
           f"{_HE} gibt sich unheilvoll priesterlich.",
           f"{_HE} murmelt vor sich hin und sammelt die Macht eines Zauberers!",
           f"{_HE} verstummt und findet die Konzentration eines Kampfk<:u>nstlers.",
           f"{_HE} hat auf einmal den gierigen Blick eines Diebes.",
           f"{_HE} wirft sich mit dem Schwung eines Barden in Pose!"],
    "es": [f"<^!>{_HE} mira en su interior y halla la furia de un guerrero!",
           f"{_HE} adopta un aire sacerdotal que no augura nada bueno.",
           f"<^!>{_HE} murmura entre dientes y re<'u>ne el poder de un mago!",
           f"{_HE} enmudece y halla la concentraci<'o>n de un artista marcial.",
           f"{_HE} tiene de pronto la mirada codiciosa de un ladr<'o>n.",
           f"<^!>{_HE} posa con el garbo de un juglar!"],
    "it": [f"{_HE} guarda dentro di s<'e> e trova la furia di un guerriero!",
           f"{_HE} assume un<1>aria sacerdotale che non promette nulla di buono.",
           f"{_HE} borbotta tra s<'e> e raccoglie il potere di un mago!",
           f"{_HE} tace e trova la concentrazione di un lottatore.",
           f"{_HE} ha d<1>un tratto lo sguardo avido di un ladro.",
           f"{_HE} si mette in posa con la verve di un clown!"],
}


def _build(zig, work, source, asks, memory):
    folder = work / "first-bosses"
    folder.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ)
    env.setdefault("ZIG_GLOBAL_CACHE_DIR", str(work / "zig-global"))
    env.setdefault("ZIG_LOCAL_CACHE_DIR", str(work / "zig-local"))

    def run(*args):
        subprocess.run([str(zig), *map(str, args)], check=True, env=env)

    run("cc", "-target", "thumb-freestanding-eabi", "-mcpu=arm946e_s", "-mthumb", "-Oz", "-fno-builtin",
        "-ffreestanding", "-fno-stack-protector", "-fno-unwind-tables", "-fno-asynchronous-unwind-tables",
        "-fno-jump-tables", "-Wall", "-Wextra", "-Werror", "-c", source, "-o", folder / "bosses.o")
    (folder / "bosses.ld").write_text(f"""is_reimagined = {asks['is_reimagined']:#x};
everyone = {asks['everyone']:#x};
s = {memory:#x};
SECTIONS {{
  . = {CODE:#x}; .text : {{ KEEP(*(.start)) *(.text .text.*) *(.rodata .rodata.*) *(.data .data.*) *(.bss .bss.*) . = ALIGN(4); }}
  /DISCARD/ : {{ *(.ARM.*) *(.comment) *(.note*) *(.eh_frame*) }}
}}
""", encoding="utf-8")
    run("ld.lld", "-T", folder / "bosses.ld", folder / "bosses.o", "-o", folder / "bosses.elf")
    run("objcopy", "-O", "binary", "--only-section=.text", folder / "bosses.elf", folder / "bosses.bin")
    code = (folder / "bosses.bin").read_bytes()
    return code, dict(zip(API, struct.unpack_from(f"<{len(API)}I", code)))


def _colour(value, to):
    """White stays white, and every other hue becomes this one"""
    low, high = min(value & 31, value >> 5 & 31, value >> 10 & 31), max(value & 31, value >> 5 & 31, value >> 10 & 31)
    return sum(min(31, round(low + (high - low) * part)) << 5 * n for n, part in enumerate(to)) | value & 0x8000


def _glow(mod, effect, to, name):
    """The effect in another colour. The game looks for its parts by the file's name"""
    data, at, done = bytearray(effect), 0, 0
    while (at := data.find(b"TEX0", at)) >= 0:
        size, start = struct.unpack_from("<H", data, at + 0x30)[0] * 8, struct.unpack_from("<I", data, at + 0x38)[0]
        for place in range(at + start, at + start + size, 2):
            struct.pack_into("<H", data, place, _colour(struct.unpack_from("<H", data, place)[0], to))
            done += 1
        at += 4
    assert done
    parts = mod.ndspy.narc.NARC(bytes(data))
    parts.filenames.files = [f"{name}.{file.rsplit('.', 1)[1]}" for file in parts.filenames.files]
    return parts.save()


def _amount(number, spread, much):
    return struct.pack("<2I", number | spread << 8, much | much << 10 | much << 20)


def _tables(rom):
    """Reimagined's own files: the bosses, the rubble, the evil eyes and the moves for the stances"""
    def change(name, new):
        rom.setFileByName(FOLDER + name, new(bytes(rom.getFileByName(FOLDER + name))))

    def rows(data):
        for name, part in archive(bytes(data))[1]:
            if "actdt" in name:
                at = data.index(part)
                yield {struct.unpack_from("<I", part, 8 + 60 * k)[0] & 4095: at + 4 + 60 * k
                       for k in range(struct.unpack_from("<I", part)[0] & 4095)}

    def actions(data):
        data = bytearray(moves(data, EYES))
        at = data.index(_amount(*RUBBLE))
        assert data.count(_amount(*RUBBLE)) == 1
        data[at:at + 8] = _amount(*AMOUNT)
        for places in rows(data):
            # Only the rubble has that amount
            assert [move for move, at in places.items() if struct.unpack_from("<I", data, at + 8)[0] >> 14 & 255 == RUBBLE[0]] == [546]
            for n in range(6):
                row, message = places[MOVES + n], MESSAGES + n
                words, own = list(struct.unpack_from("<15I", data, places[LIKE])), struct.unpack_from("<15I", data, row)
                for k in (0, 1, 13):         # Its number and its text
                    words[k] = own[k]
                words[2], words[3], words[5], words[6] = 0xA00 | words[2] & 0x18000000, 0, 0x10000000, 0x31000
                words[8:13] = message | message << 10, 0, 0, 0, 0
                struct.pack_into("<15I", data, row, *words)
        return bytes(data)

    change("mon_btldata.nat", lambda data: stats(data, BOSSES))
    change("mon_moddata.nat", lambda data: _on_map(data, {row: boss["hp"] for row, boss in BOSSES.items()}))
    change("actdt_b.gp2", actions)


def _files(rom, mod):
    """The stances' messages, scripts and pictures. Nothing in the other difficulties has their numbers."""
    messages = rom.getFileByName("data/prm/actmsg.gp2")
    parts, new = dict(archive(messages)[1]), {}
    for language, texts in TEXTS.items():
        name = f"actmsg_{language}.nat"
        if name in parts:
            table = nat(bytes(parts[name]))
            assert not table.keys() & set(range(MESSAGES, MESSAGES + 6)), name
            new[name] = pack(table | {MESSAGES + n: text for n, text in enumerate(texts)})
    rom.setFileByName("data/prm/actmsg.gp2", repack(messages, new))

    old = mod.ndspy.narc.NARC(bytes(rom.getFileByName("data/skill/actskl.nsarc")))
    script = old.files[old.filenames.idOf(f"sp{LIKE}.bact")]
    scripts = mod.ndspy.narc.NARC(bytes(rom.getFileByName("data/skill/actetc.nsarc")))
    assert script.count(GLOW.encode()) and len(GLOW) == len(COPY.format(1))
    for n in range(6):
        assert scripts.filenames.idOf(f"sp{MOVES + n}.bact") is None
        scripts.filenames.files.append(f"sp{MOVES + n}.bact")
        scripts.files.append(script.replace(GLOW.encode(), COPY.format(n + 1).encode()))
    rom.setFileByName("data/skill/actetc.nsarc", scripts.save())

    effect = bytes(rom.getFileByName(f"data/{GLOW}"))
    assert "g" not in dict(rom.filenames["data"].folders)
    rom.filenames["data"].folders.append(("g", mod.ndspy.fnt.Folder(files=[f"{n + 1}.chr" for n in range(6)], firstID=len(rom.files))))
    rom.files += [_glow(mod, effect, to, n + 1) for n, to in enumerate(COLOURS)]


def apply(source, zig, work, mod, asks):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, ovs = bytearray(rom.arm9), rom.loadArm9Overlays()
    parts = {name: (arm9, base - _section(arm9, base)) for name, base in
             {"resident": LOADER, "extra": 0x023D6000, "brain": boss_brain.CODE, "rebalance": REBALANCE}.items()}
    parts["main"] = (arm9, 0x02000000)
    overlays = {"fight": 0, "models": 17, "tactics": 24, "scenes": 25}
    for name, number in overlays.items():
        parts[name] = (bytearray(ovs[number].data), ovs[number].ramAddress)

    def word(where, at):
        data, base = parts[where]
        return struct.unpack_from("<I", data, at - base)[0]

    def patch(where, at, old, new):
        old, new = (part if isinstance(part, bytes) else asm(part, at) for part in (old, new))
        assert len(old) == len(new), hex(at)
        mod._patch_buf142(*parts[where], at, old, new, f"{where} first bosses")

    def now(where, at):
        """A branch that an earlier step has put there, and where it goes: this comes before it"""
        step = word(where, at)
        assert step >> 24 == 0xEB, hex(step)
        return struct.pack("<I", step), at + 8 + ((step & 0xFFFFFF ^ 0x800000) - 0x800000) * 4

    # What bosses remember. Its address is behind boss_brain.py's list of functions, friends.c takes it from there too
    memory = word("brain", boss_brain.CODE + 4 * len(boss_brain.API))
    assert boss_brain.CODE < memory <= boss_brain.END - 64 and memory % 4 == 0
    code, to = _build(zig, work, mod.NATIVE / "first_bosses.c", asks, memory)
    code += bytes(-len(code) % 4)
    chain = {name: now(*place) for name, place in {
        "first": ("main", 0x0208A9B8), "choose": ("main", 0x0208A340), "chosen": ("main", 0x0208A350),
        "waits": ("fight", 0x0215F66C), "hurt": ("resident", 0x027C8264),
        "shows": ("scenes", 0x021DC720)}.items()}                   # second_ally.py
    steps = {}
    for name, text in {
        "first": f"push {{r0-r3,r12,lr}}; blx {to['first'] - 1}; cmp r0,#0; strne r0,[sp]; pop {{r0-r3,r12,lr}}; bxne lr; b {chain['first'][1]}",
        "choose": f"""push {{r0-r3,r12,lr}}; blx {to['choose'] - 1}; cmp r0,#{GO_ON}; strne r0,[sp,#8]; pop {{r0-r3,r12,lr}}
            beq {chain['choose'][1]}; cmp r2,#0; moveq r0,#0; bxeq lr; b {ENEMY_RULE}""",
        "chosen": f"push {{r0-r3,r12,lr}}; mov r0,r7; ldr r1,[sp,#32]; blx {to['chosen'] - 1}; pop {{r0-r3,r12,lr}}; b {chain['chosen'][1]}",
        "waits": f"""push {{r0-r3,r12,lr}}; mov r0,r5; blx {to['waits'] - 1}; cmp r0,#0; pop {{r0-r3,r12,lr}}
            movne r0,r4; bxne lr; b {chain['waits'][1]}""",
        "hurt": f"push {{r0-r3,r12,lr}}; blx {to['hurt'] - 1}; pop {{r0-r3,r12,lr}}; b {chain['hurt'][1]}",
        "begin": f"push {{r0-r3,r12,lr}}; blx {to['begin'] - 1}; pop {{r0-r3,r12,lr}}; mov r4,r0; bx lr",
        "aim": f"""push {{r0,r2-r4,r12,lr}}; mov r0,r8; add r1,sp,#48; add r2,sp,#32; mov r3,r5; blx {to['aim'] - 1}
            movs r1,r0; moveq r1,r9; pop {{r0,r2-r4,r12,pc}}""",
        "struck": f"""push {{r0-r3,r12,lr}}; cmp r7,#0; ble out; ldr r0,[sp,#44]; mov r1,r9; mov r2,r10; mov r3,r8; push {{r4,lr}}; blx {to['struck'] - 1}
            add sp,sp,#8; out: pop {{r0-r3,r12,lr}}; ldr r0,[r8,#4]; bx lr""",
        "spends": f"push {{r1-r3,r12,lr}}; mov r0,r10; mov r1,r8; blx {to['spends'] - 1}; pop {{r1-r3,r12,pc}}",
        "pick": f"mov r2,r4; ldr r12,={to['pick']}; bx r12",
        "shows": f"""push {{r0-r3,r12,lr}}; lsr r0,r2,#20; ldr r1,={MOVES}; sub r1,r0,r1; cmp r1,#6; bhs out; blx {to['shows'] - 1}
            out: pop {{r0-r3,r12,lr}}; b {chain['shows'][1]}""",
        "again": f"push {{r0-r3,r12,lr}}; mov r0,r9; blx {to['again'] - 1}; pop {{r0-r3,r12,lr}}; tst r0,#0x1000000; bx lr",
        # When tension goes, his colours stay
        "keep": f"cmp r2,#192; bne 0x2191aac; ldr r12,={to['look']}; ldrb r12,[r12]; cmp r12,#0; beq 0x2191aac; bx lr",
        # For him the tension's colour is a sign that blend knows
        "sign": f"str r11,[sp]; cmp r8,#192; bxne lr; ldr r12,={to['look']}; ldrb r12,[r12]; cmp r12,#0; ldrne r12,=0x421; strne r12,[sp]; bx lr",
        "blend": f"""cmp r5,#1; cmpeq r6,#1; cmpeq r10,#1; and r1,r3,#31; bne 0x218fa48
            push {{r4,r7}}; ldr r7,={to['mix']}; ldrh r4,[r7,#6]
            ldrh r2,[r7]; mul r12,r1,r4; add r1,r12,r2; lsr r1,r1,#4; cmp r1,#31; movhi r1,#31
            lsr r2,r3,#5; and r2,r2,#31; mul r12,r2,r4; ldrh r2,[r7,#2]; add r2,r12,r2; lsr r2,r2,#4; cmp r2,#31; movhi r2,#31
            orr r2,r1,r2,lsl #5; lsr r3,r3,#10; and r3,r3,#31; mul r12,r3,r4; ldrh r3,[r7,#4]; add r3,r12,r3; lsr r3,r3,#4
            cmp r3,#31; movhi r3,#31; pop {{r4,r7}}; mov r12,#31; b 0x218fa9c""",
    }.items():
        steps[name] = CODE + len(code)
        code += asm(text, steps[name])
        code += bytes(-len(code) % 4)
    assert len(code) <= END - CODE, len(code)

    for name, place in {"first": ("main", 0x0208A9B8), "choose": ("main", 0x0208A340), "chosen": ("main", 0x0208A350),
                        "waits": ("fight", 0x0215F66C), "hurt": ("resident", 0x027C8264)}.items():
        patch(*place, chain[name][0], f"bl {steps[name]}")
    patch("fight", 0x0215D648, "mov r4,r0", f"bl {steps['begin']}")
    patch("fight", 0x021550EC, "mov r1,r9", f"bl {steps['aim']}")
    patch("tactics", 0x021DB0A4, "ldr r0,[r8,#4]", f"bl {steps['struck']}")
    patch("tactics", 0x021ED48C, "ldrb r0,[r10,#0x47]", f"bl {steps['spends']}")
    patch("tactics", 0x021ED8A4, "bl 0x207430c", f"bl {steps['pick']}")
    patch("scenes", 0x021DC720, chain["shows"][0], f"bl {steps['shows']}")
    patch("scenes", 0x021DA030, "bl 0x2191aac", f"bl {steps['keep']}")
    patch("fight", 0x02166760, "tst r0,#0x1000000", f"bl {steps['again']}")
    patch("models", 0x02191D9C, "str r11,[sp]", f"bl {steps['sign']}")
    patch("models", 0x0218FA44, "and r1,r3,#31", f"b {steps['blend']}")
    patch("main", 0x020C557C, struct.pack("<I", 0x020CA3C8), struct.pack("<I", to["outline"]))

    # Reimagined's numbers are behind those of Rebal.+ for each boss
    data, base = parts["rebalance"]
    start = REBALANCE - base
    for k, (old, new) in enumerate(zip(BEFORE, NUMBERS)):
        old, new = (bytes(n for party in numbers for n in party) for numbers in (old, new))
        if k == 0:      # The Hexagoon's only differ from Rebal.+ in the second half
            at = data.index(bytes((20, 100, 0)) * 4 + old, start) + 12
            first = at
        else:
            at = first + 24 * k
        assert at < start + 0x1000
        patch("rebalance", base + at, old, new)
    # two_weapons.py ends the game's own part of the extra memory below this
    assert word("extra", 0x023DFDFC) == BLOCKS - boss_brain.HEAP and BLOCKS <= CODE < END <= SOME

    _tables(rom)
    _files(rom, mod)
    for name, number in overlays.items():
        ovs[number].data = bytes(parts[name][0])
        rom.files[ovs[number].fileID] = ovs[number].save(compress=ovs[number].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    expand(arm9, CODE, code, 0)
    rom.arm9 = bytes(arm9)
    rom.saveToFile(str(source))
    return len(code), END - CODE
