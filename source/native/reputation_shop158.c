/* The top of the reputation shop's page: the category between the L and R buttons and the page number between two
 * arrows on the left, the reputation rank next to the gold on the right. Under "How many?" it puts the discount to the
 * right of the total. It sits behind the shop's own code in overlay 4 and uses that for everything else, see
 * ../reputation_shop.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define FN(address, result, ...) ((result (*)(__VA_ARGS__))(address))
#define B(p, at) (*(u8 *)((u8 *)(p) + (at)))
#define H(p, at) (*(u16 *)((u8 *)(p) + (at)))
#define W(p, at) (*(u32 *)((u8 *)(p) + (at)))

/* The shop's own code and numbers, from ../history/vpc122.c */
#define OPEN(menu) FN(0x02174d08, void, u8 *)(menu)
#define LIST_READY FN(0x02174eb4, int, u8 *, u8 *)
#define TURN(menu, step) FN(0x02175980, void, u8 *, u32)(menu, step)
#define NUMBER FN(0x021758ec, char *, char *, u32)
#define PAGES (*(u32 *)0x02176b2c)
#define CATEGORY (*(u32 *)0x0217bfbc)
#define DISCOUNT (*(u32 *)0x0217bfc0)
#define RANK (*(u32 *)0x0217bfc4)
enum {NEXT = 100, PREVIOUS = 101, NOTHING = 0xffff};         /* What a button of the list can do */

/* The game's */
#define LIST(menu) FN(0x02156ed0, u8 *, u8 *, u32)(menu, 0x5b)
#define TEXT(menu, id) FN(0x02156f04, u8 *, u8 *, u32)(menu, id)
#define NUMBER_AT(menu, id) FN(0x02156f38, u8 *, u8 *, u32)(menu, id)
#define WINDOW(menu, id) FN(0x02156f6c, u8 *, u8 *, u32)(menu, id)
#define SOUND(n) FN(0x0205eab0, u32, u32, u32, u32)(0x02108760, n, 0)
#define LANGUAGE FN(0x0200fb10, u32, u32)(*(u32 *)0x0200f3a0)
#define PAINT(window, x, y, picture) FN(0x02790940, void, u8 *, int, int, u32)((window) + 0x20, x, y, picture)

/* Texts, in English (or the game's third language) and French: the rank's word, then the five categories */
extern const char words[2][6][16];

enum {HEAD = 24, GOLD = 22, WIDE = 17, MEMORY = 26720};         /* The two windows */
enum {COIN = 700, TOTAL = 701, BRACKETS = 208, TOTAL_X = 69, COIN_X = 71, BRACKETS_X = 106};    /* Under "How many?" */
enum {LEFT = 1, RIGHT = 2, CENTRE = 3, WHITE = 15, YELLOW = 13};
enum {PAGE = 3, BOX = 4};           /* The game's memory for the page, and for "How many?" while it's open */
enum {L_AT = 8, R_AT = 76, L_PICTURE = 59, R_PICTURE = 60};     /* In the window, which starts 8 pixels in */
enum {BANK = 8, DIMMED = 10};       /* Colours of the red curtain, which is gone before the list opens */
#define BUTTON_COLOURS ((const u16 *)0x027aff50)                /* Inks 4 to 15 of L and R */
#define BUTTON_INKS 0xbb0           /* The ones they use: 4, 5, 7, 8, 9 and 11. The window's frame uses 6 and 10. */

static u32 window_calls[65], text_calls[65];
static u8 *head;
static char page_text[24], rank_text[32];

static u8 *part(u8 *menu, u32 memory, u32 size) {
    u8 *heap = FN(0x021845f8, u8 *, u8 *, u32)(menu, memory);
    u8 *p = heap ? FN(0x02032554, u8 *, u8 *, u32)(heap + 4, size) : 0;
    if (p) for (u32 i = 0; i < size; i += 4) W(p, i) = 0;
    return p;
}
static void add(u8 *menu, u8 *p) {
    FN(0x021f67ac, void, u8 *, u8 *)(FN(0x021849c8, u8 *, u8 *)(menu), p);
}

/* Every picture, after the game wrote which tile goes where. It gives the whole window one set of colours, the normal
 * or the dimmed one. The tiles under L and R get their own, with the window's and the text's colours in it. */
static void colours(u8 *window, u8 *menu) {
    FN(0x021f8140, void, u8 *, u8 *)(window, menu);
    if (B(window, 0xc) & 8) return;
    u32 dimmed = B(window, 0xe2) == 1, bank = dimmed ? DIMMED : BANK;
    volatile u16 *from = (volatile u16 *)(0x05000000 + 32 * dimmed), *to = (volatile u16 *)(0x05000000 + 32 * bank);
    for (u32 i = 0; i < 16; i++) {
        u32 c = from[i];
        if (BUTTON_INKS >> i & 1) {
            c = BUTTON_COLOURS[i - 4];
            if (dimmed) c = (c & 31) * 3 / 4 | (c >> 5 & 31) * 3 / 4 << 5 | (c >> 10 & 31) * 3 / 4 << 10;
        }
        to[i] = c;
    }
    u16 *map = (u16 *)W(W(window, 0x24), 0x14);
    for (u32 row = 0; row < 64; row += 32)
        for (u32 i = 0; i < 2; i++) {
            u16 *l = map + row + 1 + L_AT / 8 + i, *r = map + row + 1 + R_AT / 8 + i;
            *l = (*l & 0xfff) | bank << 12, *r = (*r & 0xfff) | bank << 12;
        }
}
/* The game asks where the category's text is each time it draws the window, so L and R are drawn along with it. */
static void place(u32 *at, u8 *text) {
    PAINT(head, L_AT, 4, L_PICTURE);
    PAINT(head, R_AT, 4, R_PICTURE);
    FN(0x021f8b30, void, u32 *, u8 *)(at, text);
}

static u8 *window(u8 *menu) {
    head = WINDOW(menu, HEAD);
    if (!head) {
        head = part(menu, PAGE, 0x110);
        if (!head) return 0;
        for (u32 i = 0; i < 65; i++) window_calls[i] = ((u32 *)0x021fe604)[i], text_calls[i] = ((u32 *)0x021fe708)[i];
        window_calls[0] = (u32)colours, text_calls[8] = (u32)place;
        W(head, 0) = (u32)window_calls;
        /* No window behind it (255). The shop had 1 there, a picture, and the game read an address that doesn't exist. */
        if (!FN(0x021f7da0, u32, u8 *, u8 *, u32, u32, u32, u32, u32, u32, u32)(head, menu, HEAD, 3, 11, WIDE, 2, 12, 255))
            return head = 0;
        add(menu, head);
        FN(0x021f7eb8, void, u8 *, u8 *, u32, int, int, int, int, u32, u32, u32)(head, menu, MEMORY, 1, 0, WIDE, 2, 0, 1, 0);
        FN(0x02184ad8, void, u8 *)(menu);
    }
    B(head, 0xc) &= ~8;
    return head;
}
static void write(u8 *menu, u32 memory, u32 id, u32 in, u32 x, u32 y, u32 side, u32 ink, const char *string) {
    u8 *text = TEXT(menu, id);
    if (!text) {
        text = part(menu, memory, 0x50);
        if (!text) return;
        W(text, 0) = 0x021fe708;
        if (!FN(0x021f89f4, u32, u8 *, u8 *, u32, u32, u32, u32, u32, u32, u32, u32, u32)(text, menu, id, memory, in, 3, 998, x, y, 8, ink))
            return;
        add(menu, text);
        B(text, 0x45) = (B(text, 0x45) & ~0x7e) | side << 1;
    }
    W(text, 0x20) = (u32)string;
    if (string[0]) B(text, 0xc) &= ~8;
    else B(text, 0xc) |= 8;
}

static void draw(u8 *menu) {
    OPEN(menu);
    if (!window(menu)) return;
    const char (*word)[16] = words[LANGUAGE == 2];
    u8 *list = LIST(menu);
    u32 page = list ? H(list, 0x5c) : 0;
    if (page >= PAGES) page = 0;
    char *p = NUMBER(page_text, page + 1);
    *p++ = '/';
    *NUMBER(p, PAGES) = 0;
    p = rank_text;
    for (const char *s = word[0]; *s;) *p++ = *s++;
    for (const char *s = " <PLTT=13>"; *s;) *p++ = *s++;
    *NUMBER(p, RANK) = 0;
    write(menu, PAGE, 202, HEAD, 47, 3, CENTRE, WHITE, word[1 + CATEGORY]);
    u8 *category = TEXT(menu, 202);
    if (category) W(category, 0) = (u32)text_calls;
    write(menu, PAGE, 203, HEAD, 111, 3, CENTRE, WHITE, page_text);
    write(menu, PAGE, 204, HEAD, 94, 3, LEFT, WHITE, PAGES > 1 ? "<tri-L>" : "");
    write(menu, PAGE, 205, HEAD, 125, 3, LEFT, WHITE, PAGES > 1 ? "<tri-R>" : "");
    write(menu, PAGE, 206, GOLD, 6, 3, LEFT, WHITE, rank_text);
    FN(0x021f809c, void, u8 *, u8 *)(head, menu);
}

/* The game has written the amount and the total and draws the total's window next. With the discount the total and its
 * coin move left and the discount goes behind them. Both are new each time the window opens. */
static u8 *total(u8 *menu, u32 id) {
    u8 *number = NUMBER_AT(menu, TOTAL), *coin = TEXT(menu, COIN);
    if (DISCOUNT && number && coin) {
        H(number, 0x32) = TOTAL_X, H(coin, 0x3a) = COIN_X;
        write(menu, BOX, BRACKETS, id, BRACKETS_X, 11, RIGHT, YELLOW, "(-10%)");
    }
    return WINDOW(menu, id);
}

/* L and R change the category, also if there's only one page. X and Y do nothing. A list takes X for A if it has nothing
 * else to do, so X gets a number that the shop doesn't have. */
static int ready(u8 *menu, u8 *list) {
    int pages = LIST_READY(menu, list);
    if (list) H(list, 0x50) = 0, H(list, 0x52) = NOTHING, H(list, 0x58) = PREVIOUS, H(list, 0x5a) = NEXT;
    return pages;
}
/* With the sound that L and R make on the skill point page */
static u32 next(u8 *menu) {
    SOUND(0x5d);
    TURN(menu, 1);
    return 0;
}
static u32 previous(u8 *menu) {
    SOUND(0x5d);
    TURN(menu, 4);
    return 0;
}

__attribute__((section(".start"), used)) const u32 entries[6] = {
    (u32)window, (u32)draw, (u32)ready, (u32)next, (u32)previous, (u32)total
};
