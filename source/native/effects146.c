/* Build 146: the SELECT page in battle, drawn as part of the battle menu. Build 151 puts a longer
 * version in its place, with icons and full names that scroll by if they don't fit, see effects151.c.
 *
 * The party's page keeps the battle cards on screen. Names, vocations and levels stay, and the
 * stats and effects take the place of the HP, MP and orders. The enemies get cards of their own
 * on the battle's wood background.
 *
 * - The text is the game's own font, drawn one pixel at a time into a buffer with 32 x 24 tiles.
 * - BG3 shows it. Its tiles go where the menu windows (BG2, hidden meanwhile) keep theirs, and
 *   closing the page puts back every tile the game hasn't written to since.
 * - The buffers come right after the battle file in memory (see battle_popup.py), so they're
 *   freed along with it.
 */

typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

typedef struct { u32 open, tab, dispcnt, icons; u8 *ctrl; } state_t;    /* In the battle file */
typedef struct {
    state_t *state;
    void (*draw_icons)(u8 *ctrl);
    const u8 *order;    /* The party's records from top to bottom */
    u8 *buffers;
    s32 party, french;
} page_t;

#define R16(at) (*(volatile u16 *)(at))
#define R32(at) (*(volatile u32 *)(at))
#define PAD         0x02114E30
#define DISPCNT     0x04001000
#define BG3CNT      0x0400100E
#define WIN0H       0x04001040
#define WIN0V       0x04001044
#define WININ       0x04001048
#define WINOUT      0x0400104A
#define TILES       ((volatile u32 *)0x06204000)
#define MAP         ((volatile u16 *)0x0620B800)
#define CARDS       ((volatile u16 *)0x06203000)    /* The cards' map */
#define PALETTE     ((volatile u16 *)0x05000460)    /* 3, one of the old page's */
#define SPACE       0x6000                          /* One page of tiles */
#define FILE_LIMIT  0xB000                          /* The buffers come this far after the file's start */
#define BLANK       934                             /* The micro-icons' blank tile */

/* Build 142 shows effects when they happen instead of at the start of the round. */
#define GET_ACTOR   (*(u8 *(**)(u8 *, u32))(0x027CD000 + 4 * 8))
#define GET_FOES    (*(u8 *(**)(void))(0x027CD000 + 4 * 9))
#define GET_GAME    ((u8 *(*)(void))0x0200F398)
#define GET_CODES   ((s32 (*)(const char *, u8 *, s32))0x020426CC)
#define GET_GLYPH   ((const u8 *(*)(s32, s32))0x020425C4)
#define GET_KERNING ((s32 (*)(s32, s32, s32))0x020425F4)
#define FONT        (*(const u8 **)0x02107834)
#define CLEAR       ((void (*)(u8 *, s32, u32))0x02001AAC)

/* 10 isn't used, the game repaints that colour in this palette. */
enum { DARK = 1, WHITE, GOOD, BAD, GOLD, GREY, LIGHT, EDGE, CARD, PINK = 15 };
static const u16 COLOURS[] = {
    0, 0x18C6, 0x7FFF, 0x2F68, 0x215E, 0x1B3F, 0x4A52, 0x6739,
    0x294A, 0x4610, 0, 0x5294, 0x4210, 0x6B5A, 0x2108,
#ifndef BUILD151
    0,
#else
    0x5D7F,
    /* The next palette is for tiles with icons: the text's colours and the rest of theirs */
    0, 0x18C6, 0x7FFF, 0x2F68, 0x215E, 0x1B3F, 0x4631, 0x6739,
    0x7E88, 0x7FAF, 0, 0x0821, 0x0E1F, 0x0D31, 0x7955, 0x5D7F,
    /* And this one is for those that are on a card's edge too. Only the grey is different. */
    0, 0x18C6, 0x7FFF, 0x2F68, 0x215E, 0x1B3F, 0x5294, 0x6739,
    0x7E88, 0x7FAF, 0, 0x0821, 0x0E1F, 0x0D31, 0x7955, 0x5D7F,
#endif
};
/* Build 151 only has the coups de grace in gold. */
#ifdef BUILD151
enum { COUP = GOLD, FOURCE = GOOD, TENSE = PINK };
#else
enum { COUP = GOOD, FOURCE = GOLD, TENSE = GOLD };
#endif

/* Rows 5 and columns 6 are stretched. */
enum { WINDOW, STRIP, FOE };
static const char FRAMES[3][11][14] = {{
    "...cbbbbbc...", ".cd2222222dc.", ".d22ceeec22d.", "c22e11111e22e", "b2c1111111b2e",
    "b2e1111111b2e",
    "b2c1111111b2e", "c22e11111c22e", ".d22bbbbb22c.", ".cd2222222ce.", "...eeeeeee...",
}, {
    "..888888888..", ".82222222228.", "8221111111228", "8211111111128", "8211111111128",
    "8211111111128",
    "8211111111128", "8211111111128", "8221111111228", ".82222222228.", "..888888888..",
}, {
    "8888888888888", "8822222222288", "8222999992228", "8229999999228", "8229999999228",
    "8229999999228",
    "8229999999228", "8229999999228", "8222999992228", "8822222222288", "8888888888888",
}};

/* The game's small digits and a t in the same size, 3 x 5. */
static const u16 SMALL[11] = {
    0x7B6F, 0x749A, 0x73E7, 0x79E7, 0x4F69, 0x79CF, 0x7BCF, 0x24A7, 0x7BEF, 0x79EF, 0x64BA,
};

typedef struct { const char *name[2][2]; } label_t;    /* English, French; long, short */
typedef struct { u8 bit, turns, colour; label_t label; } effect_t;

/* Build 151: battle_icons.py writes this file. The pictures are the battle cards', in the battle file.
 * PICTURES has their places: the ten stats without arrows, tension, at 100, the five Fources, the other
 * effects (PICTURE_BITS has their bits), and the stats with a column. Those have an arrow, and ARROWS goes
 * over it: the right half of the last five rows, up and then down. ON_PAGE has their colours here. */
#ifdef BUILD151
#include "page_icons.h"
enum { TENSION_PICTURE = 10, FOURCE_PICTURE = 12, OTHER_PICTURES = 17,
       STAT_PICTURES = OTHER_PICTURES + sizeof(PICTURE_BITS), ICON = 10 };
#define PICTURE(number) , (number) + 1
#else
#define PICTURE(number)
#endif

static const char *const HEADINGS[2][6] = {
    { "Atk.", "Def.", "Agi.", "Chm.", "Mgt.", "Ten." },
    { "Atq.", "D<'e>f.", "Agi.", "Chm.", "PMg.", "Ten." },
};
static const char *const TITLES[2][3] = {
#ifdef BUILD151    /* The word in the game's battle messages */
    { "Party", "Enemies", "Enemies 2" }, { "<'E>quipe", "Ennemis", "Ennemis 2" },
#else
    { "Party", "Foes", "Foes 2" }, { "<'E>quipe", "Ennemis", "Ennemis 2" },
#endif
};
static const char *const TENSION[5] = { "0", "5", "20", "50", "100" };
static const label_t STAGES[5] = {
#ifdef BUILD151    /* Mending has a column now, and Charm doesn't: only Extreme Makeover raises it */
    {{{ "Charm", "Chm." }, { "Charme", "Charme" }}},
    {{{ "Spell Res.", "Spl." }, { "R<'e>s. sorts", "Sort" }}},
    {{{ "Breath Res.", "Brth." }, { "R<'e>s. souffle", "Souf." }}},
    {{{ "Block", "Blk." }, { "Parade", "Parade" }}},    /* The game's own word, as in Taux parade */
    {{{ "Evasion", "Eva." }, { "Esquive", "Esquive" }}},
#else
    {{{ "Mending", "Mnd." }, { "Soin", "Soin" }}},
    {{{ "Spell", "Spl." }, { "Sort", "Sort" }}},
    {{{ "Breath", "Brth." }, { "Souffle", "Souf." }}},
    {{{ "Block", "Blk." }, { "Bouclier", "Bouc." }}},
    {{{ "Evasion", "Eva." }, { "Esquive", "Esq." }}},
#endif
};
static const label_t FOURCES[5] = {
    {{{ "Fire Fource", "Fire F." }, { "Pyroforce", "Pyrof." }}},
    {{{ "Frost Fource", "Frost F." }, { "Cryoforce", "Cryof." }}},
    {{{ "Gale Fource", "Gale F." }, { "Force 10", "Force 10" }}},
    {{{ "Funereal Fource", "Fun. F." }, { "Force fun<`e>bre", "F. fun." }}},
    {{{ "Life Fource", "Life F." }, { "Force vitale", "F. vit." }}},
};
static const effect_t EFFECTS[] = {
    { 9, 0x61, GOOD, {{{ "Bounce", "Bounce" }, { "R<'e>flexion", "R<'e>fl." }}}},
    { 26, 0x66, GOOD, {{{ "Reverse Cycle", "Rev. C." }, { "Vent contraire", "Vent c." }}}},
    { 31, 0x69, GOOD, {{{ "HP Regen", "Regen" }, { "R<'e>g<'e>n. PV", "R. PV" }}}},
    { 30, 0x68, GOOD, {{{ "MP Regen", "MP Reg." }, { "R<'e>g<'e>n. PM", "R. PM" }}}},
    { 22, 0x67, GOOD, {{{ "Alma Mater", "Alma" }, { "Alma mater", "Alma" }}}},
    { 27, 0x62, GOOD, {{{ "Vanish", "Vanish" }, { "Invisibilit<'e>", "Invis." }}}},
    { 28, 0x63, GOOD, {{{ "Feel the Burn", "Burn" }, { "Sto<:i>cisme", "Sto<:i>c." }}}},
    { 29, 0x64, GOOD, {{{ "Rotstopper", "Rotst." }, { "D<'e>mortification", "D<'e>mort." }}}},
    { 20, 0, GOOD, {{{ "Forbearance", "Forb." }, { "Abn<'e>gation", "Abn<'e>g." }}}},
    { 21, 0, GOOD, {{{ "Whipping Boy", "Whip." }, { "Bouclier humain", "B. hum." }}}},
    { 0, 0, BAD, {{{ "KO", "KO" }, { "KO", "KO" }}}},
    { 1, 0, BAD, {{{ "Poison", "Poison" }, { "Poison", "Poison" }}}},
    { 2, 0, BAD, {{{ "Curse", "Curse" }, { "Mal<'e>diction", "Maud." }}}},
    { 3, 0x5C, BAD, {{{ "Paralysis", "Para." }, { "Paralysie", "Para." }}}},
    { 4, 0x5D, BAD, {{{ "Sleep", "Sleep" }, { "Sommeil", "Dort" }}}},
    { 5, 0x5E, BAD, {{{ "Confusion", "Conf." }, { "Confusion", "Conf." }}}},
    { 6, 0x5F, BAD, {{{ "Dazzle", "Dazz." }, { "<'E>bloui", "<'E>bl." }}}},
    { 8, 0x60, BAD, {{{ "Fizzle", "Fizz." }, { "Silence", "Sil." }}}},
    { 19, 0, BAD, {{{ "Stun", "Stun" }, { "<'E>tourdi", "<'E>tou." }}}},
    /* The second word of flags */
    { 32 + 8, 0x7D, GOOD, {{{ "Twocus Pocus", "Twocus" }, { "Abracadoubla", "Abrac." }}}},
    { 32 + 9, 0x78, GOLD, {{{ "0 MP", "0 MP" }, { "0 PM", "0 PM" }}}},
    { 32 + 11, 0x7C, COUP, {{{ "Knight Watch", "Knight" }, { "Paradin", "Parad." }}}},
    { 32 + 3, 0x6B, GOOD, {{{ "Holy Impregnable", "Holy I." }, { "Protection divine", "P. div." }}}},
    { 32 + 10, 0x79, COUP, {{{ "Rough <1>n<1> Tumble", "Rough" }, { "Flashdance", "Flash." }}}},
    { 32 + 1, 0x6C, GOOD, {{{ "Fire Barrier", "Fire B." }, { "Barri<`e>re de feu", "B. feu" }}}},
    { 32 + 2, 0x6D, GOOD, {{{ "Ice Barrier", "Ice B." }, { "Barri<`e>re de glace", "B. glace" }}}},
    { 32 + 4, 0x7B, BAD, {{{ "Eerie Light", "Eerie" }, { "Lumi<`e>re sinistre", "L. sin." }}}},
    { 32 + 12, 0x7E, BAD, {{{ "Rage", "Rage" }, { "Rage", "Rage" }}}},
};
/* Build 151: how fast effects that don't fit scroll by, as chosen in Modifiers: 15, 30 or 60 pixels a
 * second. 0 is short names that take turns. The game counts 60 pictures a second, but the menu only
 * changes on every second one, so other speeds would be uneven. */
#ifdef BUILD151
#define CLOCK       (*(volatile u32 *)0x027FFC3C)
#define ROW         R16(0x04000006)                 /* Of the screen, the one being shown right now */
#define WAIT        (15 << speed() >> 1)            /* A second before the start goes by, in pixels */
static s32 speed(void) {
    s32 choice = *(const u8 *)(0x027CFFC0 + 11) ^ 2;
    return choice > 3 ? 2 : choice;
}
#endif

#define COUNT(list) ((s32)(sizeof(list) / sizeof(*(list))))

typedef struct {
    const label_t *label;
    s8 stage;
    u8 turns, colour;
#ifdef BUILD151
    u8 picture;    /* 0 is none */
#endif
} token_t;

#ifdef BUILD151
/* A line of effects that scrolls. All of it is in the buffer that isn't on screen, cut into pieces of
 * 256 x 10 pixels, as high as the text. at is the pixel at its left, or how long until it moves. */
typedef struct { const u8 *status; s32 x, y, start, loop, at, still; } line_t;
enum { LINE = 10, RIGHT = 236, SPACES = 24, ROOM = 192 / LINE * 256 };

/* After the page's three buffers, see battle_popup.py. */
typedef struct {
    u32 mixed[24], edges[24];    /* The tiles with icons, and the ones on an edge. They have their own palettes. */
    line_t line[6];
    struct { u8 x, y, picture, left; s8 stage; } icon[160];
    u16 cards[768];              /* See kept_cards() */
} work_t;
_Static_assert(sizeof(work_t) <= 0x1000, "battle_popup.py asks for this much");
#endif

static struct {
    u8 *shown, *canvas;          /* The buffer on screen and the one being drawn */
    u32 layout, values;          /* What the page was drawn for */
#ifdef BUILD151
    u16 colours[48];
#else
    u16 colours[16];
#endif
    u16 in, out, pressed;
    u8 turn, ticks, more;        /* Effects that don't fit take turns */
#ifdef BUILD151
    u32 since;
    s32 icons, lines, start;     /* start: where to draw in the pieces above, or -1 for the page */
    s32 left, right;             /* Nothing is drawn outside these columns */
    const u8 *pictures;
    work_t *work;
#endif
    s32 french;
#ifdef BUILD148
    const page_t *page;          /* The open page's */
#endif
} my;

/* Thumb code is a third smaller. */
#ifdef BUILD151
#pragma clang attribute push(__attribute__((target("thumb"))), apply_to = function)
#endif

/* ---- Drawing ---- */

static void dot(s32 x, s32 y, u32 colour) {
#ifdef BUILD151
    if (x < my.left || x > my.right) return;
    if (my.start >= 0) x += my.start, y += (x >> 8) * LINE, x &= 255;
#endif
    if ((u32)x > 255 || (u32)y > 191) return;
    u8 *at = my.canvas + ((y >> 3) << 10) + ((x >> 3) << 5) + ((y & 7) << 2) + ((x & 7) >> 1);
    *at = x & 1 ? (*at & 0x0F) | colour << 4 : (*at & 0xF0) | colour;
}

#ifdef BUILD151
/* Icons go on top of everything else, so they're only noted while the text is drawn. */
static void draw_icon(s32 x, s32 y, u32 picture, s32 stage) {
    const u32 *pixels = (const u32 *)(my.pictures + 32 * PICTURES[picture]);
    for (s32 k = 0; k < 64; k++) {
        u32 colour = ON_PAGE[pixels[k >> 3] >> (k & 7) * 4 & 15];
        if (stage && (k & 7) > 3 && k >> 3 >= (stage > 1 || stage < -1 ? 3 : 5))
            colour = ARROWS[stage < 0][(k >> 3) - 3] >> (k & 3) * 4 & 15;
        if (colour) dot(x + (k & 7), y + (k >> 3), colour);
    }
}

static void icon(s32 x, s32 y, u32 picture, s32 stage) {
    if (x > my.right || x + 7 < my.left) return;
    if (my.start >= 0) draw_icon(x, y, picture, stage);
    else if (my.icons < COUNT(my.work->icon) && (u32)x < 249 && (u32)y < 185) {
        s32 i = my.icons++;
        my.work->icon[i].x = x;
        my.work->icon[i].y = y;
        my.work->icon[i].stage = stage;
        my.work->icon[i].left = my.left;
        my.work->icon[i].picture = picture;
    }
}

/* Gives the tiles from here to there the icons' palette. */
static void mix(s32 x0, s32 y0, s32 x1, s32 y1) {
    /* What the page's colours are in it. The frames' greys only have similar ones. */
    static const u8 SAME[16] = { 0, 1, 2, 3, 4, 5, 6, 7, 1, 6, 0, 6, 6, 7, 1, 15 };
    for (s32 row = y0 >> 3; row <= y1 >> 3; row++)
        for (s32 column = x0 >> 3; column <= x1 >> 3; column++) {
            u32 bit = 1u << column;
            u8 *at = my.canvas + 32 * (32 * row + column);
            if (my.work->mixed[row] & bit) continue;
            my.work->mixed[row] |= bit;
            for (s32 j = 0; j < 32; j++) {
                if ((at[j] & 15) == 11 || at[j] >> 4 == 11) my.work->edges[row] |= bit;
                at[j] = SAME[at[j] & 15] | SAME[at[j] >> 4] << 4;
            }
        }
}

static void draw_icons(void) {
    /* Icons scroll through all of a line. */
    for (line_t *l = my.work->line; l < my.work->line + my.lines; l++) mix(l->x, l->y + 2, RIGHT, l->y + 9);
    for (s32 i = 0; i < my.icons; i++) {
        s32 x = my.work->icon[i].x, y = my.work->icon[i].y;
        my.left = my.work->icon[i].left;
        my.right = my.left ? RIGHT : 255;
        mix(x < my.left ? my.left : x, y, x + 7 > my.right ? my.right : x + 7, y + 7);
        draw_icon(x, y, my.work->icon[i].picture, my.work->icon[i].stage);
    }
    my.left = 0;
    my.right = 255;
}
#endif

static void fill(s32 x0, s32 y0, s32 x1, s32 y1, u32 colour) {
    if (y0 < 0) y0 = 0;
    if (y1 > 191) y1 = 191;
    colour *= 0x11111111;
    for (s32 y = y0; y <= y1; y++)
        for (s32 x = x0 & ~7; x <= x1; x += 8) {
            u32 mask = ~0u;
            if (x < x0) mask <<= (x0 - x) * 4;
            if (x + 7 > x1) mask &= ~0u >> ((x + 7 - x1) * 4);
            u32 *at = (u32 *)(my.canvas + ((y >> 3) << 10) + ((x >> 3) << 5) + ((y & 7) << 2));
            *at = (*at & ~mask) | (colour & mask);
        }
}

static void box(s32 x0, s32 y0, s32 x1, s32 y1) {
    fill(x0, y0, x1, y1, WHITE);
    fill(x0 + 1, y0 + 1, x1 - 1, y1 - 1, DARK);
}

static u32 frame_colour(char c) { return c > '9' ? c - 'a' + 10 : c == '.' ? 0 : c - '0'; }

static void frame(u32 kind, s32 x0, s32 y0, s32 x1, s32 y1) {
    for (s32 y = y0; y <= y1; y++) {
        const char *row = FRAMES[kind][y - y0 < 5 ? y - y0 : y1 - y < 5 ? 10 - (y1 - y) : 5];
        fill(x0 + 6, y, x1 - 6, y, frame_colour(row[6]));
        for (s32 i = 0; i < 6; i++) {
            dot(x0 + i, y, frame_colour(row[i]));
            dot(x1 - i, y, frame_colour(row[12 - i]));
        }
    }
}

/* The same spacing as the game's own text. Returns the first column after it. Colour 0 only
 * measures. */
static s32 codes(const u8 *code, s32 count, s32 x, s32 y, u32 colour) {
    s32 before = 0xFF, wide = *(const u16 *)(FONT + 4) >> 3;
    const u8 *pixels = *(const u8 **)(FONT + 12);
    for (s32 i = 0; i < count; i++) {
        s32 width = 2;    /* A space */
        const u8 *glyph = code[i] == 0xFF ? 0 : GET_GLYPH(code[i], 0);
        if (glyph) {
            width = *(const s8 *)(glyph + 4);
            if (colour)
                for (s32 row = 0; row < 12; row++)
                    for (s32 k = 0; k < width; k++) {
                        s32 at = *(const s16 *)(glyph + 6) + k;
                        if (pixels[wide * row + (at >> 3)] >> (7 - (at & 7)) & 1)
                            dot(x + k, y + row, colour);
                    }
        }
        x += GET_KERNING(before, code[i], 0) + width + 1;
        before = code[i];
    }
    return x - 1;
}

static s32 text(const char *string, s32 x, s32 y, u32 colour) {
    u8 code[64];
    return codes(code, GET_CODES(string, code, 0), x, y, colour);
}

static s32 width(const char *string) { return text(string, 0, 0, 0); }

static void centred(const char *string, s32 x, s32 y, u32 colour) {
    text(string, x - (width(string) >> 1), y, colour);
}

static s32 turns_width(u32 turns) { return !turns ? 0 : turns > 9 ? 11 : 7; }

static s32 draw_turns(u32 turns, s32 x, s32 y) {
    u32 tens = 0;
    if (turns > 99) turns = 99;
    while (turns > 9) turns -= 10, tens++;
    for (s32 i = !tens; i < 3; i++, x += 4) {
        u32 shape = SMALL[i == 0 ? tens : i == 1 ? turns : 10];
        for (s32 k = 0, row = 4; row < 9; row++)
            for (s32 column = 0; column < 3; column++, k++)
                if (shape >> k & 1) dot(x + column, y + row, LIGHT);
    }
    return x - 1;
}

static void arrow(s32 x, s32 y, s32 right) {
    for (s32 i = 0; i < 4; i++)
        for (s32 j = -i; j <= i; j++) dot(x + (right ? 3 - i : i), y + j, GOLD);
}

/* ---- One character or enemy ---- */

static u32 stage_colour(s32 stage) { return stage > 0 ? GOOD : stage < 0 ? BAD : GREY; }

static char *append(char *to, const char *from) {
    while ((*to = *from++)) to++;
    return to;
}

static char *append_stage(char *to, s32 stage) {
    *to++ = stage < 0 ? '-' : '+';
    *to++ = '0' + (stage < 0 ? -stage : stage);
    *to = 0;
    return to;
}

static s32 stage_of(const u8 *status, s32 stat) {
    return (s32)(*(const u32 *)(status + 0x58) << (29 - 3 * stat)) >> 29;
}

#ifdef BUILD151
/* The headings have an icon, so there's no room for the full stop. The numbers and the turns left are
 * centred under the words, and it's a dash if nothing changed. The party's small cards have the icon with
 * one or two arrows instead of the number. */
static const char *const WORDS[2][6] = {
    { "Atk", "Def", "Agi", "Mgt", "Mnd", "Ten" }, { "Atq", "D<'e>f", "Agi", "PMg", "Soin", "Ten" },
};
static const u8 COLUMNS[5] = { 0, 1, 2, 4, 5 };    /* Their places in the status */
enum { WORD = ICON - 2, TEN = 229 };

static void values(const u8 *status, s32 x, s32 step, s32 y, s32 small) {
    char number[4];
    for (s32 i = 0; i < 5; i++, x += step) {
        s32 stat = COLUMNS[i], stage = stage_of(status, stat), turns = stage ? status[0x6E + stat] : 0;
        if (stage) append_stage(number, stage);
        else append(number, "-");
        s32 at = x + WORD + (width(WORDS[my.french][i]) >> 1);
        if (small && stage) {
            at -= turns ? (ICON + turns_width(turns)) >> 1 : 4;
            icon(at, y + 2, STAT_PICTURES + i, stage);
            at += ICON;
        } else {
            at -= (width(number) + (turns ? 3 + turns_width(turns) : 0)) >> 1;
            at = text(number, at, y, stage_colour(stage)) + 3;
        }
        if (turns) draw_turns(turns, at, y);
    }
    u32 tension = status[0x24] > 4 ? 4 : status[0x24];
    centred(tension ? TENSION[tension] : "-", TEN, y, tension ? TENSE : GREY);
}
#else
static void values(const u8 *status, s32 x, s32 step, s32 y) {
    char number[4];
    for (s32 i = 0; i < 5; i++, x += step) {
        s32 stage = stage_of(status, i), turns = status[0x6E + i];
        append_stage(number, stage);
        s32 end = text(number, x, y, stage_colour(stage));
        if (stage && turns) draw_turns(turns, end + 3, y);
    }
    u32 tension = status[0x24] > 4 ? 4 : status[0x24];
    centred(TENSION[tension], 228, y, tension ? TENSE : GREY);
}
#define values(status, x, step, y, small) values(status, x, step, y)
#endif

static s32 collect(const u8 *status, token_t *to) {
    token_t *start = to;
    for (s32 i = 5; i < 10; i++) {
        s32 stat = i, stage;
#ifdef BUILD151
        if (i == 5) stat = 3;
#endif
        stage = stage_of(status, stat);
        if (stage) *to++ = (token_t){ &STAGES[i - 5], stage, status[0x6E + stat], stage_colour(stage) PICTURE(stat) };
    }
    const u32 *flags = (const u32 *)(status + 0x14);
    u32 fource = *(const u16 *)(status + 0x22) >> 9 & 7;
    if (flags[1] & 0x80 && fource && fource < 6)
        *to++ = (token_t){ &FOURCES[fource - 1], 0, status[0x6A], FOURCE PICTURE(FOURCE_PICTURE + fource - 1) };
    for (s32 i = 0; i < COUNT(EFFECTS); i++) {
        const effect_t *e = &EFFECTS[i];
        if (flags[e->bit >> 5] >> (e->bit & 31) & 1)
            *to++ = (token_t){ &e->label, 0, e->turns ? status[e->turns] : 0, e->colour };
#ifdef BUILD151
        else continue;
        for (s32 k = 0; k < COUNT(PICTURE_BITS); k++)
            if (PICTURE_BITS[k] == e->bit) to[-1].picture = OTHER_PICTURES + k + 1;
#endif
    }
#ifdef BUILD151    /* Coups de grace first, then what helps, then what doesn't */
    for (token_t *at = start; at < to; at++) {
        token_t *place = at, one = *at;
        for (; place > start && place[-1].colour != GOLD && (one.colour == GOLD || place[-1].colour > one.colour); place--)
            *place = place[-1];
        *place = one;
    }
#endif
    return to - start;
}

/* Draws one, or with colour 0 only measures it. */
static s32 token(const token_t *t, s32 brief, s32 x, s32 y, s32 draw) {
    char name[40];
    char *end = append(name, t->label->name[my.french][brief]);
#ifdef BUILD151    /* Charm, Block and Evasion only go up, and all the way at once */
    u32 stat = (u32)(t->label - STAGES);
    if (t->stage > 0 && stat < 5 && 0x19 >> stat & 1)
        append(end, !my.french ? " Up" : brief ? "" : stat ? " accrue" : " accru");
    else
#endif
    if (t->stage) end = append(end, " "), append_stage(end, t->stage);
#ifdef BUILD151
    if (t->picture && !brief) {
        if (draw) icon(x, y + 2, t->picture - 1, 0);
        x += ICON;
    }
#endif
    x = text(name, x, y, draw ? t->colour : 0);
    if (!t->turns) return x;
    return draw ? draw_turns(t->turns, x + 3, y) : x + 3 + turns_width(t->turns);
}

#ifdef BUILD151
static s32 all(const token_t *list, s32 count, s32 x, s32 y, s32 draw) {
    for (s32 i = 0; i < count && (!draw || x <= my.right); i++) x = token(&list[i], 0, x, y, draw) + 9;
    return x - 9;
}
#endif

/* On one line: closer together if needed, then with short names. If that's still too long, they
 * take turns. In Build 151 that's only so if Modifiers asks for it. Otherwise the names stay whole and
 * scroll by. */
#ifdef BUILD151
static void effects(const u8 *status, const token_t *list, s32 count, s32 x0, s32 y) {
#else
static void effects(const token_t *list, s32 count, s32 x0, s32 y) {
#endif
    static const u8 GAPS[4] = { 9, 7, 7, 5 };
    enum { END = 236, brief = 1, gap = 5 };
#ifdef BUILD151
    s32 tries = speed() ? 2 : 4;
#else
    enum { tries = 4 };
#endif
    for (s32 try = 0; try < tries; try++) {
        s32 x = x0 - GAPS[try];
        for (s32 i = 0; i < count; i++) x = token(&list[i], try > 1, x + GAPS[try], y, 0);
        if (x > END) continue;
        x = x0 - GAPS[try];
        for (s32 i = 0; i < count; i++) x = token(&list[i], try > 1, x + GAPS[try], y, 1);
        return;
    }
#ifdef BUILD151
    if (speed()) {
        line_t *l = &my.work->line[my.lines];
        s32 loop = all(list, count, 0, 0, 0) + SPACES, start = my.lines ? (l[-1].start + l[-1].loop + 15) & ~7 : 0;
        if (l->loop != loop) l->loop = loop, l->at = -WAIT;
        s32 x = l->at > 0 ? x0 - l->at : x0;
        my.left = x0;
        my.right = RIGHT;
        all(list, count, x, y, 1);
        all(list, count, x + loop, y, 1);
        my.left = 0;
        my.right = 255;
        /* There's room for far more than a battle has. If it's ever full, the line stays still. */
        if (start + loop + 8 > ROOM) return;
        l->status = status;
        l->x = x0;
        l->y = y;
        l->start = start;
        my.lines++;
        return;
    }
#endif
    my.more = 1;
    s32 lines = 1, wanted = 0;
    for (s32 pass = 0; pass < 2; pass++) {
        s32 x = x0, line = 0;
        for (s32 i = 0; i < count; i++) {
            s32 end = token(&list[i], brief, x, y, 0);
            if (end > END) line++, end = token(&list[i], brief, x = x0, y, 0);
            if (pass && line == wanted) token(&list[i], brief, x, y, 1);
            x = end + gap;
        }
        lines = line + 1;
        for (wanted = my.turn; wanted >= lines;) wanted -= lines;
    }
}

#ifndef BUILD151
#define effects(status, list, count, x, y) effects(list, count, x, y)
#endif

static void card(const u8 *status, s32 x, s32 step, s32 top, s32 bottom, s32 six) {
    token_t list[40];
    s32 count = collect(status, list), pitch = six ? 10 : 12;
    s32 y = ((top + bottom) >> 1) - 5 - (count ? (pitch >> 1) + six : 0);
    values(status, x, step, y, x == 78);    /* Not for foes */
    if (count) effects(status, list, count, x, y + pitch);
}

/* ---- The pages ---- */

#ifdef BUILD151
static void headings(s32 x, s32 step, s32 y, u32 full) {
    for (s32 i = 0; i < 6; i++) {
        const char *word = WORDS[my.french][i];
        s32 at = i < 5 ? x + WORD + step * i : TEN - (width(word) >> 1);
        icon(at - ICON + 1, y + 1, i < 5 ? COLUMNS[i] : TENSION_PICTURE + full, 0);
        text(word, at, y, LIGHT);
    }
}
#else
static void headings(s32 x, s32 step, s32 y) {
    for (s32 i = 0; i < 5; i++) text(HEADINGS[my.french][i], x - 1 + step * i, y, LIGHT);
    centred(HEADINGS[my.french][5], 228, y, LIGHT);
}
#define headings(x, step, y, full) headings(x, step, y)
#endif

static void strip(s32 y, s32 tab, s32 x, s32 step) {
    const char *title = TITLES[my.french][tab > 2 ? 2 : tab];
    s32 wide = width(title) > 34 ? 3 : 0;
    frame(STRIP, 6, y, 249, y + 23);
    centred(title, 38, y + 5, WHITE);
    arrow(13 - wide, y + 11, 0);
    arrow(59 + wide, y + 11, 1);
    headings(x, step, y + 5, 0);
}

static const u8 *record(const page_t *page, s32 i) {
    return page->order[i] < 6 ? (const u8 *)0x023D7000 + 0x448 * page->order[i] : 0;
}
static s32 top_of(const u8 *record) { return *(const s32 *)(record + 0x48); }
static u32 is_active(const u8 *record) { return *(const u32 *)(record + 0x24) & 4; }
static const u8 *status_of(const u8 *actor) { return actor ? *(const u8 **)(actor + 0x138) : 0; }

static void party_page(const page_t *page) {
    s32 n = page->party, six = n == 6, first = 192, active = 0;
    for (s32 i = 0; i < n; i++) {
        const u8 *r = record(page, i);
        if (!r) continue;
        const u8 *status = status_of(GET_ACTOR(GET_GAME(), *(const u32 *)(r + 0x4C)));
        s32 y = top_of(r);
        if (!status || (u32)y > 191) continue;
        if (y < first) first = y;
        if (!is_active(r)) {
            s32 top = y + (six ? 4 : n == 5 ? 5 : 7), bottom = y + (six ? 24 : n == 5 ? 27 : 33);
            box(69, top - 1, 239, bottom + 1);
            card(status, 78, 27, top, bottom, six);
            continue;
        }
        token_t list[40];
        s32 count = collect(status, list), pitch = six ? 10 : n == 5 ? 11 : 12;
        active = 1;
        y += six ? 2 : 8;
        frame(WINDOW, 72, y, 248, y + (six || n == 5 ? 47 : 55));
        y += (n < 5 ? 5 : 2) + (count ? 0 : 4);
        centred(TITLES[my.french][0], 152, y, WHITE);
        arrow(118, y + 6, 0);
        arrow(182, y + 6, 1);
        headings(78, 27, y + pitch, status[0x24] > 3);
        values(status, 78, 27, y + 2 * pitch, 0);
        if (count) effects(status, list, count, 78, y + 3 * pitch);
    }
    if (!active) strip(first > 23 ? first - 23 : 0, 0, 78, 27);    /* While the round plays out */
}

/* Names that are too long take two lines: at a space or after a hyphen if there is one, otherwise
 * in the middle of a word, there rather before a consonant and a vowel. */
static void foe_name(const char *name, s32 y) {
    char full[64];
    u8 code[66], other[21];    /* Consonants, then a hyphen */
    s32 count = 0, best = 0, cost = 1 << 20;
    while (name[count] && count < 63) full[count] = name[count], count++;
    full[count] = 0;
    /* Accents are written as <'e>, and other tags such as <oe> stay as they are. */
    char *first = full[0] == '<' && full[1] < 'A' && full[3] == '>' ? full + 2 : full;
    if (*first >= 'a' && *first <= 'z') *first -= 32;
    count = GET_CODES(full, code, 0);
    GET_CODES("bcdfghjklmnpqrstvwxz-", other, 0);
    s32 wide = codes(code, count, 0, 0, 0);
#ifdef BUILD151
    /* The letter always goes on the second line. */
    s32 letter = count > 2 && code[count - 2] == 0xFF && codes(code, count - 2, 0, 0, 0) <= 57 ? count - 2 : 0;
    if (letter) best = letter, cost = 0;
    else
#endif
    if (wide <= 53) { codes(code, count, 43 - (wide >> 1), y + 6, WHITE); return; }
    for (s32 i = 1; i < count; i++) {
        s32 space = code[i] == 0xFF, word = !space && code[i - 1] != other[20];
        s32 a = codes(code, i, 0, 0, 0) + 4 * word, b = codes(code + i + space, count - i - space, 0, 0, 0);
        s32 c = a > b ? a : b;
        if (c > 57) c += 1000;
        if (word) {
            u32 start = 0, end = i < 3 || i > count - 3;
            for (s32 k = 0; k < 20; k++) start |= (code[i] == other[k]) | (code[i + 1] == other[k]) << 1;
            for (s32 k = i < 3 ? 0 : i - 3; k < i + 3 && k < count; k++) end |= code[k] == 0xFF || code[k] == other[20];
            c += 60 + (start == 1 && i + 1 < count ? 0 : 12) + (end ? 20 : 0);
        }
        if (c < cost) cost = c, best = i;
    }
    s32 space = code[best] == 0xFF, rest = count - best - space, lead = best;
    u8 last[65];
    for (s32 i = 0; i < rest; i++) last[i] = code[best + space + i];
    if (!space && code[best - 1] != other[20]) code[lead++] = other[20];
    codes(code, lead, 43 - (codes(code, lead, 0, 0, 0) >> 1), y, WHITE);
    codes(last, rest, 43 - (codes(last, rest, 0, 0, 0) >> 1), y + 10, WHITE);
}

static const u8 *foe(const u8 *game, u32 id) {
    const u8 *actor = *(const u8 **)(game + 8 + 4 * id), *status = status_of(actor);
    return status && *(const u16 *)status ? actor : 0;
}

static s32 count_foes(void) {
    const u8 *game = GET_FOES();
    s32 count = 0;
    for (u32 id = 0xC0; id < 0xC8; id++) count += foe(game, id) != 0;
    return count;
}

static void foes_page(s32 tab) {
    const u8 *game = GET_FOES(), *real = GET_GAME();
    s32 skip = 6 * (tab - 1), i = 0;
    strip(0, tab, 82, 26);
    for (u32 id = 0xC0; id < 0xC8; id++) {
        const u8 *actor = foe(game, id);
        if (!actor || skip-- > 0) continue;
        if (i == 6) break;
        s32 y = 23 + 28 * i++;
        frame(FOE, 8, y, 247, y + 28);
        fill(14, y + 3, 72, y + 25, DARK);
        box(76, y + 3, 239, y + 25);
        const u8 *named = *(const u8 **)(real + 8 + 4 * id);    /* "winkster A" */
        foe_name(named && named[0x14C] ? (const char *)named + 0x14C : *(const char **)(actor + 0x134), y + 3);
        card(status_of(actor), 82, 26, y + 4, y + 24, 1);
    }
}

/* The battle's wood instead of the party's cards, from the tiles their own background is made of.
 * The other half is a mirror. The game puts the cards together again each frame, before the page
 * is drawn, and then copies them to video memory. */
#ifdef BUILD151    /* Thumb can't reach the data cache */
#pragma clang attribute pop
#endif
static void wood(const u8 *ctrl) {
    static const u8 EDGE_ROW[16] = {
        0x4C, 0x4D, 0x4E, 0x4F, 0x50, 0x50, 0x51, 0x4F, 0x50, 0x51, 0x52, 0x53, 0x54, 0x55, 0x56, 0x57,
    };
    u16 *cards = *(u16 **)(ctrl + 0x8D8);
    for (s32 i = 0; i < 768; i++) {
        s32 y = i >> 5, x = i & 31, row = y < 12 ? y : 23 - y, column = x < 16 ? x : 31 - x;
        u32 tile = row < 4 ? 0x0C + 16 * row + column : row == 4 ? EDGE_ROW[column] : 0x58 + column;
        cards[i] = tile | 0xF000 | (x < 16 ? 0 : 0x400) | (y > 18 ? 0x800 : 0);
    }
    for (u32 at = (u32)cards & ~31; at < (u32)(cards + 768); at += 32)    /* Out of the data cache */
        __asm__ volatile("mcr p15, 0, %0, c7, c14, 1" : : "r"(at));
    __asm__ volatile("mcr p15, 0, %0, c7, c10, 4" : : "r"(0));
}

#ifdef BUILD151
#pragma clang attribute push(__attribute__((target("thumb"))), apply_to = function)
#endif

/* ---- Opening and closing ---- */

static u32 is_blank(const u32 *tile) {
    return !(tile[0] | tile[1] | tile[2] | tile[3] | tile[4] | tile[5] | tile[6] | tile[7]);
}

/* A tile that changed since is the game's, for example the next command menu. */
static void put_back(const page_t *page) {
    const u32 *shown = (const u32 *)my.shown, *saved = (const u32 *)(page->buffers + 2 * SPACE);
    for (s32 i = 0; i < 768; i++, shown += 8, saved += 8) {
        if (is_blank(shown)) continue;
        volatile u32 *tile = TILES + 8 * i;
        s32 k = 0;
        while (k < 8 && tile[k] == shown[k]) k++;
        if (k == 8) for (k = 0; k < 8; k++) tile[k] = saved[k];
    }
}

#ifdef BUILD151
/* From the tile on screen, if there is one, to the new one. It changes straight from the old picture to
 * the new one, or not at all if they're the same, so nothing else ever shows. */
static void put_tile(const page_t *page, s32 i, const u32 *from, const u32 *old) {
    volatile u32 *tile = TILES + 8 * i;
    u32 *saved = (u32 *)(page->buffers + 2 * SPACE) + 8 * i;
    u32 now = !is_blank(from), before = old && !is_blank(old), ours = before, new = 0;
    for (s32 k = 0; before && k < 8; k++) {
        if (tile[k] != old[k]) ours = 0;    /* The game's */
        if (from[k] != old[k]) new = 1;
    }
    if (now) {
        if (!ours || new)
            for (s32 k = 0; k < 8; k++) {
                if (!ours) saved[k] = tile[k];
                tile[k] = from[k];
            }
        MAP[i] = (3 + (my.work->mixed[i >> 5] >> (i & 31) & 1) + (my.work->edges[i >> 5] >> (i & 31) & 1)) << 12 | i;
    } else {
        MAP[i] = BLANK;
        if (ours) for (s32 k = 0; k < 8; k++) tile[k] = saved[k];
    }
}

static void clear(u32 colour) {
    for (u32 *at = (u32 *)my.canvas, *end = at + SPACE / 4; at < end; at += 4)
        at[0] = at[1] = at[2] = at[3] = colour * 0x11111111;
}

/* Draws the lines that scroll in the buffer that isn't on screen, each with its start again at its end. */
static void draw_lines(const page_t *page) {
    token_t list[40];
    my.canvas = my.shown == page->buffers ? page->buffers + SPACE : page->buffers;
    if (my.lines) clear(DARK);
    for (line_t *l = my.work->line; l < my.work->line + my.lines; l++) {
        s32 count = collect(l->status, list);
        my.start = l->start;
        my.right = l->loop + 7;
        all(list, count, 0, 0, 1);
        all(list, count, l->loop, 0, 1);
    }
    my.start = -1;
    my.right = 255;
}

/* Moves one of them, a tile's row of eight pixels at a time. That takes as long as the screen needs for
 * about 12 rows. If it's about to show this line, that goes first, or it would show half of each. */
static void slide(const page_t *page, const line_t *l) {
    while (ROW - (l->y - 20) < 20u + LINE);
    for (s32 row = l->y >> 3; row <= (l->y + LINE - 1) >> 3; row++) {
        s32 at = (l->at > 0 ? l->at : 0) - (l->x & 7);
        if (at < 0) at += l->loop;
        for (s32 column = l->x >> 3; column <= RIGHT >> 3; column++) {
            u32 tile[8], *shown = (u32 *)my.shown + 8 * (32 * row + column), mask = ~0u;
            s32 x = l->start + at, bits = (x & 7) * 4;
            if (column == l->x >> 3) mask <<= (l->x & 7) * 4;
            if (column == RIGHT >> 3) mask &= ~0u >> (7 - (RIGHT & 7)) * 4;
            for (s32 k = 0; k < 8; k++) {
                s32 y = 8 * row + k - l->y;
                tile[k] = shown[k];
                if ((u32)y >= LINE) continue;
                u32 pixels = 0;
                for (s32 half = 0; half < 2; half++) {
                    s32 from = x + 8 * half, line = (from >> 8) * LINE + y;
                    u32 word = *(const u32 *)(my.canvas + ((line >> 3) << 10) + ((from & 0xF8) << 2) + ((line & 7) << 2));
                    pixels |= !half ? word >> bits : bits ? word << (32 - bits) : 0;
                }
                tile[k] = (shown[k] & ~mask) | (pixels & mask);
            }
            put_tile(page, 32 * row + column, tile, shown);
            for (s32 k = 0; k < 8; k++) shown[k] = tile[k];
            at += 8;
            if (at >= l->loop) at -= l->loop;
        }
    }
}

static void restart(void) {
    my.since = CLOCK;
    my.turn = 0;
    for (s32 i = 0; i < COUNT(my.work->line); i++) my.work->line[i].loop = 0;
}
#endif

static u32 layout_of(const page_t *page) {
    u32 sum = 0x81;
    for (s32 i = 0; i < page->party; i++) {
        const u8 *r = record(page, i);
        if (r) sum = (sum << 5 | sum >> 27) ^ top_of(r) ^ is_active(r) << 14;
    }
    return sum;
}

static u32 add_values(u32 sum, const u8 *status) {
    if (!status) return sum + 1;
    sum = (sum << 3 | sum >> 29) ^ *(const u32 *)(status + 0x14) ^ status[0x24];
    sum = (sum << 3 | sum >> 29) ^ *(const u32 *)(status + 0x18) ^ *(const u16 *)(status + 0x22) << 8;
    for (s32 i = 0x58; i < 0x80; i += 4) sum = (sum << 3 | sum >> 29) + *(const u32 *)(status + i);
    return sum;
}

static u32 values_of(const page_t *page) {
    u32 sum = 0;
    if (page->state->tab) {
        const u8 *game = GET_FOES();
        for (u32 id = 0xC0; id < 0xC8; id++) sum = add_values(sum, status_of(foe(game, id)));
    } else
        for (s32 i = 0; i < page->party; i++) {
            const u8 *r = record(page, i);
            if (r) sum = add_values(sum, status_of(GET_ACTOR(GET_GAME(), *(const u32 *)(r + 0x4C))));
        }
    return sum;
}

/* The party, the enemies, and more enemies if there are over six. */
static u32 last_tab(void) { return count_foes() > 6 ? 2 : 1; }

#if defined BUILD148 && !defined BUILD151    /* Build 151 has put_tile() instead */
static u32 same(const volatile u32 *a, const u32 *b) {
    s32 k = 0;
    while (k < 8 && a[k] == b[k]) k++;
    return k == 8;
}

static void copy(volatile u32 *to, const volatile u32 *from) {
    for (s32 k = 0; k < 8; k++) to[k] = from[k];
}

/* Build 146 put the menu's tiles back and then wrote the new page over them, while the screen was
 * being drawn. This goes straight from the old page (0 when it opens) to the new one. A tile that
 * isn't the old page's was written by the game, so that's the one to put back on closing. */
static void change(const page_t *page, const u32 *old) {
    const u32 *new = (const u32 *)my.shown;
    u32 *saved = (u32 *)(page->buffers + 2 * SPACE);
    for (s32 i = 0; i < 768; i++, new += 8, saved += 8) {
        volatile u32 *tile = TILES + 8 * i;
        u32 ours = old && !is_blank(old + 8 * i) && same(tile, old + 8 * i);
        if (is_blank(new)) {
            MAP[i] = BLANK;
            if (ours) copy(tile, saved);
        } else {
            if (!ours) copy(saved, tile);
            if (!same(tile, new)) copy(tile, new);
            MAP[i] = 3 << 12 | i;
        }
    }
}
#endif

static void show(const page_t *page) {
    state_t *state = page->state;
    u32 last = last_tab();
    if (state->tab > last) state->tab = last;
    my.french = page->french;
    my.more = 0;
    my.layout = layout_of(page);
    my.values = values_of(page);
    my.canvas = my.shown == page->buffers ? page->buffers + SPACE : page->buffers;
#ifdef BUILD151
    clear(0);
    my.icons = my.lines = my.left = 0;
    my.right = 255;
    my.start = -1;
    for (s32 i = 0; i < 24; i++) my.work->mixed[i] = my.work->edges[i] = 0;
#else
    for (u32 *at = (u32 *)my.canvas, *end = at + SPACE / 4; at < end; at += 4) at[0] = at[1] = at[2] = at[3] = 0;
#endif
    if (state->tab) foes_page(state->tab);
    else party_page(page);
#ifdef BUILD151
    draw_icons();
#endif

#ifdef BUILD148
    const u32 *old = (const u32 *)my.shown;
    if (!old) {
#else
    if (my.shown) put_back(page);
    else {
#endif
        my.in = R16(WININ);
        my.out = R16(WINOUT);
        for (s32 i = 0; i < COUNT(my.colours); i++) my.colours[i] = PALETTE[i], PALETTE[i] = COLOURS[i];
        state->dispcnt = R32(DISPCNT);
        R32(DISPCNT) = state->dispcnt & ~0xC00;
    }
    my.shown = my.canvas;
#ifdef BUILD151
    for (s32 i = 0; i < 768; i++) put_tile(page, i, (const u32 *)my.shown + 8 * i, old ? old + 8 * i : 0);
#elif defined BUILD148
    change(page, old);
#else
    const u32 *from = (const u32 *)my.shown;
    u32 *saved = (u32 *)(page->buffers + 2 * SPACE);
    for (s32 i = 0; i < 768; i++, from += 8, saved += 8) {
        u32 blank = is_blank(from);
        MAP[i] = blank ? BLANK : 3 << 12 | i;
        if (!blank) for (s32 k = 0; k < 8; k++) saved[k] = TILES[8 * i + k], TILES[8 * i + k] = from[k];
    }
#endif
    R16(BG3CNT) = 0x1704;
    if (state->tab) R32(DISPCNT) = (state->dispcnt & ~0x3400) | 0xA00;    /* No menus or sprites */
    else {
        /* The cards, and the sprites up to the page: names, vocations, levels and the big card's HP. */
        R16(WIN0H) = 68;
        R16(WIN0V) = 192;
        R16(WININ) = 0x3F;
        R16(WINOUT) = 0x2F;
        R32(DISPCNT) = (state->dispcnt & ~0x400) | 0x2800;
    }
#ifdef BUILD151    /* They take a picture or two, so that's after the page is on screen */
    draw_lines(page);
#endif
    state->open = 1;
}

static void open_page(const page_t *page) {
#ifdef BUILD148
    my.page = page;
#endif
    my.shown = 0;
#ifdef BUILD151
    my.work = (work_t *)(page->buffers + 3 * SPACE);
    my.pictures = page->buffers - FILE_LIMIT + PICTURE_TILES;
    restart();
#else
    my.turn = my.ticks = 0;
#endif
    page->state->tab = 0;
    show(page);
}

static void close_page(const page_t *page, s32 hidden) {
    state_t *state = page->state;
    R32(DISPCNT) = state->dispcnt & ~0x800;
    put_back(page);
    for (s32 i = 0; i < COUNT(my.colours); i++) PALETTE[i] = my.colours[i];
    R16(WININ) = my.in;
    R16(WINOUT) = my.out;
    state->open = 0;
    state->icons = ~0u;
    if (!hidden) page->draw_icons(state->ctrl);
    R16(BG3CNT) = 0x170A;
    R32(DISPCNT) = hidden ? (state->dispcnt & ~0x800) | 0x1600 : state->dispcnt | 0x1E00;
}

static u32 is_hidden(const u8 *ctrl) { return *(const u16 *)(ctrl + 0x1D72) & 0x680; }

static u32 choosing(const page_t *page) {    /* Someone's picking what to do */
    for (s32 i = 0; i < page->party; i++) {
        const u8 *r = record(page, i);
        if (r && is_active(r)) return 1;
    }
    return 0;
}

static u32 handle(const page_t *page) {
    state_t *state = page->state;
    u32 now = R16(PAD), keys = now & ~my.pressed;
    my.pressed = now;
    if (!state->open) {
        /* The seventh window is the "takes off" message, which only shows for a moment. */
        if (!(keys & 4) || state->ctrl[0x23C] >= 7) return 0;
        open_page(page);
    } else if (keys & 7) close_page(page, 0);
    else if (keys & 0x330) {
        u32 last = last_tab();
        if (keys & 0x110) state->tab = state->tab < last ? state->tab + 1 : 0;
        else state->tab = state->tab ? state->tab - 1 : last;
#ifdef BUILD151
        restart();
#else
        my.turn = my.ticks = 0;
#endif
        show(page);
    }
    return 1;
}

/* Each time the menu reads the buttons. Returns 1 if they were for the page. */
static u32 update(u8 *ctrl, const page_t *page) {
    page->state->ctrl = ctrl;
    if (!is_hidden(ctrl)) return handle(page);
    if (page->state->open) close_page(page, 1);
    return 0;
}

#ifdef BUILD148
/* The cards wood() writes over, in the page that isn't shown. */
static u16 *kept_cards(const page_t *page) {
#ifdef BUILD151    /* Lines that scroll are in there now */
    (void)page;
    return my.work->cards;
#else
    return (u16 *)(my.shown == page->buffers ? page->buffers + SPACE : page->buffers);
#endif
}

/* At the end of a round the game clears the next command menu's text, writes its tiles over the page
 * and doesn't draw the cards again for up to 16 pictures. So the page closes before that. The icons
 * come back with the cards, their places are for the new orders already. */
static void new_orders(u8 *text) {
    if (R16(BG3CNT) == 0x1704) {
        const u16 *kept = kept_cards(my.page);
        if (my.page->state->tab) for (s32 i = 0; i < 768; i++) CARDS[i] = kept[i];
        close_page(my.page, 1);
    }
    CLEAR(text, 0, 0x960);
}
#endif

/* Each frame. The menu doesn't read the buttons while a round plays out, so that's done here. */
static void render(u8 *ctrl, const page_t *page) {
#ifdef BUILD148
    if (!page) {    /* Called by the game instead of CLEAR, with the text and 0 */
        new_orders(ctrl);
        return;
    }
#endif
    state_t *state = page->state;
    state->ctrl = ctrl;
    if (is_hidden(ctrl)) {
        if (state->open) close_page(page, 1);
        R32(DISPCNT) &= ~0x800;
        state->icons = ~0u;
        return;
    }
    if (!choosing(page)) handle(page);
    if (state->open && layout_of(page) != my.layout) close_page(page, 0);    /* Time for new orders */
    if (state->open) {
#ifdef BUILD151
        u32 period = speed() ? 8 >> speed() : 120, steps = 0;    /* Or two seconds a turn, as before */
        for (; CLOCK - my.since >= period; my.since += period) steps++;
        if (steps && my.more) my.turn++, my.values = ~my.values;
        for (line_t *l = my.work->line; steps && l < my.work->line + my.lines; l++) {
            s32 before = l->at;
            l->at += steps;
            if (l->at >= l->loop) l->at = -WAIT;
            l->still = before <= 0 && l->at <= 0;
        }
        if (values_of(page) != my.values) show(page);
        else
            for (line_t *l = my.work->line; steps && l < my.work->line + my.lines; l++)
                if (!l->still) slide(page, l);
#else
        if (my.more && ++my.ticks == 60) my.ticks = 0, my.turn++, my.values = ~my.values;
        if (values_of(page) != my.values) show(page);
#endif
#ifdef BUILD148
        const u16 *cards = *(const u16 **)(ctrl + 0x8D8);
        u16 *kept = kept_cards(page);
        if (state->tab) for (s32 i = 0; i < 768; i++) kept[i] = cards[i];
#endif
        if (state->tab) wood(ctrl);
        return;
    }
    R32(DISPCNT) |= 0x800;
    R16(BG3CNT) = 0x170A;
    page->draw_icons(ctrl);
}

#ifdef BUILD151
#pragma clang attribute pop
#endif

extern u8 __bss_start[], __bss_end[];

__attribute__((section(".start"), used))
const u32 effects146_api[] = { 0x36343145, (u32)update, (u32)render, (u32)__bss_start, (u32)__bss_end };
