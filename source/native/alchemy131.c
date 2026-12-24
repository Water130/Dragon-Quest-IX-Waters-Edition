/* Water Mod v131 — Alchemy (ov006) Crafted / Equipped / Inventory Status & 6-Party Consistency
 *
 * Compiled with Zig 0.15.2 (ARM946E-S, freestanding) and placed at 0x02160400 inside ov006
 * (143.75 KiB headroom before ov007@0x021842A0). Zero ARM9, ov023, VRAM, OAM, or save edits!
 *
 * Features (bilingual FR + EN, DeSmuME + melonDS 1.1 8 MiB strict-MPU compatible):
 *   1. Window 9 (Recipe List rows 41..56):
 *      - Prefix bright green star `<PLTT=5><hos><PLTT=15>` if recipe is already created
 *        in the Alchenomicon/Alchimanach (`alch_entry->flags & 1`).
 *      - For equipment recipes (`cat <= 7`):
 *          * Append gold `<PLTT=13><E`>` (FR) / `<PLTT=13><E>` (EN) if currently equipped on
 *            any of the 6 active party members.
 *          * Append orange `<PLTT=11><blksquare>` if held in any of the 6 active party
 *            members' inventories (pockets).
 *   2. Window 13 (Bottom-screen Top Header Bar, 162 px blank space right of Alchimanach/Alchenomicon):
 *      - For the currently highlighted known recipe, displays explicit FR / EN status:
 *          * FR equipment: `<hos>Créé` / `Inédit` + `É:N Inv:N Sac:N`
 *          * EN equipment: `<hos>Made` / `New` + `E:N Held:N Bag:N`
 *          * Non-equipment: `<hos>Créé`/`Inédit` + `Inv:N Sac:N` (FR) / `Made`/`New` + `Held:N Bag:N` (EN)
 *      - Cached by status signature (zero idle redraw overhead; updates immediately on cursor move
 *        or right after crafting!). Cleanly restores lbl 87 when leaving recipe-list states.
 *   3. 6-Party Consistency Fixes in ov006:
 *      - Equipped ingredient `(N)` counter on top screen scans all 6 active party members (`SIDE`).
 *      - Ingredient pocket snapshot & consumption cover party members 5 & 6 (`233`, `234`).
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

typedef u8 *(*fn_get_gs_t)(void);
typedef u8 *(*fn_get_inv_t)(void *gs);
typedef u32 (*fn_get_lang_t)(void *gs);
typedef u8 *(*fn_get_actor_t)(void *gs, u32 phys_id);
typedef u8 *(*fn_get_char_t)(void *actor);
typedef u32 (*fn_bag_count_t)(void *inv_mgr, s32 item_id);
typedef void *(*fn_eq_find_t)(void *char_data, s32 item_id);
typedef u32 (*fn_pkt_count_t)(void *char_data, s32 item_id);
typedef u32 (*fn_pkt_remove_t)(void *char_data, s32 item_id);
typedef u32 (*fn_inv_remove_t)(void *inv_mgr, s32 item_id);
typedef u8 *(*fn_find_lbl_t)(void *lbl_mgr, u32 lbl_id);
typedef void (*fn_bm_lbl_t)(void *bm_mgr, u32 lbl_id);
typedef void (*fn_bm_redraw_t)(void *bm_mgr, u32 win_id);
typedef const u16 *(*fn_find_alch_t)(void *alch_helper, s32 recipe_id);
typedef void (*fn_top_update_t)(void *top_ctrl, const void *recipe_rec, const void *alch_entry, void *ingr_counts);
typedef void (*fn_snap_add_t)(void *snap, u32 bucket, s32 item_id, u32 qty);

#define ARM9_GET_GS      ((fn_get_gs_t)0x0200f398)
#define ARM9_GET_LANG    ((fn_get_lang_t)0x0200fb10)
#define ARM9_GET_ACTOR   ((fn_get_actor_t)0x0200ff2c)
#define ARM9_GET_INV     ((fn_get_inv_t)0x02010838)
#define ARM9_GET_CHAR    ((fn_get_char_t)0x02053c7c)
#define ARM9_FIND_LBL    ((fn_find_lbl_t)0x0207f6bc)
#define ARM9_BM_DIRTY    ((fn_bm_lbl_t)0x02080604)
#define ARM9_BM_HIDE     ((fn_bm_lbl_t)0x02080b3c)
#define ARM9_BM_SHOW     ((fn_bm_lbl_t)0x02080b50)
#define ARM9_BM_REDRAW   ((fn_bm_redraw_t)0x020813fc)
#define ARM9_EQ_FIND     ((fn_eq_find_t)0x02083564)
#define ARM9_PKT_REMOVE  ((fn_pkt_remove_t)0x020838d4)
#define ARM9_PKT_COUNT   ((fn_pkt_count_t)0x020839a4)
#define ARM9_BAG_COUNT   ((fn_bag_count_t)0x02086c04)
#define ARM9_INV_REMOVE  ((fn_inv_remove_t)0x02086d98)

#define OV6_FIND_ALCH    ((fn_find_alch_t)0x02153c6c)
#define OV6_TOP_UPDATE   ((fn_top_update_t)0x021555b0)
#define OV6_SNAP_ADD     ((fn_snap_add_t)0x02158fd8)

#define SIDE_PTR         ((const volatile u8 *)0x023dbf00)

static u32 g_saved_lbl87;
static s16 g_orig_x;
static s16 g_orig_y;
static u8 g_orig_type;
static u8 g_orig_style;
static u32 g_last_sig;
static char g_hdr_buf[128];

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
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

static void count_item_status(s16 item_id, u32 *out_eq, u32 *out_inv, u32 *out_bag) {
    u32 eq = 0u, inv = 0u, bag = 0u;
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs) && item_id > 0) {
        u8 *inv_mgr = ARM9_GET_INV(gs);
        if (valid_ptr(inv_mgr)) {
            bag = ARM9_BAG_COUNT(inv_mgr, (s32)item_id);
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
                inv += ARM9_PKT_COUNT(cdata, (s32)item_id);
            }
        }
    }
    *out_eq = eq;
    *out_inv = inv;
    *out_bag = bag;
}

static void save_lbl87_once(u8 *bm_mgr) {
    if (g_saved_lbl87 || !valid_ptr(bm_mgr)) return;
    u8 *lbl = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
    if (!valid_ptr(lbl)) return;
    g_orig_x = *(const s16 *)(lbl + 6);
    g_orig_y = *(const s16 *)(lbl + 8);
    g_orig_type = lbl[0x12];
    g_orig_style = lbl[0x13];
    g_saved_lbl87 = 1u;
}

static void capitalize_first(char *s) {
    if (s[0] >= 'a' && s[0] <= 'z') {
        s[0] = (char)(s[0] - 32);
    } else if (s[0] == '<' && (s[1] == '\'' || s[1] == '`' || s[1] == '^' || s[1] == '\"') &&
               s[2] >= 'a' && s[2] <= 'z' && s[3] == '>') {
        s[2] = (char)(s[2] - 32);
    }
}

/* Hook 1 (called from ov006@0x0215F92C): decorate known recipe row text in Window 9 */
char *alch131_decorate_row(u8 *menu, const u8 *recipe_rec, u32 row_idx) {
    if (!valid_ptr(menu) || row_idx >= 16u) return (char *)0;
    char **bufs = *(char ***)(menu + 4);
    if (!valid_ptr(bufs)) return (char *)0;
    char *buf = bufs[row_idx];
    if (!valid_ptr(buf) || !valid_ptr(recipe_rec)) return buf;

    char orig[96];
    u32 olen = 0u;
    while (olen < 95u && buf[olen] != '\0') {
        orig[olen] = buf[olen];
        olen++;
    }
    orig[olen] = '\0';

    s16 recipe_id = *(const s16 *)(recipe_rec + 0);
    s16 item_id = *(const s16 *)(recipe_rec + 2);
    u32 cat = (*(const u32 *)(recipe_rec + 0x0c) >> 20) & 0xffu;
    u32 is_equip = (cat <= 7u) ? 1u : 0u;

    const u16 *entry = OV6_FIND_ALCH(menu + 0x74, (s32)recipe_id);
    u32 created = (valid_ptr(entry) && ((entry[1] & 1u) != 0u)) ? 1u : 0u;

    u32 eq = 0u, inv = 0u, bag = 0u;
    if (is_equip) {
        count_item_status(item_id, &eq, &inv, &bag);
    }

    if (!created && (!is_equip || (eq == 0u && inv == 0u))) {
        return buf;
    }

    u32 fr = is_french();
    char *p = buf;
    char *end = buf + 126;

    if (created) {
        capitalize_first(orig);
        p = put_str(p, end, "<PLTT=5><hos><PLTT=15>");
    }
    p = put_str(p, end, orig);
    if (is_equip && (eq > 0u || inv > 0u)) {
        if (eq > 0u) {
            p = put_str(p, end, fr ? "<PLTT=13><E`>" : "<PLTT=13><E>");
        }
        if (inv > 0u) {
            p = put_str(p, end, "<PLTT=7><blksquare>");
        }
        p = put_str(p, end, "<PLTT=15>");
    }
    *p = '\0';
    return buf;
}

/* Hook 2 (replaces bl 0x021555B0 at 0x0215B6DC & 0x0215E054): update Window 13 status bar */
void alch131_on_highlight(void *top_ctrl, const u8 *recipe_rec, const u16 *alch_entry, void *ingr_counts) {
    OV6_TOP_UPDATE(top_ctrl, recipe_rec, alch_entry, ingr_counts);

    if (!valid_ptr(ingr_counts)) return;
    u8 *menu = (u8 *)ingr_counts - 0x398;
    if (!valid_ptr(menu)) return;
    u32 state = menu[0x38f];
    if (state != 3u && state != 10u) return;

    u8 *bm_mgr = *(u8 **)(menu + 0x14);
    if (!valid_ptr(bm_mgr)) return;
    save_lbl87_once(bm_mgr);
    u8 *lbl = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
    if (!valid_ptr(lbl)) return;

    u32 known = (valid_ptr(recipe_rec) && valid_ptr(alch_entry) && ((alch_entry[1] & 2u) != 0u)) ? 1u : 0u;
    if (!known) {
        u32 sig = 0x80000001u ^ ((u32)bm_mgr & 0x00fffffcu);
        if (g_last_sig != sig) {
            ARM9_BM_HIDE(bm_mgr, 0x57u);
            ARM9_BM_REDRAW(bm_mgr, 13u);
            g_last_sig = sig;
        }
        return;
    }

    s16 recipe_id = *(const s16 *)(recipe_rec + 0);
    s16 item_id = *(const s16 *)(recipe_rec + 2);
    u32 cat = (*(const u32 *)(recipe_rec + 0x0c) >> 20) & 0xffu;
    u32 is_equip = (cat <= 7u) ? 1u : 0u;
    u32 created = (alch_entry[1] & 1u) ? 1u : 0u;
    u32 fr = is_french();

    u32 eq = 0u, inv = 0u, bag = 0u;
    count_item_status(item_id, &eq, &inv, &bag);

    u32 c_eq = eq > 99u ? 99u : eq;
    u32 c_inv = inv > 99u ? 99u : inv;
    u32 c_bag = bag > 99u ? 99u : bag;
    u32 sig = ((u32)(recipe_id & 0x3ff) << 21)
            | (created << 20)
            | (is_equip << 19)
            | (fr << 18)
            | ((c_eq & 0x1f) << 13)
            | ((c_inv & 0x3f) << 7)
            | (c_bag & 0x7f);
    if (sig == 0u) sig = 1u;
    if (sig == g_last_sig) return;

    char *p = g_hdr_buf;
    char *end = g_hdr_buf + sizeof(g_hdr_buf) - 1;
    if (fr) {
        p = put_str(p, end, created ? "<PLTT=5><hos>Cr<'e><'e>" : "<PLTT=13>In<'e>dit");
        if (is_equip) {
            p = put_str(p, end, c_eq ? " <PLTT=13><E`>:" : " <PLTT=3><E`>:");
            p = put_u32(p, end, c_eq);
        }
        p = put_str(p, end, c_inv ? " <PLTT=7>Inv:" : " <PLTT=3>Inv:");
        p = put_u32(p, end, c_inv);
        p = put_str(p, end, c_bag ? " <PLTT=15>Sac:" : " <PLTT=3>Sac:");
        p = put_u32(p, end, c_bag);
    } else {
        p = put_str(p, end, created ? "<PLTT=5><hos>Made" : "<PLTT=13>New");
        if (is_equip) {
            p = put_str(p, end, c_eq ? " <PLTT=13><E>:" : " <PLTT=3><E>:");
            p = put_u32(p, end, c_eq);
        }
        p = put_str(p, end, c_inv ? " <PLTT=7>Held:" : " <PLTT=3>Held:");
        p = put_u32(p, end, c_inv);
        p = put_str(p, end, c_bag ? " <PLTT=15>Bag:" : " <PLTT=3>Bag:");
        p = put_u32(p, end, c_bag);
    }
    p = put_str(p, end, "<PLTT=15>");
    *p = '\0';

    *(char **)(lbl + 0) = g_hdr_buf;
    *(s16 *)(lbl + 6) = 62;
    *(s16 *)(lbl + 8) = g_orig_y;
    lbl[0x12] = 4u; /* dynamic char* */
    lbl[0x13] = (u8)((15u << 4) | (g_orig_style & 0x0fu));

    ARM9_BM_SHOW(bm_mgr, 0x57u);
    ARM9_BM_REDRAW(bm_mgr, 13u);
    g_last_sig = sig;
}

/* Hook 3 (replaces bl 0x02080B50 at 0x0215FA40 in Window 13 setup): restore lbl 87 cleanly */
void alch131_header_init(u8 *bm_mgr, u32 lbl_id) {
    ARM9_BM_SHOW(bm_mgr, lbl_id);
    if (g_saved_lbl87 && valid_ptr(bm_mgr)) {
        u8 *lbl = ARM9_FIND_LBL(bm_mgr + 4, 0x57u);
        if (valid_ptr(lbl)) {
            *(s16 *)(lbl + 6) = g_orig_x;
            *(s16 *)(lbl + 8) = g_orig_y;
            lbl[0x12] = g_orig_type;
            lbl[0x13] = g_orig_style;
        }
    }
    g_last_sig = 0u;
}

/* Hook 4a (ov006@0x02155C04..0x02155CD4): count equipped recipe ingredients across all 6 party members */
void alch131_count_ingr_eq(u8 *gs, u8 *inv_mgr, u8 *top_ctrl, u8 *out3) {
    static const u8 slots[8] = {0, 1, 5, 6, 7, 8, 9, 10};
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
            const u8 *slot_p = cdata + 0x194u + ((u32)slots[s] << 5);
            if (((*(const u32 *)(slot_p + 8)) & 0x0fu) > 7u) continue;
            s16 eq_id = *(const s16 *)(slot_p + 0x18);
            if (eq_id == ing0) out3[0]++;
            if (eq_id == ing1) out3[1]++;
            if (eq_id == ing2) out3[2]++;
        }
    }
}

/* Hook 4b (ov006@0x02158EB8..0x02158F24): snapshot pocket items across all 6 active party members */
void alch131_scan_pockets_6p(void *snap, u8 *inv_mgr, u8 *gs) {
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

/* Hook 4c (ov006@0x02157614/0x02157640/0x0215766C): consume ingredient from bag/0..3, then 233/234 pockets */
u32 alch131_consume_one_6p(u8 *inv_mgr, s32 item_id) {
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
    return 0u;
}

extern u8 __bss_start[];
extern u8 __bss_end[];

__attribute__((section(".start"), used))
const u32 alchemy131_api[] = {
    0x31333141u, /* 'A131' magic */
    (u32)alch131_decorate_row,
    (u32)alch131_on_highlight,
    (u32)alch131_header_init,
    (u32)alch131_count_ingr_eq,
    (u32)alch131_scan_pockets_6p,
    (u32)alch131_consume_one_6p,
    (u32)__bss_start,
    (u32)__bss_end,
};
