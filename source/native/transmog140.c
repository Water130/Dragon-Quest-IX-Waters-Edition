/* Water Mod v140 — Global Wardrobe-Based Transmog System (Camp Menu -> Misc -> Transmog + ov005 START toggle)
 *
 * Split across two linker regions:
 *   1. `.mod` (autoload[7] @ 0x027C6100..0x027C6C00, 2,816 B):
 *      Resident ARM9 runtime hooks (Save/Load 0x74E4..0x75E4, ov017 Field/Inn/Battle 3D visual
 *      cache & Hair/Face/Arms resolution, ov025 Battle Whip/Bow, ov023 High-Poly Preview,
 *      ov002 Camp -> Misc -> Transmog launcher, v139 Makeover sex-change cleanup).
 *   2. `.ov5` (ov005 tail @ 0x0215CE20, 157 KiB free headroom before ov007@0x021842A0):
 *      Full Transmog UI inside DQ9's native Equip screen (Wardrobe-unlocked catalogue filtered by
 *      character sex & weapon family, live rotatable 3D try-on preview, Hide Helmet, Clear Slot,
 *      Clear All, 6-party Y switching, START live toggle between Equip and Transmog, FR + EN).
 *   3. Two zero-initialized BSS regions in autoload[7] (registered in audit_memory_map.py):
 *      - `.bss.tmstate` (0x027C6D00..0x027C6E00, 256 B): active transmog slots + UI state
 *      - `.bss.tmvis`   (0x027B5880..0x027B6000, 1,920 B): 6 chars x 8 visual item_rec+def cache
 */

typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

typedef u32 (*fn_crc32_t)(const void *buf, u32 len);
typedef u8 *(*fn_get_gs_t)(void);
typedef u32 (*fn_get_lang_t)(void *gs);
typedef u8 *(*fn_get_actor_t)(void *gs, u32 pid);
typedef u32 (*fn_get_hero_pid_t)(void *gs);
typedef u8 *(*fn_get_inv_t)(void *gs);
typedef u8 *(*fn_get_char_t)(void *actor);
typedef s16 *(*fn_get_eq_arr_t)(void *actor);
typedef u8 *(*fn_flag_mgr_t)(void);
typedef u32 (*fn_is_flag_t)(void *mgr, void *bits, u32 idx);
typedef void (*fn_build_vis11_t)(s32 pid, u32 *out_objs, s16 *out_ids);
typedef u8 *(*fn_find_eq_rec_t)(void *cdata, s32 item_id);
typedef u8 *(*fn_get_item_def_t)(const void *item_db, s32 item_id);
typedef u32 (*fn_can_equip_t)(s32 pid, const void *item_rec);
typedef const char *(*fn_msg_lookup_t)(void *msg_mgr, s32 msg_id);
typedef u32 (*fn_key_trig_t)(void *input_mgr, u32 mask);
typedef void (*fn_play_sfx_t)(void *sfx_ptr, u32 a, u32 b);
typedef u8 *(*fn_field_ctx_t)(void);
typedef void (*fn_ov17_launch_t)(void *field_mgr, u32 mode, u32 pid);
typedef u8 *(*fn_ov17_get_ctrl_t)(void *sub_task);
typedef void (*fn_ov5_void_t)(void *eq_ctx);
typedef void (*fn_ov5_cursor_t)(void *eq_ctx, s32 pid, u32 force);

#define ARM9_CRC32          ((fn_crc32_t)0x01ff85b8)
#define ARM9_GET_GS         ((fn_get_gs_t)0x0200f398)
#define ARM9_GET_LANG       ((fn_get_lang_t)0x0200fb10)
#define ARM9_GET_ACTOR      ((fn_get_actor_t)0x0200ff2c)
#define ARM9_GET_HERO_PID   ((fn_get_hero_pid_t)0x020100b8)
#define ARM9_GET_INV        ((fn_get_inv_t)0x02010838)
#define ARM9_KEY_TRIG       ((fn_key_trig_t)0x02012454)
#define ARM9_GET_NET        ((fn_get_gs_t)0x0202ae28)
#define ARM9_IS_MULTI       ((fn_get_lang_t)0x0202b7e8)
#define ARM9_GET_EQ_ARR     ((fn_get_eq_arr_t)0x02052e24)
#define ARM9_GET_CHAR       ((fn_get_char_t)0x02053c7c)
#define ARM9_PLAY_SFX       ((fn_play_sfx_t)0x0205eab0)
#define ARM9_FLAG_MGR       ((fn_flag_mgr_t)0x0205ec44)
#define ARM9_IS_FLAG        ((fn_is_flag_t)0x0206dfc0)
#define ARM9_BUILD_VIS11    ((fn_build_vis11_t)0x02072b0c)
#define ARM9_FIND_EQ_REC    ((fn_find_eq_rec_t)0x02083564)
#define ARM9_CAN_EQUIP      ((fn_can_equip_t)0x020dd4d4)
#define ARM9_GET_ITEM_DEF   ((fn_get_item_def_t)0x020dede0)
#define ARM9_MSG_LOOKUP     ((fn_msg_lookup_t)0x020e0444)

#define OV17_FIELD_CTX      ((fn_field_ctx_t)0x0218b5b0)
#define OV17_LAUNCH_SUB     ((fn_ov17_launch_t)0x021a120c)
#define OV17_GET_CTRL       ((fn_ov17_get_ctrl_t)0x021a193c)

#define OV5_REFRESH_EQ_ICN  ((fn_ov5_void_t)0x02155544)
#define OV5_FILL_GRID_ORIG  ((fn_ov5_void_t)0x021555c0)
#define OV5_UPDATE_CARD     ((fn_ov5_cursor_t)0x021551fc)

#define INPUT_MGR_PTR       ((void *)0x02114e30)
#define SFX_CONFIRM_PTR     ((void *)0x02108760)
#define SIDE_PTR            ((const volatile u8 *)0x023dbf00)

#define TM_NONE             ((s16)-1)
#define TM_HIDE_HELM        ((s16)0x7ffe)
#define TM_SAVE_OFF         0x74e4u
#define TM_MAGIC_LO         0x57395144u /* "DQ9W" */
#define TM_MAGIC_HI         0x31474d54u /* "TMG1" */
#define TM_VERSION          1u

/* Resident Transmog State (256 B exact at 0x027C6D00..0x027C6E00) */
typedef struct {
    u8  inited;          /* 0 until slots initialized to TM_NONE */
    u8  mode;            /* 1 while launching ov005 from Camp -> Misc -> Transmog */
    u8  in_ov5;          /* 1 while ov005 is running in Transmog Mode */
    u8  hover_active;    /* 1 while live 3D hover preview is active in ov005 */
    u8  hover_pid;       /* active hover character pid */
    u8  hover_cat;       /* canonical bag_cat 0..6 */
    s16 hover_item;      /* highlighted item_id */
    s16 slots[6][8];     /* [pidx 0..5][bag_cat 0..7]: 0=Wpn,1=Shd,2=Torso,3=Legs,4=Head,5=Arm,6=Feet */
    s16 wpn_reject[6];   /* last weapon item_id rejected for weapon-type mismatch in ov017 */
    s16 fake_save[10];   /* returned by tm5_get_eq_save_arr for ov005 equipped slots */
    u8  _pad[120];
} tm_state_t;

/* 40-byte cached visual item_rec + (def_w0, def_w1) for ov017 / load_vis_b / apply_skin_hair_pal.
 * Vis index 0..7: 0=Torso(cat2), 1=Legs(cat3), 2=Arms(cat5), 3=Feet(cat6),
 *                 4=Head(cat4),  5=Wpn(cat0),  6=Shd(cat1),  7=BareSleeveArms(14000+torso%1000) */
typedef struct {
    u32 rec[8];          /* 0x20 B item_rec; rec[0] points to &def_w0 */
    u32 def_w0;          /* skin palette counts (read by 0x020de2b4) */
    u32 def_w1;          /* gender bits 27/28 & weapon type (bits 12..15) */
} tm_vis_slot_t;

__attribute__((section(".bss.tmstate")))
static tm_state_t g_tm;

__attribute__((section(".bss.tmvis")))
static tm_vis_slot_t g_tm_vis[6][8];

/* Canonical mappings (resident rodata) */
/* vis_idx (0..6) -> bag_cat */
static const u8 g_vis_to_cat[7] = {2u, 3u, 5u, 6u, 4u, 0u, 1u};
/* vis_idx (0..6) -> out11/out10 index */
static const u8 g_vis_to_out[7] = {0u, 1u, 5u, 6u, 7u, 8u, 9u};
/* UI tab (0..7: Wpn,Shd,Head,Torso,Arm,Legs,Feet,Acc) -> canonical bag_cat */
static const u8 g_tab_to_cat[8] = {0u, 1u, 4u, 2u, 5u, 3u, 6u, 7u};

/* ============================================================================
 * Resident Helpers (.mod @ autoload[7])
 * ============================================================================ */

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
}

__attribute__((noinline))
static s32 pid_to_idx(s32 pid) {
    if (pid >= 0 && pid <= 3) return pid;
    if (pid == 233) return 4;
    if (pid == 234) return 5;
    return -1;
}

__attribute__((noinline))
static u32 is_french(void) {
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs)) return ARM9_GET_LANG(gs) == 2u ? 1u : 0u;
    return 0u;
}

__attribute__((noinline))
static void tm_ensure_init(void) {
    if (g_tm.inited) return;
    for (u32 p = 0u; p < 6u; p++) {
        for (u32 c = 0u; c < 8u; c++) {
            g_tm.slots[p][c] = TM_NONE;
        }
        g_tm.wpn_reject[p] = TM_NONE;
    }
    g_tm.inited = 1u;
}

__attribute__((noinline))
static u8 *get_live_cdata(s32 pid) {
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return (u8 *)0;
    u8 *actor = ARM9_GET_ACTOR(gs, (u32)pid);
    if (!valid_ptr(actor)) return (u8 *)0;
    u8 *cd = ARM9_GET_CHAR(actor);
    return valid_ptr(cd) ? cd : (u8 *)0;
}

__attribute__((noinline))
static s16 valid_tm_id(s16 v, u32 cat) {
    if (v == TM_NONE) return TM_NONE;
    if (cat == 4u && v == TM_HIDE_HELM) return TM_HIDE_HELM;
    if (v >= 12000 && v <= 22000) return v;
    return TM_NONE;
}

__attribute__((noinline))
static void vis_clear_slot(tm_vis_slot_t *s) {
    for (u32 i = 0u; i < 8u; i++) s->rec[i] = 0u;
    *(s16 *)((u8 *)s->rec + 0x18) = TM_NONE;
    s->def_w0 = 0u;
    s->def_w1 = 0u;
}

__attribute__((noinline))
static int nat_extract_rec(const u8 *nat, s16 item_id, tm_vis_slot_t *out) {
    if (!valid_ptr(nat) || item_id <= 0) return 0;
    u32 cnt = *(const u16 *)(nat + 0);
    u32 def_cnt = (u32)(*(const u16 *)(nat + 2)) & 0x7fffu;
    if (cnt == 0u || cnt > 2048u) return 0;
    const u8 *recs = nat + 12u;
    const u8 *defs = recs + cnt * 32u;

    /* Binary search sorted item_id table */
    s32 lo = 0, hi = (s32)cnt - 1;
    while (lo <= hi) {
        s32 mid = (lo + hi) >> 1;
        const u8 *r = recs + ((u32)mid << 5);
        s16 id = *(const s16 *)(r + 0x18);
        if (id == item_id) {
            const u32 *rw = (const u32 *)r;
            u32 r0 = rw[0];
            const u32 *dw;
            if (r0 >= 0x02000000u && r0 < 0x027ff000u && (r0 & 3u) == 0u) {
                dw = (const u32 *)r0;
            } else if (r0 < def_cnt) {
                dw = (const u32 *)(defs + (r0 << 5));
            } else {
                return 0;
            }
            for (u32 k = 0u; k < 8u; k++) out->rec[k] = rw[k];
            out->def_w0 = dw[0];
            out->def_w1 = dw[1];
            out->rec[0] = (u32)&out->def_w0;
            return 1;
        }
        if (id < item_id) lo = mid + 1;
        else hi = mid - 1;
    }
    return 0;
}

/* ============================================================================
 * 1. Save / Load Persistence (bank + 0x74E4 .. 0x75E3, self-checksummed DQ9WTMG1)
 * ============================================================================ */

void tm140_save_pack(u8 *bank_base) {
    if (!valid_ptr(bank_base)) return;
    tm_ensure_init();
    u8 *dst = bank_base + TM_SAVE_OFF;
    for (u32 i = 0u; i < 256u; i++) dst[i] = 0u;
    *(u32 *)(dst + 0) = TM_MAGIC_LO;
    *(u32 *)(dst + 4) = TM_MAGIC_HI;
    *(u32 *)(dst + 12) = TM_VERSION;
    s16 *out = (s16 *)(dst + 16);
    for (u32 p = 0u; p < 6u; p++) {
        for (u32 c = 0u; c < 8u; c++) {
            out[p * 8u + c] = g_tm.slots[p][c];
        }
    }
    *(u32 *)(dst + 8) = ARM9_CRC32(dst + 12, 244u);
}

void tm140_load_unpack(const u8 *bank_plus_88) {
    g_tm.inited = 0u;
    g_tm.mode = 0u;
    g_tm.in_ov5 = 0u;
    g_tm.hover_active = 0u;
    tm_ensure_init();
    for (u32 p = 0u; p < 6u; p++) {
        for (u32 v = 0u; v < 8u; v++) vis_clear_slot(&g_tm_vis[p][v]);
    }
    if (!valid_ptr(bank_plus_88)) return;
    const u8 *src = bank_plus_88 + (TM_SAVE_OFF - 0x88u);
    if (*(const u32 *)(src + 0) != TM_MAGIC_LO) return;
    if (*(const u32 *)(src + 4) != TM_MAGIC_HI) return;
    if (*(const u32 *)(src + 12) != TM_VERSION) return;
    u32 want_crc = *(const u32 *)(src + 8);
    if (ARM9_CRC32(src + 12, 244u) != want_crc) return;
    const s16 *in = (const s16 *)(src + 16);
    for (u32 p = 0u; p < 6u; p++) {
        for (u32 c = 0u; c < 8u; c++) {
            g_tm.slots[p][c] = valid_tm_id(in[p * 8u + c], c);
        }
    }
}

/* ============================================================================
 * 2. ov017 / ARM9 / ov025 Low-Poly 3D Visual Pipeline (Field, Inn, Cutscenes, Battle)
 * ============================================================================ */

/* Called right after ov017@0x021b35fc (bl 0x020def04) while itemdt_<LG>.nat is in RAM! */
__attribute__((section(".mod2.text")))
void tm140_ov17_extract_vis(s32 pid, u8 *cdata, const u8 *nat) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0 || !valid_ptr(cdata) || !valid_ptr(nat)) return;

    u32 sex = (u32)(cdata[0x49c] & 1u);
    s16 real_wpn = *(const s16 *)(cdata + 0x496);
    u32 real_wtype = 0u;
    if (real_wpn > 0) {
        const u32 *rdef = *(const u32 *const *)(cdata + 0x294);
        if (valid_ptr(rdef)) real_wtype = (rdef[1] >> 12) & 0x0fu;
    }

    g_tm.wpn_reject[pidx] = TM_NONE;
    for (u32 v = 0u; v < 8u; v++) vis_clear_slot(&g_tm_vis[pidx][v]);

    for (u32 v = 0u; v < 7u; v++) {
        u32 cat = g_vis_to_cat[v];
        s16 tid = g_tm.slots[pidx][cat];
        if (tid <= 0 || tid == TM_HIDE_HELM) continue;
        tm_vis_slot_t *dst = &g_tm_vis[pidx][v];
        if (!nat_extract_rec(nat, tid, dst)) {
            vis_clear_slot(dst);
            continue;
        }
        /* Validate character's sex bit (clears stale gender-locked slot after Makeover!) */
        if (((dst->def_w1 >> (27u + sex)) & 1u) == 0u) {
            g_tm.slots[pidx][cat] = TM_NONE;
            vis_clear_slot(dst);
            continue;
        }
        /* Validate weapon family match */
        if (cat == 0u) {
            u32 tm_wtype = (dst->def_w1 >> 12) & 0x0fu;
            if (real_wpn <= 0 || real_wtype == 0u || tm_wtype != real_wtype) {
                g_tm.wpn_reject[pidx] = tid;
                vis_clear_slot(dst);
            }
        }
    }

    /* Extract companion bare-sleeve Arms (14000 + torso%1000) when Torso is transmogged */
    s16 eff_torso = *(const s16 *)((u8 *)g_tm_vis[pidx][0].rec + 0x18);
    if (eff_torso >= 13000 && eff_torso < 14000) {
        s16 sleeve_id = (s16)(14000 + (eff_torso - 13000));
        if (!nat_extract_rec(nat, sleeve_id, &g_tm_vis[pidx][7])) {
            vis_clear_slot(&g_tm_vis[pidx][7]);
        }
    }
}

/* Visual replacement for ARM9_BUILD_VIS11 (0x02072b0c) at the 4 visual-only callers */
__attribute__((section(".mod2.text")))
void tm140_vis11_build(s32 pid, u32 *out_objs, s16 *out_ids) {
    ARM9_BUILD_VIS11(pid, out_objs, out_ids);
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0 || !valid_ptr(out_ids)) return;
    u8 *cd = get_live_cdata(pid);
    if (!valid_ptr(cd)) return;

    s16 real_save_arms = *(const s16 *)(cd + 0x490);
    s16 real_wpn = *(const s16 *)(cd + 0x496);
    s16 real_shd = *(const s16 *)(cd + 0x498);

    for (u32 v = 0u; v < 7u; v++) {
        u32 cat = g_vis_to_cat[v];
        u32 oi = g_vis_to_out[v];
        s16 tid = g_tm.slots[pidx][cat];
        if (tid == TM_NONE) continue;
        if (cat == 4u && tid == TM_HIDE_HELM) {
            out_ids[7] = -1;
            continue;
        }
        if (cat == 0u) {
            if (real_wpn <= 0 || g_tm.wpn_reject[pidx] == tid) continue;
            /* Double-check cached weapon type if vis[5] already populated */
            s16 cid = *(const s16 *)((u8 *)g_tm_vis[pidx][5].rec + 0x18);
            if (cid == tid) {
                const u32 *rdef = *(const u32 *const *)(cd + 0x294);
                if (valid_ptr(rdef)) {
                    if (((rdef[1] >> 12) & 0x0fu) != ((g_tm_vis[pidx][5].def_w1 >> 12) & 0x0fu)) continue;
                }
            }
        }
        if (cat == 1u && real_shd <= 0) continue;
        out_ids[oi] = tid;
    }

    /* If effective Arms is bare and Torso is transmogged, use companion bare-sleeve Arms (14000 + torso%1000) */
    if (g_tm.slots[pidx][5] == TM_NONE && (real_save_arms < 0 || real_save_arms == 0x1f4a)) {
        s16 tm_torso = g_tm.slots[pidx][2];
        if (tm_torso >= 13000 && tm_torso < 14000) {
            out_ids[5] = (s16)(14000 + (tm_torso - 13000));
        }
    }
}

/* Visual replacement for ARM9_FIND_EQ_REC (0x02083564) at ov017@0x021b3b2c and ARM9@0x02073178 */
__attribute__((section(".mod2.text")))
u8 *tm140_vis_find_rec(u8 *cdata, s32 item_id) {
    tm_ensure_init();
    if (valid_ptr(cdata) && item_id > 0) {
        s32 pid = (s32)(*(const s16 *)(cdata + 0x568));
        s32 pidx = pid_to_idx(pid);
        if (pidx >= 0) {
            for (u32 v = 0u; v < 8u; v++) {
                s16 cid = *(const s16 *)((u8 *)g_tm_vis[pidx][v].rec + 0x18);
                if (cid == (s16)item_id) {
                    return (u8 *)g_tm_vis[pidx][v].rec;
                }
            }
        }
    }
    return ARM9_FIND_EQ_REC(cdata, item_id);
}

/* Returns effective Head item_rec (NULL when Hide Helmet!) for Hair1-under-Hat (0x02072f84)
 * and Full-Face Helmet Face-Hide (ov017@0x021b4690). */
__attribute__((section(".mod2.text")))
u8 *tm140_vis_head_rec(s32 pid, u8 *real_head_rec) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0) return real_head_rec;
    s16 th = g_tm.slots[pidx][4];
    if (th == TM_HIDE_HELM) return (u8 *)0;
    if (th > 0 && *(const s16 *)((u8 *)g_tm_vis[pidx][4].rec + 0x18) == th) {
        return (u8 *)g_tm_vis[pidx][4].rec;
    }
    return real_head_rec;
}

/* Called at ARM9@0x02073038 (slot 5 Arms in load_vis_b):
 * Returns effective Torso item_rec if effective Arms is bare, else NULL (keep gloved Arms). */
__attribute__((section(".mod2.text")))
u8 *tm140_vis_arms_torso_rec(s32 pid, u8 *real_torso_rec, s16 real_save_arms) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0) {
        return (real_save_arms < 0 || real_save_arms == 0x1f4a) ? real_torso_rec : (u8 *)0;
    }
    /* Gloved transmog -> NOT bare */
    if (g_tm.slots[pidx][5] > 0) return (u8 *)0;
    /* Real gloves equipped -> NOT bare */
    if (real_save_arms >= 0 && real_save_arms != 0x1f4a) return (u8 *)0;
    /* Bare arms -> use transmogged Torso rec if cached, else real Torso rec */
    s16 tt = g_tm.slots[pidx][2];
    if (tt > 0 && *(const s16 *)((u8 *)g_tm_vis[pidx][0].rec + 0x18) == tt) {
        return (u8 *)g_tm_vis[pidx][0].rec;
    }
    return real_torso_rec;
}

/* Called at ov025@0x021e6444 (Battle Whip/Bow animated weapon):
 * Substitutes transmogged Weapon item_rec if weapon type matches real_wpn_rec. */
__attribute__((section(".mod2.text")))
u8 *tm140_battle_weap_rec(s32 pid, u8 *real_wpn_rec) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0 || !valid_ptr(real_wpn_rec)) return real_wpn_rec;
    s16 tw = g_tm.slots[pidx][0];
    if (tw <= 0 || *(const s16 *)((u8 *)g_tm_vis[pidx][5].rec + 0x18) != tw) return real_wpn_rec;
    const u32 *rdef = *(const u32 *const *)(real_wpn_rec + 0);
    if (!valid_ptr(rdef)) return real_wpn_rec;
    if (((rdef[1] >> 12) & 0x0fu) != ((g_tm_vis[pidx][5].def_w1 >> 12) & 0x0fu)) return real_wpn_rec;
    return (u8 *)g_tm_vis[pidx][5].rec;
}

/* ============================================================================
 * 3. ov023 High-Poly 3D Preview Pipeline (Camp, Equip, Status, Transmog Live Hover)
 * ============================================================================ */

__attribute__((section(".mod3.text")))
static s16 ov23_cand_for(s32 pid, s32 pidx, u32 cat) {
    if (g_tm.in_ov5 && g_tm.hover_active && (s32)g_tm.hover_pid == pid && (u32)g_tm.hover_cat == cat) {
        return g_tm.hover_item;
    }
    return g_tm.slots[pidx][cat];
}

__attribute__((section(".mod3.text")))
void tm140_ov23_apply_vis10(s32 pid, s16 *out10, const s16 *save_eq, const u8 *item_db) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0 || !valid_ptr(out10) || !valid_ptr(save_eq)) return;
    u8 *cd = get_live_cdata(pid);
    /* Exclude ov009 Character Creator / Makeover temporary preview cdata! */
    if (!valid_ptr(cd) || (const u8 *)save_eq != cd + 0x488u) return;

    u32 sex = (u32)(cd[0x49c] & 1u);
    s16 real_wpn = save_eq[7];
    s16 real_shd = save_eq[8];
    u32 real_wtype = 0u;
    if (real_wpn > 0 && valid_ptr(item_db)) {
        const u8 *rrec = ARM9_GET_ITEM_DEF(item_db, real_wpn);
        if (valid_ptr(rrec)) {
            const u32 *rdef = *(const u32 *const *)(rrec + 0);
            if (valid_ptr(rdef)) real_wtype = (rdef[1] >> 12) & 0x0fu;
        }
    }

    for (u32 v = 0u; v < 7u; v++) {
        u32 cat = g_vis_to_cat[v];
        u32 oi = g_vis_to_out[v];
        s16 tid = ov23_cand_for(pid, pidx, cat);
        if (tid == TM_NONE) continue;
        if (cat == 4u && tid == TM_HIDE_HELM) {
            out10[7] = -1;
            continue;
        }
        if (cat == 1u && real_shd <= 0) continue;
        if (cat == 0u && real_wpn <= 0) continue;
        if (valid_ptr(item_db)) {
            const u8 *trec = ARM9_GET_ITEM_DEF(item_db, tid);
            if (!valid_ptr(trec)) continue;
            const u32 *tdef = *(const u32 *const *)(trec + 0);
            if (!valid_ptr(tdef)) continue;
            if (((tdef[1] >> (27u + sex)) & 1u) == 0u) {
                if (g_tm.slots[pidx][cat] == tid) g_tm.slots[pidx][cat] = TM_NONE;
                continue;
            }
            if (cat == 0u && (real_wtype == 0u || ((tdef[1] >> 12) & 0x0fu) != real_wtype)) continue;
        }
        out10[oi] = tid;
    }

    /* Companion bare-sleeve Arms when effective Arms is bare */
    s16 eff_arms = ov23_cand_for(pid, pidx, 5u);
    if (eff_arms == TM_NONE && (save_eq[4] < 0 || save_eq[4] == 0x1f4a)) {
        s16 eff_torso = out10[0];
        if (eff_torso >= 13000 && eff_torso < 14000) {
            out10[5] = (s16)(14000 + (eff_torso - 13000));
        }
    }
}

/* Returns -1 if effective visual Arms is bare in ov023 (use Torso sleeve), else 1 (gloved) */
__attribute__((section(".mod3.text")))
s32 tm140_ov23_arms_is_bare(s32 pid, const s16 *save_eq) {
    tm_ensure_init();
    if (!valid_ptr(save_eq)) return -1;
    s32 pidx = pid_to_idx(pid);
    u8 *cd = (pidx >= 0) ? get_live_cdata(pid) : (u8 *)0;
    if (pidx < 0 || !valid_ptr(cd) || (const u8 *)save_eq != cd + 0x488u) {
        return (save_eq[4] < 0 || save_eq[4] == 0x1f4a) ? -1 : 1;
    }
    s16 eff_arms = ov23_cand_for(pid, pidx, 5u);
    if (eff_arms > 0) return 1;
    return (save_eq[4] < 0 || save_eq[4] == 0x1f4a) ? -1 : 1;
}

/* ============================================================================
 * 4. ov002 Camp -> Misc -> Transmog & v139 Makeover Sex-Change Synergy
 * ============================================================================ */

const char *tm140_ov2_misc_str(void *msg_mgr, s32 str_id) {
    u32 multi = ARM9_IS_MULTI(ARM9_GET_NET());
    if (!multi) {
        if (str_id == 4009) return "Transmog";
        if (str_id == 4028) {
            return is_french()
                ? "Modifier l<1>apparence de votre <'e>quipement."
                : "Change the appearance of your equipment.";
        }
    }
    if (str_id == 1500 && g_tm.mode) {
        return "Transmog";
    }
    return ARM9_MSG_LOOKUP(msg_mgr, str_id);
}

/* Called on ov002 Misc case 8.
 * Returns 2 if multiplayer (caller jumps to vanilla 0x021664d0 Call to Arms),
 * 1 if launched solo Hero (caller jumps to 0x02166460), 0 if opening State 2 picker (0x0216659c). */
u32 tm140_ov2_misc_select(u8 *camp_ctx, u8 *field_mgr) {
    if (ARM9_IS_MULTI(ARM9_GET_NET())) return 2u;
    tm_ensure_init();
    ARM9_PLAY_SFX(SFX_CONFIRM_PTR, 1u, 0u);
    g_tm.mode = 1u;
    s32 pcnt = (s32)(*(const s8 *)(camp_ctx + 0x1c73));
    if (pcnt <= 1) {
        u8 *gs = ARM9_GET_GS();
        u32 hero = valid_ptr(gs) ? ARM9_GET_HERO_PID(gs) : 0u;
        OV17_LAUNCH_SUB(field_mgr, 3u, hero);
        return 1u;
    }
    /* Transition cleanly from Misc (0x15) to 6-party Equip character picker (0x02) */
    camp_ctx[0xf80] = (u8)(*(const u32 *)(camp_ctx + 0x1bb8));
    *(u32 *)(camp_ctx + 0x247c) &= ~4u;
    *(u32 *)(camp_ctx + 0x1bb8) = 2u;
    *(u32 *)(camp_ctx + 0x1bc0) = 0u;
    return 0u;
}

void tm140_ov2_clear_mode(void) {
    g_tm.mode = 0u;
}

/* Called right after v139 Makeover commits a character's new appearance/sex in ov009 */
void tm140_on_sex_change(s32 pid, u32 new_sex) {
    tm_ensure_init();
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0) return;
    for (u32 v = 0u; v < 7u; v++) {
        u32 cat = g_vis_to_cat[v];
        s16 tid = g_tm.slots[pidx][cat];
        if (tid <= 0 || tid == TM_HIDE_HELM) continue;
        if (*(const s16 *)((u8 *)g_tm_vis[pidx][v].rec + 0x18) == tid) {
            if (((g_tm_vis[pidx][v].def_w1 >> (27u + new_sex)) & 1u) == 0u) {
                g_tm.slots[pidx][cat] = TM_NONE;
                vis_clear_slot(&g_tm_vis[pidx][v]);
            }
        }
    }
}

/* ============================================================================
 * 5. ov005 Transmog UI (.ov5 @ 0x0215CE20, 157 KiB free headroom!)
 * ============================================================================ */

__attribute__((section(".ov5.data"))) static s16 g_tm5_ids[272] = {0};
__attribute__((section(".ov5.data"))) static u16 g_tm5_cnt = 0u;
__attribute__((section(".ov5.data"))) static u8  g_tm5_did_init = 0u;
__attribute__((section(".ov5.data"))) static s8  g_tm5_hover_pending = 0;
__attribute__((section(".ov5.data"))) static s8  g_tm5_last_sel = -1;
__attribute__((section(".ov5.data"))) static u8  g_tm5_last_tab = 0xffu;
__attribute__((section(".ov5.data"))) static s8  g_tm5_last_page = -1;

__attribute__((section(".ov5.text"), noinline))
static u8 *tm5_get_ctrl(void) {
    u8 *fctx = OV17_FIELD_CTX();
    if (!valid_ptr(fctx)) return (u8 *)0;
    u8 *task = *(u8 **)(fctx + 0x3708);
    if (!valid_ptr(task)) return (u8 *)0;
    u8 *ctrl = OV17_GET_CTRL(task);
    return valid_ptr(ctrl) ? ctrl : (u8 *)0;
}

__attribute__((section(".ov5.text"), noinline))
static s32 tm5_get_pid(void) {
    u8 *ctrl = tm5_get_ctrl();
    if (!valid_ptr(ctrl)) return 0;
    return (s32)(*(const u32 *)(ctrl + 0x4fc));
}

__attribute__((section(".ov5.text"), noinline))
static void tm5_req_3d_reload(void) {
    u8 *ctrl = tm5_get_ctrl();
    if (!valid_ptr(ctrl)) return;
    u16 fl = *(u16 *)(ctrl + 0x634);
    if ((fl & 0x0cu) == 0u) {
        *(u16 *)(ctrl + 0x634) = (u16)(fl | 4u);
        g_tm5_hover_pending = 0;
    } else {
        g_tm5_hover_pending = 1;
    }
}

__attribute__((section(".ov5.text"), noinline))
static int tm5_equipped_on_party(s16 item_id) {
    const volatile u8 *side = SIDE_PTR;
    u32 n = (side[7] == 1u && side[6] >= 1u && side[6] <= 6u) ? side[6] : 0u;
    for (u32 i = 0u; i < n; i++) {
        u8 *cd = get_live_cdata((s32)side[i]);
        if (!valid_ptr(cd)) continue;
        const s16 *se = (const s16 *)(cd + 0x488);
        for (u32 k = 0u; k < 9u; k++) {
            if (k == 2u || k == 3u) continue;
            if (se[k] == item_id) return 1;
        }
    }
    return 0;
}

/* Scan parsed item_db struct (at eq_ctx + 0xdf4: +0=u16 count, +0x0c=item_rec* recs)
 * for unlocked Wardrobe items matching target_pid's sex (and equipped weapon family on Tab 0). */
__attribute__((section(".ov5.text"), noinline))
static u32 tm5_scan_tab(u8 *eq_ctx, u32 tab, int write_list) {
    if (tab >= 7u) {
        if (write_list) g_tm5_cnt = 0u;
        return 0u;
    }
    const u8 *item_db = *(const u8 *const *)(eq_ctx + 0xdf4);
    if (!valid_ptr(item_db)) {
        if (write_list) g_tm5_cnt = 0u;
        return 0u;
    }
    const u8 *recs = *(const u8 *const *)(item_db + 0x0c);
    u32 cnt = *(const u16 *)(item_db + 0);
    if (!valid_ptr(recs) || cnt == 0u || cnt > 2048u) {
        if (write_list) g_tm5_cnt = 0u;
        return 0u;
    }
    s32 pid = tm5_get_pid();
    u8 *cd = get_live_cdata(pid);
    if (!valid_ptr(cd)) {
        if (write_list) g_tm5_cnt = 0u;
        return 0u;
    }

    u32 sex = (u32)(cd[0x49c] & 1u);
    u32 want_cat = g_tab_to_cat[tab];
    u32 want_wtype = 0u;
    if (tab == 0u) {
        s16 real_wpn = *(const s16 *)(cd + 0x496);
        if (real_wpn <= 0) {
            if (write_list) g_tm5_cnt = 0u;
            return 0u;
        }
        const u8 *rrec = ARM9_GET_ITEM_DEF(item_db, real_wpn);
        if (!valid_ptr(rrec)) {
            if (write_list) g_tm5_cnt = 0u;
            return 0u;
        }
        const u32 *rdef = *(const u32 *const *)(rrec + 0);
        if (!valid_ptr(rdef)) {
            if (write_list) g_tm5_cnt = 0u;
            return 0u;
        }
        want_wtype = (rdef[1] >> 12) & 0x0fu;
        if (want_wtype == 0u) {
            if (write_list) g_tm5_cnt = 0u;
            return 0u;
        }
    }

    u8 *fmgr = ARM9_FLAG_MGR();
    u32 out_n = 0u;

    for (u32 i = 0u; i < cnt; i++) {
        const u32 *rw = (const u32 *)(recs + (i << 5));
        if ((rw[2] & 0x0fu) != want_cat) continue;
        u32 ward_id = (rw[3] >> 12) & 0x7ffu;
        if (ward_id == 0u) continue;
        s16 iid = *(const s16 *)((const u8 *)rw + 0x18);
        if (iid <= 0) continue;

        const u32 *dw = (const u32 *)rw[0];
        if (!valid_ptr(dw)) continue;

        /* Must match character sex (vocation ignored!) */
        if (((dw[1] >> (27u + sex)) & 1u) == 0u) continue;
        /* Weapon tab: must match equipped weapon family */
        if (tab == 0u && (((dw[1] >> 12) & 0x0fu) != want_wtype)) continue;
        /* Must be unlocked in Wardrobe ("Armoire") OR currently worn by active party */
        u32 unlocked = valid_ptr(fmgr) ? ARM9_IS_FLAG(fmgr, fmgr + 0x8c, 0x0c76u + ward_id) : 0u;
        if (!unlocked && !tm5_equipped_on_party(iid)) continue;

        if (write_list && out_n < 272u) {
            g_tm5_ids[out_n] = iid;
        }
        out_n++;
    }
    if (write_list) g_tm5_cnt = (u16)out_n;
    return out_n;
}

__attribute__((section(".ov5.text"), noinline))
static void tm5_rebuild_all_pages(u8 *eq_ctx) {
    for (u32 t = 0u; t < 8u; t++) {
        u32 n = tm5_scan_tab(eq_ctx, t, 0);
        u32 pages = (n == 0u) ? 1u : ((n + 15u) >> 4);
        if (pages > 17u) pages = 17u;
        eq_ctx[0x3df4u + t] = (u8)pages;
        eq_ctx[0x3dfcu + t] = 0u;
    }
}

/* Recompute vanilla Equipment Bag page counts when toggling START back from Transmog -> Equip */
__attribute__((section(".ov5.text"), noinline))
static void tm5_restore_vanilla_pages(u8 *eq_ctx) {
    typedef s32 (*fn_bag_cnt_t)(void *eq_bag, u32 bag_cat);
    u8 *gs = ARM9_GET_GS();
    u8 *inv = valid_ptr(gs) ? ARM9_GET_INV(gs) : (u8 *)0;
    for (u32 t = 0u; t < 8u; t++) {
        u32 n = 0u;
        if (valid_ptr(inv)) {
            s32 c = ((fn_bag_cnt_t)0x0207c648)(inv + 0x1d4, g_tab_to_cat[t]);
            if (c > 0) n = (u32)c;
        }
        u32 pages = (n == 0u) ? 1u : ((n + 15u) >> 4);
        if (pages > 17u) pages = 17u;
        eq_ctx[0x3df4u + t] = (u8)pages;
        eq_ctx[0x3dfcu + t] = 0u;
    }
}

/* Hook: end of ov005 init (0x02154160) */
__attribute__((section(".ov5.text")))
void tm5_on_init(u8 *eq_ctx) {
    tm_ensure_init();
    g_tm.in_ov5 = g_tm.mode;
    g_tm.mode = 0u;
    g_tm.hover_active = 0u;
    g_tm5_did_init = 0u;
    g_tm5_hover_pending = 0;
    g_tm5_last_sel = -1;
    g_tm5_last_tab = 0xffu;
    g_tm5_last_page = -1;
    (void)eq_ctx;
}

/* Hook: ov005 teardown (0x02154198) */
__attribute__((section(".ov5.text")))
void tm5_on_teardown(void) {
    g_tm.mode = 0u;
    g_tm.in_ov5 = 0u;
    g_tm.hover_active = 0u;
    g_tm5_did_init = 0u;
    g_tm5_hover_pending = 0;
}

/* Hook: ov005 per-frame tick (0x02154de8) -> first-frame init, START live toggle & deferred hover 3D preview */
__attribute__((section(".ov5.text")))
void tm5_on_tick(u8 *eq_ctx) {
    if (!valid_ptr(eq_ctx)) return;

    /* Complete Transmog Mode init on the first tick after item_db (+0xdf4) is populated */
    if (g_tm.in_ov5 && !g_tm5_did_init && valid_ptr(*(void **)(eq_ctx + 0xdf4))) {
        g_tm5_did_init = 1u;
        tm5_rebuild_all_pages(eq_ctx);
        eq_ctx[0x3dbd] = 0u;
        OV5_REFRESH_EQ_ICN(eq_ctx);
        OV5_FILL_GRID_ORIG(eq_ctx);
        *(u32 *)(eq_ctx + 0x3dcc) |= 0x360u;
        OV5_UPDATE_CARD(eq_ctx, tm5_get_pid(), 1u);
    }

    u8 st = eq_ctx[0x3db8];

    /* Deferred smooth 3D hover preview reload once previous async load completes */
    if (g_tm.in_ov5 && g_tm5_hover_pending) {
        tm5_req_3d_reload();
    }

    /* START button (0x008) toggles live between Equip Mode and Transmog Mode in browse states */
    if ((st == 0u || st == 2u || st == 3u || st == 4u) && valid_ptr(*(void **)(eq_ctx + 0xdf4)) &&
        ARM9_KEY_TRIG(INPUT_MGR_PTR, 8u)) {
        tm_ensure_init();
        g_tm.in_ov5 = g_tm.in_ov5 ? 0u : 1u;
        g_tm5_did_init = g_tm.in_ov5;
        g_tm.hover_active = 0u;
        g_tm5_hover_pending = 0;
        g_tm5_last_sel = -1;
        g_tm5_last_tab = 0xffu;
        ARM9_PLAY_SFX(SFX_CONFIRM_PTR, 1u, 0u);
        if (g_tm.in_ov5) {
            tm5_rebuild_all_pages(eq_ctx);
        } else {
            tm5_restore_vanilla_pages(eq_ctx);
        }
        eq_ctx[0x3dbd] = 0u;
        OV5_REFRESH_EQ_ICN(eq_ctx);
        OV5_FILL_GRID_ORIG(eq_ctx);
        *(u32 *)(eq_ctx + 0x3dcc) |= 0x360u;
        OV5_UPDATE_CARD(eq_ctx, tm5_get_pid(), 1u);
        tm5_req_3d_reload();
    }
}

/* Hook: ov005 4x4 grid builder (0x021555c0). Returns 1 if handled in Transmog Mode, 0 for vanilla. */
__attribute__((section(".ov5.text")))
u32 tm5_fill_grid(u8 *eq_ctx) {
    if (!g_tm.in_ov5 || !valid_ptr(eq_ctx)) return 0u;
    u32 tab = eq_ctx[0x3dbc];
    u32 n = tm5_scan_tab(eq_ctx, tab, 1);
    u32 pages = (n == 0u) ? 1u : ((n + 15u) >> 4);
    if (pages > 17u) pages = 17u;
    eq_ctx[0x3df4u + tab] = (u8)pages;
    s8 page = *(s8 *)(eq_ctx + 0x3dbd);
    if (page < 0 || (u32)page >= pages) {
        page = 0;
        eq_ctx[0x3dbd] = 0u;
    }

    u32 base_idx = (u32)page << 4;
    u8 *slots = eq_ctx + 0x2d90u;
    for (u32 k = 0u; k < 16u; k++) {
        u8 *sl = slots + ((8u + k) * 0x1cu);
        s16 iid = (base_idx + k < n && base_idx + k < 272u) ? g_tm5_ids[base_idx + k] : TM_NONE;
        *(s16 *)(sl + 0) = iid;
        sl[2] = (iid > 0) ? 1u : 0u;
        s16 cached = *(const s16 *)(sl + 0x18);
        sl[3] = (iid == cached) ? 1u : 0u;
    }
    return 1u;
}

/* Hook: all 6 BL 0x02052e24 sites in ov005 */
__attribute__((section(".ov5.text")))
s16 *tm5_get_eq_save_arr(u8 *actor) {
    if (!g_tm.in_ov5 || !valid_ptr(actor)) return ARM9_GET_EQ_ARR(actor);
    tm_ensure_init();
    s16 *real = ARM9_GET_EQ_ARR(actor);
    u8 *cd = ARM9_GET_CHAR(actor);
    s32 pid = valid_ptr(cd) ? (s32)(*(const s16 *)(cd + 0x568)) : -1;
    s32 pidx = pid_to_idx(pid);
    if (pidx < 0 || !valid_ptr(real)) return real;

    /* save_eq layout: 0=Torso(cat2), 1=Legs(cat3), 2=Face, 3=Hair, 4=Arm(cat5),
     *                 5=Feet(cat6),  6=Head(cat4), 7=Wpn(cat0), 8=Shd(cat1), 9=Acc */
    static const u8 save_to_cat[10] = {2u, 3u, 0xffu, 0xffu, 5u, 6u, 4u, 0u, 1u, 0xffu};
    for (u32 i = 0u; i < 10u; i++) {
        u8 c = save_to_cat[i];
        if (c == 0xffu) {
            g_tm.fake_save[i] = (i == 2u || i == 3u) ? real[i] : TM_NONE;
        } else {
            s16 v = g_tm.slots[pidx][c];
            g_tm.fake_save[i] = (v == TM_HIDE_HELM) ? TM_NONE : v;
        }
    }
    return g_tm.fake_save;
}

/* Hook: ov005@0x0215afd8 ("Nothing Equipped" label lookup in 0x0215ae7c; slot_tab = sb 0..7) */
__attribute__((section(".ov5.text")))
const char *tm5_empty_slot_str(void *msg_mgr, s32 str_id, u32 slot_tab) {
    if (!g_tm.in_ov5) return ARM9_MSG_LOOKUP(msg_mgr, str_id);
    u32 fr = is_french();
    if (slot_tab == 2u) {
        s32 pidx = pid_to_idx(tm5_get_pid());
        if (pidx >= 0 && g_tm.slots[pidx][4] == TM_HIDE_HELM) {
            return fr ? "Casque masqu<'e>" : "Helmet Hidden";
        }
    }
    if (slot_tab == 7u) {
        return fr ? "Indisponible" : "Not available";
    }
    return fr ? "Apparence normale" : "Default Look";
}

/* Hook: ARM9_CAN_EQUIP (0x020dd4d4) at ov005@0x0215a020, 0x0215ad84, 0x0215bff8 */
__attribute__((section(".ov5.text")))
u32 tm5_can_equip_ui(s32 pid, const void *item_rec) {
    if (g_tm.in_ov5) return 0u; /* All filtered Wardrobe items are selectable & bright */
    return ARM9_CAN_EQUIP(pid, item_rec);
}

/* Hook: State 5 (Action Popup) entry checks at ov005@0x02156468, 0x021575ec, 0x021578e0.
 * Returns >= 0 to allow opening popup, < 0 to reject. */
__attribute__((section(".ov5.text")))
s32 tm5_allow_state5(s32 slot_idx, s16 item_id) {
    if (!g_tm.in_ov5) return (s32)item_id;
    if (slot_idx >= 0 && slot_idx < 7) return 1; /* Top slots 0..6 always open (Hide Helmet / Clear All) */
    if (slot_idx == 7) return -1;               /* Tab 7 Accessory disabled in Transmog Mode */
    return (s32)item_id;                        /* Grid cells 8..23 require a valid item */
}

/* Hook: Action Popup row count (ov005@0x02159928 & 0x02159a84) */
__attribute__((section(".ov5.text")))
u32 tm5_popup_rows(u8 *eq_ctx) {
    s8 sel = *(const s8 *)(eq_ctx + 0x3dbb);
    if (!g_tm.in_ov5) {
        return (sel >= 0 && sel < 8) ? 3u : 4u;
    }
    if (sel >= 8) return 2u;       /* Apply / Cancel */
    if (sel == 2) return 4u;       /* Hide|Show Helmet / Clear Transmog / Clear All / Cancel */
    return 3u;                     /* Clear Transmog / Clear All / Cancel */
}

/* Hook: Action Popup label strings (ov005@0x02159aec) */
__attribute__((section(".ov5.text")))
const char *tm5_popup_label(void *msg_mgr, s32 orig_id, u8 *eq_ctx, u32 row) {
    if (!g_tm.in_ov5) return ARM9_MSG_LOOKUP(msg_mgr, orig_id);
    u32 fr = is_french();
    s8 sel = *(const s8 *)(eq_ctx + 0x3dbb);
    if (sel >= 8) {
        if (row == 0u) return fr ? "Appliquer" : "Apply";
        return fr ? "Annuler" : "Cancel";
    }
    if (sel == 2) {
        s32 pidx = pid_to_idx(tm5_get_pid());
        int hidden = (pidx >= 0 && g_tm.slots[pidx][4] == TM_HIDE_HELM);
        if (row == 0u) {
            if (hidden) return fr ? "Afficher le casque" : "Show Helmet";
            return fr ? "Masquer le casque" : "Hide Helmet";
        }
        if (row == 1u) return fr ? "Retirer transmog" : "Clear Transmog";
        if (row == 2u) return fr ? "Tout retirer" : "Clear All";
        return fr ? "Annuler" : "Cancel";
    }
    if (row == 0u) return fr ? "Retirer transmog" : "Clear Transmog";
    if (row == 1u) return fr ? "Tout retirer" : "Clear All";
    return fr ? "Annuler" : "Cancel";
}

/* Hook: Action Popup confirm (ov005@0x02159040). Returns 1 if handled in Transmog Mode, 0 for vanilla. */
__attribute__((section(".ov5.text")))
u32 tm5_popup_confirm(u8 *eq_ctx) {
    if (!g_tm.in_ov5 || !valid_ptr(eq_ctx)) return 0u;
    tm_ensure_init();
    s8 sel = *(const s8 *)(eq_ctx + 0x3dbb);
    s8 row = *(const s8 *)(eq_ctx + 0x3dde);
    u32 tab = eq_ctx[0x3dbc];
    s32 pid = tm5_get_pid();
    s32 pidx = pid_to_idx(pid);
    int changed = 0;

    if (pidx >= 0) {
        if (sel >= 8 && sel < 24) {
            /* Grid item: row 0 = Apply, row 1 = Cancel */
            if (row == 0 && tab < 7u) {
                s16 iid = *(const s16 *)(eq_ctx + 0x2d90u + ((u32)sel * 0x1cu));
                if (iid > 0) {
                    g_tm.slots[pidx][g_tab_to_cat[tab]] = iid;
                    changed = 1;
                }
            }
        } else if (sel == 2) {
            /* Head top box: 0 = Hide/Show Helmet, 1 = Clear Transmog, 2 = Clear All, 3 = Cancel */
            if (row == 0) {
                g_tm.slots[pidx][4] = (g_tm.slots[pidx][4] == TM_HIDE_HELM) ? TM_NONE : TM_HIDE_HELM;
                changed = 1;
            } else if (row == 1) {
                g_tm.slots[pidx][4] = TM_NONE;
                changed = 1;
            } else if (row == 2) {
                for (u32 c = 0u; c < 8u; c++) g_tm.slots[pidx][c] = TM_NONE;
                changed = 1;
            }
        } else if (sel >= 0 && sel < 7) {
            /* Other top box: 0 = Clear Transmog, 1 = Clear All, 2 = Cancel */
            if (row == 0) {
                g_tm.slots[pidx][g_tab_to_cat[(u32)sel]] = TM_NONE;
                changed = 1;
            } else if (row == 1) {
                for (u32 c = 0u; c < 8u; c++) g_tm.slots[pidx][c] = TM_NONE;
                changed = 1;
            }
        }
    }

    if (changed) {
        g_tm.hover_active = 0u;
        g_tm5_last_sel = -1;
        OV5_REFRESH_EQ_ICN(eq_ctx);
        *(u32 *)(eq_ctx + 0x3dcc) |= 0x220u;
        OV5_UPDATE_CARD(eq_ctx, pid, 1u);
        tm5_req_3d_reload();
    }

    /* Close popup cleanly (state 5 -> cancel/return to browse state) */
    eq_ctx[0x3ddf] = 4u;
    eq_ctx[0x3ddc] = 0u;
    return 1u;
}

/* Hook: ov005@0x021551fc (cursor / detail card update) -> live 3D hover try-on preview! */
__attribute__((section(".ov5.text")))
void tm5_on_cursor(u8 *eq_ctx, s32 pid) {
    if (!g_tm.in_ov5 || !valid_ptr(eq_ctx)) return;
    s8 sel = *(const s8 *)(eq_ctx + 0x3dbb);
    u8 tab = eq_ctx[0x3dbc];
    s8 page = *(const s8 *)(eq_ctx + 0x3dbd);
    if (sel == g_tm5_last_sel && tab == g_tm5_last_tab && page == g_tm5_last_page) return;
    g_tm5_last_sel = sel;
    g_tm5_last_tab = tab;
    g_tm5_last_page = page;

    u8 new_active = 0u;
    s16 new_item = TM_NONE;
    if (sel >= 8 && sel < 24 && tab < 7u) {
        s16 iid = *(const s16 *)(eq_ctx + 0x2d90u + ((u32)sel * 0x1cu));
        if (iid > 0) {
            new_active = 1u;
            new_item = iid;
        }
    }
    if (new_active != g_tm.hover_active ||
        (new_active && (g_tm.hover_item != new_item || g_tm.hover_cat != g_tab_to_cat[tab] || (s32)g_tm.hover_pid != pid))) {
        g_tm.hover_active = new_active;
        g_tm.hover_pid = (u8)pid;
        g_tm.hover_cat = (tab < 7u) ? g_tab_to_cat[tab] : 7u;
        g_tm.hover_item = new_item;
        tm5_req_3d_reload();
    }
}

/* Hook: ov005@0x021551d4 (Y character switch) -> rebuild Wardrobe grid for new character! */
__attribute__((section(".ov5.text")))
void tm5_on_char_switch(u8 *eq_ctx) {
    if (!g_tm.in_ov5 || !valid_ptr(eq_ctx)) return;
    g_tm.hover_active = 0u;
    g_tm5_hover_pending = 0;
    g_tm5_last_sel = -1;
    g_tm5_last_tab = 0xffu;
    tm5_rebuild_all_pages(eq_ctx);
    eq_ctx[0x3dbd] = 0u;
    OV5_FILL_GRID_ORIG(eq_ctx);
    *(u32 *)(eq_ctx + 0x3dcc) |= 0x260u;
}

/* ============================================================================
 * Exported Symbol Table (.start @ 0x027C6100)
 * ============================================================================ */

extern u8 __tm_bss_start[];
extern u8 __tm_bss_end[];
extern u8 __vis_bss_start[];
extern u8 __vis_bss_end[];

__attribute__((section(".start"), used))
const u32 transmog140_api[] = {
    0x30343154u, /* 'T140' magic */
    (u32)tm140_save_pack,
    (u32)tm140_load_unpack,
    (u32)tm140_ov17_extract_vis,
    (u32)tm140_vis11_build,
    (u32)tm140_vis_find_rec,
    (u32)tm140_vis_head_rec,
    (u32)tm140_vis_arms_torso_rec,
    (u32)tm140_battle_weap_rec,
    (u32)tm140_ov23_apply_vis10,
    (u32)tm140_ov23_arms_is_bare,
    (u32)tm140_ov2_misc_str,
    (u32)tm140_ov2_misc_select,
    (u32)tm140_ov2_clear_mode,
    (u32)tm140_on_sex_change,
    (u32)tm5_on_init,
    (u32)tm5_on_teardown,
    (u32)tm5_on_tick,
    (u32)tm5_fill_grid,
    (u32)tm5_get_eq_save_arr,
    (u32)tm5_empty_slot_str,
    (u32)tm5_can_equip_ui,
    (u32)tm5_allow_state5,
    (u32)tm5_popup_rows,
    (u32)tm5_popup_label,
    (u32)tm5_popup_confirm,
    (u32)tm5_on_cursor,
    (u32)tm5_on_char_switch,
    (u32)&g_tm,
    (u32)&g_tm_vis,
    (u32)__tm_bss_start,
    (u32)__tm_bss_end,
    (u32)__vis_bss_start,
    (u32)__vis_bss_end,
};
