"""Build 158: the story's points in the reputation are the same wherever you are.

The game keeps five stories, 28 bytes each: the main one, then those of Alltrades, Dourbridge, Gleeba and Swinedimples.
On the maps of these four areas it copies the area's own chapter to where the reputation read it, so the score there was
up to 50 points higher or lower. Now it always reads the main story, the first of the five, like in Stornway.
"""
FILE, BASE = "water/qmark.bin", 0x02780000    # Where the file is in memory

# The chapter is the first byte and the part is the second. r6 has their place + 0x2cc, for the list of quests.
CHAPTER, PART = 0x02784874, 0x027848A0
OLD_CHAPTER = """ldr r0,[r8,#0x620]; str r0,[sp,#0x4c]; sub r0,r0,#20; cmn r0,#17; blo 0x02784864
    add r0,r7,#0x17c; ldr r6,[pc,#0xf3c]"""
NEW_CHAPTER = """ldr r6,[pc,#0xf54]; ldrb r0,[r6,#-0x2cc]; str r0,[sp,#0x4c]; sub r0,r0,#20; cmn r0,#17; blo 0x02784864
    add r0,r7,#0x17c"""


def apply(source, mod):
    asm, rom = mod.asm, mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    data = bytearray(rom.getFileByName(FILE))
    for at, old, new in ((CHAPTER, OLD_CHAPTER, NEW_CHAPTER), (PART, "ldr r0,[r8,#0x624]", "ldrb r0,[r6,#-0x2cb]")):
        mod._patch_buf142(data, BASE, at, asm(old, at), asm(new, at), "story points")
    assert data[0x027857D0 - BASE:0x027857D4 - BASE] == (0x02108844 + 0x2CC).to_bytes(4, "little")
    rom.setFileByName(FILE, bytes(data))
    rom.saveToFile(str(source))
