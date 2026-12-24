/* Water Mod v136 — Alchemy (ov006):
 *   1. Window 9 (Recipe List rows 41..56):
 *      - No green stars (`★`) and NO equipped `É`/`E` icon on recipe list rows (already shown in
 *        Window 13 top banner).
 *      - Equipment recipes (`cat <= 7`) show green `<PLTT=5><blksquare>` whenever held in Stock
 *        (Bag + 6-party Pockets), matching the green Stock color in the top banner.
 *   2. Window 13 (Bottom-Screen Top Banner):
 *      - Exact baseline alignment synced from `lbl 86` (`Alchimanach` / `Alchenomicon`), full-height
 *        `<'E>` (FR `É`) / `E` (EN), right-aligned to x = 160 before `[SELECT] Trier/Sort`.
 *      - `lbl 87` (fixed x = 64): golden `<PLTT=13>` `Inédit` (FR) / `Unique` (EN) ONLY for
 *        strictly Alchemy-Exclusive items (244/470 recipes).
 *      - `lbl 88`: **blue (`<PLTT=7>`) `É:N`/`E:N`** when equipped > 0, **green (`<PLTT=5>`)
 *        `Stock:M`** when stock > 0 (grey `<PLTT=3>` when 0).
 *   3. Craft from Equipped Equipment (By-Recipe mode, all 6 active party members, non-cursed only):
 *      - Bilingual Yes/No confirmation prompt, clean unequip, automatic compatible re-equip,
 *        otherwise drops cleanly into the Bag (carried over identically from v134).
 */
#include "alchemy136_excl.h"

typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

typedef u8 *(*fn_get_gs_t)(void);
typedef u8 *(*fn_get_inv_t)(void *gs);
typedef u32 (*fn_get_lang_t)(void *gs);
typedef u8 *(*fn_get_actor_t)(void *gs, u32 phys_id);
typedef u8 *(*fn_get_char_t)(void *actor);
typedef u32 (*fn_str_width_t)(const char *str, u32 font_idx);
typedef u32 (*fn_font_map_t)(u32 font_nibble);
typedef void (*fn_set_eq_save_t)(void *actor, s32 save_idx, s32 item_id);
typedef const u8 *(*fn_get_recipe_t)(void *recipe_db, s32 recipe_id);
typedef u32 (*fn_eqbag_cnt_t)(void *eq_bag, s32 item_id, s32 cat);
typedef u32 (*fn_eqbag_dec1_t)(void *eq_bag, s32 item_id, s32 cat);
typedef u8 *(*fn_find_lbl_t)(void *lbl_mgr, u32 lbl_id);
typedef void (*fn_bm_lbl_t)(void *bm_mgr, u32 lbl_id);
typedef void (*fn_bm_redraw_t)(void *bm_mgr, u32 win_id);
typedef void *(*fn_eq_find_t)(void *char_data, s32 item_id);
typedef void (*fn_equip_rec_t)(void *char_data, const void *item_rec, s32 slot_override);
typedef void (*fn_unequip_cat_t)(void *char_data, s32 cat);
typedef u32 (*fn_pkt_remove_t)(void *char_data, s32 item_id);
typedef u32 (*fn_pkt_count_t)(void *char_data, s32 item_id);
typedef void (*fn_recalc_stats_t)(void *char_data, void *unused);
typedef u32 (*fn_bag_count_t)(void *inv_mgr, s32 item_id);
typedef u32 (*fn_inv_remove_t)(void *inv_mgr, s32 item_id);
typedef u32 (*fn_can_equip_t)(s32 phys_id, const void *item_rec);
typedef const char *(*fn_msg_lookup_t)(void *msg_mgr, s32 msg_id);
typedef void (*fn_item_name_fmt_t)(const char *raw, char *dst, u32 a2, u32 a3, u32 a4, u32 a5);
typedef const void *(*fn_item_name_raw_t)(void *name_mgr, s32 item_id);

typedef void (*fn_top_update_t)(void *top_ctrl, const void *recipe_rec, const void *alch_entry, void *ingr_counts);
typedef void (*fn_start_bubble_t)(void *pot_ctrl);
typedef void (*fn_craft_exec_t)(void *res_rec, const void *recipe_rec, u32 qty);
typedef void (*fn_snap_add_t)(void *snap, u32 bucket, s32 item_id, u32 qty);
typedef void (*fn_yesno_open_t)(void *menu);
typedef s32 (*fn_yesno_poll_t)(void *menu);
typedef void (*fn_restore_qty_t)(void *menu);

#define ARM9_GET_GS         ((fn_get_gs_t)0x0200f398)
#define ARM9_GET_LANG       ((fn_get_lang_t)0x0200fb10)
#define ARM9_GET_ACTOR      ((fn_get_actor_t)0x0200ff2c)
#define ARM9_GET_INV        ((fn_get_inv_t)0x02010838)
#define ARM9_STR_WIDTH      ((fn_str_width_t)0x020420f8)
#define ARM9_FONT_MAP       ((fn_font_map_t)0x020421a0)
#define ARM9_SET_EQ_SAVE    ((fn_set_eq_save_t)0x02052d8c)
#define ARM9_GET_CHAR       ((fn_get_char_t)0x02053c7c)
#define ARM9_GET_RECIPE     ((fn_get_recipe_t)0x02071d70)
#define ARM9_EQBAG_CNT      ((fn_eqbag_cnt_t)0x0207c7b0)
#define ARM9_EQBAG_DEC1     ((fn_eqbag_dec1_t)0x0207c8a4)
#define ARM9_FIND_LBL       ((fn_find_lbl_t)0x0207f6bc)
#define ARM9_BM_HIDE        ((fn_bm_lbl_t)0x02080b3c)
#define ARM9_BM_SHOW        ((fn_bm_lbl_t)0x02080b50)
#define ARM9_BM_REDRAW      ((fn_bm_redraw_t)0x020813fc)
#define ARM9_EQ_FIND        ((fn_eq_find_t)0x02083564)
#define ARM9_EQUIP_REC      ((fn_equip_rec_t)0x0208359c)
#define ARM9_UNEQUIP_CAT    ((fn_unequip_cat_t)0x02083748)
#define ARM9_PKT_REMOVE     ((fn_pkt_remove_t)0x020838d4)
#define ARM9_PKT_COUNT      ((fn_pkt_count_t)0x020839a4)
#define ARM9_RECALC_STATS   ((fn_recalc_stats_t)0x02083e38)
#define ARM9_BAG_COUNT      ((fn_bag_count_t)0x02086c04)
#define ARM9_INV_REMOVE     ((fn_inv_remove_t)0x02086d98)
#define ARM9_CAN_EQUIP      ((fn_can_equip_t)0x020dd4d4)
#define ARM9_MSG_LOOKUP     ((fn_msg_lookup_t)0x020e0444)
#define ARM9_ITEM_NAME_FMT  ((fn_item_name_fmt_t)0x020e4874)
#define ARM9_ITEM_NAME_RAW  ((fn_item_name_raw_t)0x020e52a4)

#define OV6_TOP_UPDATE      ((fn_top_update_t)0x021555b0)
#define OV6_START_BUBBLE    ((fn_start_bubble_t)0x02157184)
#define OV6_CRAFT_EXEC      ((fn_craft_exec_t)0x0215759c)
#define OV6_SNAP_ADD        ((fn_snap_add_t)0x02158fd8)
#define OV6_YESNO_OPEN      ((fn_yesno_open_t)0x02159db0)
#define OV6_YESNO_POLL      ((fn_yesno_poll_t)0x02159e50)
#define OV6_RESTORE_QTY     ((fn_restore_qty_t)0x0215a5dc)

#define SIDE_PTR            ((const volatile u8 *)0x023dbf00)

#define HDR_EXCL_X          64
#define HDR_CNT_RIGHT_X     160
#define HDR_CNT_MIN_X       96
#define CUSTOM_WARN_MSG_ID  0x0100
#define MAX_UNEMP           18

static const u8 g_cat_to_slot[8] = {8, 9, 0, 1, 7, 5, 6, 10};
static const u8 g_cat_to_save[8] = {7, 8, 0, 1, 6, 4, 5, 9};

static u32 g_saved_hdr;
static s16 g_orig87_x;
static s16 g_orig87_y;
static s16 g_orig87_yoff;
static u8 g_orig87_type;
static u8 g_orig87_style;
static u8 g_orig87_align;
static u8 g_orig87_flags;
static s16 g_orig88_x;
static s16 g_orig88_y;
static s16 g_orig88_yoff;
static u8 g_orig88_type;
static u8 g_orig88_style;
static u8 g_orig88_align;
static u8 g_orig88_flags;
static u32 g_last_sig;
static char g_excl_buf[40];
static char g_cnt_buf[96];

static u8 g_in_by_recipe_craft;
static s16 g_pending_msg_id;
static u8 g_unemp_cnt;
static u8 g_unemp_pid[MAX_UNEMP];
static u8 g_unemp_cat[MAX_UNEMP];
static char g_eq_warn_msg[256];

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
}

static int valid_cstr_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u;
}

static u32 is_alch_excl(s16 rid) {
    if (rid < 0 || rid >= 480) return 0u;
    return (g_alch_excl[(u32)rid >> 3] >> ((u32)rid & 7u)) & 1u;
}

static u32 div10_u32(u32 n) {
    u32 q = 0u, d = 10u, bit = 1u;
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

static char *put_str(char *dst, char *end, const char *s) {
    while (*s && dst < end) {
        *dst++ = *s++;
    }
    return dst;
}

static char *put_u32(char *dst, char *end, u32 n) {
    char tmp[12];
    u32 k = 0u;
    if (n == 0u) {
        if (dst < end) *dst++ = '0';
        return dst;
    }
    while (n > 0u && k < 10u) {
        u32 q = div10_u32(n);
        tmp[k++] = (char)('0' + (n - q * 10u));
        n = q;
    }
    while (k > 0u && dst < end) {
        *dst++ = tmp[--k];
    }
    return dst;
}

static u32 get_party_ids(u8 *inv_mgr, u8 out_ids[6]) {
    const volatile u8 *side = SIDE_PTR;
    u32 n = 0u;
    if (side[7] == 1u && side[6] >= 1u && side[6] <= 6u) {
        n = side[6];
        for (u32 i = 0u; i < n; i++) {
            out_ids[i] = side[i];
        }
        return n;
    }
    if (valid_ptr(inv_mgr)) {
        n = inv_mgr[0xf7c];
        if (n > 4u) n = 4u;
        for (u32 i = 0u; i < n; i++) {
            out_ids[i] = inv_mgr[0xf78u + i];
        }
    }
    return n;
}

static u32 is_french(void) {
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs)) {
        return ARM9_GET_LANG(gs) == 2u ? 1u : 0u;
    }
    return 0u;
}

static u32 count_uncursed_equipped_6p(s32 item_id) {
    if (item_id <= 0) return 0u;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return 0u;
    u8 *inv_mgr = ARM9_GET_INV(gs);
    u8 ids[6];
    u32 n = get_party_ids(inv_mgr, ids);
    u32 eq = 0u;
    for (u32 i = 0u; i < n; i++) {
        u32 pid = ids[i];
        if (pid > 3u && pid != 233u && pid != 234u) continue;
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = ARM9_GET_CHAR(actor);
        if (!valid_ptr(cdata)) continue;
        for (u32 cat = 0u; cat < 8u; cat++) {
            const u8 *slot_p = cdata + 0x194u + ((u32)g_cat_to_slot[cat] << 5);
            u32 flags = *(const u32 *)(slot_p + 8);
            if ((flags & 0x0fu) > 7u) continue;
            if ((flags & (1u << 18)) != 0u) continue;
            if (*(const s16 *)(slot_p + 0x18) == (s16)item_id) {
                eq++;
            }
        }
    }
    return eq;
}

static u32 snap_qty_of(u8 *h, s32 item_id, s16 *out_idx, s8 *out_bkt) {
    if (out_idx) *out_idx = -1;
    if (out_bkt) *out_bkt = -1;
    if (!valid_ptr(h) || item_id <= 0) return 0u;
    s16 *const *bkt_ids = *(s16 *const **)(h + 4);
    u8 *const *bkt_qtys = *(u8 *const **)(h + 8);
    const u16 *bkt_cnts = *(const u16 **)(h + 0x0c);
    if (!valid_ptr(bkt_ids) || !valid_ptr(bkt_qtys) || !valid_ptr(bkt_cnts)) return 0u;

    u32 total = 0u;
    for (s32 b = 0; b < 9; b++) {
        u32 cnt = bkt_cnts[b];
        if (cnt == 0u) continue;
        const s16 *ids = bkt_ids[b];
        const u8 *qtys = bkt_qtys[b];
        if (!valid_ptr(ids) || !valid_ptr(qtys)) continue;
        for (u32 j = 0u; j < cnt; j++) {
            if ((s32)ids[j] == item_id) {
                total += qtys[j];
                if (out_idx) *out_idx = (s16)j;
                if (out_bkt) *out_bkt = (s8)b;
                break;
            }
        }
    }
    return total;
}

static void count_item_status(s16 item_id, u32 *out_eq, u32 *out_stock) {
    u32 eq = 0u, stock = 0u;
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs) && item_id > 0) {
        u8 *inv_mgr = ARM9_GET_INV(gs);
        if (valid_ptr(inv_mgr)) {
            stock = ARM9_BAG_COUNT(inv_mgr, (s32)item_id);
            u8 ids[6];
            u32 n = get_party_ids(inv_mgr, ids);
            for (u32 i = 0u; i < n; i++) {
                u32 pid = ids[i];
                if (pid > 3u && pid != 233u && pid != 234u) continue;
                u8 *actor = ARM9_GET_ACTOR(gs, pid);
                if (!valid_ptr(actor)) continue;
                u8 *cdata = ARM9_GET_CHAR(actor);
                if (!valid_ptr(cdata)) continue;
                if (ARM9_EQ_FIND(cdata, (s32)item_id) != (void *)0) {
                    eq++;
                }
                stock += ARM9_PKT_COUNT(cdata, (s32)item_id);
            }
        }
    }
    *out_eq = eq;
    *out_stock = stock;
}

static void save_hdr_once(u8 *bm_mgr) {
    if (g_saved_hdr || !valid_ptr(bm_mgr)) return;
    u8 *l87 = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
    u8 *l88 = ARM9_FIND_LBL(bm_mgr + 4, 0x58u);
    if (!valid_ptr(l87) || !valid_ptr(l88)) return;
    g_orig87_x = *(const s16 *)(l87 + 6);
    g_orig87_y = *(const s16 *)(l87 + 8);
    g_orig87_yoff = *(const s16 *)(l87 + 0x28);
    g_orig87_type = l87[0x12];
    g_orig87_style = l87[0x13];
    g_orig87_align = l87[0x14];
    g_orig87_flags = l87[0x2a];
    g_orig88_x = *(const s16 *)(l88 + 6);
    g_orig88_y = *(const s16 *)(l88 + 8);
    g_orig88_yoff = *(const s16 *)(l88 + 0x28);
    g_orig88_type = l88[0x12];
    g_orig88_style = l88[0x13];
    g_orig88_align = l88[0x14];
    g_orig88_flags = l88[0x2a];
    g_saved_hdr = 1u;
}

/* Hook 1 (ov006@0x0215F92C): decorate known equipment recipe row (NO stars, NO É/E; green ■ for Stock!) */
char *alch136_decorate_row(u8 *menu, const u8 *recipe_rec, u32 row_idx) {
    if (!valid_ptr(menu) || row_idx >= 16u) return (char *)0;
    char **bufs = *(char ***)(menu + 4);
    if (!valid_ptr(bufs)) return (char *)0;
    char *buf = bufs[row_idx];
    if (!valid_ptr(buf) || !valid_ptr(recipe_rec)) return buf;

    s16 item_id = *(const s16 *)(recipe_rec + 2);
    u32 cat = (*(const u32 *)(recipe_rec + 0x0c) >> 20) & 0xffu;
    if (cat > 7u) {
        return buf;
    }

    u32 eq = 0u, stock = 0u;
    count_item_status(item_id, &eq, &stock);
    if (stock == 0u) {
        return buf;
    }

    char orig[96];
    u32 olen = 0u;
    while (olen < 95u && buf[olen] != '\0') {
        orig[olen] = buf[olen];
        olen++;
    }
    orig[olen] = '\0';

    char *p = buf;
    char *end = buf + 126;

    p = put_str(p, end, orig);
    u32 w = ARM9_STR_WIDTH(orig, 0u);
    if (w <= 92u) {
        p = put_str(p, end, " ");
    }
    p = put_str(p, end, "<PLTT=5><blksquare><PLTT=15>");
    *p = '\0';
    return buf;
}

/* Hook 2 (ov006@0x0215B6DC & 0x0215E054): Window 13 banner synced to lbl 86; blue É/E + green Stock! */
void alch136_on_highlight(void *top_ctrl, const u8 *recipe_rec, const u16 *alch_entry, void *ingr_counts) {
    OV6_TOP_UPDATE(top_ctrl, recipe_rec, alch_entry, ingr_counts);

    if (!valid_ptr(ingr_counts)) return;
    u8 *menu = (u8 *)ingr_counts - 0x398;
    if (!valid_ptr(menu)) return;
    u32 state = menu[0x38f];
    if (state != 3u && state != 10u) return;

    u8 *bm_mgr = *(u8 **)(menu + 0x14);
    if (!valid_ptr(bm_mgr)) return;
    save_hdr_once(bm_mgr);
    u8 *l86 = ARM9_FIND_LBL(bm_mgr + 4, 0x56u);
    u8 *l87 = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
    u8 *l88 = ARM9_FIND_LBL(bm_mgr + 4, 0x58u);
    if (!valid_ptr(l87) || !valid_ptr(l88)) return;

    u32 known = (valid_ptr(recipe_rec) && valid_ptr(alch_entry) && ((alch_entry[1] & 2u) != 0u)) ? 1u : 0u;
    if (!known) {
        u32 sig = 0x80000001u ^ ((u32)bm_mgr & 0x00fffffcu);
        if (g_last_sig != sig) {
            ARM9_BM_HIDE(bm_mgr, 0x57u);
            ARM9_BM_HIDE(bm_mgr, 0x58u);
            ARM9_BM_REDRAW(bm_mgr, 13u);
            g_last_sig = sig;
        }
        return;
    }

    s16 recipe_id = *(const s16 *)(recipe_rec + 0);
    s16 item_id = *(const s16 *)(recipe_rec + 2);
    u32 cat = (*(const u32 *)(recipe_rec + 0x0c) >> 20) & 0xffu;
    u32 is_equip = (cat <= 7u) ? 1u : 0u;
    u32 excl = is_alch_excl(recipe_id);
    u32 fr = is_french();

    u32 eq = 0u, stock = 0u;
    count_item_status(item_id, &eq, &stock);

    u32 c_eq = eq > 99u ? 99u : eq;
    u32 c_st = stock > 99u ? 99u : stock;
    u32 sig = ((u32)(recipe_id & 0x3ff) << 20)
            | (excl << 19)
            | (is_equip << 18)
            | (fr << 17)
            | ((c_eq & 0x7f) << 10)
            | (c_st & 0x7f)
            | (((u32)bm_mgr & 0x0e0u) << 2);
    if (sig == 0u) sig = 1u;
    if (sig == g_last_sig) return;

    s16 base_y = valid_ptr(l86) ? *(const s16 *)(l86 + 8) : g_orig87_y;
    s16 base_yoff = valid_ptr(l86) ? *(const s16 *)(l86 + 0x28) : (s16)0;
    u8 font_nib = valid_ptr(l86) ? (u8)(l86[0x13] & 0x0fu) : (u8)(g_orig87_style & 0x0fu);
    u32 font_idx = ARM9_FONT_MAP(font_nib);

    if (excl) {
        char *ep = g_excl_buf;
        char *eend = g_excl_buf + sizeof(g_excl_buf) - 1;
        ep = put_str(ep, eend, fr ? "<PLTT=13>In<'e>dit<PLTT=15>" : "<PLTT=13>Unique<PLTT=15>");
        *ep = '\0';
        *(char **)(l87 + 0) = g_excl_buf;
        *(s16 *)(l87 + 6) = HDR_EXCL_X;
        *(s16 *)(l87 + 8) = base_y;
        *(s16 *)(l87 + 0x28) = base_yoff;
        l87[0x12] = 4u;
        l87[0x13] = (u8)((15u << 4) | font_nib);
        l87[0x14] = (u8)(g_orig87_align & ~3u);
        l87[0x2a] = (u8)(l87[0x2a] & ~0x48u);
        ARM9_BM_SHOW(bm_mgr, 0x57u);
    } else {
        ARM9_BM_HIDE(bm_mgr, 0x57u);
    }

    /* Blue (<PLTT=7>) for Equipped (É/E), Green (<PLTT=5>) for Stock, Grey (<PLTT=3>) when 0 */
    char plain[48];
    char *cp = g_cnt_buf;
    char *cend = g_cnt_buf + sizeof(g_cnt_buf) - 1;
    char *pp = plain;
    char *pend = plain + sizeof(plain) - 1;

    if (is_equip) {
        cp = put_str(cp, cend, fr ? (c_eq ? "<PLTT=7><'E>:" : "<PLTT=3><'E>:")
                                  : (c_eq ? "<PLTT=7>E:"    : "<PLTT=3>E:"));
        cp = put_u32(cp, cend, c_eq);
        cp = put_str(cp, cend, c_st ? "  <PLTT=5>Stock:" : "  <PLTT=3>Stock:");
        cp = put_u32(cp, cend, c_st);

        pp = put_str(pp, pend, fr ? "<'E>:" : "E:");
        pp = put_u32(pp, pend, c_eq);
        pp = put_str(pp, pend, "  Stock:");
        pp = put_u32(pp, pend, c_st);
    } else {
        cp = put_str(cp, cend, c_st ? "<PLTT=5>Stock:" : "<PLTT=3>Stock:");
        cp = put_u32(cp, cend, c_st);

        pp = put_str(pp, pend, "Stock:");
        pp = put_u32(pp, pend, c_st);
    }
    cp = put_str(cp, cend, "<PLTT=15>");
    *cp = '\0';
    *pp = '\0';

    u32 w = ARM9_STR_WIDTH(plain, font_idx);
    s16 x88 = (w <= (u32)(HDR_CNT_RIGHT_X - HDR_CNT_MIN_X))
            ? (s16)(HDR_CNT_RIGHT_X - (s32)w)
            : (s16)HDR_CNT_MIN_X;

    *(char **)(l88 + 0) = g_cnt_buf;
    *(s16 *)(l88 + 6) = x88;
    *(s16 *)(l88 + 8) = base_y;
    *(s16 *)(l88 + 0x28) = base_yoff;
    l88[0x12] = 4u;
    l88[0x13] = (u8)((15u << 4) | font_nib);
    l88[0x14] = (u8)(g_orig88_align & ~3u);
    l88[0x2a] = (u8)(l88[0x2a] & ~0x48u);
    ARM9_BM_SHOW(bm_mgr, 0x58u);

    ARM9_BM_REDRAW(bm_mgr, 13u);
    g_last_sig = sig;
}

void alch136_header_init(u8 *bm_mgr, u32 lbl_id) {
    ARM9_BM_SHOW(bm_mgr, lbl_id);
    if (g_saved_hdr && valid_ptr(bm_mgr)) {
        u8 *l87 = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
        if (valid_ptr(l87)) {
            *(s16 *)(l87 + 6) = g_orig87_x;
            *(s16 *)(l87 + 8) = g_orig87_y;
            *(s16 *)(l87 + 0x28) = g_orig87_yoff;
            l87[0x12] = g_orig87_type;
            l87[0x13] = g_orig87_style;
            l87[0x14] = g_orig87_align;
            l87[0x2a] = (u8)((l87[0x2a] & 1u) | (g_orig87_flags & ~1u));
        }
        u8 *l88 = ARM9_FIND_LBL(bm_mgr + 4, 0x58u);
        if (valid_ptr(l88)) {
            *(s16 *)(l88 + 6) = g_orig88_x;
            *(s16 *)(l88 + 8) = g_orig88_y;
            *(s16 *)(l88 + 0x28) = g_orig88_yoff;
            l88[0x12] = g_orig88_type;
            l88[0x13] = g_orig88_style;
            l88[0x14] = g_orig88_align;
            l88[0x2a] = (u8)((l88[0x2a] & 1u) | (g_orig88_flags & ~1u));
        }
    }
    g_last_sig = 0u;
}

void alch136_count_ingr_eq(u8 *gs, u8 *inv_mgr, u8 *top_ctrl, u8 *out3) {
    if (!valid_ptr(gs) || !valid_ptr(top_ctrl) || !valid_ptr(out3)) return;
    const u8 *rec = *(const u8 **)(top_ctrl + 0x1b8);
    if (!valid_ptr(rec)) return;
    s16 ing0 = *(const s16 *)(rec + 4);
    s16 ing1 = *(const s16 *)(rec + 6);
    s16 ing2 = *(const s16 *)(rec + 8);

    u8 ids[6];
    u32 n = get_party_ids(inv_mgr, ids);
    for (u32 i = 0u; i < n; i++) {
        u32 pid = ids[i];
        if (pid > 3u && pid != 233u && pid != 234u) continue;
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = *(u8 **)(actor + 0x150);
        if (!valid_ptr(cdata)) continue;
        for (u32 s = 0u; s < 8u; s++) {
            const u8 *slot_p = cdata + 0x194u + ((u32)g_cat_to_slot[s] << 5);
            if (((*(const u32 *)(slot_p + 8)) & 0x0fu) > 7u) continue;
            s16 eq_id = *(const s16 *)(slot_p + 0x18);
            if (eq_id == ing0) out3[0]++;
            if (eq_id == ing1) out3[1]++;
            if (eq_id == ing2) out3[2]++;
        }
    }
}

void alch136_scan_pockets_6p(void *snap, u8 *inv_mgr, u8 *gs) {
    if (!valid_ptr(snap) || !valid_ptr(gs)) return;
    u8 ids[6];
    u32 n = get_party_ids(inv_mgr, ids);
    for (u32 i = 0u; i < n; i++) {
        u32 pid = ids[i];
        if (pid > 3u && pid != 233u && pid != 234u) continue;
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = *(u8 **)(actor + 0x150);
        if (!valid_ptr(cdata)) continue;
        const s16 *pkts = (const s16 *)(cdata + 0x454u);
        for (u32 s = 0u; s < 8u; s++) {
            OV6_SNAP_ADD(snap, 8u, (s32)pkts[s], 1u);
        }
    }
}

u32 alch136_can_craft_recipe(u8 *h, s32 recipe_id) {
    if (!valid_ptr(h)) return 0u;
    if (!valid_ptr(*(void **)(h + 0x0c))) return 0u;
    const u8 *rec = ARM9_GET_RECIPE(*(void **)(h + 0), recipe_id);
    *(const u8 **)(h + 0x10) = rec;
    if (!valid_ptr(rec)) return 0u;

    u16 req_pack = *(const u16 *)(rec + 0x0a);
    for (u32 k = 0u; k < 3u; k++) {
        s16 ing_id = *(const s16 *)(rec + 4u + k * 2u);
        u32 req = ((u32)req_pack >> (k * 4u)) & 0x0fu;
        s16 *idx_p = (s16 *)(h + 0x14u + k * 2u);
        s8 *bkt_p = (s8 *)(h + 0x1au + k);
        if (ing_id <= 0 || req == 0u) {
            continue;
        }
        u32 have = snap_qty_of(h, (s32)ing_id, idx_p, bkt_p);
        if (have < req) {
            have += count_uncursed_equipped_6p((s32)ing_id);
        }
        if (have < req) {
            return 0u;
        }
    }
    return 1u;
}

u32 alch136_can_craft_qty(u8 *h, s32 qty) {
    if (!valid_ptr(h) || qty <= 0) return 0u;
    const u8 *rec = *(const u8 **)(h + 0x10);
    if (!valid_ptr(rec)) return 0u;

    u16 req_pack = *(const u16 *)(rec + 0x0a);
    for (u32 k = 0u; k < 3u; k++) {
        s16 ing_id = *(const s16 *)(rec + 4u + k * 2u);
        u32 req = ((u32)req_pack >> (k * 4u)) & 0x0fu;
        if (ing_id <= 0 || req == 0u) {
            continue;
        }
        u32 need = req * (u32)qty;
        u32 have = snap_qty_of(h, (s32)ing_id, (s16 *)0, (s8 *)0);
        if (have < need) {
            have += count_uncursed_equipped_6p((s32)ing_id);
        }
        if (have < need) {
            return 0u;
        }
    }
    return 1u;
}

static void start_bubbling_now(u8 *menu, s16 msg_id) {
    *(s16 *)(menu + 0x37e) = msg_id;
    menu[0x392] = 0u;
    menu[0x38f] = 0x0bu;
    OV6_START_BUBBLE(*(void **)(menu + 0x10));
    menu[0x390] = 0u;
}

void alch136_confirm_or_start(u8 *menu, u32 qty, s32 pending_msg) {
    if (!valid_ptr(menu)) return;
    menu[0x387] = (u8)qty;
    *(u16 *)(menu + 0x394) = (u16)(*(u16 *)(menu + 0x394) & ~8u);

    u8 *h = menu + 0x74;
    const u8 *rec = *(const u8 **)(h + 0x10);
    if (!valid_ptr(rec)) {
        rec = *(const u8 **)(menu + 0x34);
    }
    if (!valid_ptr(rec) || qty == 0u) {
        start_bubbling_now(menu, (s16)pending_msg);
        return;
    }

    u8 *gs = ARM9_GET_GS();
    u8 *inv_mgr = valid_ptr(gs) ? ARM9_GET_INV(gs) : (u8 *)0;
    u8 ids[6];
    u32 n_party = get_party_ids(inv_mgr, ids);

    s16 first_ing = -1;
    u32 first_pid = 0xffu;
    u32 total_eq_needed = 0u;

    u16 req_pack = *(const u16 *)(rec + 0x0a);
    for (u32 k = 0u; k < 3u; k++) {
        s16 ing_id = *(const s16 *)(rec + 4u + k * 2u);
        u32 req = ((u32)req_pack >> (k * 4u)) & 0x0fu;
        if (ing_id <= 0 || req == 0u) continue;
        u32 need = req * qty;
        u32 stock = snap_qty_of(h, (s32)ing_id, (s16 *)0, (s8 *)0);
        if (stock >= need) continue;
        u32 shortfall = need - stock;
        total_eq_needed += shortfall;
        if (first_ing < 0 && valid_ptr(gs)) {
            for (u32 i = 0u; i < n_party && first_ing < 0; i++) {
                u32 pid = ids[i];
                if (pid > 3u && pid != 233u && pid != 234u) continue;
                u8 *actor = ARM9_GET_ACTOR(gs, pid);
                if (!valid_ptr(actor)) continue;
                u8 *cdata = ARM9_GET_CHAR(actor);
                if (!valid_ptr(cdata)) continue;
                for (u32 cat = 0u; cat < 8u; cat++) {
                    const u8 *slot_p = cdata + 0x194u + ((u32)g_cat_to_slot[cat] << 5);
                    u32 flags = *(const u32 *)(slot_p + 8);
                    if ((flags & 0x0fu) > 7u) continue;
                    if ((flags & (1u << 18)) != 0u) continue;
                    if (*(const s16 *)(slot_p + 0x18) == ing_id) {
                        first_ing = ing_id;
                        first_pid = pid;
                        break;
                    }
                }
            }
        }
    }

    if (total_eq_needed == 0u || first_ing < 0) {
        start_bubbling_now(menu, (s16)pending_msg);
        return;
    }

    char item_name[64];
    item_name[0] = '\0';
    const void *raw_entry = ARM9_ITEM_NAME_RAW(menu + 0x170, (s32)first_ing);
    if (valid_ptr(raw_entry)) {
        const char *raw_str = *(const char *const *)raw_entry;
        if (valid_cstr_ptr(raw_str)) {
            ARM9_ITEM_NAME_FMT(raw_str, item_name, 1u, 0u, 0u, 0u);
        }
    }
    if (item_name[0] == '\0') {
        item_name[0] = '?';
        item_name[1] = '\0';
    }

    const char *char_name = "???";
    if (valid_ptr(gs)) {
        u8 *actor = ARM9_GET_ACTOR(gs, first_pid);
        if (valid_ptr(actor)) {
            const char *nm = *(const char *const *)(actor + 0x134);
            if (valid_cstr_ptr(nm) && nm[0] != '\0') {
                char_name = nm;
            }
        }
    }

    u32 fr = is_french();
    char *p = g_eq_warn_msg;
    char *end = g_eq_warn_msg + sizeof(g_eq_warn_msg) - 1;
    if (fr) {
        p = put_str(p, end, "L<1>ingr<'e>dient ");
        p = put_str(p, end, item_name);
        if (total_eq_needed > 1u) {
            p = put_str(p, end, " (+");
            p = put_u32(p, end, total_eq_needed - 1u);
            p = put_str(p, end, ")");
        }
        p = put_str(p, end, " est actuellement d<'e>j<`a> <'e>quip<'e> sur ");
        p = put_str(p, end, char_name);
        p = put_str(p, end, ".\\nVoulez-vous continuer<?>");
    } else {
        p = put_str(p, end, "Ingredient ");
        p = put_str(p, end, item_name);
        if (total_eq_needed > 1u) {
            p = put_str(p, end, " (+");
            p = put_u32(p, end, total_eq_needed - 1u);
            p = put_str(p, end, ")");
        }
        p = put_str(p, end, " is currently equipped on ");
        p = put_str(p, end, char_name);
        p = put_str(p, end, ".\\nDo you wish to continue?");
    }
    *p = '\0';

    g_pending_msg_id = (s16)pending_msg;
    *(s16 *)(menu + 0x37e) = CUSTOM_WARN_MSG_ID;
    menu[0x392] = 0u;
    *(u16 *)(menu + 0x394) = (u16)(*(u16 *)(menu + 0x394) | 0x20u);
    menu[0x390] = 0x20u;
}

void alch136_state10_sub20_21(u8 *menu) {
    if (!valid_ptr(menu)) return;
    u8 sub = menu[0x390];
    if (sub == 0x20u) {
        OV6_YESNO_OPEN(menu);
        menu[0x390] = 0x21u;
        return;
    }
    if (sub == 0x21u) {
        s32 res = OV6_YESNO_POLL(menu);
        if (res == 1) {
            start_bubbling_now(menu, g_pending_msg_id);
        } else if (res == -1) {
            menu[0x38b] = 1u;
            menu[0x387] = 1u;
            menu[0x390] = 0u;
            OV6_RESTORE_QTY(menu);
        }
    }
}

const char *alch136_msg_lookup(void *msg_mgr, s32 msg_id) {
    if (msg_id == CUSTOM_WARN_MSG_ID) {
        return g_eq_warn_msg;
    }
    return ARM9_MSG_LOOKUP(msg_mgr, msg_id);
}

u32 alch136_consume_one_6p(u8 *inv_mgr, s32 item_id) {
    if (ARM9_INV_REMOVE(inv_mgr, item_id)) return 1u;
    if (item_id <= 0) return 0u;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return 0u;
    u8 ids[6];
    u32 n = get_party_ids(inv_mgr, ids);
    for (u32 i = 0u; i < n; i++) {
        u32 pid = ids[i];
        if (pid != 233u && pid != 234u) continue;
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = ARM9_GET_CHAR(actor);
        if (!valid_ptr(cdata)) continue;
        if (ARM9_PKT_REMOVE(cdata, item_id)) return 1u;
    }
    if (!g_in_by_recipe_craft) return 0u;

    for (u32 i = 0u; i < n; i++) {
        u32 pid = ids[i];
        if (pid > 3u && pid != 233u && pid != 234u) continue;
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = ARM9_GET_CHAR(actor);
        if (!valid_ptr(cdata)) continue;
        for (u32 cat = 0u; cat < 8u; cat++) {
            const u8 *slot_p = cdata + 0x194u + ((u32)g_cat_to_slot[cat] << 5);
            u32 flags = *(const u32 *)(slot_p + 8);
            if ((flags & 0x0fu) > 7u) continue;
            if ((flags & (1u << 18)) != 0u) continue;
            if (*(const s16 *)(slot_p + 0x18) != (s16)item_id) continue;

            u32 save_idx = g_cat_to_save[cat];
            ARM9_SET_EQ_SAVE(actor, (s32)save_idx, -1);
            ARM9_UNEQUIP_CAT(cdata, (s32)cat);
            if (cat == 2u) {
                *(s16 *)(cdata + 0x49e) = -1;
            }
            ARM9_RECALC_STATS(cdata, (void *)0);
            if (g_unemp_cnt < MAX_UNEMP) {
                g_unemp_pid[g_unemp_cnt] = (u8)pid;
                g_unemp_cat[g_unemp_cnt] = (u8)cat;
                g_unemp_cnt++;
            }
            return 1u;
        }
    }
    return 0u;
}

void alch136_exec_craft_by_recipe(u8 *res_rec, const void *recipe_rec, u32 qty) {
    u8 *gs = ARM9_GET_GS();
    u8 *inv_mgr = valid_ptr(gs) ? ARM9_GET_INV(gs) : (u8 *)0;

    s16 res_id = valid_ptr(res_rec) ? *(const s16 *)(res_rec + 0x18) : (s16)-1;
    u32 res_flags = valid_ptr(res_rec) ? *(const u32 *)(res_rec + 8) : 0x0fu;
    u32 res_cat = res_flags & 0x0fu;
    u32 res_cursed = (res_flags >> 18) & 1u;

    u32 before_bag = 0u;
    if (valid_ptr(inv_mgr) && res_id > 0 && res_cat <= 7u) {
        before_bag = ARM9_EQBAG_CNT(inv_mgr + 0x1d4, (s32)res_id, (s32)res_cat);
    }

    g_unemp_cnt = 0u;
    g_in_by_recipe_craft = 1u;
    OV6_CRAFT_EXEC(res_rec, recipe_rec, qty);
    g_in_by_recipe_craft = 0u;
    g_last_sig = 0u;

    if (g_unemp_cnt == 0u || !valid_ptr(gs) || !valid_ptr(inv_mgr)) return;
    if (res_id <= 0 || res_cat > 7u || res_cursed != 0u) return;

    u32 after_bag = ARM9_EQBAG_CNT(inv_mgr + 0x1d4, (s32)res_id, (s32)res_cat);
    u32 avail_to_equip = (after_bag > before_bag) ? (after_bag - before_bag) : 0u;
    if (avail_to_equip == 0u) return;

    u32 save_idx = g_cat_to_save[res_cat];
    u32 equipped_cnt = 0u;
    for (u32 i = 0u; i < g_unemp_cnt && equipped_cnt < avail_to_equip; i++) {
        if (g_unemp_cat[i] != (u8)res_cat) continue;
        u32 pid = g_unemp_pid[i];
        u8 *actor = ARM9_GET_ACTOR(gs, pid);
        if (!valid_ptr(actor)) continue;
        u8 *cdata = ARM9_GET_CHAR(actor);
        if (!valid_ptr(cdata)) continue;
        if (*(const s16 *)(cdata + 0x488u + save_idx * 2u) >= 0) continue;
        if (ARM9_CAN_EQUIP((s32)pid, res_rec) != 0u) continue;

        ARM9_SET_EQ_SAVE(actor, (s32)save_idx, (s32)res_id);
        ARM9_EQUIP_REC(cdata, res_rec, -1);
        if (res_cat == 2u) {
            *(s16 *)(cdata + 0x49e) = -1;
        }
        ARM9_RECALC_STATS(cdata, (void *)0);
        ARM9_EQBAG_DEC1(inv_mgr + 0x1d4, (s32)res_id, (s32)res_cat);
        equipped_cnt++;
    }
}

extern u8 __bss_start[];
extern u8 __bss_end[];

__attribute__((section(".start"), used))
const u32 alchemy136_api[] = {
    0x36333141u, /* 'A136' magic */
    (u32)alch136_decorate_row,
    (u32)alch136_on_highlight,
    (u32)alch136_header_init,
    (u32)alch136_count_ingr_eq,
    (u32)alch136_scan_pockets_6p,
    (u32)alch136_consume_one_6p,
    (u32)alch136_can_craft_recipe,
    (u32)alch136_can_craft_qty,
    (u32)alch136_confirm_or_start,
    (u32)alch136_state10_sub20_21,
    (u32)alch136_msg_lookup,
    (u32)alch136_exec_craft_by_recipe,
    (u32)__bss_start,
    (u32)__bss_end,
};
