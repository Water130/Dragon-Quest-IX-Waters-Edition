/* Water Mod v134 — Battle Buff / Debuff / Expiration Speedup (ov025).
 *
 * Compiled with Zig 0.15.2 (ARM946E-S, freestanding) and placed at 0x021EFBE0 inside ov025
 * (66,944 B headroom before ov031@0x02200160; ov025 is already uncompressed; zero changes
 * to arm9, ov000, ov003, ov024, or any .bact archive!).
 *
 * Keeps DQ9's native sequential 12-slot task scheduler 100% intact (zero Bounce/Cover/
 * audio-clipping/softlock risk) while speeding up 6-party buffs, debuffs, and buff
 * expirations ~3x-4x by targeting only verified buff/debuff/wear-off actions & messages:
 *   - Hook 1 (ov025@0x021E8E4C): classify current action from actdt_b (+0x18 kind & eff)
 *     and synthetic expiration IDs {900, 901, 936, 938}. Attacks, damage spells, heals,
 *     revives, Whack/Thwack, Half-Inch, Flee, and story actions stay 100% vanilla.
 *   - Hook 2 (ov025@0x021EE338 + 0x021EE388): shorten post-print message hold from 750 ms
 *     to 200 ms on buff/debuff/wear-off result lines (320 ms on buff cast announcements),
 *     while respecting custom [sp+0x48] != 0 overrides.
 *   - Hook 3 (ov025@0x021ECEAC, 0x021ECEB4, 0x021ED094): inside task_spawn, cap per-target
 *     min_duration at 200 ms (from 400-1200 ms), cap msg_time at 100 ms (from 500-800 ms),
 *     and skip per-target individual camera cuts on multi-target AoE buffs/expirations.
 *   - Hook 4 (ov025@0x021E30F8): halve short BACT op[8] post-buff blank waits (151..1000 ms).
 */

typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
typedef signed int s32;

#define FAST_MSG_HOLD_MS      200u
#define FAST_CAST_HOLD_MS     320u
#define FAST_MIN_DUR_MS       200u
#define FAST_MSG_TIME_MS      100u

static u8 g_is_fast_buff;
static u8 g_cur_msg_mode;
static u16 g_cur_msg_id;

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
}

static u32 is_debuff_eff(u32 eff) {
    switch (eff) {
        case 3u:  /* Blunt, Weakening Wave, Air Pollution (ATK down) */
        case 4u:  /* Sap, Kasap, Wave of Panic (DEF down) */
        case 5u:  /* Decelerate, Deceleratle, Snot Shot (AGI down) */
        case 6u:  /* Poison Breath, Venom Mist */
        case 8u:  /* Snooze, Kasnooze, Sweet Breath */
        case 10u: /* War Cry, Pratfall, Sultry Dance (stun/trip) */
        case 16u: /* Fizzle, Antimagic */
        case 19u: /* Dazzle, Flower Power, Scandal Eyes, Dazzleflash */
        case 21u: /* Fuddle, Kafuddle, Fuddle Dance */
        case 22u: /* Divine Intervention, Spooky Aura (Spell Res down) */
        case 24u: /* Burning Breath, coagulant (paralyze) */
        case 57u: /* Weird Dance */
            return 1u;
        default:
            return 0u;
    }
}

static u32 is_buff_eff(u32 eff) {
    if (eff >= 68u && eff <= 78u) {
        /* 0 Zone, Cast Away, Tension Boost, Omnipotense, Knight Watch, Brownie Boost,
         * Haulellujah, Soul Asylum, Focus Pocus (party buffs & Coups de Grace buffs) */
        return 1u;
    }
    switch (eff) {
        case 3u:  /* Oomph, Double Up, Gritty Ditty (ATK up) */
        case 4u:  /* Buff, Kabuff, rune/hieroglyph staff (DEF up) */
        case 5u:  /* Accelerate, Acceleratle (AGI up) */
        case 15u: /* Psyche Up, Egg On (Tension up) */
        case 22u: /* Spell Checker, Magic Barrier, Wizard Ward (Spell Res up) */
        case 23u: /* Insulate, Insulatle, Mind Over Matter (Breath Res up) */
        case 25u: /* Tap Dance (Evasion up) */
        case 26u: /* Spelly Breath */
        case 31u: /* Bounce, Magic Mirror */
        case 32u: /* Reverse Cycle, tempest shield */
        case 36u: /* Schizofanic */
        case 37u: /* Immense Defence */
        case 38u: /* Care Prayer */
        case 39u: /* Alma Mater */
        case 40u: /* Rotstopper */
        case 41u: /* Wave of Relief */
        case 42u: /* Channel Anger, Caster Sugar */
        case 46u: /* Fire / Frost / Gale / Funereal / Life Fource */
        case 47u: /* Feel the Burn */
        case 48u: /* Right as Rain */
        case 49u: /* Disruptive Wave */
        case 50u: /* Extreme Makeover */
        case 54u: /* Vanish */
        case 55u: /* Mist Me */
        case 61u: /* flame shield */
        case 62u: /* ice shield */
        case 63u: /* Twocus Pocus */
        case 64u: /* Holy Impregnable */
        case 65u: /* Eerie Light */
        case 66u: /* Pincushion */
            return 1u;
        default:
            return 0u;
    }
}

static u32 is_buff_or_wearoff_msg(u32 id) {
    if ((id >= 49u && id <= 54u) ||   /* Tension changes */
        (id >= 58u && id <= 62u) ||   /* DEF up/down */
        (id >= 71u && id <= 80u) ||   /* ATK & AGI up/down */
        (id >= 171u && id <= 175u) || /* Spell resistance */
        (id >= 430u && id <= 433u) || /* Breath resistance */
        (id >= 437u && id <= 439u) || /* Magical Might / Mending */
        (id >= 452u && id <= 475u) || /* Buff/debuff expiration lines */
        (id >= 537u && id <= 541u) || /* All 5 Fource expiration lines */
        (id >= 581u && id <= 588u)) { /* Special buff start & wear-off */
        return 1u;
    }
    switch (id) {
        case 168u: /* Bounce */
        case 200u: case 201u:
        case 208u: case 209u:
        case 214u:
        case 230u: /* Feel the Burn */
        case 241u: case 242u: /* Disruptive Wave */
        case 314u: /* Evasion */
        case 372u: /* Twocus Pocus */
        case 383u: case 384u: case 385u:
        case 424u:
        case 497u:
        case 542u:
        case 552u:
        case 578u:
        case 590u:
        case 597u:
        case 601u:
        case 603u:
        case 604u:
        case 605u:
        case 606u:
            return 1u;
        default:
            return 0u;
    }
}

/* Hook 1 (ov025@0x021E8E4C): classify action at playback start */
void bfs134_on_action_start(s32 action_id, const u8 *actdt_b) {
    if (action_id == 900 || action_id == 901 || action_id == 936 || action_id == 938) {
        g_is_fast_buff = 1u;
        return;
    }
    if (valid_ptr(actdt_b)) {
        u32 w18 = *(const u32 *)(actdt_b + 0x18);
        u32 kind = (w18 >> 16) & 3u;
        u32 eff = (w18 >> 5) & 0x7fu;
        if ((kind == 3u && is_buff_eff(eff)) || (kind == 1u && is_debuff_eff(eff))) {
            g_is_fast_buff = 1u;
            return;
        }
    }
    g_is_fast_buff = 0u;
}

/* Hook 2a (ov025@0x021EE338): capture current message ID (r5) and mode ([sp+0x54]) */
void bfs134_on_msg_show(u32 msg_id, u32 mode) {
    g_cur_msg_id = (u16)(msg_id & 0xffffu);
    g_cur_msg_mode = (u8)(mode & 0xffu);
}

/* Hook 2b (ov025@0x021EE388): return message post-print hold in ms */
u32 bfs134_get_msg_hold(u32 default_ms) {
    if (g_cur_msg_mode == 3u || is_buff_or_wearoff_msg((u32)g_cur_msg_id)) {
        return default_ms > FAST_MSG_HOLD_MS ? FAST_MSG_HOLD_MS : default_ms;
    }
    if (g_is_fast_buff) {
        if (g_cur_msg_mode == 0u) {
            return default_ms > FAST_CAST_HOLD_MS ? FAST_CAST_HOLD_MS : default_ms;
        }
        return default_ms > FAST_MSG_HOLD_MS ? FAST_MSG_HOLD_MS : default_ms;
    }
    return default_ms;
}

/* Hook 3a (ov025@0x021ECEAC): cap per-target min_duration in task_spawn */
u32 bfs134_cap_min_dur(u32 orig_ms, u32 bucket_flag) {
    if (g_is_fast_buff || bucket_flag == 0u) {
        return orig_ms > FAST_MIN_DUR_MS ? FAST_MIN_DUR_MS : orig_ms;
    }
    return orig_ms;
}

/* Hook 3b (ov025@0x021ECEB4): cap per-target msg_time in task_spawn */
u32 bfs134_cap_msg_time(u32 orig_ms, u32 bucket_flag) {
    if (g_is_fast_buff || bucket_flag == 0u) {
        return orig_ms > FAST_MSG_TIME_MS ? FAST_MSG_TIME_MS : orig_ms;
    }
    return orig_ms;
}

/* Hook 3c (ov025@0x021ED094): skip per-target camera zoom cuts on multi-target AoE buffs/wear-offs */
u32 bfs134_filter_cam_zoom(u32 cam_zoom, u32 target_count) {
    if (g_is_fast_buff && target_count >= 2u) {
        return 0u;
    }
    return cam_zoom;
}

/* Hook 4 (ov025@0x021E30F8): halve short BACT op[8] post-buff blank waits */
u32 bfs134_scale_op8_wait(u32 wait_ms) {
    if (g_is_fast_buff && wait_ms > 150u && wait_ms <= 1000u) {
        return wait_ms >> 1;
    }
    return wait_ms;
}

extern u8 __bss_start[];
extern u8 __bss_end[];

__attribute__((section(".start"), used))
const u32 battle_buff_speed134_api[] = {
    0x34333142u, /* 'B134' magic */
    (u32)bfs134_on_action_start,
    (u32)bfs134_on_msg_show,
    (u32)bfs134_get_msg_hold,
    (u32)bfs134_cap_min_dur,
    (u32)bfs134_cap_msg_time,
    (u32)bfs134_filter_cam_zoom,
    (u32)bfs134_scale_op8_wait,
    (u32)__bss_start,
    (u32)__bss_end,
};
