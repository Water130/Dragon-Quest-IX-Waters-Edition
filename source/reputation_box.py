"""Build 158: the Reputation box is the same in all five languages.

Build 118 drew the medal, the rank and the bar if the text started with an R. In Italian and Spanish the title is "Fama",
so the box only had the text there. Now it's compared with the reputation's own text. native/reputation_box158.c draws
the box and takes the place of Build 118's code. The medals stay where they are.
"""
import zlib

from euro152 import col
from reputation_shop import RANK, build

# The title and the three lines, from Builds 118 and 152
TEXTS = {
    "en": ("Reputation", "Inn rank", "Visits", "VIPs"),
    "fr": ("Réputation", "Auberge", "Visites", "Invités"),
    "de": ("Ruf", "Gasthof", "Bes.", "VIPs"),
    "it": ("Fama", "Locanda", "Visite", "VIPs"),
    "es": ("Fama", "Posada", "Vis.", "VIPs"),
}
MENU, BASE, START, MEDALS = 2, 0x021536E0, 0x02182C60, 0x02183840     # Overlay 2, and what the code has in it
STRINGS = 0x0218373C, 0x021837DC            # Build 118's texts, which Build 152 translated
CODE = 0xDEF26D8A   # The checksum of what was there without them
HOOKS = 0x02182C30, 0x0215BAD0              # Where the game calls the two functions


def words(language):
    """The game reads the French texts in French and these in any other language."""
    pair = language if language != "fr" else "en", "fr"
    data = b"".join(col([word]).ljust(16, b"\0") for l in pair for word in (RANK[l], *TEXTS[l]))
    assert len(data) == 2 * 5 * 16
    return data


def apply(source, zig, work, mod, language):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    ovs = rom.loadArm9Overlays()
    menu = bytearray(ovs[MENU].data)
    assert ovs[MENU].ramAddress == BASE
    old = menu[START - BASE:STRINGS[0] - BASE] + menu[STRINGS[1] - BASE:MEDALS - BASE]
    assert zlib.crc32(old) == CODE, hex(zlib.crc32(old))

    code, (prepare, render) = build(zig, work, mod.NATIVE / "reputation_box158.c", START, words(language), 2,
                                    f"medals = {MEDALS:#x}; ")
    assert START + len(code) <= MEDALS, len(code)
    menu[START - BASE:MEDALS - BASE] = code.ljust(MEDALS - START, b"\0")
    for at, old, new in zip(HOOKS, (0x02182C60, 0x02182D34), (prepare, render)):
        mod._patch_buf142(menu, BASE, at, asm(f"bl {old}", at), asm(f"bl {new}", at), "Reputation box")

    ovs[MENU].data = bytes(menu)
    rom.files[ovs[MENU].fileID] = ovs[MENU].save(compress=ovs[MENU].compressed)
    rom.arm9OverlayTable = mod.ndspy.code.saveOverlayTable(ovs)
    rom.saveToFile(str(source))
    return len(code)
