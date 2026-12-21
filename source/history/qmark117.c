/* DQIX Water's Edition v117 — Unified 184-Quest Engine, Collision-Free Top-Right World Map Badges
 * & Inn Guest Sanitizer.
 *
 * Compiled freestanding ARM9 (`arm-freestanding-eabi`, -Os -marm) and linked
 * inside verified-free `water/qmark.bin` space (`0x02789520..0x0278F000`).
 * Preserves 0x0278F000..0x0278F134 (reputation58 Report* R), 0x0278FFFC ('P6MQ'),
 * 0x027AFFFC (0x64000000), v68 persistent clear bit (0x02096098), v77 Bank 14
 * palette (0x050007C0) & 0x06603E00 tiles, and party6_solo (0x02784800).
 */
#include <stdint.h>

/* ---- Engine addresses (DQ9 EU YDQP) ---- */
#define QUEST_MGR_ADDR       0x02109418u
#define TRIGGER_MGR_ADDR     0x02108844u
#define MAP_MGR_ADDR         0x020FB3F0u

#define FN_GET_GAMESTATE     ((void* (*)(void))0x0200F398u)
#define FN_GET_PROG_MAJOR    ((int (*)(void*))0x020107ACu)
#define FN_GET_PROG_MINOR    ((int (*)(void*))0x020107E0u)
#define FN_GET_PROG_SUB      ((int (*)(void*))0x02010814u)
#define FN_IS_MAP_VISITED    ((int (*)(void*, uint32_t))0x0201BB88u)
#define FN_GET_FIELDMGR      ((void* (*)(void))0x0202AE28u)
#define FN_IS_FIELD_READY    ((int (*)(void*))0x0202C518u)
#define FN_DRAW_SPRITE       ((void (*)(void*, void*))0x0205AC50u)
#define FN_EVAL_COND_LIST    ((int (*)(void*, const void*, void*))0x02064714u)
#define FN_GET_QUEST_STATE   ((int (*)(void*, uint32_t))0x0206E130u)
#define FN_CHECK_DLC         ((int (*)(void*, uint32_t))0x0206E2ECu)
#define FN_IS_EVER_CLEARED   ((int (*)(void*, uint32_t))0x02096098u)

/* Existing helpers & structs inside water/qmark.bin (v55..v77) */
#define FN_IS_READY_TURN_IN  ((int (*)(void*, uint32_t, uint32_t))0x027800B0u)
#define FN_PARTY6_SOLO       ((void (*)(void))0x02784800u)

#define DATA_PAL_ADDR        0x02780E00u
#define DATA_BASE_TILES_ADDR 0x02784000u
#define DATA_BASE_CELLS_ADDR 0x02784200u
#define RT_CACHE_ADDR        0x02780E80u
#define RT_DOOR_CACHE_ADDR   0x02780EC0u

#define SUB_OBJ_VRAM_BASE    0x06603E00u  /* 4 x 16x16 (!, ?, ✓, !R), tiles 0x1F0..0x1FF */
#define SUB_OBJ_VRAM_PLUS    0x06603D80u  /* 1 x 16x16 (!+),           tiles 0x1EC..0x1EF */
#define SUB_OBJ_VRAM_DIGITS  0x06603900u  /* 9 x 16x16 (!1..!9),       tiles 0x1C8..0x1EB (free in ALL modes!) */
#define SUB_OBJ_PAL_BANK14   0x050007C0u
#define INN_ROOM_ADDR        (MAP_MGR_ADDR + 0x840u)

/* ---- Data Structures (populated by tools/qmark_v116.py) ---- */

typedef struct {
    uint16_t qid;
    uint16_t map_id;          /* True giver map_id (from trigger*.bin) */
    uint16_t npc_id;          /* True giver npc_id (from trigger*.bin) */
    uint16_t min_prog;        /* maj*1000 + min*10 + sub */
    uint16_t max_prog;        /* upper prog bound */
    uint16_t prereq_qid;      /* 0xFFFF if none */
    uint8_t  flags;           /* bit 0 = dlc; bit 1 = alt_inn_lobby (50101..50501); bit 2 = multi_offer_or */
    uint8_t  offer_cnt;       /* 0 = no extra cond; 1 = single CondNode*; >1 = array of CondNode* (OR) */
    uint8_t  turnin_cnt;      /* count of OR'd turnin CondNode* in turnin_ptrs_ptr */
    uint8_t  story_slot;      /* Level-5 TriggerMgr parallel story slot 0..4 (arm9:0x02064BA8) */
    uint32_t offer_cond_ptr;  /* CondNode* (if offer_cnt==1) or u32* array (if offer_cnt>1) */
    uint32_t turnin_ptrs_ptr; /* u32[turnin_cnt] of CondNode* (or 1 = always true) */
} QuestDef116; /* 24 B */

typedef struct {
    uint16_t q_idx;           /* index into QuestDef116[] */
    uint16_t turnin_map_id;   /* separate turn-in map (e.g. Q028 C02M19) */
    uint16_t turnin_npc_id;   /* separate turn-in npc (0xFFFF if event/no-npc) */
    uint16_t pad;
} TurninOverride116; /* 8 B */

typedef struct {
    uint16_t child_map_id;
    uint16_t root_map_id;
} ChildToRoot116; /* 4 B */

typedef struct {
    uint16_t map_id;          /* displayed .bmmp root map_id */
    uint16_t pin_count;
    uint32_t pins_ptr;        /* PinDef116[pin_count] */
} MapPinDir116; /* 8 B */

typedef struct {
    int32_t  fx_x;
    int32_t  fx_y;
    int32_t  fx_z;
    uint8_t  flags;           /* bit 0 = outdoor_when_child_only */
    uint8_t  q_count;
    uint16_t q_offset;        /* offset into pin_q_indices[] (u8 index into QuestDef116[]) */
} PinDef116; /* 16 B */

typedef struct {
    int16_t  scr_x;           /* 16x16 top-left screen X */
    int16_t  scr_y;           /* 16x16 top-left screen Y */
    uint16_t visit_map_id;    /* passed to IsMapVisited */
    uint8_t  q_count;
    uint8_t  pad;
    uint16_t q_offset;        /* offset into world_q_indices[] (u8 index into QuestDef116[]) */
    uint16_t pad2;
} WorldLoc116; /* 12 B */

typedef struct {
    uint32_t magic;                  /* 'QM16' */
    uint32_t quest_count;
    uint32_t quests_ptr;             /* QuestDef116* */
    uint32_t turnin_ov_count;
    uint32_t turnin_ov_ptr;          /* TurninOverride116* */
    uint32_t child_count;
    uint32_t child_ptr;              /* ChildToRoot116* */
    uint32_t map_dir_count;
    uint32_t map_dir_ptr;            /* MapPinDir116* */
    uint32_t pin_q_idx_ptr;          /* uint8_t* */
    uint32_t world_loc_count;
    uint32_t world_loc_ptr;          /* WorldLoc116* */
    uint32_t world_q_idx_ptr;        /* uint8_t* */
    uint32_t digit_tiles_ptr;        /* 9 * 128 = 1152 B (!1..!9) */
    uint32_t plus_tile_ptr;          /* 1 * 128 =  128 B (!+) */
    uint32_t world_cells_ptr;        /* 10 * 8  =   80 B (OAM cells for !1..!9, !+) */
} Header116;

/* Runtime state stored right in .bss (inside 0x02789520..0x0278F000) */
typedef struct {
    uint32_t cached_map_id;
    uint32_t cached_tick;
    uint32_t npc_count;
    uint32_t frame_cnt;
    uint16_t entries[8][2];          /* [npc_id, status] */
} RtCache;

typedef struct {
    uint32_t door_count;
    struct {
        int32_t  fx_x;
        int32_t  fx_y;
        int32_t  fx_z;
        uint32_t status;
    } doors[16];
} RtDoorCache;

/* Filled by builder at fixed offset in .data.hdr (non-const so clang never constant-folds fields!) */
__attribute__((section(".data.hdr"), used))
Header116 g_hdr_placeholder = { 0x36314D51u };

static uint32_t g_skip_map_npcs = 0;
static uint32_t g_wm_last_tick = 0xFFFFFFFFu;
static uint32_t g_wm_last_map  = 0xFFFFFFFFu;
static uint32_t g_wm_last_fcnt = 0xFFFFFFFFu;
static uint32_t g_wm_frame     = 0;
static uint32_t g_wm_active_cnt = 0;
static struct {
    int16_t  scr_x;
    int16_t  scr_y;
    uint8_t  cell_idx; /* 0=!, 1=?, 2=✓, 3=!R, 4..12=!1..!9, 13=!+ */
    uint8_t  pad;
} g_wm_items[48];

/* 40 verified collision-free Sub OAM slots on World Map (never touches 0x14..0x3F HUD, 0x44..0x49 player, 0x54 ship, 0x55..0x79 town dots) */
static const uint8_t g_wm_oam_slots[40] = {
    0x4A, 0x4B, 0x4C, 0x4D, 0x4E, 0x4F, 0x50, 0x51, 0x52, 0x53,
    0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x06, 0x07, 0x08, 0x09,
    0x0A, 0x0B, 0x0C, 0x0D, 0x0E, 0x0F, 0x10, 0x11, 0x12, 0x13,
    0x40, 0x41, 0x42, 0x43, 0x7A, 0x7B, 0x7C, 0x7D, 0x7E, 0x7F
};

/* Priority table: 3 (✓) = 4, 1 (!) = 3, 4 (!R) = 2, 2 (?) = 1, 0 = 0 */
static inline uint32_t status_prio(uint32_t st) {
    if (st == 3u) return 4u;
    if (st == 1u) return 3u;
    if (st == 4u) return 2u;
    if (st == 2u) return 1u;
    return 0u;
}

/* Read the exact per-arc parallel story progress (slot 0..4) from TriggerMgr + slot*0x1C,
 * matching Level-5's 0x02064BA8 switcher bit-for-bit!
 *   Slot 0: Main story / overworld / Stornway / Coffinwell / Porth Llaffan / etc.
 *   Slot 1: Alltrades Abbey (4200..4202) & Tower of Trades (9000..9008)
 *   Slot 2: Dourbridge / Slurry Quay / Zere Rocks (1700..1808, 6000..6001, 7700..7709)
 *   Slot 3: Gleeba & Bad Cave (200..219, 7802..7809)
 *   Slot 4: Swinedimples & Old School (2100..2109, 8301..8303)
 */
static inline uint32_t get_slot_prog(uint32_t slot) {
    const volatile uint8_t *p = (const volatile uint8_t*)(TRIGGER_MGR_ADDR + slot * 0x1Cu);
    return (uint32_t)p[0] * 1000u + (uint32_t)p[1] * 10u + (uint32_t)p[2];
}

static int eval_cond_safe(void *tmgr, const void *cond_list, uint32_t npc_id) {
    uint32_t ctx[14];
    for (int i = 0; i < 14; ++i) ctx[i] = 0;
    ctx[0] = npc_id;
    ((volatile uint8_t*)tmgr)[0x492] = 0;
    return FN_EVAL_COND_LIST(tmgr, cond_list, ctx);
}

static int is_map_match(const QuestDef116 *q, uint32_t map_id) {
    if (q->map_id == map_id) return 1;
    if ((q->flags & 2u) &&
        (map_id == 50101u || map_id == 50201u || map_id == 50301u ||
         map_id == 50401u || map_id == 50501u)) {
        return 1;
    }
    return 0;
}

/* Unified 184-quest evaluator shared identically by 3D overhead, town minimap, and World Map.
 * Returns: 0 = hidden, 1 = Blue '!' (new), 2 = Purple '?', 3 = Green '✓', 4 = '!R' (repeatable).
 */
__attribute__((noinline))
uint32_t eval_quest_v116(const QuestDef116 *q, uint32_t on_map_npc) {
    void *tmgr = (void*)TRIGGER_MGR_ADDR;
    uint32_t qid = q->qid;
    int st = FN_GET_QUEST_STATE(tmgr, qid);

    if (st == 0 || st == 1) {
        /* Strictly check that quest's OWN parallel story-slot progress window, prereq, DLC,
         * AND unified offer/spawn conditions for BOTH state == 0 AND state == 1! */
        uint32_t cur_prog = get_slot_prog(q->story_slot);
        if (cur_prog < q->min_prog || cur_prog > q->max_prog) return 0u;
        if (q->prereq_qid != 0xFFFFu) {
            if (FN_GET_QUEST_STATE(tmgr, q->prereq_qid) != 3) return 0u;
        }
        if ((q->flags & 1u) != 0u) {
            if (FN_CHECK_DLC(tmgr, qid) == 0) return 0u;
        }
        if (q->offer_cnt == 1u && q->offer_cond_ptr != 0u) {
            if (eval_cond_safe(tmgr, (const void*)q->offer_cond_ptr, q->npc_id) == 0)
                return 0u;
        } else if (q->offer_cnt > 1u && q->offer_cond_ptr != 0u) {
            const uint32_t *chains = (const uint32_t*)q->offer_cond_ptr;
            int ok = 0;
            for (uint32_t i = 0; i < q->offer_cnt; ++i) {
                uint32_t ptr = chains[i];
                if (ptr == 1u || (ptr != 0u && eval_cond_safe(tmgr, (const void*)ptr, q->npc_id) != 0)) {
                    ok = 1;
                    break;
                }
            }
            if (!ok) return 0u;
        }
        /* v68 persistent completion bit (0x02096098 on QUEST_MGR): distinguishes repeatable from abandoned */
        if (FN_IS_EVER_CLEARED((void*)QUEST_MGR_ADDR, qid) != 0)
            return 4u;
        return 1u;
    }

    if (st == 2) {
        if (q->turnin_cnt > 0u && q->turnin_ptrs_ptr != 0u) {
            const uint32_t *ptrs = (const uint32_t*)q->turnin_ptrs_ptr;
            for (uint32_t i = 0; i < q->turnin_cnt; ++i) {
                uint32_t ptr = ptrs[i];
                if (ptr == 1u) return 3u;
                if (ptr != 0u && eval_cond_safe(tmgr, (const void*)ptr, q->npc_id) != 0)
                    return 3u;
            }
        }
        if (on_map_npc != 0xFFFFu) {
            if (FN_IS_READY_TURN_IN(tmgr, on_map_npc, qid) != 0)
                return 3u;
        }
        return 2u;
    }

    return 0u;
}

static void merge_npc_status(RtCache *rc, uint16_t npc_id, uint32_t st) {
    uint32_t pnew = status_prio(st);
    if (pnew == 0u) return;
    uint32_t cnt = rc->npc_count;
    for (uint32_t i = 0; i < cnt; ++i) {
        if (rc->entries[i][0] == npc_id) {
            if (pnew > status_prio(rc->entries[i][1])) {
                rc->entries[i][1] = (uint16_t)st;
            }
            return;
        }
    }
    if (cnt < 8u) {
        rc->entries[cnt][0] = npc_id;
        rc->entries[cnt][1] = (uint16_t)st;
        rc->npc_count = cnt + 1u;
    }
}

static uint16_t resolve_bmmp_root(const Header116 *hdr, uint16_t cur_map, uint32_t *is_child_out) {
    const ChildToRoot116 *ct = (const ChildToRoot116*)hdr->child_ptr;
    uint32_t lo = 0, hi = hdr->child_count;
    while (lo < hi) {
        uint32_t mid = (lo + hi) >> 1;
        uint16_t cm = ct[mid].child_map_id;
        if (cm == cur_map) {
            *is_child_out = 1u;
            return ct[mid].root_map_id;
        }
        if (cm < cur_map) lo = mid + 1u;
        else hi = mid;
    }
    *is_child_out = 0u;
    return cur_map;
}

/* Repair out-of-bounds hair color (p[47] >= 10) and birthday month left by the pre-v117
 * reputation58 rem() overflow bug on existing 0x58D9 Water Mod Inn guests. */
static void sanitize_inn_guests_v117(void) {
    uint8_t *room = (uint8_t*)INN_ROOM_ADDR;
    for (uint32_t i = 0; i < 30u; ++i) {
        uint8_t *p = room + i * 232u;
        uint32_t idx = (*(volatile uint32_t*)(p + 16u)) >> 2;
        if (idx == 0u) continue;
        if (*(volatile uint16_t*)(p + 24u) != 0x58D9u) continue;
        uint8_t hc = p[47];
        if (hc >= 10u) {
            while (hc >= 10u) hc -= 10u;
            p[47] = hc;
        }
        uint32_t w108 = *(volatile uint32_t*)(p + 108u);
        uint32_t mon = (w108 >> 12) & 0xFu;
        if (mon == 0u || mon > 12u) {
            uint32_t fixed = (mon > 12u) ? (mon - 12u) : 1u;
            *(volatile uint32_t*)(p + 108u) = (w108 & ~(0xFu << 12)) | (fixed << 12);
        }
    }
}

/* Entry 0: Replaces REFRESH_CACHE (0x027803A0) for 3D overhead, speech bubble, and 2D minimap. */
__attribute__((section(".text.entry0"), used))
void refresh_cache_v116(void) {
    RtCache *rc = (RtCache*)RT_CACHE_ADDR;
    RtDoorCache *dc = (RtDoorCache*)RT_DOOR_CACHE_ADDR;
    uint16_t cur_map = *(volatile uint16_t*)MAP_MGR_ADDR;
    uint32_t tick = rc->frame_cnt >> 3;

    if (rc->cached_map_id == cur_map && rc->cached_tick == tick)
        return;

    rc->cached_map_id = cur_map;
    rc->cached_tick = tick;
    rc->npc_count = 0u;
    dc->door_count = 0u;
    g_skip_map_npcs = 0u;

    if (FN_IS_FIELD_READY(FN_GET_FIELDMGR()) == 0)
        return;

    /* Preserve party6_solo tick hook, then sanitize any pre-v117 Inn guest hair/month overflow */
    FN_PARTY6_SOLO();
    sanitize_inn_guests_v117();

    const Header116 *hdr = &g_hdr_placeholder;
    const QuestDef116 *qtab = (const QuestDef116*)hdr->quests_ptr;
    uint32_t qcnt = hdr->quest_count;

    /* Part A: Current-map NPCs for bottom-screen 3D overhead & same-map minimap */
    for (uint32_t i = 0; i < qcnt; ++i) {
        const QuestDef116 *q = &qtab[i];
        if (is_map_match(q, cur_map)) {
            uint32_t st = eval_quest_v116(q, q->npc_id);
            if (st != 0u) merge_npc_status(rc, q->npc_id, st);
        }
    }
    /* Separate turn-in NPCs on current map (when quest state == 2) */
    const TurninOverride116 *tov = (const TurninOverride116*)hdr->turnin_ov_ptr;
    for (uint32_t i = 0; i < hdr->turnin_ov_count; ++i) {
        if (tov[i].turnin_map_id == cur_map && tov[i].turnin_npc_id != 0xFFFFu) {
            const QuestDef116 *q = &qtab[tov[i].q_idx];
            if (FN_GET_QUEST_STATE((void*)TRIGGER_MGR_ADDR, q->qid) == 2) {
                uint32_t st = eval_quest_v116(q, tov[i].turnin_npc_id);
                if (st != 0u) merge_npc_status(rc, tov[i].turnin_npc_id, st);
            }
        }
    }

    /* Part B: Top-screen minimap pins for currently displayed .bmmp root map */
    uint32_t is_child = 0u;
    uint16_t disp_root = resolve_bmmp_root(hdr, cur_map, &is_child);
    g_skip_map_npcs = is_child;

    const MapPinDir116 *mdir = (const MapPinDir116*)hdr->map_dir_ptr;
    uint32_t lo = 0, hi = hdr->map_dir_count;
    const MapPinDir116 *hit = 0;
    while (lo < hi) {
        uint32_t mid = (lo + hi) >> 1;
        uint16_t mid_id = mdir[mid].map_id;
        if (mid_id == disp_root) {
            hit = &mdir[mid];
            break;
        }
        if (mid_id < disp_root) lo = mid + 1u;
        else hi = mid;
    }
    if (!hit) return;

    const PinDef116 *pins = (const PinDef116*)hit->pins_ptr;
    const uint8_t *qidx_pool = (const uint8_t*)hdr->pin_q_idx_ptr;
    uint32_t out_cnt = 0u;

    for (uint32_t i = 0; i < hit->pin_count && out_cnt < 16u; ++i) {
        const PinDef116 *p = &pins[i];
        /* Skip parent's static outdoor NPC pins when standing outside in parent (Phase 0 draws live NPCs!) */
        if ((p->flags & 1u) != 0u && is_child == 0u) continue;

        uint32_t best_st = 0u;
        uint32_t best_pr = 0u;
        for (uint32_t k = 0; k < p->q_count; ++k) {
            uint8_t qi = qidx_pool[p->q_offset + k];
            uint32_t st = eval_quest_v116(&qtab[qi], 0xFFFFu);
            uint32_t pr = status_prio(st);
            if (pr > best_pr) {
                best_pr = pr;
                best_st = st;
                if (pr == 4u) break; /* Green ✓ is top priority */
            }
        }
        if (best_st != 0u) {
            dc->doors[out_cnt].fx_x   = p->fx_x;
            dc->doors[out_cnt].fx_y   = p->fx_y;
            dc->doors[out_cnt].fx_z   = p->fx_z;
            dc->doors[out_cnt].status = best_st;
            out_cnt++;
        }
    }
    dc->door_count = out_cnt;
}

/* Entry 1: Tiny helper called by HOOK_DRAW_MINIMAP_MARKERS at 0x02780AB8
 * to skip Phase 0 (room-local NPC projection) when displaying a parent .bmmp!
 * Input r4 = RT_CACHE. Returns r5 (in r0? No, let's return in r0 and have 2-inst stub or return in r0).
 * Actually HOOK_DRAW_MINIMAP_MARKERS calls `bl check_skip_phase0_v116` where we can keep it pure C returning uint32_t:
 * In HOOK_DRAW_MINIMAP_MARKERS: r4 = RT_CACHE, r0..r3 are free right before loop! */
__attribute__((section(".text.entry1"), used))
uint32_t get_phase0_count_v116(void) {
    if (g_skip_map_npcs != 0u) return 0u;
    return ((const RtCache*)RT_CACHE_ADDR)->npc_count;
}

/* Helper: fast 32-bit word copy to VRAM/PRAM */
static void copy_u32(uint32_t dst, uint32_t src, uint32_t words) {
    volatile uint32_t *d = (volatile uint32_t*)dst;
    const uint32_t *s = (const uint32_t*)src;
    for (uint32_t i = 0; i < words; ++i) d[i] = s[i];
}

static void upload_worldmap_assets(const Header116 *hdr) {
    /* Unconditional VRAM/PRAM upload on every World Map draw (1,824 B total; <25 us, zero stale cache!) */
    /* 1. Base 4 icons (!, ?, ✓, !R) at 0x06603E00 (128 words = 512 B) */
    copy_u32(SUB_OBJ_VRAM_BASE, DATA_BASE_TILES_ADDR, 128u);
    /* 2. '!+' icon at 0x06603D80 (32 words = 128 B) */
    copy_u32(SUB_OBJ_VRAM_PLUS, hdr->plus_tile_ptr, 32u);
    /* 3. '!1'..'!'9 icons at 0x06603900 (288 words = 1152 B; tiles 0x1C8..0x1EB, free in ALL modes!) */
    copy_u32(SUB_OBJ_VRAM_DIGITS, hdr->digit_tiles_ptr, 288u);
    /* 4. Bank 14 palette at 0x050007C0 (8 words = 32 B) */
    copy_u32(SUB_OBJ_PAL_BANK14, DATA_PAL_ADDR, 8u);
}

/* Entry 2: World Map Quest Markers with count badges (called from WorldMap_Draw epilogue 0x02026308) */
__attribute__((section(".text.entry2"), used))
void draw_worldmap_v116(void *minimap, void *gamestate) {
    (void)gamestate;
    if (!minimap) return;

    const Header116 *hdr = &g_hdr_placeholder;
    uint16_t cur_map = *(volatile uint16_t*)MAP_MGR_ADDR;
    uint32_t fcnt = ((const RtCache*)RT_CACHE_ADDR)->frame_cnt;
    uint32_t tick = (++g_wm_frame) >> 3;

    if (g_wm_last_tick != tick || g_wm_last_map != cur_map || g_wm_last_fcnt != fcnt) {
        g_wm_last_tick = tick;
        g_wm_last_map = cur_map;
        g_wm_last_fcnt = fcnt;

        const WorldLoc116 *locs = (const WorldLoc116*)hdr->world_loc_ptr;
        const QuestDef116 *qtab = (const QuestDef116*)hdr->quests_ptr;
        const uint8_t *qpool    = (const uint8_t*)hdr->world_q_idx_ptr;
        uint32_t out_cnt = 0u;

        for (uint32_t i = 0; i < hdr->world_loc_count && out_cnt < 40u; ++i) {
            const WorldLoc116 *loc = &locs[i];
            int visited = 1;
            if (loc->visit_map_id != 0xFFFFu) {
                visited = FN_IS_MAP_VISITED((void*)MAP_MGR_ADDR, loc->visit_map_id);
            }

            uint32_t n_new = 0u;
            uint32_t has_turnin = 0u;
            uint32_t has_inprog = 0u;
            uint32_t has_repeat = 0u;

            for (uint32_t k = 0; k < loc->q_count; ++k) {
                const QuestDef116 *q = &qtab[qpool[loc->q_offset + k]];
                uint32_t st = eval_quest_v116(q, 0xFFFFu);
                if (st == 3u) has_turnin = 1u;
                else if (st == 1u) n_new++;
                else if (st == 2u) has_inprog = 1u;
                else if (st == 4u) has_repeat = 1u;
            }

            /* Gate unvisited places unless player already has an active quest there */
            if (!visited && !has_inprog && !has_turnin) continue;

            uint8_t cell = 0xFFu;
            if (has_turnin) {
                cell = 2u; /* Green ✓ */
            } else if (n_new >= 1u) {
                cell = (uint8_t)(4u + (n_new >= 10u ? 9u : (n_new - 1u))); /* !1..!9 or !+ */
            } else if (has_inprog) {
                cell = 1u; /* Purple ? */
            } else if (has_repeat) {
                cell = 3u; /* !R */
            }
            if (cell != 0xFFu) {
                g_wm_items[out_cnt].scr_x = loc->scr_x;
                g_wm_items[out_cnt].scr_y = loc->scr_y;
                g_wm_items[out_cnt].cell_idx = cell;
                out_cnt++;
            }
        }
        g_wm_active_cnt = out_cnt;
    }

    if (g_wm_active_cnt == 0u) return;

    upload_worldmap_assets(hdr);

    /* Copy 40-byte SpriteDesc template from minimap + 0x110 (identical to HOOK_DRAW_MINIMAP_MARKERS) */
    uint32_t desc[10];
    const uint32_t *tmpl = (const uint32_t*)((const uint8_t*)minimap + 0x110u);
    for (int i = 0; i < 10; ++i) desc[i] = tmpl[i];

    desc[3] = 0x1000u; /* scale X */
    desc[4] = 0x1000u; /* scale Y */
    uint8_t *db = (uint8_t*)desc;
    *(uint16_t*)(db + 0x1Eu) = 0u;
    *(uint16_t*)(db + 0x20u) = 0x00FFu;
    db[0x25u] = 14u;   /* Palette Bank 14 */
    db[0x26u] = 0u;

    void *spr_mgr = (uint8_t*)minimap + 0x94u;
    for (uint32_t i = 0; i < g_wm_active_cnt; ++i) {
        uint8_t ci = g_wm_items[i].cell_idx;
        uint32_t cell_ptr = (ci < 4u)
            ? (DATA_BASE_CELLS_ADDR + (uint32_t)ci * 8u)
            : (hdr->world_cells_ptr + (uint32_t)(ci - 4u) * 8u);
        desc[1] = cell_ptr;
        desc[2] = cell_ptr;
        desc[5] = (uint32_t)((int32_t)g_wm_items[i].scr_x << 12);
        desc[6] = (uint32_t)((int32_t)g_wm_items[i].scr_y << 12);
        db[0x22u] = g_wm_oam_slots[i];
        FN_DRAW_SPRITE(spr_mgr, desc);
    }
}
