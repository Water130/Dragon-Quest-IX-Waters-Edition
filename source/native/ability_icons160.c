/* Build 160: draws the small icons beside the abilities in more colours than the text has. The pixels are in
 * ability_icons.py.
 *
 * All tiles of a window use one set of 16 colours, the text's. Three sets are free on these pages and in battle, and
 * the tiles with a part of an icon get one of those. The Reputation box has the last one, but writes its own colours.
 * The background, grey and white are at the same places there, for the letters in the same tiles. In the lists a tile
 * can have parts of two icons, or of an icon and a weapon or spell. So the colours are shared out again for every
 * icon that's drawn, and the tiles before it change with them. If there's no way to do that, Water's old picture is
 * drawn there.
 *
 * The game writes the window's tiles to the screen's all the time, with the text's set or its darker one. After that
 * these tiles get their own set back. That ends when something else has been drawn there. A pixel of every icon is
 * checked for that, in the memory where windows are drawn and on the screen. In the menu all windows are drawn in the
 * same memory, one after the other.
 *
 * A page that has been drawn is on the screen a few pictures later. The colours change at that moment too, so the page
 * before keeps its own until then.
 *
 * When you've chosen a row, the game draws its grey hand into the window, partly over the icon. Its greys are shared
 * out like the other colours. If there's no room for them, it gets the nearest ones that are in every set.
 */

typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

/* The game's windows and screens */
typedef struct {
    u32 a[5];
    u16 *map;
    u32 b;
    u8 engine;          /* The low half is 1 for the DS's second graphics engine, the high one is the layer */
} screen_t;
typedef struct {
    u32 a;
    screen_t *screen;
    u32 *pixels;
    u8 b[0xA0 - 0xC];
    u32 tiles, size;    /* Where its pixels go to in the screen's memory */
    u16 width, height;
    s16 x, y;
    u8 c[0xC2 - 0xB0];
    u16 set;            /* 0, or 1 for the darker one */
    u8 d[0xD4 - 0xC4];
    u16 *numbers;       /* Its tiles */
} window_t;
#define SHOW ((void (*)(screen_t *, u32))0x0204B0F8)
#define OPEN (*(const u32 *)0x023D9FFC)    /* 0 in battle */

/* From ability_icons.py. An ink is one of the text's colours if it has no colour here, the rest are the icons' own. */
typedef struct { u16 inks[32]; struct { u16 at; u8 rows; signed char top; } icons[12]; } art_t;
#define ART ((const art_t *)ART_AT)
#define OLD ((const u8 *)0x027AF400)       /* Water's pictures, 10 x 10, two pixels a byte */
enum { ICONS = 12, HAND = 99, SIDE = 11, SETS = 3, TEXT = SETS, TILES = 48, STEPS = 500 };
enum { FIXED = 1 << 0 | 1 << 1 | 1 << 3 | 1 << 15, PLACE = 32, NONE = 63 };

typedef struct {
    u32 column : 5, row : 5, set : 2;
    u32 dot : 6, ink : 6;                  /* Where one of the icon's pixels is, and its ink */
    u32 inks;
} tile_t;
static struct {
    window_t *window;
    screen_t *screen;
    u32 *pixels;
    u16 *numbers, *map;
    u32 width, dark, steps, count;
    u32 waiting;                           /* 1 while the page that's been drawn isn't on the screen */
    u32 inks[SETS];                        /* The colours in each set */
    u8 place[SETS][32];                    /* And where they are */
    tile_t tiles[TILES];
    const u8 *picture;                     /* The one that isn't a new icon */
    u32 size;
} my;
#define EACH(tile) for (tile_t *tile = my.tiles; tile < my.tiles + my.count; tile++)

static const u8 SET[SETS] = {3, 4, 13};
/* The places for them. In battle the game changes one colour in the first two sets, and three in the last. */
static const u16 FREE[2][SETS] = {{0x7BF4, 0x7BF4, 0x39F4}, {0x7FF4, 0x7FF4, 0x7FF4}};

/* This starts with four branches: in place of Water's painter, in place of the code that copies a window's tiles, before
 * a window goes to the screen (it's in r2), and for a quarter of the grey hand. */
__asm__(".type game_copy,%function\n .section .start,\"ax\"\n .arm\n b 1f\n b 2f\n b 3f\n b 4f\n"
        "1: push {r0-r3,ip,lr}\n ldr ip,[sp,#28]\n push {ip,lr}\n blx draw\n add sp,sp,#8\n cmp r0,#0\n"
        "pop {r0-r3,ip,lr}\n bxne lr\n push {r4-r11,lr}\n b old_painter\n"
        "4: push {r0-r3,ip,lr}\n blx hand\n cmp r0,#0\n pop {r0-r3,ip,lr}\n bxne lr\n b game_painter\n"
        "3: push {r0,r1,ip,lr}\n mov r0,r2\n blx ready\n pop {r0,r1,ip,lr}\n b game_flush\n"
        "2: ldr ip,=copy\n bx ip\n"
        "game_copy: stmdb sp!,{lr}\n b game_copy_rest\n .pool\n .thumb\n .text\n");
void game_copy(window_t *window);

static u32 bits(u32 v) {
    u32 n = 0;
    for (; v; v &= v - 1) n++;
    return n;
}

static u32 same_window(void) {
    window_t *window = my.window;
    return window && window->screen == my.screen && window->pixels == my.pixels && window->numbers == my.numbers
        && window->width == my.width && my.screen->map == my.map;
}

static u32 *lines(u32 *pixels, const tile_t *tile) { return pixels + 8 * (tile->row * my.width + tile->column); }

static u32 icons_in(u32 *pixels) {
    if (!same_window()) return 0;
    EACH(tile) {
        if (tile->ink == NONE) continue;
        if ((lines(pixels, tile)[tile->dot >> 3] >> 4 * (tile->dot & 7) & 15) != my.place[tile->set][tile->ink]) return 0;
    }
    return 1;
}

static u32 *shown(void) {
    u32 second = my.screen->engine & 15, all = 0x04000000 + (second << 12);
    u32 layer = *(volatile u16 *)(all + 8 + 2 * (my.screen->engine >> 4)), start = second ? 0 : *(volatile u32 *)all >> 24 & 7;
    return (u32 *)(0x06000000 + (second << 21) + (start << 16) + ((layer >> 2 & 15) << 14) + my.window->tiles);
}

/* Gives the tiles on the screen the icons' sets, or the text's again. */
static void mark(u32 ours) {
    EACH(tile) {
        u32 x = my.window->x + tile->column, y = my.window->y + tile->row;
        u32 number = my.numbers[tile->row * my.width + tile->column];
        u16 *cell = my.map + 32 * y + x;
        if (x < 32 && y < 32 && number && !((number ^ *cell) & 0xFFF))
            *cell = (number & 0xFFF) | (ours ? SET[tile->set] : my.window->set & 15) << 12;
    }
}

static void forget(void) {
    if (same_window()) mark(0);
    my.window = 0;
    my.count = 0;
}

static void write_colours(void) {
    my.waiting = 0;
    my.dark = my.window->set & 15;
    volatile u16 *all = (volatile u16 *)(0x05000000 + ((my.screen->engine & 15) << 10)), *text = all + 16 * my.dark;
    for (u32 set = 0; set < SETS; set++) {
        volatile u16 *to = all + 16 * SET[set];
        to[1] = text[1], to[3] = text[3], to[15] = text[15];
        for (u32 ink = 0; ink < 32; ink++) {
            if (!(my.inks[set] >> ink & 1)) continue;
            u32 own = ART->inks[ink];
            to[my.place[set][ink]] = !own ? text[ink] : my.dark ? own - (own >> 2 & 0x1CE7) : own;
        }
    }
}

/* Puts every tile's inks into one of the sets. The tile that fits into the fewest is next. */
static u32 share_out(u32 *sets) {
    const u16 *free = FREE[OPEN != 0];
    s32 lowest = 999;
    u32 next = 0, possible = 0;
    if (my.steps++ > STEPS) return 0;
    EACH(tile) {
        u32 fits = 0, done = 0;
        s32 order = -bits(tile->inks);
        for (u32 set = 0; set < SETS; set++) {
            u32 both = sets[set] | tile->inks;
            done |= both == sets[set];
            if (bits(both) <= bits(free[set])) fits |= 1 << set, order += 32;
        }
        if (!done && order < lowest) lowest = order, next = tile->inks, possible = fits;
    }
    if (lowest == 999) return 1;
    while (possible) {
        u32 best = 0, least = 99, now[SETS];
        for (u32 set = 0; set < SETS; set++) {
            u32 more = bits(next & ~sets[set]);
            now[set] = sets[set];
            if (possible >> set & 1 && more < least) least = more, best = set;
        }
        possible &= ~(1 << best);
        now[best] |= next;
        if (share_out(now)) {
            for (u32 set = 0; set < SETS; set++) sets[set] = now[set];
            return 1;
        }
    }
    return 0;
}

/* Shares the colours out, and changes the pixels that are there already. */
static u32 change(void) {
    const u16 *free = FREE[OPEN != 0];
    u32 sets[SETS] = {0, 0, 0};
    u8 place[SETS][32], now[16];
    my.steps = 0;
    if (!share_out(sets)) return 0;
    for (u32 set = 0; set < SETS; set++)
        for (u32 ink = 0, at = 0; ink < 32; ink++) {
            if (!(sets[set] >> ink & 1)) continue;
            while (!(free[set] >> at & 1)) at++;
            place[set][ink] = at++;
        }
    EACH(tile) {
        u32 set = 0, *line = lines(my.pixels, tile);
        while ((sets[set] | tile->inks) != sets[set]) set++;
        for (u32 i = 0; i < 16; i++) now[i] = i;
        for (u32 ink = 0; ink < 32; ink++) {
            if (!(tile->inks >> ink & 1)) continue;
            if (tile->set != TEXT) {
                if (my.inks[tile->set] >> ink & 1) now[my.place[tile->set][ink]] = place[set][ink];
            } else if (!ART->inks[ink]) now[ink] = place[set][ink];
        }
        for (u32 y = 0; y < 8; y++) {
            u32 dots = 0;
            for (u32 x = 0; x < 32; x += 4) dots |= now[line[y] >> x & 15] << x;
            line[y] = dots;
        }
        tile->set = set;
    }
    for (u32 set = 0; set < SETS; set++) {
        my.inks[set] = sets[set];
        for (u32 ink = 0; ink < 32; ink++) my.place[set][ink] = place[set][ink];
    }
    return 1;
}

static tile_t *find(u32 x, u32 y) {
    EACH(tile) if (tile->column == x >> 3 && tile->row == y >> 3) return tile;
    return 0;
}

/* The ink of a pixel, or PLACE and a place that all sets share. Water's pictures come after the new icons. */
static u32 dot(u32 number, u32 x, u32 y) {
    u32 ink;
    if (number < ICONS) {
        const u8 *data = (const u8 *)ART + ART->icons[number].at;
        if (y >= ART->icons[number].rows) return NONE;
        ink = data[data[0] + 6 * y + (x >> 1)] >> 4 * (x & 1) & 15;
        return ink ? data[ink] : NONE;
    }
    if (!x || x > my.size || y >= my.size) return NONE;
    x--;
    ink = my.picture[my.size / 2 * y + (x >> 1)] >> 4 * (x & 1) & 15;
    return !ink ? NONE : FIXED >> ink & 1 ? PLACE + ink : ink;
}

/* Makes room for a picture. */
static u32 add(u32 left, u32 top, u32 number) {
    u32 before[TILES], count = my.count;
    for (u32 i = 0; i < count; i++) before[i] = my.tiles[i].inks;
    for (u32 y = 0; y < SIDE; y++) for (u32 x = 0; x < SIDE; x++) {
        u32 ink = dot(number, x, y);
        if (ink == NONE) continue;
        tile_t *tile = find(left + x, top + y);
        if (!tile) {
            if (number == HAND) continue;
            if (my.count == TILES) goto no;
            tile = &my.tiles[my.count++];
            tile->column = (left + x) >> 3, tile->row = (top + y) >> 3;
            tile->set = TEXT, tile->ink = NONE, tile->inks = 0;
            u32 *line = lines(my.pixels, tile);
            for (u32 i = 0; i < 64; i++) tile->inks |= 1 << (line[i >> 3] >> 4 * (i & 7) & 15);
            tile->inks &= ~FIXED;
        }
        if (ink < PLACE) tile->inks |= 1 << ink;
    }
    if (change()) return 1;
no:
    my.count = count;
    for (u32 i = 0; i < count; i++) my.tiles[i].inks = before[i];
    return 0;
}

/* Returns 0 if the game's code should draw this one: a spell or a part of the hand that isn't in a tile of ours. */
__attribute__((used)) u32 draw(window_t *window, s32 x, s32 y, u32 number, u32 colour) {
    u32 flat = colour == 3 ? 3 : 0, icon = number < ICONS;
    if (number != HAND) my.picture = OLD + 50 * number, my.size = 10;
    if (!icon && (window != my.window || flat)) return 0;
    x--;    /* Both kinds have a free column on the left, but the Ranger's bow uses it. */
    if (icon) x--, y += ART->icons[number].top;    /* And the icons are one pixel further from the name. */
    if (x < 0 || y < 0 || x + SIDE > 8 * window->width || y + SIDE > 8 * window->height) return 0;
    if (window != my.window || !icons_in(my.pixels)) forget();
    if (!icon) {
        u32 ours = 0;
        for (u32 i = 0; i < 9; i += 4) ours |= (find(x + 1 + i, y) || find(x + 1 + i, y + 9));
        if (!ours) return 0;
    }
    my.window = window;
    my.screen = window->screen;
    my.pixels = window->pixels;
    my.numbers = window->numbers;
    my.width = window->width;
    my.map = my.screen->map;
    if (!flat && !add(x, y, number)) {
        if (icon) x++, y -= ART->icons[number].top, number += ICONS;
        if (!icon || !add(x, y, number)) flat = 15;
    }
    for (u32 down = 0; down < SIDE; down++) for (u32 across = 0; across < SIDE; across++) {
        u32 ink = dot(number, across, down), at = x + across, line = y + down, place = flat;
        if (ink == NONE) continue;
        if (!flat && ink >= PLACE) place = ink - PLACE;
        else if (!flat || number == HAND) {
            tile_t *tile = find(at, line);
            place = ink;
            if (tile && flat) place = ink < 4 ? 1 : ink < 8 ? 3 : 15, tile->ink = NONE;
            else if (tile) place = my.place[tile->set][ink], tile->ink = ink, tile->dot = (line & 7) << 3 | (at & 7);
        }
        u32 *to = my.pixels + 8 * ((line >> 3) * my.width + (at >> 3)) + (line & 7), shift = 4 * (at & 7);
        *to = (*to & ~(15 << shift)) | place << shift;
    }
    my.waiting = 1;
    return 1;
}

__attribute__((used)) u32 hand(window_t *window, const u8 *data, s32 x, s32 y) {
    if (window != my.window) return 0;
    my.picture = data, my.size = 8;
    return draw(window, x, y, HAND, 0);
}

/* Writes a window's tiles to the screen's. */
__attribute__((used)) void copy(window_t *window) {
    game_copy(window);
    if (window != my.window) return;
    u32 there = icons_in(shown());
    if (!there && !icons_in(my.pixels)) {
        my.window = 0;
        my.count = 0;
    } else if (there || !my.waiting) {
        if (my.waiting || my.dark != (window->set & 15)) write_colours();
        mark(1);
    }
}

/* A window has been drawn, and is on the screen after this. If it has no icon now, its tiles get the text's set. */
__attribute__((used)) void ready(window_t *window) {
    if (window != my.window) return;
    screen_t *screen = my.screen;
    if (icons_in(my.pixels)) write_colours(), mark(1);
    else forget();
    SHOW(screen, 0);
}
