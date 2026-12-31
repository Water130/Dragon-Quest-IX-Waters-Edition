"""Build 161: the icons of the 14 weapon types and of the mini medal, redrawn.

The types follow the symbols on the game's skill point page. The letters are the colours in item_icons.py."""
import zlib
from modifiers import _section

TYPES = {
    # Swords
    0: (".kyyk.koo. .kyyokror. ..kyyrork. ..koyork.. .kmwyyyok. "
          "kmwwloyyo. mwwlmkkyo. wwlmk..kk. wlmk...... .........."),
    # Spears
    1: (".....kkml. ....kmwwm. ..kkwwwlk. .kykwwlmk. .koylwlk.. "
          ".kdoykk... kdodoyk... dodkkk.... odk....... .........."),
    # Knives
    2: ("...kk.koo. ..kyykooo. ..kyyoook. ..kyyook.. .kmwyyyyk. "
          "kmwwlyyyk. mwwlmkkk.. wwlmk..... wlmk...... .........."),
    # Wands
    3: (".kdyyodk.. kdyyooodk. kyoddoook. kdyoddook. .kddooodk. "
          ".kyyoodk.. kdyorkk... kyook..... dyok...... .........."),
    # Whips
    4: (".koyok.... koyodok... dyodkdok.. ykokkdykk. ykdokoyod. "
          "dykyooyod. kykkyydyo. kdokdkkyo. .kyok.kyo. .........."),
    # Staves
    5: ("......kyw. .....koyy. ....koyok. ...koyok.. ..koyok... "
          ".koyok.... koyok..... yyok...... wyk....... .........."),
    # Claws
    6: (".....kook. .....kyyo. ....kyyyo. ...kyyyoo. ..kdddyyd. "
          ".kwlwwdok. kwdwdwdk.. wdwdwlk... lklklk.... .........."),
    # Fans
    7: ("..krrrrrr. .krrwwlww. krrwwwlww. rrwwwlwwy. rwwwlwlwy. "
          "rwwwwlyyk. rwlwwyyyk. rwwwyyoor. rwwykkkrr. .........."),
    # Axes
    8: ("klwwk..... wwlmkkk... wlmkkoyk.. lmmoyyok.. mkoyylkkk. "
          "kkoyymklw. koyommmlw. oyokkmlwl. yokkmlwwk. .........."),
    # Hammers
    9: ("kwlmkkk... wwlllmlk.. wlllmyyk.. mllmywlmk. kmlywwllm. "
          ".kmywlllm. koodlllmm. yookmllmd. ook.kdddk. .........."),
    # Boomerangs
    10: (".kyyook... koyyyyok.. wwyyyyyok. kkooyyyyk. ..kkooyyo. "
          "....koyyy. .....koyy. ......kow. .......kl. .........."),
    # Bows
    11: ("ykkkk.kk.. oyyyoklwk. kmkkrollk. kmk.klok.. kmkklkrok. "
          "kmklk.kyk. kmlkkkkok. kwmmmmmok. ykkkkkkry. .........."),
    # Shields
    12: (".kkyyykk.. kyywlbyok. ywwwlbbbo. ywwwlbbbo. ywwwlbbbo. "
          "kywwlbbok. .kywlbok.. ..kylok... ...kok.... .........."),
    # Fisticuffs
    13: ("..kkyyk... .kyykyyk.. kykyykkok. kyykykyyy. ykyykyyky. "
          "yykykkkoy. kyykkoyyy. .kkkoyyyy. ...kkooyy. .........."),
}

MEDAL = {
    # Mini medal
    816: ("...kkkk... .kkyyyykk. .kyowooyk. kywwwyyyok kyowwyoyok "
          "kyowoyoyok kyyoooyyok .kwyyyyok. .kkwoookk. ...kkkk..."),
}

# Beside the abilities you can't use at the moment, the types are the same pictures in two greys. They had shapes of their own
# there, and this goes where those and their code were. FROM gets the text's colour in ip, 15 is white.
FROM, PAINT, PICTURES = 0x02790600, 0x02790C00, 0x0279CE88
FROM_OLD = f"""and r2,r2,#15; cmp r2,#15; bne 0x023D5DBC
    push {{r0-r3,ip,lr}}; mov r1,r0; mov r0,r10; mov r2,r5; mov r3,r6
    bl {PAINT}; pop {{r0-r3,ip,lr}}; b 0x023D5E70"""
SECTION, OLD = 0x023D5000, 0xBAA87204
GREY, GREY_END, PIXEL, PIXEL_END = 0x023D5DBC, 0x023D5E70, 0x023D5EA0, 0x023D5F10
FROM_NEW = f"""push {{r0-r3,ip,lr}}; and ip,r2,#15; mov r1,r0; mov r0,r10; mov r2,r5; mov r3,r6
    bl {GREY}; pop {{r0-r3,ip,lr}}; b 0x023D5E70; mov r0,r0; mov r0,r0"""
# r0 is the window, r1 the picture, r2 and r3 where it goes
GREY_CODE = f"""cmp ip,#15; beq {PAINT}
    push {{r4-r11,lr}}
    sub r2,r2,#1; add r3,r3,#1
    ldr r4,[r0,#8]; ldrh r5,[r0,#0xa8]; ldrh r6,[r0,#0xaa]
    cmp r4,#0; beq done
    ldr r7,={PICTURES}; mov r8,#50; mla r7,r1,r8,r7
    mov r9,#0
  row:
    add r10,r3,r9
    cmp r10,r6,lsl #3; bhs done
    lsr r0,r10,#3; mul r1,r0,r5; add r1,r4,r1,lsl #5
    and r0,r10,#7; add r1,r1,r0,lsl #2
    mov r11,#0
  pixel:
    add r0,r9,r9,lsl #2; add r0,r11,r0,lsl #1
    ldrb r10,[r7,r0,lsr #1]; tst r0,#1; lsrne r10,r10,#4; ands r10,r10,#15; blne {PIXEL}
    add r11,r11,#1; cmp r11,#10; blo pixel
    add r9,r9,#1; cmp r9,#10; blo row
  done:
    pop {{r4-r11,pc}}
    .ltorg"""
PIXEL_CODE = f"""ldr r8,={PIXEL_END - 16}; ldrb r10,[r8,r10]
    add r0,r2,r11; cmp r0,r5,lsl #3; bxhs lr
    lsr r8,r0,#3; add r8,r1,r8,lsl #5; and ip,r0,#7; add r8,r8,ip,lsr #1
    ldrb ip,[r8]; tst r0,#1
    biceq ip,ip,#15; orreq ip,ip,r10; bicne ip,ip,#0xf0; orrne ip,ip,r10,lsl #4
    strb ip,[r8]; bx lr
    .ltorg"""
# Colour by colour: black stays, white, light grey, orange and yellow turn grey, the others dark grey
GREYS = bytes([0, 1, 2, 2, 2, 2, 2, 2, 4, 2, 2, 4, 2, 4, 2, 4])


def apply(source, mod):
    """The grey ones. item_icons.apply writes the pictures."""
    rom = mod.ndspy.rom.NintendoDSRom.fromFile(str(source))
    arm9, menu = bytearray(rom.arm9), bytearray(rom.getFileByName("water/qmark.bin"))
    base = SECTION - _section(arm9, SECTION)
    code, pixel = mod.asm(GREY_CODE, GREY), mod.asm(PIXEL_CODE, PIXEL)
    assert len(code) <= GREY_END - GREY and len(pixel) <= PIXEL_END - 16 - PIXEL, (len(code), len(pixel))
    assert zlib.crc32(arm9[GREY - base:GREY_END - base] + arm9[PIXEL - base:PIXEL_END - base]) == OLD
    arm9[GREY - base:GREY_END - base] = code.ljust(GREY_END - GREY, b"\0")
    arm9[PIXEL - base:PIXEL_END - base] = pixel.ljust(PIXEL_END - 16 - PIXEL, b"\0") + GREYS
    mod._patch_buf142(menu, 0x02780000, FROM, mod.asm(FROM_OLD, FROM), mod.asm(FROM_NEW, FROM), "type icons")
    rom.arm9 = bytes(arm9)
    rom.setFileByName("water/qmark.bin", bytes(menu))
    rom.saveToFile(str(source))
