/* DQIX Water's Edition v118 — Reputation Golden-Yellow Pixel EXP Gauge & 12 Distinct Level Badges.
 *
 * Compiled freestanding ARM9 (`arm-freestanding-eabi`, -Os -marm) into verified-free
 * resident ARM9 sec[8] (`0x027CB800..0x027CCA00`).
 *
 * Uses ONLY window 0x16's native Bank 0 palette inks (zero palette writes, zero OAM slots,
 * zero extra VRAM allocations). Automatically clears whenever cursor leaves Profile Settings.
 */
#include <stdint.h>
#include "rep_badges118.h"

typedef uint8_t  u8;
typedef uint16_t u16;
typedef uint32_t u32;

typedef struct {
    u32 ready, rep, visits, rank, stars, wins, quests, species, recipes,
        titles, clears, bosses, master, revo, lang, shop, chapter;
    u8  levels[13], skills[27];
    char help[200];
} Report;

#define R            ((Report*)0x0278F000u)
#define QMARK_MAGIC  (*(volatile u32*)0x0278FFFCu)
#define REP_MAGIC    0x38525057u
#define QM_MAGIC_VAL 0x514D3650u

#define FN_SET_WIN_TEXT ((u32(*)(u8*, u32, const char*, u32, u32))0x0205D5E0u)
#define FN_GET_WIN      ((u8*(*)(u8*, u32))0x0205D82Cu)
#define FN_GET_UPLOAD   ((void*(*)(u32, u32))0x0204A5F4u)
#define FN_DC_FLUSH     ((void(*)(const void*, u32))0x020C8300u)

static const u16 rep_goals_118[11] = {
    105, 195, 285, 375, 450, 500, 750, 1000, 1500, 2000, 3000
};

static int in_ram(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027FE000u && !(a & 3u);
}

static char *put_str(char *dst, const char *s) {
    while (*s) *dst++ = *s++;
    return dst;
}

static char *put_num(char *dst, u32 n) {
    char tmp[12];
    u32 k = 0;
    do {
        u32 q = 0;
        while (n >= 1000u) { n -= 1000u; q += 100u; }
        while (n >= 100u)  { n -= 100u;  q += 10u; }
        while (n >= 10u)   { n -= 10u;   q += 1u; }
        tmp[k++] = (char)('0' + n);
        n = q;
    } while (n);
    while (k--) *dst++ = tmp[k];
    return dst;
}

/* Compute reputation level (1..12), tier floor `lo`, and tier ceiling `hi` (0 at Lv.12 MAX). */
static u32 rep_tier_info(u32 s, u32 *lo_out, u32 *hi_out) {
    u32 lo = 0u, hi = 0u, lv = 1u;
    for (u32 i = 0; i < 11u; ++i) {
        if (s < rep_goals_118[i]) {
            hi = rep_goals_118[i];
            break;
        }
        lo = rep_goals_118[i];
        lv = i + 2u;
    }
    *lo_out = lo;
    *hi_out = hi;
    return lv;
}

static void format_rep_help(void) {
    int fr = (R->lang == 2u);
    u32 lo = 0u, hi = 0u;
    u32 s = R->rep;
    rep_tier_info(s, &lo, &hi);

    char *t = put_str(R->help, fr ? "<PLTT=13>R<'e>putation" : "<PLTT=13>Reputation");
    if (hi) {
        t = put_num(put_str(t, "\\n<PLTT=15>"), s);
        t = put_num(put_str(t, "/"), hi);
    } else {
        t = put_num(put_str(t, "\\n<PLTT=13>"), s);
        t = put_str(t, " pts");
    }
    /* Blank Line 2 reserves exact 12px vertical slot for the golden-yellow pixel EXP gauge. */
    t = put_str(t, "\\n ");
    t = put_num(put_str(t, fr ? "\\n<PLTT=15>Auberge " : "\\n<PLTT=15>Inn rank "), R->rank);
    t = put_num(put_str(t, fr ? "/6\\nVisites " : "/6\\nVisits "), R->visits);
    t = put_num(put_str(t, fr ? "\\nInvit<'e>s " : "\\nVIPs "), R->stars);
    *put_str(t, "/23") = '\0';
}

/* Direct 4bpp 8x8 tiled pixel write into window bitmap (exact same addressing as bars110.c). */
static __attribute__((noinline)) void set_px(u8 *base, u32 pitch, u32 x, u32 y, u32 ink) {
    u8 *p = base + 32u * ((x >> 3) + pitch * (y >> 3)) + 4u * (y & 7u) + ((x & 7u) >> 1);
    u32 sh = (x & 1u) << 2;
    *p = (u8)((*p & ~(0xFu << sh)) | ((ink & 0xFu) << sh));
}

/* 5px-tall crisp pixel font for badge level labels: 0..9, N(10), L(11), v(12), .(13), M(14), A(15), X(16).
 * Each entry packs width (top 4 bits) + 5 rows of up to 5 bits (row 0 at bits 24..20, ..., row 4 at bits 4..0). */
static const u32 mini_font_118[17] = {
    /* 0 (4px) */ (4u<<28) | (0x6u<<20) | (0x9u<<15) | (0x9u<<10) | (0x9u<<5) | 0x6u,
    /* 1 (4px) */ (4u<<28) | (0x4u<<20) | (0xCu<<15) | (0x4u<<10) | (0x4u<<5) | 0xEu,
    /* 2 (4px) */ (4u<<28) | (0xEu<<20) | (0x1u<<15) | (0x6u<<10) | (0x8u<<5) | 0xFu,
    /* 3 (4px) */ (4u<<28) | (0xEu<<20) | (0x1u<<15) | (0x6u<<10) | (0x1u<<5) | 0xEu,
    /* 4 (4px) */ (4u<<28) | (0x9u<<20) | (0x9u<<15) | (0xFu<<10) | (0x1u<<5) | 0x1u,
    /* 5 (4px) */ (4u<<28) | (0xFu<<20) | (0x8u<<15) | (0xEu<<10) | (0x1u<<5) | 0xEu,
    /* 6 (4px) */ (4u<<28) | (0x7u<<20) | (0x8u<<15) | (0xEu<<10) | (0x9u<<5) | 0x6u,
    /* 7 (4px) */ (4u<<28) | (0xFu<<20) | (0x1u<<15) | (0x2u<<10) | (0x4u<<5) | 0x4u,
    /* 8 (4px) */ (4u<<28) | (0x6u<<20) | (0x9u<<15) | (0x6u<<10) | (0x9u<<5) | 0x6u,
    /* 9 (4px) */ (4u<<28) | (0x6u<<20) | (0x9u<<15) | (0x7u<<10) | (0x1u<<5) | 0xEu,
    /* N (4px) */ (4u<<28) | (0x9u<<20) | (0xDu<<15) | (0xBu<<10) | (0x9u<<5) | 0x9u,
    /* L (4px) */ (4u<<28) | (0x8u<<20) | (0x8u<<15) | (0x8u<<10) | (0x8u<<5) | 0xFu,
    /* v (3px) */ (3u<<28) | (0x0u<<20) | (0x5u<<15) | (0x5u<<10) | (0x5u<<5) | 0x2u,
    /* . (1px) */ (1u<<28) | (0x0u<<20) | (0x0u<<15) | (0x0u<<10) | (0x0u<<5) | 0x1u,
    /* M (5px) */ (5u<<28) | (0x11u<<20)| (0x1Bu<<15)| (0x15u<<10)| (0x11u<<5)| 0x11u,
    /* A (4px) */ (4u<<28) | (0x6u<<20) | (0x9u<<15) | (0xFu<<10) | (0x9u<<5) | 0x9u,
    /* X (4px) */ (4u<<28) | (0x9u<<20) | (0x9u<<15) | (0x6u<<10) | (0x9u<<5) | 0x9u,
};

static u32 draw_mini_glyph(u8 *base, u32 pitch, u32 x, u32 y, u32 code, u32 ink) {
    u32 packed = mini_font_118[code];
    u32 w = packed >> 28;
    for (u32 r = 0; r < 5u; ++r) {
        u32 bits = (packed >> (20u - 5u * r)) & 0x1Fu;
        for (u32 c = 0; c < w; ++c) {
            if (bits & (1u << (w - 1u - c))) {
                set_px(base, pitch, x + c, y + r, ink);
            }
        }
    }
    return w;
}

static void paint_reputation_graphics(u8 *base, u32 pitch) {
    u32 lo = 0u, hi = 0u;
    u32 s = R->rep;
    u32 lv = rep_tier_info(s, &lo, &hi);
    int is_max = (hi == 0u);
    int fr = (R->lang == 2u);

    /* 1) Golden-Yellow Beveled EXP Gauge (80x7 px at x=7..86, y=30..36; 76 interior fill px) */
    u32 fill = 76u;
    if (!is_max) {
        u32 span = hi - lo;
        u32 delta = (s > lo) ? (s - lo) : 0u;
        u32 num = delta * 76u;
        fill = 0u;
        while (span > 0u && fill < 76u && (fill + 1u) * span <= num) ++fill;
        if (delta > 0u && fill == 0u) fill = 1u;
        if (s < hi && fill >= 76u) fill = 75u;
    }

    const u32 gx = 7u, gy = 30u;
    for (u32 dy = 0; dy < 7u; ++dy) {
        u32 mod12 = 0u;
        for (u32 dx = 0; dx < 80u; ++dx) {
            if ((dx == 0u || dx == 79u) && (dy == 0u || dy == 6u)) continue;
            u32 ink;
            if (dy == 0u) {
                ink = 0x8u; /* bright silver top bevel */
            } else if (dy == 6u) {
                ink = 0x3u; /* steel bottom bevel */
            } else if (dx == 0u || dx == 79u) {
                ink = (dy <= 3u) ? 0x6u : 0x3u;
            } else if (dx == 1u || dx == 78u) {
                ink = 0xEu; /* inner dark inset */
            } else {
                u32 fx = dx - 2u; /* 0..75 */
                if (fx < fill) {
                    if (dy == 1u) {
                        ink = (fx + 1u == fill || (is_max && mod12 == 3u)) ? 0xFu : 0xDu;
                    } else if (dy == 2u) {
                        ink = (!is_max && fx + 1u == fill) ? 0xFu : 0xDu;
                    } else if (dy == 3u || dy == 4u) {
                        ink = 0xDu; /* vivid golden-yellow body (#f8c000) */
                    } else {
                        ink = 0xBu; /* warm amber bottom shade (#f87030) */
                    }
                } else {
                    ink = (dy == 1u || dy == 5u) ? 0xEu : 0x2u; /* recessed dark track */
                }
                if (++mod12 == 12u) mod12 = 0u;
            }
            set_px(base, pitch, gx + dx, gy + dy, ink);
        }
    }

    /* 2) 16x16 Handcrafted Multi-Color Pixel-Art Tier Badge at top-right (x=70..85, y=5..20) */
    const u8 *badge = rep_badges_118[(lv >= 1u && lv <= 12u) ? (lv - 1u) : 0u];
    const u32 bx = 70u, by = 5u;
    for (u32 y = 0; y < 16u; ++y) {
        for (u32 x = 0; x < 16u; ++x) {
            u8 b = badge[y * 8u + (x >> 1)];
            u32 ink = (x & 1u) ? (u32)(b >> 4) : (u32)(b & 0xFu);
            if (ink != 0u) set_px(base, pitch, bx + x, by + y, ink);
        }
    }

    /* 3) Crisp 5px-tall Level Tag centered directly below badge (y=22..26, center x=78) */
    u8 codes[6];
    u32 cnt = 0u;
    u32 label_ink = 0xFu;
    if (is_max) {
        codes[0] = 14u; /* M */
        codes[1] = 15u; /* A */
        codes[2] = 16u; /* X */
        cnt = 3u;
        label_ink = 0xDu; /* golden MAX! */
    } else {
        codes[cnt++] = fr ? 10u : 11u; /* N or L */
        codes[cnt++] = 12u;            /* v */
        codes[cnt++] = 13u;            /* . */
        if (lv >= 10u) {
            codes[cnt++] = 1u;
            codes[cnt++] = (u8)(lv - 10u);
        } else {
            codes[cnt++] = (u8)lv;
        }
    }
    u32 total_w = 0u;
    for (u32 i = 0; i < cnt; ++i) {
        total_w += (mini_font_118[codes[i]] >> 28);
        if (i + 1u < cnt) total_w += 1u;
    }
    u32 cx = 78u - (total_w >> 1);
    for (u32 i = 0; i < cnt; ++i) {
        u32 ink = (!is_max && i >= 3u) ? 0xDu : label_ink; /* highlight level digit in gold! */
        cx += draw_mini_glyph(base, pitch, cx, 22u, codes[i], ink) + 1u;
    }
}

static int is_reputation_string(const char *s) {
    /* Matches both FR "<PLTT=13>R<'e>putation" and EN "<PLTT=13>Reputation". */
    static const char pfx[10] = "<PLTT=13>R";
    if (!s) return 0;
    for (u32 i = 0; i < 10u; ++i) {
        if (s[i] != pfx[i]) return 0;
    }
    return 1;
}

static int has_old_ascii_bar(const char *s) {
    for (u32 i = 0; i < 120u && s[i]; ++i) {
        if (s[i] == '[' && (s[i + 1] == '=' || s[i + 1] == '-')) return 1;
    }
    return 0;
}

/* Entry 0: Called from ov02:0x02182c18 (replaces v58 help(menu) before 0x0215b9a4). */
__attribute__((section(".text.rep_prepare_v118"), used, noinline))
void rep_prepare_v118(u8 *menu) {
    if (QMARK_MAGIC != QM_MAGIC_VAL || R->ready != REP_MAGIC || !in_ram(menu)) return;
    format_rep_help();
    u32 *entries = *(u32**)(menu + 0x24);
    u32 count = *(u16*)(menu + 0x20) & 4095u;
    if (!in_ram(entries) || !count || count > 480u) return;
    for (u32 i = 0; i < count; ++i) {
        if (entries[2u * i] == 4024u) {
            entries[2u * i + 1u] = (u32)R->help;
            break;
        }
    }
}

/* Entry 1: Hooked at ov02:0x0215bad0 (wraps bl 0x0205d5e0).
 * Paints golden EXP gauge + 16x16 tier badge directly onto window 0x16's bitmap & uploads to VRAM. */
__attribute__((section(".text.rep_post_render_v118"), used, noinline))
u32 rep_post_render_v118(u8 *win_mgr, u32 win_id, const char *str_buf, u32 arg3, u32 arg4) {
    int is_rep = (win_id == 0x16u && QMARK_MAGIC == QM_MAGIC_VAL &&
                  R->ready == REP_MAGIC && is_reputation_string(str_buf));
    if (is_rep && has_old_ascii_bar(str_buf)) {
        format_rep_help();
        str_buf = R->help;
    }
    u32 ret = FN_SET_WIN_TEXT(win_mgr, win_id, str_buf, arg3, arg4);
    if (!is_rep) return ret;

    u8 *win = FN_GET_WIN(win_mgr, 0x16u);
    if (!win) return ret;
    u8 *pbuf = *(u8**)(win + 8u);
    u32 pitch = *(u16*)(win + 0xA8u);
    u32 ht = *(u16*)(win + 0xAAu);
    u32 vram_off = *(u32*)(win + 0xA0u);
    u32 byte_sz = *(u32*)(win + 0xA4u);
    if (!pbuf || pitch < 12u || pitch > 32u || ht < 10u || byte_sz != pitch * ht * 32u) {
        return ret;
    }

    paint_reputation_graphics(pbuf, pitch);

    u8 *p4 = *(u8**)(win + 4u);
    if (p4) {
        u8 flags = p4[0x1Cu];
        void (*upload)(const void*, u32, u32) =
            (void(*)(const void*, u32, u32))FN_GET_UPLOAD(flags & 0xFu, (flags >> 4) & 0xFu);
        if (upload) {
            FN_DC_FLUSH(pbuf, byte_sz);
            upload(pbuf, vram_off, byte_sz);
        }
    }
    return ret;
}
