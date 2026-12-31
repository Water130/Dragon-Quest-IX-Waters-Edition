/* Build 149: the effect icons on the battle cards. The pictures are in battle_icons.py.
 *
 * The icons used to be whole tiles, so they could only be on a grid of 8 pixels. Now they're drawn
 * into tiles that battles leave free, and can be anywhere.
 *
 * - A small card has room for six, four on the left of the game's text and two on the right. If
 *   there are more, the last one is a plus.
 * - The big card shows everything, from the top right corner. What went up, what went down and the
 *   special effects each start a row of their own if there's room for that.
 *
 * In Build 150 the small cards take turns, see battle_icons150.c.
 *
 * This replaces the old icons' code in water/btl*.bin. Those files are loaded wherever the heap has
 * room, so nothing here may depend on its own address.
 */

typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

#define TILES     ((volatile u32 *)0x06208000)
#define MAP       ((volatile u16 *)0x0620B800)
#ifdef BUILD150
#define FRAMES    (*(volatile u32 *)0x027FFC3C)      /* 60 every second, however fast the game runs */
#define TIME      (*(const u8 *)(0x027CFFC0 + 9))    /* The choices in Modifiers, see modifiers147.c */
#define TOGETHER  (*(const u8 *)(0x027CFFC0 + 10) == 1)
#endif
#define CARDS     ((const u8 *)0x023D7000)
#define CARD_SIZE 0x448
#define TEXTS     (*(const u8 *const *)0x02105244)    /* The game's text sprites */
#define GET_GAME  ((u8 *(*)(void))0x0200F398)
#define GET_ACTOR (*(u8 *(**)(u8 *, u32))(0x027CD000 + 4 * 8))    /* Build 142's, like on the SELECT page */

enum {
    FIRST_TILE = 256, SMALL_TILES = 20, BIG_TILES = 40, BLANK = 422, BADGE = 446, ICON_COLOURS = 2 << 12, BADGE_COLOURS = 5 << 12,
    BOX_LEFT = 121, MIDDLE = 180, BIG_LEFT = 210, BESIDE = 216, STEP = 10, ROW = 4, NEXT_TO_BADGE = 2,
};

/* The pictures, in the order of battle_icons.py */
enum { UP = 0, TENSION = 17, MORE = 19, DOWN = 34, EERIE = 51, SPECIAL = 52, FOURCE = 67, ABILITIES = 20 };
enum { STATS = 10, TWICE = 7, SPECIALS = 15 };

/* From battle_icons.py, right before this code in the file */
typedef struct {
    s32 state, order, pictures;    /* How far they are from here */
    u8 members, rows, badge, height, box, box_height;
    u8 stats[STATS];               /* Their places in the status, in the order they're shown */
    u8 special[SPECIALS];          /* Bits in the status, from 32 for the second word */
} table_t;

typedef struct { u32 count; u8 icons[32]; } list_t;
typedef struct { const u8 *status; s32 top, text; u32 split, big; } member_t;
typedef struct { u8 icon, x, y, card; } icon_t;
typedef struct {
    u32 count;
    icon_t icons[32 + 6 * 6];
#ifdef BUILD150
    u32 now;           /* The turns since power on */
    u32 kind, page;    /* For Together, which of the three lists is next, and which four of it */
#endif
} shown_t;
enum { ALL = 3 };           /* As the kind: no turns, everything at once */

/* Thumb code is a third smaller. Only the start is ARM, for the jump from the file. */
#ifdef __arm__
#pragma clang attribute push(__attribute__((target("thumb"))), apply_to = function)
#endif

static u32 word(const u8 *at) { return *(const u32 *)at; }

static void add(list_t *list, u32 icon) { list->icons[list->count++] = (u8)icon; }

/* What went up, what went down and the special effects */
static void find(const table_t *t, const u8 *status, list_t *lists) {
    list_t *up = lists, *down = lists + 1, *special = lists + 2;
    u32 icon = 0;
    up->count = down->count = special->count = 0;
    for (u32 i = 0; i < STATS; i++) {
        s32 stage = (s32)(word(status + 0x58) << (29 - 3 * t->stats[i])) >> 29;
        u32 twice = i < TWICE && (stage > 1 || stage < -1);    /* The others only go up, all the way at once */
        if (stage > 0) add(up, UP + icon + twice);
        if (stage < 0) add(down, DOWN + icon + twice);
        icon += i < TWICE ? 2 : 1;
    }
    if (word(status + 0x18) & 1 << 4) add(down, EERIE);
    if (status[0x24]) add(special, TENSION + (status[0x24] > 3));
    icon = *(const u16 *)(status + 0x22) >> 9 & 7;
    if (word(status + 0x18) & 1 << 7 && icon - 1 < 5) add(special, FOURCE + icon - 1);
    for (u32 i = 0; i < SPECIALS; i++) {
        u32 bit = t->special[i];
        if (word(status + (bit & 32 ? 0x18 : 0x14)) >> (bit & 31) & 1) add(special, SPECIAL + i);
    }
#ifdef BUILD161    /* The turns left, see last() in abilities.c */
    for (u32 i = 0; i < 3; i++)
        if (word(status + 0x18) >> (20 + 2 * i) & 3) add(special, ABILITIES + i);
#endif
}

#ifdef BUILD150
static u32 remainder(u32 value, u32 by) {
    while (value >= by << 8) value -= by << 8;
    while (value >= by) value -= by;
    return value;
}
#endif

static u32 pages(const list_t *list, u32 places) {
    u32 count = 0;
    while (count * places < list->count) count++;
    return count;
}

static void show(shown_t *shown, const list_t *list, u32 page, u32 places, u32 columns, s32 step, s32 x, s32 y,
                 s32 down, u32 card) {
    u32 row = 0, column = 0;
    for (u32 i = 0; i < places && page * places + i < list->count; i++) {
        icon_t *icon = &shown->icons[shown->count++];
        icon->icon = list->icons[page * places + i];
        icon->x = (u8)(x + (s32)column * step);
        icon->y = (u8)(y + (s32)row * down);
        icon->card = (u8)card;
        if (++column == columns) column = 0, row++;
    }
}

static void join(const list_t *lists, list_t *all) {
    all->count = 0;
    for (u32 i = 0; i < 3; i++)
        for (u32 k = 0; k < lists[i].count; k++) add(all, lists[i].icons[k]);
}

/* How many columns there's room for between the edge of the box and the text */
static u32 columns_for(s32 text) {
    s32 room = text - BOX_LEFT;
    return room > 19 ? 2 : room > 9;
}

#ifdef BUILD150
/* The card's own turns, only through what it has. Returns which of the lists is next. */
static u32 own_turn(const list_t *lists, u32 now, u32 places, u32 *page) {
    u32 turns = 0, kind = 0;
    for (u32 i = 0; i < 3; i++) turns += pages(&lists[i], places);
    *page = remainder(now, turns);
    while (*page >= pages(&lists[kind], places)) *page -= pages(&lists[kind++], places);
    return kind;
}
#endif

/* Two by two. With up to four members, a line splits the box when the text has two lines. */
static void small_card(const table_t *t, shown_t *shown, const list_t *lists, const member_t *member, u32 card) {
    s32 room = member->text - BOX_LEFT, step = room > 20 ? STEP : STEP - 1, spare, y = member->top + t->box;
    s32 down = member->split ? 13 : STEP, right = 2 * MIDDLE - member->text + 2;
    u32 columns = columns_for(member->text), rows = 1, count = columns * 2 + 2;
    list_t all;
    if (!columns) return;
    join(lists, &all);
#ifdef BUILD150
    u32 kind = shown->kind, page = shown->page;
    if (kind != ALL && !TOGETHER)    /* If everything fits, it stays */
        kind = all.count > columns * 2 ? own_turn(lists, shown->now, columns * 2, &page) : ALL;
    if (kind != ALL) {    /* Two rows if any of its turns has them, so the icons don't move up and down */
        for (u32 i = 0; i < 3; i++)
            if (lists[i].count > columns) rows = 2;
    } else
#endif
    rows += all.count > columns;
    spare = room - (columns > 1 ? step + 8 : 8) - 2;
    spare = spare > 3 ? 3 : spare < 1 ? 1 : spare;
    y += member->split ? 3 : (t->box_height - (rows > 1 ? STEP + 8 : 8)) >> 1;
#ifdef BUILD150
    if (kind != ALL) {
        const list_t *list = &lists[kind];
        if (list->count)
            show(shown, list, remainder(page, pages(list, columns * 2)), columns * 2, columns, step,
                 BOX_LEFT + spare, y, down, card);
        return;
    }
#endif
    if (all.count > count) all.icons[count - 1] = MORE, all.count = count;
    show(shown, &all, 0, columns * 2, columns, step, BOX_LEFT + spare, y, down, card);
    show(shown, &all, columns, 2, 1, step, right < BESIDE ? BESIDE : right, y, down, card);
}

static void big_card(const table_t *t, shown_t *shown, const list_t *lists, u32 card, s32 top) {
    u32 rows = 0, places = t->rows * ROW + NEXT_TO_BADGE, before = shown->count, count, last, page = 0;
    s32 y = top + 6;
    list_t all;
    for (u32 i = 0; i < 3; i++) rows += pages(&lists[i], ROW);
    if (rows <= t->rows) {
        for (u32 i = 0; i < 3; i++)
            for (u32 row = 0; row < pages(&lists[i], ROW); row++, y += STEP) {
                u32 left = lists[i].count - row * ROW, empty = left < ROW ? ROW - left : 0;
                show(shown, &lists[i], row, ROW, ROW, STEP, BIG_LEFT + (s32)empty * STEP, y, STEP, card);
            }
        return;
    }
    join(lists, &all);
#ifdef BUILD150    /* More than fit take turns here too */
    if (shown->kind != ALL) page = remainder(shown->now, pages(&all, places));
    else
#endif
    if (all.count > places) all.icons[places - 1] = MORE;
    show(shown, &all, page, places, ROW, STEP, BIG_LEFT, y, STEP, card);
    count = shown->count - before;
    last = count & (ROW - 1);
    if (last && count <= t->rows * ROW)    /* The last row starts from the right as well */
        for (u32 i = shown->count - last; i < shown->count; i++) shown->icons[i].x += (u8)((ROW - last) * STEP);
}

static void draw(const u32 *picture, const icon_t *icon, u16 *map, u32 *tiles, u32 first, u32 *used) {
    u32 shift = (icon->x & 7u) * 4, y = icon->y;
    for (u32 i = 0; i < 8 && y < 192; i++, y++) {
        u16 *cell = map + (y >> 3) * 32 + (icon->x >> 3);
        u32 part = picture[i] << shift;
        for (u32 side = 0; side < 2; side++, cell++) {
            if (*cell == BLANK) {
                if (*used == BIG_TILES) return;
                *cell = (u16)(ICON_COLOURS | (first + *used));
                for (u32 k = 0; k < 8; k++) tiles[*used * 8 + k] = 0;
                ++*used;
            }
            tiles[((*cell & 1023u) - first) * 8 + (y & 7)] |= part;
            if (!shift) break;
            part = picture[i] >> (32 - shift);
        }
    }
}

/* Every card has its own tiles, so nothing changes on the others when one is drawn again. */
static void draw_all(const table_t *t, const u32 *pictures, const shown_t *shown, u32 big, s32 badge) {
    u16 map[32 * 24];
    u32 tiles[BIG_TILES * 8], i = 0;
    for (u32 k = 0; k < 32 * 24; k++) map[k] = BLANK;
    for (u32 card = 0; card < t->members; card++) {
        u32 first = FIRST_TILE + SMALL_TILES * (card == big ? 6 : card), used = 0;
        for (; i < shown->count && shown->icons[i].card == card; i++)
            draw(pictures + 8 * shown->icons[i].icon, &shown->icons[i], map, tiles, first, &used);
        for (u32 k = 0; k < used * 8; k++) TILES[first * 8 + k] = tiles[k];
    }
    if (badge >= 0) {    /* SL, two whole tiles */
        map[badge * 32 + 29] = BADGE_COLOURS | BADGE;
        map[badge * 32 + 30] = BADGE_COLOURS | (BADGE + 1);
    }
    for (u32 k = 0; k < 32 * 24; k++) MAP[k] = map[k];
}

/* Where the card is and how much room its text leaves. The text is sprites with 32 x 16 pixels. */
static void look(const table_t *t, member_t *member, const u8 *card, const u8 *actor) {
    const u8 *texts = TEXTS;
    s32 high = 255, low = 0;
    member->top = (s32)word(card + 0x48);
    member->status = actor && (u32)member->top < 192 ? (const u8 *)word(actor + 0x138) : 0;
    member->big = card[0x24] & 4;
    member->text = MIDDLE;
    if (texts && word(texts)) {
        const u16 *sprite = (const u16 *)word(texts);
        for (u32 count = *(const u16 *)(texts + 0x510) & 127; count--; sprite += 4) {
            s32 x = sprite[1] & 511, y = sprite[0] & 255;
            if (sprite[0] >> 14 != 1 || sprite[1] >> 14 != 2 || x < BOX_LEFT || (u32)(y - member->top) >= t->height)
                continue;
            if (x < member->text) member->text = x;
            if (y < high) high = y;
            if (y > low) low = y;
        }
    }
    member->split = t->members < 5 && low > high + 4;
}

#ifdef BUILD150
/* With Together all the cards show the same list, so this looks at everyone's effects first. */
static void whose_turn(const table_t *t, const u8 *order, u8 *game, shown_t *shown) {
    u32 seconds = TIME ^ 2, frames = FRAMES, turns[3] = {0, 0, 0}, turn, time;    /* 0 seconds is without turns */
    member_t member;
    list_t lists[3];
    shown->kind = ALL;
    if (!seconds) return;
    time = 60 * (seconds > 3 ? 2 : seconds);
    while (frames >= time << 12) frames -= time << 12;
    shown->now = 0;
    for (u32 bit = time << 11; bit >= time; bit >>= 1)
        if ((shown->now <<= 1, frames >= bit)) frames -= bit, shown->now++;
    shown->kind = 0;
    if (!TOGETHER) return;

    for (u32 i = 0; i < t->members; i++) {
        const u8 *card = CARDS + CARD_SIZE * order[i];
        look(t, &member, card, GET_ACTOR(game, word(card + 0x4C)));
        u32 columns = columns_for(member.text);
        if (!member.status || member.big || !columns) continue;
        find(t, member.status, lists);
        for (u32 k = 0; k < 3; k++) {
            u32 count = pages(&lists[k], columns * 2);
            if (count > turns[k]) turns[k] = count;
        }
    }
    turn = turns[0] + turns[1] + turns[2];
    if (turn) turn = remainder(shown->now, turn);
    for (shown->kind = 0; shown->kind < 2 && turn >= turns[shown->kind];) turn -= turns[shown->kind++];
    shown->page = turn;
}
#endif

#ifdef __arm__
#pragma clang attribute pop
#endif

static void battle_icons(u8 *ctrl, const table_t *t) {
    const u8 *here = (const u8 *)t, *order = here + t->order;
    u32 *drawn = (u32 *)(here + t->state) + 3, hash = 1, big = 6;
    s32 badge = -1;
    u8 *game = GET_GAME();
    member_t member;
    list_t lists[3];
    shown_t shown;
    (void)ctrl;

    shown.count = 0;
#ifdef BUILD150
    whose_turn(t, order, game, &shown);
#endif
    for (u32 i = 0; i < t->members; i++) {
        const u8 *card = CARDS + CARD_SIZE * order[i];
        look(t, &member, card, GET_ACTOR(game, word(card + 0x4C)));
        if (!member.status) continue;
        find(t, member.status, lists);
        if (member.big) {
            big_card(t, &shown, lists, i, member.top);
            big = i;
            badge = ((member.top + (t->members > 4 ? 9 : 8)) >> 3) + t->badge;
            if (badge > 23) badge = -1;
        } else small_card(t, &shown, lists, &member, i);
    }
    for (u32 i = 0; i < shown.count; i++) hash = hash * 31 + *(const u32 *)&shown.icons[i];
    hash = hash * 31 + (u32)badge;
    if (*drawn == hash) return;
    *drawn = hash;
    draw_all(t, (const u32 *)(here + t->pictures), &shown, big, badge);
}

extern u8 __bss_start[], __bss_end[];
__attribute__((used, section(".start"))) const struct {
    u32 magic;
    void (*draw)(u8 *, const table_t *);
    const void *bss, *bss_end;
} battle_icons149_api = {0x39343149, battle_icons, __bss_start, __bss_end};
