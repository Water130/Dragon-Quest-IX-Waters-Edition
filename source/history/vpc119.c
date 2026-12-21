/* Water Mod v119 - Cumulative Reputation-Level DQVC (VPC) Shop + Native Header
 * ARM946E-S, freestanding overlay 4 extension at 0x02174C00.
 * Zero libgcc division helpers, zero save-format changes.
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

#include "vpc_tables119.h"

#define TRIG ((const volatile u8 *)0x02108844)
#define GAME (*(u8 *volatile *)0x0200f3a0)

typedef struct {
    u32 ready, rep, visits, rank, stars, wins, quests, species, recipes, titles,
        clears, bosses, master, revo, lang, shop, chapter;
} RepReport119;

#define REP_R ((const volatile RepReport119 *)0x0278f000)
#define REP_MAGIC 0x38525057u

typedef struct {
    u16 item;
    u16 pad0;
    u32 packed; /* (price << 7) | (qty & 0x7f) */
    u32 reserved[8];
} StockSlot119; /* 40 bytes (0x28), exact native DQVC entry layout */

/* Native DQ9 overlay / ARM9 routines */
typedef void *(*fn_get_widget_t)(void *menu, u32 wid);
typedef void *(*fn_get_heap_t)(void *menu, u32 heap_id);
typedef void *(*fn_alloc_t)(void *exp_heap, u32 size);
typedef void *(*fn_get_mgr_t)(void *menu);
typedef u32 (*fn_cb_t)(void *menu);
typedef u32 (*fn_lang_t)(void *gs);
typedef u32 (*fn_text_init_t)(void *w, void *menu, u32 wid, u32 heap_id,
                              u32 win_id, u32 str_tbl, u32 str_id, u32 x,
                              u32 y, u32 font, u32 color);
typedef void (*fn_add_widget_t)(void *mgr, void *w);

#define OV4_GET_LIST   ((fn_get_widget_t)0x02156ed0)
#define OV4_GET_TEXT   ((fn_get_widget_t)0x02156f04)
#define OV4_CB7_GOLD   ((fn_cb_t)0x02158b78)
#define OV4_CB8_PANEL  ((fn_cb_t)0x02158bd4)
#define OV4_CB9_DESC   ((fn_cb_t)0x02158dcc)
#define OV11_GET_HEAP  ((fn_get_heap_t)0x021845f8)
#define OV11_GET_MGR   ((fn_get_mgr_t)0x021849c8)
#define ARM9_ALLOC     ((fn_alloc_t)0x02032554)
#define ARM9_GET_LANG  ((fn_lang_t)0x0200fb10)
#define OV23_TEXT_INIT ((fn_text_init_t)0x021f89f4)
#define OV23_ADD_WID   ((fn_add_widget_t)0x021f67ac)

#define TEXT_WIDGET_VTABLE 0x021fe708u
#define HEADER_WID 202u

/* Session state in overlay 4 data/bss */
static void *g_session_menu;
static u32 g_initialized;
static u32 g_pages;
static u32 g_discount;
static u32 g_rep_lvl;
static char g_header_str[96];
static StockSlot119 g_stock[VPC119_MAX_ITEMS];

static u32 div10_u32(u32 n) {
    u32 q = 0;
    u32 d = 10;
    u32 bit = 1;
    while (d <= n && (d & 0x80000000u) == 0u) {
        d <<= 1;
        bit <<= 1;
    }
    while (bit) {
        if (n >= d) {
            n -= d;
            q |= bit;
        }
        d >>= 1;
        bit >>= 1;
    }
    return q;
}

static char *append_str(char *p, const char *s) {
    while (*s) *p++ = *s++;
    return p;
}

static char *append_num(char *p, u32 n) {
    char buf[12];
    u32 k = 0;
    if (n == 0u) {
        *p++ = '0';
        return p;
    }
    while (n > 0u) {
        u32 q = div10_u32(n);
        buf[k++] = (char)('0' + (n - q * 10u));
        n = q;
    }
    while (k > 0u) {
        *p++ = buf[--k];
    }
    return p;
}

static u32 compute_rep_level(u32 rep) {
    u32 lvl = 1u;
    for (u32 i = 0u; i < 11u; i++) {
        if (rep >= (u32)vpc119_goals[i]) {
            lvl++;
        } else {
            break;
        }
    }
    return lvl;
}

static u32 is_french(void) {
    if (REP_R->ready == REP_MAGIC && REP_R->lang != 0u) {
        return REP_R->lang == 2u ? 1u : 0u;
    }
    u8 *gs = GAME;
    if ((u32)gs >= 0x02000000u && (u32)gs < 0x02400000u) {
        return ARM9_GET_LANG(gs) == 2u ? 1u : 0u;
    }
    return 0u;
}

static void vpc119_ensure_init(void *menu) {
    if (g_initialized && g_session_menu == menu) {
        return;
    }
    g_session_menu = menu;
    g_initialized = 1u;

    u32 rep = 0u;
    if (REP_R->ready == REP_MAGIC) {
        rep = REP_R->rep;
    }
    u32 lvl = compute_rep_level(rep);
    if (lvl < 1u) lvl = 1u;
    if (lvl > VPC119_MAX_PAGES) lvl = VPC119_MAX_PAGES;
    g_rep_lvl = lvl;
    g_pages = lvl;
    g_discount = (rep >= VPC119_VIP_REP) ? 1u : 0u;

    u32 count = g_pages * 6u;
    for (u32 i = 0u; i < VPC119_MAX_ITEMS; i++) {
        u32 *raw = (u32 *)&g_stock[i];
        for (u32 w = 0u; w < 10u; w++) raw[w] = 0u;
        if (i < count) {
            u32 price = vpc119_goods[i].price;
            if (g_discount) {
                price = div10_u32(price * 9u);
            }
            g_stock[i].item = vpc119_goods[i].item;
            g_stock[i].packed = (price << 7) | (vpc119_goods[i].qty & 0x7fu);
        } else {
            g_stock[i].item = 0xffffu;
            g_stock[i].packed = 0u;
        }
    }

    /* Internal quest 165 is Quest #155: guarantee Christmas Cake on Page 1
       slot 5 whenever Q155 is actively accepted (status == 2). */
    if (((TRIG[0x2ccu + (165u >> 1)] >> 4) & 3u) == 2u) {
        u32 cake_price = VPC119_Q155_CAKE_PRICE;
        if (g_discount) {
            cake_price = div10_u32(cake_price * 9u);
        }
        g_stock[5].item = (u16)VPC119_Q155_CAKE_ID;
        g_stock[5].packed = (cake_price << 7) | 1u;
    }
}

static void format_header(u32 cur_page) {
    u32 fr = is_french();
    u32 page1 = cur_page + 1u;
    if (page1 > g_pages) page1 = g_pages;
    char *p = g_header_str;

    /* Compact bilingual banner inside widened Win 22 (x=6..168, y=3):
       Lv.1:      "<PLTT=13>Nv.1<PLTT=15>  Page 1/1"
       Lv.2..10:  "<PLTT=13>Nv.2<PLTT=15>  Page 1/2  <PLTT=13>(L/R)"
       Lv.11..12: "<PLTT=13>Nv.12<PLTT=15> 1/12 <PLTT=13>-10% (L/R)" */
    p = append_str(p, fr ? "<PLTT=13>Nv." : "<PLTT=13>Lv.");
    p = append_num(p, g_rep_lvl);
    if (g_discount) {
        p = append_str(p, "<PLTT=15> ");
        p = append_num(p, page1);
        *p++ = '/';
        p = append_num(p, g_pages);
        p = append_str(p, " <PLTT=13>-10% (L/R)");
    } else {
        p = append_str(p, "<PLTT=15>  Page ");
        p = append_num(p, page1);
        *p++ = '/';
        p = append_num(p, g_pages);
        if (g_pages > 1u) {
            p = append_str(p, "  <PLTT=13>(L/R)");
        }
    }
    *p = '\0';
}

/* Hook 1: called before v60's init at ov4:0x02158278 */
void vpc119_on_init(void) {
    g_initialized = 0u;
    g_session_menu = 0;
}

/* Hook 2: replaces ov4:0x021570a4 (GetStockSlot) */
StockSlot119 *vpc119_get_stock_slot(void *menu, u32 row) {
    if (row >= 6u) {
        return 0;
    }
    vpc119_ensure_init(menu);
    void *list = OV4_GET_LIST(menu, 0x5bu);
    s32 page = 0;
    if (list) {
        page = *(s16 *)((u8 *)list + 0x5c);
    }
    if (page < 0 || page >= (s32)g_pages) {
        page = 0;
    }
    return &g_stock[(u32)page * 6u + row];
}

/* Hook 3: called at ov4:0x02159020 inside cb[10] */
s32 vpc119_cb10_pre(void *menu, void *list) {
    vpc119_ensure_init(menu);
    if (!list) {
        return 1;
    }
    s32 total = (s32)g_pages;
    s32 cur = *(s16 *)((u8 *)list + 0x5c);
    if (cur < 0 || cur >= total) {
        cur = 0;
    }
    *(s16 *)((u8 *)list + 0x5c) = (s16)cur;
    *(s16 *)((u8 *)list + 0x5e) = (s16)total;
    /* Native ov23 multi-page bindings:
       +0x48: page-change callback (LEFT/RIGHT) -> cb[10]
       +0x58: L shoulder button -> cb[86] (Prev Page)
       +0x5a: R shoulder button -> cb[85] (Next Page) */
    *(u16 *)((u8 *)list + 0x48) = (u16)(total > 1 ? 10u : 0u);
    *(u16 *)((u8 *)list + 0x58) = (u16)(total > 1 ? 86u : 0u);
    *(u16 *)((u8 *)list + 0x5a) = (u16)(total > 1 ? 85u : 0u);
    return total;
}

/* Hook 4: called at ov4:0x02159328 at the end of cb[10] */
void vpc119_cb10_post(void *menu) {
    /* cb[8] updates BOTH the top-screen item card/description AND bottom 6-party panel! */
    OV4_CB8_PANEL(menu);
    OV4_CB7_GOLD(menu);
}

/* Hook 5: called at ov4:0x02158bb0 inside cb[7] right before Win 22 redraw */
void vpc119_cb7_hook(void *menu) {
    vpc119_ensure_init(menu);
    void *list = OV4_GET_LIST(menu, 0x5bu);
    s32 cur = 0;
    if (list) {
        cur = *(s16 *)((u8 *)list + 0x5c);
        if (cur < 0 || cur >= (s32)g_pages) cur = 0;
    }
    format_header((u32)cur);

    void *w = OV4_GET_TEXT(menu, HEADER_WID);
    if (!w) {
        void *heap = OV11_GET_HEAP(menu, 3u);
        if (!heap) return;
        w = ARM9_ALLOC((u8 *)heap + 4, 0x50u);
        if (!w) return;
        u32 *wp = (u32 *)w;
        for (u32 i = 0u; i < 20u; i++) wp[i] = 0u;
        wp[0] = TEXT_WIDGET_VTABLE;
        if (!OV23_TEXT_INIT(w, menu, HEADER_WID, 3u, 22u, 3u, 998u, 6u, 3u, 8u, 15u)) {
            return;
        }
        void *mgr = OV11_GET_MGR(menu);
        if (!mgr) return;
        OV23_ADD_WID(mgr, w);
    }
    *(const char **)((u8 *)w + 0x20) = g_header_str;
    ((u8 *)w)[0xc] &= (u8)~8u;
}

/* Fixed entry table at 0x02174C00 (.start) for clean build_v119.py wiring */
extern u8 __bss_start[];
extern u8 __bss_end[];

typedef struct {
    u32 magic;
    void (*on_init)(void);
    StockSlot119 *(*get_stock_slot)(void *, u32);
    s32 (*cb10_pre)(void *, void *);
    void (*cb10_post)(void *);
    void (*cb7_hook)(void *);
    StockSlot119 *stock_buf;
    char *header_buf;
    u32 *pages_ptr;
    u32 *discount_ptr;
    u8 *bss_start;
    u8 *bss_end;
} Vpc119Api;

__attribute__((section(".start"), used))
const Vpc119Api vpc119_api = {
    0x39313156u, /* 'V119' */
    vpc119_on_init,
    vpc119_get_stock_slot,
    vpc119_cb10_pre,
    vpc119_cb10_post,
    vpc119_cb7_hook,
    g_stock,
    g_header_str,
    &g_pages,
    &g_discount,
    __bss_start,
    __bss_end,
};
