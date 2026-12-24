/* Water Mod v142 — Battle Buff HUD Timing Synchronization + 6-Ally Battle Parity Helpers.
 *
 * Linked into extended autoload[7] (0x027CD000..0x027D4000, +28 KiB, zero overlap):
 *   - `.text` / `.rodata` @ 0x027CD000..0x027CF000 (8 KiB immutable resident code + trampolines)
 *   - `.bss`              @ 0x027CF000..0x027D4000 (20 KiB zero-initialized runtime state,
 *     registered in audit_memory_map.py RUNTIME_ZERO_BUFFERS)
 *
 * Part A — Battle Buff HUD Timing Sync (Two-Level Snapshot Mirror):
 *   DQ9 resolves the ENTIRE round up-front in State 17 (ov024), mutating live actor->status
 *   straight to end-of-round before ov025 loads to play Action #0. This engine captures the
 *   pre-round state into disp_snap[16][0x80], records sparse post-event snapshots per
 *   ResultNode (ov000@0x0215CCBC) and per ActionRecord end (ov000@0x02157E10), and commits
 *   each change into disp_snap[] at the exact visual impact (ov025@0x021DAD9C) and action
 *   advance (ov025@0x021DEF38), resetting sync_mode = 0 on leaving State 8 (ov000@0x02160D80
 *   & ov025@0x021DB7F8). All 12 water/btl{1..6}_{fr,en}.bin bundles redirect only their 4
 *   already-relocated BL instructions (0x23D8, 0x247C, 0x2A04, 0x2A2C) to our proxy getters.
 *
 * Part B — 6-Ally Battle Parity Helpers:
 *   - Co-op Coup de Grace 4-participant collector (works for 4..6 living allies & Ally 5/6 initiator)
 *   - Active party CdG ready counter (all 6 allies)
 *   - Electro Light full-party level sum (all 6 allies)
 *   - ov025 6-ally plural message grammar counter (no stack overflow on sp+0x5d)
 *   - Safe 4-slot urgency-prioritized Tactics AI / Guest AI wrapper (zero stack overflow on ov024 AI!)
 *   - Safe Back Atcha / Deflect / Mist Me extension slots for Allies 5, 6 & Guest (eliminates sl+0x65/7a OOB!)
 */

typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

typedef u8 *(*fn_get_gs_t)(void);
typedef u8 *(*fn_get_actor_t)(void *gs, u32 pid);
typedef s32 (*fn_get_ally_list_t)(void *ctx, s16 *out, s32 max_cnt, u32 flags);
typedef u8 *(*fn_ctx_get_actor_t)(void *ctx, s32 pid);
typedef u32 (*fn_get_level_t)(void *actor);
typedef u8 *(*fn_ov25_get_ui_t)(void *ui_mgr, u32 pid);
typedef u32 (*fn_actor_active_t)(void *bm_list, u32 pid);
typedef u8 *(*fn_field_ctx_t)(void);
typedef u8 *(*fn_ov17_bm_t)(void *sub);
typedef u8 *(*fn_ov0_get_mgr_t)(void);
typedef u8 *(*fn_ov0_get_ui_t)(void *mgr);
typedef u32 (*fn_udiv_t)(u32 num, u32 den);

#define ARM9_UDIV           ((fn_udiv_t)0x0200cf44)
#define ARM9_GET_GS         ((fn_get_gs_t)0x0200f398)
#define ARM9_GET_ACTOR      ((fn_get_actor_t)0x0200ff2c)
#define ARM9_GET_LEVEL      ((fn_get_level_t)0x0202054c)
#define ARM9_ACTOR_ACTIVE   ((fn_actor_active_t)0x020a35f0)
#define OV0_GET_ACTOR       ((fn_ctx_get_actor_t)0x021536e0)
#define OV0_ALLY_LIST_ORIG  ((fn_get_ally_list_t)0x023d9840)
#define OV0_GET_BMGR        ((fn_ov0_get_mgr_t)0x02160130)
#define OV0_GET_UI_MGR      ((fn_ov0_get_ui_t)0x02160f08)
#define OV17_FIELD_CTX      ((fn_field_ctx_t)0x0218b5b0)
#define OV17_GET_BM_LIST    ((fn_ov17_bm_t)0x021b8478)
#define OV25_GET_UI_REC     ((fn_ov25_get_ui_t)0x021dafd0)

#define SIDE_PTR            ((const volatile u8 *)0x023dbf00)

#define NUM_SLOTS           16u
#define MAX_RES_NODES       360u
#define MAX_ACT_RECS        72u
#define SNAP_POOL_CAP       256u
#define SNAP_NONE           0xffffu

/* 56-byte sparse status snapshot (covers every field read by party6_battle_buffs) */
typedef struct {
    u16 hp;
    u16 bits22;
    u32 flags1;
    u32 flags2;
    u32 stages58;
    u8  tension;
    u8  slot;
    u8  act_idx;
    u8  counters[35]; /* +0x5C .. +0x7E inclusive */
    u16 next_idx;
} compact_snap_t;

/* Complete 20 KiB BSS state (0x027CF000..0x027D4000) */
typedef struct {
    u8             disp_snap[NUM_SLOTS][0x80]; /* 2,048 B: exact mirror of actor->status[0..0x7F] */
    u32            disp_name[NUM_SLOTS];       /*    64 B: cached [actor + 0x134] name ptr */
    u8            *slot_actor[NUM_SLOTS];      /*    64 B: cached actor ptr at round start */
    compact_snap_t shadow[NUM_SLOTS];          /*   896 B: last recorded state per actor in State 17 */
    u16            res_to_snap[MAX_RES_NODES]; /*   720 B: ResultNode pool index -> snap_pool index */
    u16            act_end_head[MAX_ACT_RECS]; /*   144 B: ActionRecord index -> snap_pool chain head */
    compact_snap_t pool[SNAP_POOL_CAP];        /* 14,336 B: sparse change log */
    u8             ally_proxy[0x140];          /*   320 B: fake actor for DRAW_ICONS & DRAW_POPUP allies */
    u8             enemy_slab[0x178];          /*   376 B: 8 staggered fake actors (stride 8 -> +0x134/+0x138) */
    u8             fake_gs[0x328];             /*   808 B: fake game_data for DRAW_POPUP Tab 1 enemies */
    u8            *battle_ctx;                 /*     4 B: active battle_ctx during State 17/19/8 */
    u32            sync_mode;                  /*     4 B: 1 during State 17/19/8, 0 otherwise */
    u16            pool_used;                  /*     2 B */
    u16            ai_rot;                     /*     2 B: rotating tie-breaker for 4-slot Tactics AI */
    u8             ext_sl_b[4];                /*     4 B: Back Atcha/Deflect byte slots for 233, 234, 206 */
    u16            ext_sl_h[4];                /*     8 B: Back Atcha/Deflect halfword slots for 233, 234, 206 */
} b142_state_t;

__attribute__((section(".bss.b142")))
static b142_state_t g_b142;

static const u8 g_slot_pids[NUM_SLOTS] = {
    0u, 1u, 2u, 3u, 233u, 234u, 206u, 0xffu,
    0xc0u, 0xc1u, 0xc2u, 0xc3u, 0xc4u, 0xc5u, 0xc6u, 0xc7u
};

/* ============================================================================
 * Helpers
 * ============================================================================ */

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
}

__attribute__((noinline))
static s32 pid_to_slot(s32 pid) {
    if (pid >= 0 && pid <= 3) return pid;
    if (pid == 233) return 4;
    if (pid == 234) return 5;
    if (pid == 206) return 6;
    if (pid >= 0xc0 && pid <= 0xc7) return 8 + (pid - 0xc0);
    return -1;
}

__attribute__((noinline))
static u8 *get_slot_actor_live(u8 *gs, u32 slot) {
    if (!valid_ptr(gs) || slot >= NUM_SLOTS) return (u8 *)0;
    u32 pid = g_slot_pids[slot];
    if (pid == 0xffu) return (u8 *)0;
    u8 *a;
    if (pid >= 0xc0u && pid <= 0xc7u) {
        a = *(u8 **)(gs + 8u + (pid << 2));
    } else {
        a = ARM9_GET_ACTOR(gs, pid);
    }
    return valid_ptr(a) ? a : (u8 *)0;
}

__attribute__((noinline))
static void live_to_compact(compact_snap_t *dst, const u8 *st) {
    dst->hp       = *(const u16 *)(st + 0x00);
    dst->bits22   = *(const u16 *)(st + 0x22);
    dst->flags1   = *(const u32 *)(st + 0x14);
    dst->flags2   = *(const u32 *)(st + 0x18);
    dst->stages58 = *(const u32 *)(st + 0x58);
    dst->tension  = st[0x24];
    for (u32 i = 0u; i < 35u; i++) {
        dst->counters[i] = st[0x5cu + i];
    }
}

__attribute__((noinline))
static void compact_to_disp(u32 slot, const compact_snap_t *src) {
    u8 *d = g_b142.disp_snap[slot];
    *(u16 *)(d + 0x00) = src->hp;
    *(u16 *)(d + 0x22) = src->bits22;
    *(u32 *)(d + 0x14) = src->flags1;
    *(u32 *)(d + 0x18) = src->flags2;
    *(u32 *)(d + 0x58) = src->stages58;
    d[0x24]            = src->tension;
    for (u32 i = 0u; i < 35u; i++) {
        d[0x5cu + i] = src->counters[i];
    }
}

__attribute__((noinline))
static void copy_compact(compact_snap_t *dst, const compact_snap_t *src) {
    const u32 *s = (const u32 *)src;
    u32 *d = (u32 *)dst;
    for (u32 i = 0u; i < (sizeof(compact_snap_t) / 4u); i++) {
        d[i] = s[i];
    }
}

__attribute__((noinline))
static u32 div36_exact(u32 diff) {
    if (diff >= MAX_RES_NODES * 0x24u) return MAX_RES_NODES;
    u32 idx = (u32)(((unsigned long long)diff * 0x071c71c8ull) >> 32);
    return (idx < MAX_RES_NODES && idx * 0x24u == diff) ? idx : MAX_RES_NODES;
}

__attribute__((noinline))
static int compact_changed(const compact_snap_t *a, const compact_snap_t *b) {
    /* Compare visual buff/debuff/ailment/tension/fource/counter fields + enemy alive/dead bit */
    if ((a->hp == 0u) != (b->hp == 0u)) return 1;
    if (a->flags1 != b->flags1) return 1;
    if (a->flags2 != b->flags2) return 1;
    if (a->stages58 != b->stages58) return 1;
    if (a->tension != b->tension) return 1;
    if ((a->bits22 & 0x0e00u) != (b->bits22 & 0x0e00u)) return 1;
    for (u32 i = 0u; i < 35u; i++) {
        if (a->counters[i] != b->counters[i]) return 1;
    }
    return 0;
}

__attribute__((noinline))
static s32 actor_ptr_to_slot(u8 *actor) {
    if (!valid_ptr(actor)) return -1;
    for (u32 s = 0u; s < NUM_SLOTS; s++) {
        if (g_b142.slot_actor[s] == actor) return (s32)s;
    }
    /* Handle mid-round newly summoned enemy */
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs)) {
        for (u32 s = 0u; s < NUM_SLOTS; s++) {
            u8 *a = get_slot_actor_live(gs, s);
            if (a == actor) {
                g_b142.slot_actor[s] = a;
                return (s32)s;
            }
        }
    }
    return -1;
}

/* ============================================================================
 * Part A — Battle Buff HUD Timing Sync Hooks
 * ============================================================================ */

/* Hook: ov000@0x02160D80 (set_battle_state(battle_mgr, new_state)) */
void b142_on_set_state(u32 new_state) {
    if (new_state != 8u && new_state != 17u && new_state != 18u && new_state != 19u) {
        g_b142.sync_mode = 0u;
    }
}

/* Hook: ov000@0x021697CC (before bl 0x0215D63C resolve_entire_round) */
void b142_round_start(u8 *battle_ctx) {
    u8 *gs = ARM9_GET_GS();
    g_b142.battle_ctx = battle_ctx;
    g_b142.pool_used = 0u;
    for (u32 i = 0u; i < 4u; i++) {
        g_b142.ext_sl_b[i] = 0u;
        g_b142.ext_sl_h[i] = 0u;
    }
    for (u32 i = 0u; i < MAX_RES_NODES; i++) g_b142.res_to_snap[i] = SNAP_NONE;
    for (u32 i = 0u; i < MAX_ACT_RECS; i++) g_b142.act_end_head[i] = SNAP_NONE;

    for (u32 s = 0u; s < NUM_SLOTS; s++) {
        for (u32 j = 0u; j < 0x80u; j++) g_b142.disp_snap[s][j] = 0u;
        g_b142.disp_name[s] = 0u;
        g_b142.slot_actor[s] = (u8 *)0;
        compact_snap_t *sh = &g_b142.shadow[s];
        sh->hp = 0u; sh->bits22 = 0u; sh->flags1 = 0u; sh->flags2 = 0u;
        sh->stages58 = 0u; sh->tension = 0u; sh->slot = (u8)s;
        sh->act_idx = 0u; sh->next_idx = SNAP_NONE;
        for (u32 i = 0u; i < 35u; i++) sh->counters[i] = 0u;

        u8 *a = get_slot_actor_live(gs, s);
        if (!valid_ptr(a)) continue;
        g_b142.slot_actor[s] = a;
        g_b142.disp_name[s] = *(const u32 *)(a + 0x134);
        const u8 *st = *(const u8 *const *)(a + 0x138);
        if (valid_ptr(st)) {
            live_to_compact(sh, st);
            compact_to_disp(s, sh);
        }
    }
    g_b142.sync_mode = 1u;
}

/* Hook: ov000@0x0215CCBC (fill_result_node(battle_ctx, res, actor, ...)) */
void b142_on_result_node(u8 *battle_ctx, u8 *res, u8 *actor) {
    if (!g_b142.sync_mode || !valid_ptr(battle_ctx) || !valid_ptr(res) || !valid_ptr(actor)) return;
    u32 base = (u32)(battle_ctx + 0x21e0u);
    u32 addr = (u32)res;
    if (addr < base) return;
    u32 diff = addr - base;
    u32 idx = div36_exact(diff);
    if (idx >= MAX_RES_NODES) return;

    s32 slot = actor_ptr_to_slot(actor);
    if (slot < 0) return;
    const u8 *st = *(const u8 *const *)(actor + 0x138);
    if (!valid_ptr(st)) return;

    u32 name_ptr = *(const u32 *)(actor + 0x134);
    if (name_ptr != 0u && g_b142.disp_name[slot] == 0u) {
        g_b142.disp_name[slot] = name_ptr;
    }

    compact_snap_t cur;
    live_to_compact(&cur, st);
    if (!compact_changed(&cur, &g_b142.shadow[slot])) return;

    if (g_b142.pool_used < SNAP_POOL_CAP) {
        u16 k = g_b142.pool_used++;
        u32 act_idx = *(const u32 *)(battle_ctx + 0x8e24u);
        cur.slot = (u8)slot;
        cur.act_idx = (u8)(act_idx < MAX_ACT_RECS ? act_idx : (MAX_ACT_RECS - 1u));
        cur.next_idx = SNAP_NONE;
        copy_compact(&g_b142.pool[k], &cur);
        g_b142.res_to_snap[idx] = k;
        copy_compact(&g_b142.shadow[slot], &cur);
    }
}

/* Hook: ov000@0x02157E10 (epilogue of 0x02157D3C per-action tick, before act_count++) */
void b142_on_action_end(void) {
    if (!g_b142.sync_mode || !valid_ptr(g_b142.battle_ctx)) return;
    u32 act_idx = *(const u32 *)(g_b142.battle_ctx + 0x8e24u);
    if (act_idx >= MAX_ACT_RECS) return;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return;

    for (u32 s = 0u; s < NUM_SLOTS; s++) {
        u8 *a = get_slot_actor_live(gs, s);
        if (!valid_ptr(a)) continue;
        g_b142.slot_actor[s] = a;
        const u8 *st = *(const u8 *const *)(a + 0x138);
        if (!valid_ptr(st)) continue;

        u32 name_ptr = *(const u32 *)(a + 0x134);
        if (name_ptr != 0u && g_b142.disp_name[s] == 0u) {
            g_b142.disp_name[s] = name_ptr;
        }

        compact_snap_t cur;
        live_to_compact(&cur, st);
        if (!compact_changed(&cur, &g_b142.shadow[s])) continue;

        if (g_b142.pool_used < SNAP_POOL_CAP) {
            u16 k = g_b142.pool_used++;
            cur.slot = (u8)s;
            cur.act_idx = (u8)act_idx;
            cur.next_idx = g_b142.act_end_head[act_idx];
            copy_compact(&g_b142.pool[k], &cur);
            g_b142.act_end_head[act_idx] = k;
            copy_compact(&g_b142.shadow[s], &cur);
        }
    }
}

/* Hook: ov025@0x021DAD9C (visual impact/message commit for BOTH allies & enemies!) */
void b142_on_impact_commit(u8 *battle_mgr, u8 *res) {
    if (!g_b142.sync_mode || !valid_ptr(battle_mgr) || !valid_ptr(res)) return;
    u8 *bctx = *(u8 **)(battle_mgr + 0x29cu);
    if (!valid_ptr(bctx)) bctx = g_b142.battle_ctx;
    if (!valid_ptr(bctx)) return;

    u32 base = (u32)(bctx + 0x21e0u);
    u32 addr = (u32)res;
    if (addr < base) return;
    u32 diff = addr - base;
    u32 idx = div36_exact(diff);
    if (idx >= MAX_RES_NODES) return;

    u16 k = g_b142.res_to_snap[idx];
    if (k < g_b142.pool_used) {
        compact_snap_t *sn = &g_b142.pool[k];
        if (sn->slot < NUM_SLOTS) {
            compact_to_disp(sn->slot, sn);
        }
        g_b142.res_to_snap[idx] = SNAP_NONE;
    }
}

/* Hook: ov025@0x021DEF38 (action advance, right before [battle_mgr + 0x55D8]++) */
void b142_on_action_advance(u8 *battle_mgr) {
    if (!g_b142.sync_mode || !valid_ptr(battle_mgr)) return;
    u32 cur_act = *(const u32 *)(battle_mgr + 0x55d8u);
    if (cur_act >= MAX_ACT_RECS) return;

    /* 1. Safety-net: commit any un-committed ResultNode snapshots belonging to cur_act */
    for (u32 i = 0u; i < MAX_RES_NODES; i++) {
        u16 k = g_b142.res_to_snap[i];
        if (k < g_b142.pool_used && g_b142.pool[k].act_idx == (u8)cur_act) {
            compact_snap_t *sn = &g_b142.pool[k];
            if (sn->slot < NUM_SLOTS) {
                compact_to_disp(sn->slot, sn);
            }
            g_b142.res_to_snap[i] = SNAP_NONE;
        }
    }

    /* 2. Commit end-of-action diffs (caster Tension drop, 5t->4t counter ticks, summons) */
    u16 k = g_b142.act_end_head[cur_act];
    g_b142.act_end_head[cur_act] = SNAP_NONE;
    while (k < g_b142.pool_used) {
        compact_snap_t *sn = &g_b142.pool[k];
        if (sn->slot < NUM_SLOTS) {
            compact_to_disp(sn->slot, sn);
        }
        k = sn->next_idx;
    }
}

/* Hook: ov025@0x021DB7F8 (end of State 8 round playback) */
void b142_on_round_end(void) {
    g_b142.sync_mode = 0u;
}

/* Proxy getter replacing BL 0x0200FF2C at 0x23D8, 0x247C, 0x2A2C in all 12 water/btl*.bin */
u8 *b142_get_actor_for_buffs(void *ignored_gs, u32 pid) {
    (void)ignored_gs;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return (u8 *)0;
    u8 *real = ARM9_GET_ACTOR(gs, pid);
    if (!g_b142.sync_mode || !valid_ptr(real)) return real;
    s32 slot = pid_to_slot((s32)pid);
    if (slot < 0) return real;

    u32 name_ptr = g_b142.disp_name[slot];
    if (name_ptr == 0u) name_ptr = *(const u32 *)(real + 0x134);
    *(u32 *)(g_b142.ally_proxy + 0x134) = name_ptr;
    *(u32 *)(g_b142.ally_proxy + 0x138) = (u32)g_b142.disp_snap[slot];
    return g_b142.ally_proxy;
}

/* Proxy getter replacing BL 0x0200F398 at 0x2A04 (DRAW_POPUP) in all 12 water/btl*.bin */
u8 *b142_get_gs_for_popup(void) {
    u8 *gs = ARM9_GET_GS();
    if (!g_b142.sync_mode || !valid_ptr(gs)) return gs;
    for (u32 e = 0u; e < 8u; e++) {
        u32 slot = 8u + e;
        u32 slot_off = 8u + ((0xc0u + e) << 2);
        u16 vis_hp = *(const u16 *)(g_b142.disp_snap[slot] + 0x00);
        u32 name_ptr = g_b142.disp_name[slot];
        if (vis_hp > 0u && name_ptr != 0u) {
            u8 *ep = g_b142.enemy_slab + (e << 3);
            *(u32 *)(ep + 0x134) = name_ptr;
            *(u32 *)(ep + 0x138) = (u32)g_b142.disp_snap[slot];
            *(u32 *)(g_b142.fake_gs + slot_off) = (u32)ep;
        } else {
            *(u32 *)(g_b142.fake_gs + slot_off) = 0u;
        }
    }
    return g_b142.fake_gs;
}

/* ============================================================================
 * Part B — 6-Ally Battle Parity Helpers
 * ============================================================================ */

/* Hook: ov000@0x02157760 (Co-op Coup de Grace participant collector) */
s32 b142_coop_collect(void *ctx, s16 *out4, s32 initiator_id) {
    s16 tmp[8];
    s32 n = OV0_ALLY_LIST_ORIG(ctx, tmp, 8, 1u);
    if (n < 4) return n;
    out4[0] = (s16)initiator_id;
    s32 k = 1;
    for (s32 i = 0; i < n && k < 4; i++) {
        if (tmp[i] != (s16)initiator_id) {
            out4[k++] = tmp[i];
        }
    }
    return k;
}

/* Replaces ov024@0x021EB2B4 (active party CdG-ready counter across all 6 allies) */
s32 b142_count_cdg_ready(u8 *sl) {
    if (!valid_ptr(sl)) return 0;
    void *ctx = *(void **)(sl + 0x10);
    s16 tmp[8];
    s32 n = OV0_ALLY_LIST_ORIG(ctx, tmp, 8, 1u);
    s32 ready = 0;
    for (s32 i = 0; i < n; i++) {
        u8 *a = OV0_GET_ACTOR(ctx, (s32)tmp[i]);
        if (!valid_ptr(a)) continue;
        const u8 *st = *(const u8 *const *)(a + 0x138);
        if (valid_ptr(st) && ((st[0x3b] >> 3) & 1u)) {
            ready++;
        }
    }
    return ready;
}

/* Hook: ov024@0x021E2108 (Electro Light level sum across all 6 allies) */
u32 b142_sum_party_levels(void *ctx, s32 *out_cnt) {
    s16 tmp[8];
    s32 n = OV0_ALLY_LIST_ORIG(ctx, tmp, 8, 0u);
    *out_cnt = n;
    if (n <= 0) return 0u;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return 0u;
    u32 sum = 0u;
    for (s32 i = 0; i < n; i++) {
        u8 *a = ARM9_GET_ACTOR(gs, (u32)tmp[i]);
        if (valid_ptr(a)) {
            sum += ARM9_GET_LEVEL(a);
        }
    }
    return sum & 0xffffu;
}

/* Hook: ov025@0x021EE140 (6-ally plural message grammar counter without sp+0x5d overflow) */
void b142_ov25_count_party(u8 *msg_obj) {
    if (!valid_ptr(msg_obj)) return;
    u8 *fctx = OV17_FIELD_CTX();
    if (!valid_ptr(fctx)) return;
    u8 *bm_list = OV17_GET_BM_LIST(*(void **)(fctx + 0x3718u));
    u8 *bmgr = OV0_GET_BMGR();
    if (!valid_ptr(bm_list) || !valid_ptr(bmgr)) return;
    u8 *ui_mgr = OV0_GET_UI_MGR(bmgr);
    if (!valid_ptr(ui_mgr)) return;

    /* Collect up to 7 ally IDs: SIDE[0..cnt-1] + guest 206 */
    u8 pids[8];
    u32 n = 0u;
    u32 side_ok = (SIDE_PTR[7] == 1u && SIDE_PTR[6] >= 1u && SIDE_PTR[6] <= 6u);
    if (side_ok) {
        u32 cnt = SIDE_PTR[6];
        for (u32 i = 0u; i < cnt; i++) pids[n++] = SIDE_PTR[i];
    } else {
        for (u32 i = 0u; i < 4u; i++) pids[n++] = (u8)i;
    }
    pids[n++] = 206u;

    u32 total = 0u;
    u32 alive = 0u;
    for (u32 i = 0u; i < n; i++) {
        u32 pid = pids[i];
        u8 *rec = OV25_GET_UI_REC(ui_mgr, pid);
        if (!valid_ptr(rec)) continue;
        if (!ARM9_ACTOR_ACTIVE(bm_list, pid)) continue;
        total++;
        if (*(const s16 *)(rec + 0x0c) > 0) alive++;
    }
    msg_obj[0x30] = (u8)total;
    msg_obj[0x31] = (u8)alive;
}

/* Safe 4-slot urgency-prioritized wrapper for ov024 Tactics AI / Guest AI calls to 0x0215E9FC.
 * Never writes more than 4 halfwords into caller's 8-byte stack buffer, while ensuring dead,
 * injured, afflicted, and rotating healthy Allies 5 & 6 are always visible to Tactics AI! */
s32 b142_ai_ally_list4(void *ctx, s16 *out4, u32 flags) {
    s16 tmp[8];
    s32 n = OV0_ALLY_LIST_ORIG(ctx, tmp, 8, flags);
    if (n <= 4) {
        for (s32 i = 0; i < n; i++) out4[i] = tmp[i];
        return n;
    }
    u32 rot = g_b142.ai_rot++;
    u32 scores[8];
    for (s32 i = 0; i < n; i++) {
        u32 sc = 1000u + (((u32)i + rot) & 7u);
        u8 *a = OV0_GET_ACTOR(ctx, (s32)tmp[i]);
        if (valid_ptr(a)) {
            const u8 *st = *(const u8 *const *)(a + 0x138);
            if (valid_ptr(st)) {
                u32 hp = *(const u16 *)(st + 0x00);
                u32 mhp = *(const u16 *)(st + 0x04);
                u32 fl1 = *(const u32 *)(st + 0x14);
                if (hp == 0u) {
                    sc = (((u32)i + rot) & 7u); /* Dead ally = highest revive priority */
                } else {
                    u32 pct = (mhp > 0u) ? ARM9_UDIV(hp * 1000u, mhp) : 1000u;
                    if (pct > 1000u) pct = 1000u;
                    /* Afflicted (Poison/Curse/Para/Sleep/Conf/Dazz/Fizz/Stun = 0x0008017E) */
                    if (fl1 & 0x0008017eu) {
                        pct = (pct > 300u) ? (pct - 300u) : 10u;
                    }
                    sc = 16u + pct * 8u + (((u32)i + rot) & 7u);
                }
            }
        }
        scores[i] = sc;
    }
    /* Selection-pick 4 lowest-score (highest-urgency) allies without modifying order beyond top-4 */
    u8 used = 0u;
    for (s32 k = 0; k < 4; k++) {
        s32 best = -1;
        u32 best_sc = 0xffffffffu;
        for (s32 i = 0; i < n; i++) {
            if (used & (1u << i)) continue;
            if (scores[i] < best_sc) {
                best_sc = scores[i];
                best = i;
            }
        }
        used |= (u8)(1u << best);
        out4[k] = tmp[best];
    }
    return 4;
}

/* ============================================================================
 * Exported Symbol Table (.start @ 0x027CD000)
 * ============================================================================ */

extern u8 __b142_bss_start[];
extern u8 __b142_bss_end[];

__attribute__((section(".start"), used))
const u32 battle142_api[] = {
    0x32343142u, /* 'B142' magic */
    (u32)b142_on_set_state,
    (u32)b142_round_start,
    (u32)b142_on_result_node,
    (u32)b142_on_action_end,
    (u32)b142_on_impact_commit,
    (u32)b142_on_action_advance,
    (u32)b142_on_round_end,
    (u32)b142_get_actor_for_buffs,
    (u32)b142_get_gs_for_popup,
    (u32)b142_coop_collect,
    (u32)b142_count_cdg_ready,
    (u32)b142_sum_party_levels,
    (u32)b142_ov25_count_party,
    (u32)b142_ai_ally_list4,
    (u32)&g_b142,
    (u32)&g_b142.ext_sl_b[0],
    (u32)&g_b142.ext_sl_h[0],
    (u32)__b142_bss_start,
    (u32)__b142_bss_end,
};
