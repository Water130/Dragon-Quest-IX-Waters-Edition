/* The Reputation box under Misc., next to Profile Settings: the texts, the medal, the rank and the bar. It replaces
 * ../history/repui118.c in the same place in overlay 2 and draws the same picture, see ../reputation_box.py.
 * Build 159 has bigger badges with their own colours in place of the medals, see ../reputation_badges.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define FN(address, result, ...) ((result (*)(__VA_ARGS__))(address))
#define B(p, at) (*(u8 *)((u8 *)(p) + (at)))
#define H(p, at) (*(u16 *)((u8 *)(p) + (at)))
#define W(p, at) (*(u32 *)((u8 *)(p) + (at)))

/* What ../history/reputation58.c counted */
#define SCORE W(0x0278f000, 0x04)
#define VISITS W(0x0278f000, 0x08)
#define INN W(0x0278f000, 0x0c)
#define GUESTS W(0x0278f000, 0x10)
#define FRENCH (W(0x0278f000, 0x38) == 2)
#define BOX_TEXT ((char *)0x0278f06c)       /* 200 bytes */
#define COUNTED (*(u32 *)0x0278fffc == 0x514d3650 && W(0x0278f000, 0) == 0x38525057)

/* Texts, in English (or the game's third language) and French: the rank's word, the title and the three lines */
extern const char words[2][5][16];
#if BUILD >= 159
extern const u8 shapes[12], runs[];         /* The shape of each rank's badge, and all shapes */
extern const u16 colours[12][14];           /* and what a badge's inks 1 to 14 are */
#else
extern const u8 medals[12][128];            /* 16x16, still in the place where Build 118 put them */
#endif

enum {MISC = 0x16, TEXT_ID = 4024, RANKS = 12};         /* The window, and the text that it had before Build 58 */
static const u16 goals[RANKS - 1] = {105, 195, 285, 375, 450, 500, 750, 1000, 1500, 2000, 3000};

static __attribute__((noinline)) u32 rank(void) {
    u32 n = 0;
    while (n < RANKS - 1 && SCORE >= goals[n]) n++;
    return n + 1;
}
static __attribute__((noinline)) char *text(char *to, const char *from) {
    while (*from) *to++ = *from++;
    *to = 0;
    return to;
}
static char *number(char *to, u32 n) {
    if (n >= 10) to = number(to, n / 10);
    *to++ = '0' + n % 10;
    *to = 0;
    return to;
}
static void write(void) {
    const char (*word)[16] = words[FRENCH];
    u32 at = rank();
    char *t = text(text(BOX_TEXT, "<PLTT=13>"), word[1]);
    if (at < RANKS) t = number(text(number(text(t, "\\n<PLTT=15>"), SCORE), "/"), goals[at - 1]);
    else t = text(number(text(t, "\\n<PLTT=13>"), SCORE), " pts");
    t = text(text(text(t, "\\n \\n<PLTT=15>"), word[2]), " ");           /* The empty line is where the bar goes */
    t = text(text(text(number(t, INN), "/6\\n"), word[3]), " ");
    t = text(text(text(number(t, VISITS), "\\n"), word[4]), " ");
    text(number(t, GUESTS), "/23");
}

static int in_ram(u32 p) { return p >= 0x02000000 && p < 0x027fe000 && !(p & 3); }

/* Before the game opens the menu: the box's text is this one */
static void prepare(u8 *menu) {
    if (!COUNTED || !in_ram((u32)menu)) return;
    write();
    u32 *list = (u32 *)W(menu, 0x24);
    u32 count = H(menu, 0x20) & 0xfff;
    if (!in_ram((u32)list) || count > 480) return;
    for (u32 i = 0; i < count; i++)
        if (list[2 * i] == TEXT_ID) {
            list[2 * i + 1] = (u32)BOX_TEXT;
            return;
        }
}

static u8 *pixels;
static u32 across;      /* The window's width in tiles */

static __attribute__((noinline)) void dot(u32 x, u32 y, u32 ink) {
    u8 *p = pixels + 32 * ((x >> 3) + across * (y >> 3)) + 4 * (y & 7) + ((x & 7) >> 1);
    u32 shift = (x & 1) * 4;
    *p = (*p & ~(15 << shift)) | ink << shift;
}

/* Small letters: the width, then one row of dots in each byte. The rank's word needs its letters here. */
static const struct {char letter; u8 width, rows[6];} small[] = {
    {'0', 4, {6, 9, 9, 9, 6}}, {'1', 4, {4, 12, 4, 4, 14}}, {'2', 4, {14, 1, 6, 8, 15}}, {'3', 4, {14, 1, 6, 1, 14}},
    {'4', 4, {9, 9, 15, 1, 1}}, {'5', 4, {15, 8, 14, 1, 14}}, {'6', 4, {7, 8, 14, 9, 6}}, {'7', 4, {15, 1, 2, 4, 4}},
    {'8', 4, {6, 9, 6, 9, 6}}, {'9', 4, {6, 9, 7, 1, 14}}, {'M', 5, {17, 27, 21, 17, 17}}, {'A', 4, {6, 9, 15, 9, 9}},
    {'X', 4, {9, 9, 6, 9, 9}}, {'R', 4, {14, 9, 14, 10, 9}}, {'a', 4, {0, 6, 10, 10, 7}}, {'n', 3, {0, 6, 5, 5, 5}},
    {'k', 3, {4, 5, 6, 6, 5}},
#if BUILD >= 159
    {'g', 3, {7, 5, 7, 1, 6}},      /* One row higher, because the text is right above the bar now */
#else
    {'g', 3, {0, 7, 5, 7, 1, 6}},
#endif
    {'o', 3, {0, 2, 5, 5, 2}}, {' ', 1, {0}},
};
/* Where the text would end. It's only drawn with an ink: digits in yellow, letters in that one. */
static __attribute__((noinline)) u32 small_text(u32 x, u32 y, const char *string, u32 ink) {
    for (; *string; string++)
        for (u32 i = 0; i < sizeof small / sizeof small[0]; i++) {
            if (small[i].letter != *string) continue;
            for (u32 row = 0; ink && row < 6; row++)
                for (u32 k = 0; k < small[i].width; k++)
                    if (small[i].rows[row] >> (small[i].width - 1 - k) & 1) dot(x + k, y + row, *string <= '9' && *string >= '0' ? 13 : ink);
            x += small[i].width + 1;
        }
    return x;
}

enum {BAR_X = 7, BAR_Y = 30, BAR_WIDE = 80, FULL = 76};
#if BUILD >= 159
enum {BADGE_X = 64, BADGE_Y = 3, BADGE_WIDE = 24, BADGE_HIGH = 20, MIDDLE = BADGE_X + BADGE_WIDE / 2, LABEL_Y = 24};
enum {KEEP = 15};
/* Two sets of colours that nothing on the touch screen uses with this menu open. The game loads all sets again for
 * the next page and for the field. */
enum {COLOURS = 12, TOP_COLOURS = 13, EACH_TILE = 0xffff};
#define SCREEN_COLOURS ((volatile u16 *)0x05000000)
#define SCREEN_MAP ((u16 *)(0x06000000 + (*(volatile u16 *)0x0400000c >> 8 & 31) * 0x800))     /* Background 2 */

/* Which colours the badge's tiles have, 3 by 3. The other texts of this window need the first set. The game copies the
 * window's map to the background's and that one to the screen, but only one step after the picture. For that long the
 * badge would have the wrong colours, so all three get it here. */
static __attribute__((noinline)) void tiles(u8 *window, u32 top, u32 rest) {
    u16 *map = (u16 *)W(window, 0xd4) + BADGE_X / 8;
    u32 at = 32 * H(window, 0xae) + H(window, 0xac) + BADGE_X / 8;
    u16 *background = (u16 *)W(W(window, 4), 0x14) + at, *screen = SCREEN_MAP + at;
    for (u32 y = 0; y < 3; y++, top = rest, map += across, background += 32, screen += 32)
        for (u32 x = 0; x < 3; x++) screen[x] = background[x] = map[x] = (map[x] & 0xfff) | top << 12;
}
/* The top tiles have the window's frame in them. No badge has the inks 9 and 10 there, so those are the frame's greys. */
static void badge(u8 *window, u32 at) {
    const u8 *run = runs;
    for (u32 i = 0; i <= shapes[at]; i++)
        for (u32 x = 0, y = 0; y < BADGE_HIGH; run++)
            for (u32 n = (*run >> 4) + 1; n; n--) {
                if ((*run & 15) != KEEP) dot(BADGE_X + x, BADGE_Y + y, *run & 15);
                if (++x == BADGE_WIDE) x = 0, y++;
            }
    for (u32 x = 0; x < BADGE_WIDE; x++) dot(BADGE_X + x, 0, 9), dot(BADGE_X + x, 1, 7), dot(BADGE_X + x, 2, 10);
    for (u32 i = 1; i < 15; i++) {
        u32 colour = colours[at][i - 1];
        SCREEN_COLOURS[16 * COLOURS + i] = colour;
        SCREEN_COLOURS[16 * TOP_COLOURS + i] = i == 7 ? 0x7fff : i == 9 ? SCREEN_COLOURS[6] : i == 10 ? SCREEN_COLOURS[2] : colour;
    }
    tiles(window, TOP_COLOURS, COLOURS);
    H(window, 0xc2) = EACH_TILE;
}
#else
enum {MEDAL_X = 70, MEDAL_Y = 5, MIDDLE = MEDAL_X + 8, LABEL_Y = 22};
#endif
/* The bar has the same start as the numbers, so 1500/2000 is three quarters. It's only full with the last rank. */
static void draw(u8 *window) {
    u32 at = rank(), fill = FULL;
    if (at < RANKS) {
        for (fill = 0; (fill + 1) * goals[at - 1] <= SCORE * FULL; fill++);
        if (SCORE && !fill) fill = 1;
        if (fill >= FULL) fill = FULL - 1;
    }
    for (u32 y = 0; y < 7; y++)
        for (u32 x = 0; x < BAR_WIDE; x++) {
            u32 end = x == 0 || x == BAR_WIDE - 1, ink;
            if (y == 0 || y == 6) {
                if (end) continue;
                ink = y ? 3 : 8;
            } else if (end) ink = y <= 3 ? 6 : 3;
            else if (x == 1 || x == BAR_WIDE - 2) ink = 14;
            else if (x - 2 >= fill) ink = y == 1 || y == 5 ? 14 : 2;
            else if (y <= 2 && at < RANKS && x - 1 == fill) ink = 15;           /* The shine at its end */
            else if (y == 1 && at == RANKS && ((x - 2) % 12 == 3 || x - 1 == fill)) ink = 15;
            else ink = y == 5 ? 11 : 13;
            dot(BAR_X + x, BAR_Y + y, ink);
        }
#if BUILD >= 159
    badge(window, at - 1);
#else
    (void)window;
    for (u32 y = 0; y < 16; y++)
        for (u32 x = 0; x < 16; x++) {
            u32 ink = medals[at - 1][8 * y + x / 2] >> (x & 1) * 4 & 15;
            if (ink) dot(MEDAL_X + x, MEDAL_Y + y, ink);
        }
#endif
    char label[20];
    if (at == RANKS) text(label, "MAX");
    else number(text(text(label, words[FRENCH][0]), " "), at);
    /* In the middle under the picture if that isn't past the end of the bar */
    u32 wide = small_text(0, 0, label, 0) - 1, x = MIDDLE - wide / 2, last = BAR_X + BAR_WIDE - wide;
    small_text(x < last ? x : last, LABEL_Y, label, at == RANKS ? 13 : 15);
}

static int same(const char *a, const char *b) {
    while (*a && *a == *b) a++, b++;
    return *a == *b;
}
/* The game puts a text in a window. The Reputation box is the one with the text above, in any language. */
static u32 render(u8 *windows, u32 id, const char *string, u32 a, u32 b) {
    int box = id == MISC && COUNTED && string && same(string, BOX_TEXT);
    if (box) write(), string = BOX_TEXT;                /* The map's own step writes it too, without room for the bar */
    u32 result = FN(0x0205d5e0, u32, u8 *, u32, const char *, u32, u32)(windows, id, string, a, b);
#if BUILD >= 159
    u8 *window = id == MISC ? FN(0x0205d82c, u8 *, u8 *, u32)(windows, MISC) : 0;
    if (!window) return result;
#else
    u8 *window = box ? FN(0x0205d82c, u8 *, u8 *, u32)(windows, MISC) : 0;
    if (!window) return result;
#endif
    pixels = (u8 *)W(window, 8), across = H(window, 0xa8);
#if BUILD >= 159
    if (!box) {
        u16 *map = (u16 *)W(window, 0xd4);
        if (map && across >= 12 && map[BADGE_X / 8] >> 12 == TOP_COLOURS) tiles(window, 0, 0);
        return result;
    }
#endif
    u32 high = H(window, 0xaa), size = W(window, 0xa4);
    if (!pixels || across < 12 || across > 32 || high < 10 || size != across * high * 32) return result;
    draw(window);
    u8 *picture = (u8 *)W(window, 4);
    if (!picture) return result;
    void (*send)(void *, u32, u32) = FN(0x0204a5f4, void *, u32, u32)(B(picture, 0x1c) & 15, B(picture, 0x1c) >> 4);
    if (send) {
        FN(0x020c8300, void, void *, u32)(pixels, size);
        send(pixels, W(window, 0xa0), size);
    }
    return result;
}

__attribute__((section(".start"), used)) const u32 entries[2] = {(u32)prepare, (u32)render};
