/* Water Mod v120 - Complete 512-Item Cumulative Reputation-Level DQVC (VPC) Shop
 * + Live Category Tabs (Y = Next, X = Prev) + Partial-Page Safe Row Re-Enable.
 * ARM946E-S, freestanding overlay 4 extension at 0x02174C00.
 * Zero libgcc helpers, zero ARM9 RAM footprint, zero save-format changes.
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

#include "vpc_tables120.h"

#define TRIG ((const volatile u8 *)0x02108844)
#define GAME (*(u8 *volatile *)0x0200f3a0)

typedef struct {
    u32 ready, rep, visits, rank, stars, wins, quests, species, recipes, titles,
        clears, bosses, master, revo, lang, shop, chapter;
} RepReport120;

#define REP_R ((const volatile RepReport120 *)0x0278f000)
#define REP_MAGIC 0x38525057u

typedef struct {
    u16 item;
    u16 pad0;
    u32 packed; /* (price << 7) | (qty & 0x7f) */
    u32 reserved[8];
} StockSlot120; /* 40 bytes (0x28), exact native DQVC entry layout */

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
typedef u32 (*fn_set_cell_t)(void *list, u32 wid, u32 row, u32 col);
typedef void (*fn_update_cursor_t)(void *list, void *menu);

#define OV4_GET_LIST     ((fn_get_widget_t)0x02156ed0)
#define OV4_GET_TEXT     ((fn_get_widget_t)0x02156f04)
#define OV4_GET_NUM      ((fn_get_widget_t)0x02156f38)
#define OV4_GET_ICON     ((fn_get_widget_t)0x02156fa0)
#define OV4_CB7_GOLD     ((fn_cb_t)0x02158b78)
#define OV4_CB8_PANEL    ((fn_cb_t)0x02158bd4)
#define OV4_CB10_REFRESH ((fn_cb_t)0x02158fec)
#define OV11_GET_HEAP    ((fn_get_heap_t)0x021845f8)
#define OV11_GET_MGR     ((fn_get_mgr_t)0x021849c8)
#define ARM9_ALLOC       ((fn_alloc_t)0x02032554)
#define ARM9_GET_LANG    ((fn_lang_t)0x0200fb10)
#define OV23_TEXT_INIT   ((fn_text_init_t)0x021f89f4)
#define OV23_ADD_WID     ((fn_add_widget_t)0x021f67ac)
#define OV23_SET_CELL    ((fn_set_cell_t)0x021f9b30)
#define OV23_UPD_CURSOR  ((fn_update_cursor_t)0x021f98e0)

#define TEXT_WIDGET_VTABLE 0x021fe708u
#define HEADER_WID 202u
#define CB_NEXT_CAT 100u
#define CB_PREV_CAT 101u

/* Session state in overlay 4 .bss (zero-initialized cleanly at overlay load) */
static void *g_session_menu;
static u32 g_initialized;
static u32 g_rep_lvl;
static u32 g_discount;
static u32 g_q155_active;
static u32 g_cat;           /* 0=All, 1=Items, 2=Weapons, 3=Armour, 4=Acc */
static u32 g_filtered_cnt;
static u32 g_pages;
static u32 g_cbs[102];
static char g_header_str[96];
static u16 g_filtered[VPC120_TOTAL_ITEMS];
static StockSlot120 g_empty_slot;
static StockSlot120 g_stock[VPC120_TOTAL_ITEMS];

/* Forward declarations for extended callback table */
static u32 vpc120_cb_next_cat(void *menu);
static u32 vpc120_cb_prev_cat(void *menu);

static u32 div_u32(u32 n, u32 d0) {
    u32 q = 0u;
    u32 d = d0;
    u32 bit = 1u;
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
    u32 k = 0u;
    if (n == 0u) {
        *p++ = '0';
        return p;
    }
    while (n > 0u) {
        u32 q = div_u32(n, 10u);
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
        if (rep >= (u32)vpc120_goals[i]) {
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

static void unhide_widget(void *w) {
    if (w) {
        ((u8 *)w)[0xc] &= (u8)~8u;
    }
}

static void rebuild_filter(void) {
    u32 n = 0u;
    for (u32 i = 0u; i < VPC120_TOTAL_ITEMS; i++) {
        u32 tier = (u32)vpc120_goods[i].tier;
        u32 cat = (u32)(vpc120_goods[i].cat_qty >> 4);
        u32 unlocked = (tier <= g_rep_lvl) ||
                       (g_q155_active && vpc120_goods[i].item == VPC120_Q155_CAKE_ID);
        if (!unlocked) continue;
        if (g_cat != 0u && cat != g_cat) continue;
        g_filtered[n++] = (u16)i;
    }
    g_filtered_cnt = n;
    g_pages = n > 0u ? div_u32(n + 5u, 6u) : 1u;
}

static void install_extended_cbs(void *menu) {
    if (!menu) return;
    u32 *orig_cbs = *(u32 **)((u8 *)menu + 0x1b4);
    u32 orig_cnt = *(u32 *)((u8 *)menu + 0x1b8);
    if (orig_cbs && orig_cbs != g_cbs && orig_cnt >= 100u) {
        for (u32 i = 0u; i < 100u; i++) {
            g_cbs[i] = orig_cbs[i];
        }
        g_cbs[CB_NEXT_CAT] = (u32)vpc120_cb_next_cat;
        g_cbs[CB_PREV_CAT] = (u32)vpc120_cb_prev_cat;
        *(u32 **)((u8 *)menu + 0x1b4) = g_cbs;
        *(u32 *)((u8 *)menu + 0x1b8) = 102u;
    }
}

static void vpc120_ensure_init(void *menu) {
    if (g_initialized && g_session_menu == menu) {
        install_extended_cbs(menu);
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
    if (lvl > VPC120_MAX_TIER) lvl = VPC120_MAX_TIER;
    g_rep_lvl = lvl;
    g_discount = (rep >= VPC120_VIP_REP) ? 1u : 0u;
    /* Internal quest 165 is Quest #155: unlock Christmas Cake early when active */
    g_q155_active = (((TRIG[0x2ccu + (165u >> 1)] >> 4) & 3u) == 2u) ? 1u : 0u;
    g_cat = 0u;

    /* Empty sentinel slot (signed s16 -1 <= 0 triggers native row hide/disable) */
    {
        u32 *eraw = (u32 *)&g_empty_slot;
        for (u32 w = 0u; w < 10u; w++) eraw[w] = 0u;
        g_empty_slot.item = 0xffffu;
    }

    for (u32 i = 0u; i < VPC120_TOTAL_ITEMS; i++) {
        u32 *raw = (u32 *)&g_stock[i];
        for (u32 w = 0u; w < 10u; w++) raw[w] = 0u;
        u32 price = vpc120_goods[i].price;
        if (g_discount) {
            price = div_u32(price * 9u, 10u);
        }
        u32 qty = (u32)(vpc120_goods[i].cat_qty & 0x0fu);
        g_stock[i].item = vpc120_goods[i].item;
        g_stock[i].packed = (price << 7) | (qty & 0x7fu);
    }

    install_extended_cbs(menu);
    rebuild_filter();
}

static void format_header(u32 cur_page) {
    static const char *const cats_fr[5] = {"Tous", "Obj.", "Armes", "Armu.", "Acc."};
    static const char *const cats_en[5] = {"All", "Item", "Weap.", "Armr", "Acc."};
    u32 fr = is_french();
    u32 page1 = cur_page + 1u;
    if (page1 > g_pages) page1 = g_pages;
    u32 c = g_cat < VPC120_NUM_CATS ? g_cat : 0u;
    char *p = g_header_str;

    /* Compact bilingual banner inside widened Win 22 (x=6..168, y=3):
       Normal: "<PLTT=13>Nv.2<PLTT=15> Tous 1/16 <PLTT=13>L/R Y"
       1 page: "<PLTT=13>Nv.2<PLTT=15> Armes 1/1 <PLTT=13>(Y)"
       VIP:    "<PLTT=13>Nv.12<PLTT=15> Tous 86/86 <PLTT=13>-10% Y" */
    p = append_str(p, fr ? "<PLTT=13>Nv." : "<PLTT=13>Lv.");
    p = append_num(p, g_rep_lvl);
    p = append_str(p, "<PLTT=15> ");
    p = append_str(p, fr ? cats_fr[c] : cats_en[c]);
    *p++ = ' ';
    p = append_num(p, page1);
    *p++ = '/';
    p = append_num(p, g_pages);
    if (g_discount) {
        p = append_str(p, " <PLTT=13>-10% Y");
    } else if (g_pages > 1u) {
        p = append_str(p, " <PLTT=13>L/R Y");
    } else {
        p = append_str(p, " <PLTT=13>(Y)");
    }
    *p = '\0';
}

static void cycle_category(void *menu, u32 step) {
    vpc120_ensure_init(menu);
    for (u32 tries = 0u; tries < VPC120_NUM_CATS; tries++) {
        g_cat += step;
        while (g_cat >= VPC120_NUM_CATS) g_cat -= VPC120_NUM_CATS;
        rebuild_filter();
        if (g_filtered_cnt > 0u) break;
    }
    if (g_filtered_cnt == 0u) {
        g_cat = 0u;
        rebuild_filter();
    }
    void *list = OV4_GET_LIST(menu, 0x5bu);
    if (list) {
        *(s16 *)((u8 *)list + 0x5c) = 0;
        *(s16 *)((u8 *)list + 0x5e) = (s16)g_pages;
        *(u16 *)((u8 *)list + 0x28) = 0u;
        *(u32 *)((u8 *)list + 0x38) = 1u;
    }
    OV4_CB10_REFRESH(menu);
}

static u32 vpc120_cb_next_cat(void *menu) {
    cycle_category(menu, 1u);
    return 0u;
}

static u32 vpc120_cb_prev_cat(void *menu) {
    cycle_category(menu, VPC120_NUM_CATS - 1u);
    return 0u;
}

/* Hook 1: called before v60's init at ov4:0x02158278 */
void vpc120_on_init(void) {
    g_initialized = 0u;
    g_session_menu = 0;
}

/* Hook 2: replaces ov4:0x021570a4 (GetStockSlot) */
StockSlot120 *vpc120_get_stock_slot(void *menu, u32 row) {
    if (row >= 6u) {
        return 0;
    }
    vpc120_ensure_init(menu);
    void *list = OV4_GET_LIST(menu, 0x5bu);
    s32 page = 0;
    if (list) {
        page = *(s16 *)((u8 *)list + 0x5c);
    }
    if (page < 0 || page >= (s32)g_pages) {
        page = 0;
    }
    u32 fidx = (u32)page * 6u + row;
    if (fidx >= g_filtered_cnt) {
        return &g_empty_slot;
    }
    return &g_stock[g_filtered[fidx]];
}

/* Hook 3: called at ov4:0x02159020 inside cb[10] */
s32 vpc120_cb10_pre(void *menu, void *list) {
    vpc120_ensure_init(menu);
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

    /* Re-enable all 6 rows & unhide all row widgets before vanilla cb[10]
       populates rows 0..5 (vanilla cb[10] hides trailing empty rows on partial
       last pages, so we must restore them when flipping back to a full page!). */
    for (u32 r = 0u; r < 6u; r++) {
        unhide_widget(OV4_GET_TEXT(menu, 0x12cu + r));
        unhide_widget(OV4_GET_TEXT(menu, 0x132u + r));
        unhide_widget(OV4_GET_TEXT(menu, 0x138u + r));
        unhide_widget(OV4_GET_NUM(menu,  0x13eu + r));
        unhide_widget(OV4_GET_NUM(menu,  0x144u + r));
        unhide_widget(OV4_GET_ICON(menu, 0x14au + r));
        OV23_SET_CELL(list, 0x12cu + r, r, 0u);
    }

    /* Clamp cursor row onto valid rows of a partial last page */
    u32 base = (u32)cur * 6u;
    u32 valid_rows = (g_filtered_cnt > base) ? (g_filtered_cnt - base) : 1u;
    if (valid_rows > 6u) valid_rows = 6u;
    u16 cur_row = *(u16 *)((u8 *)list + 0x28);
    if (cur_row >= valid_rows) {
        *(u16 *)((u8 *)list + 0x28) = (u16)(valid_rows - 1u);
        *(u32 *)((u8 *)list + 0x38) = 1u;
    }

    /* Native ov23 bindings on list 0x5b:
       +0x48: LEFT/RIGHT page change -> cb[10]
       +0x50: Y button -> cb[100] (Next Category)
       +0x52: X button -> cb[101] (Prev Category)
       +0x58: L button -> cb[86]  (Prev Page)
       +0x5a: R button -> cb[85]  (Next Page) */
    *(u16 *)((u8 *)list + 0x48) = (u16)(total > 1 ? 10u : 0u);
    *(u16 *)((u8 *)list + 0x50) = (u16)CB_NEXT_CAT;
    *(u16 *)((u8 *)list + 0x52) = (u16)CB_PREV_CAT;
    *(u16 *)((u8 *)list + 0x58) = (u16)(total > 1 ? 86u : 0u);
    *(u16 *)((u8 *)list + 0x5a) = (u16)(total > 1 ? 85u : 0u);
    return total;
}

/* Hook 4: called at ov4:0x02159328 at the end of cb[10] */
void vpc120_cb10_post(void *menu) {
    /* Refresh cursor visual if clamped on a partial last page, then update
       top-screen card + bottom 6-party panel (cb[8]) and Gold/Header (cb[7]). */
    void *list = OV4_GET_LIST(menu, 0x5bu);
    if (list && *(u32 *)((u8 *)list + 0x38)) {
        OV23_UPD_CURSOR(list, menu);
    }
    OV4_CB8_PANEL(menu);
    OV4_CB7_GOLD(menu);
}

/* Hook 5: called at ov4:0x02158bb0 inside cb[7] right before Win 22 redraw */
void vpc120_cb7_hook(void *menu) {
    vpc120_ensure_init(menu);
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

extern u8 __bss_start[];
extern u8 __bss_end[];

typedef struct {
    u32 magic;
    void (*on_init)(void);
    StockSlot120 *(*get_stock_slot)(void *, u32);
    s32 (*cb10_pre)(void *, void *);
    void (*cb10_post)(void *);
    void (*cb7_hook)(void *);
    u32 (*cb_next_cat)(void *);
    u32 (*cb_prev_cat)(void *);
    StockSlot120 *stock_buf;
    char *header_buf;
    u32 *pages_ptr;
    u32 *cat_ptr;
    u32 *filtered_cnt_ptr;
    u32 *discount_ptr;
    u8 *bss_start;
    u8 *bss_end;
} Vpc120Api;

__attribute__((section(".start"), used))
const Vpc120Api vpc120_api = {
    0x30323156u, /* 'V120' */
    vpc120_on_init,
    vpc120_get_stock_slot,
    vpc120_cb10_pre,
    vpc120_cb10_post,
    vpc120_cb7_hook,
    vpc120_cb_next_cat,
    vpc120_cb_prev_cat,
    g_stock,
    g_header_str,
    &g_pages,
    &g_cat,
    &g_filtered_cnt,
    &g_discount,
    __bss_start,
    __bss_end,
};
