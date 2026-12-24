/* Water Mod v139 — Relooking / Makeover at Patty's Inn (ov003 + ov009), compiled into autoload[7]
 * at 0x027C1500 (code/rodata) + 0x027C1F00..0x027C2000 (256 B BSS, registered in RUNTIME_ZERO_BUFFERS).
 *
 * Features:
 *   1. New bilingual option "Relooking" (FR) / "Makeover" (EN) in Patty's main menu (Windows 0x1d solo
 *      and 0x1e party), reusing Patty's paginated 6-member active party picker (Hero + active companions
 *      1..6 ONLY — never waiting list guests).
 *   2. Launches DQ9's native 3D Character Creator (ov009 + ov015) pre-populated with the chosen
 *      character's exact current sex, body proportions, hairstyle, hair color, face, skin tone,
 *      eye color, vocation preview, and current name, with ALL 8 tabs immediately unlocked.
 *   3. On confirmation:
 *      - Copies ONLY sex, appearance (face, hair, skin, eyes, hair color, body height/width), and
 *        edited name back onto the live character without touching level, XP, vocations, skill points,
 *        spells, inventory, or quests.
 *      - Checks all 8 equipment categories via ARM9_CAN_EQUIP (bit 0x80 = strictly gender-locked):
 *        any piece incompatible with the new sex is cleanly unequipped (runtime + save + head extra)
 *        and returned safely to the Equipment Bag (ARM9_EQBAG_ADD), followed by ARM9_RECALC_STATS.
 *      - Patty's native ov003 return task automatically reloads all 3D Inn actor models and displays
 *        a bilingual FR/EN completion dialogue (mentioning unequipped gender gear if any).
 */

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
typedef void (*fn_set_eq_save_t)(void *actor, s32 save_idx, s32 item_id);
typedef u32 (*fn_eqbag_add_t)(void *eq_bag, s32 item_id, s32 qty, s32 cat);
typedef u8 *(*fn_find_lbl_t)(void *lbl_mgr, u32 lbl_id);
typedef void (*fn_bm_close_all_t)(void *bm_mgr);
typedef void (*fn_bm_redraw_t)(void *bm_mgr, u32 win_id);
typedef void (*fn_unequip_cat_t)(void *char_data, s32 cat);
typedef void (*fn_recalc_stats_t)(void *char_data, void *unused);
typedef u32 (*fn_can_equip_t)(s32 phys_id, const void *item_rec);
typedef const char *(*fn_msg_lookup_t)(void *msg_mgr, s32 msg_id);

typedef u8 *(*fn_field_ctx_t)(void);
typedef void (*fn_ov3_launch_cm_t)(void *field_ctx, u32 vocation);
typedef void (*fn_ov9_set_state_t)(void *cm, u32 state);

#define ARM9_GET_GS         ((fn_get_gs_t)0x0200f398)
#define ARM9_GET_LANG       ((fn_get_lang_t)0x0200fb10)
#define ARM9_GET_ACTOR      ((fn_get_actor_t)0x0200ff2c)
#define ARM9_GET_INV        ((fn_get_inv_t)0x02010838)
#define ARM9_SET_EQ_SAVE    ((fn_set_eq_save_t)0x02052d8c)
#define ARM9_GET_CHAR       ((fn_get_char_t)0x02053c7c)
#define ARM9_EQBAG_ADD      ((fn_eqbag_add_t)0x0207c388)
#define ARM9_FIND_LBL       ((fn_find_lbl_t)0x0207f6bc)
#define ARM9_BM_CLOSE_ALL   ((fn_bm_close_all_t)0x0207fe54)
#define ARM9_BM_REDRAW      ((fn_bm_redraw_t)0x020813fc)
#define ARM9_UNEQUIP_CAT    ((fn_unequip_cat_t)0x02083748)
#define ARM9_RECALC_STATS   ((fn_recalc_stats_t)0x02083e38)
#define ARM9_CAN_EQUIP      ((fn_can_equip_t)0x020dd4d4)
#define ARM9_MSG_LOOKUP     ((fn_msg_lookup_t)0x020e0444)

#define OV17_FIELD_CTX      ((fn_field_ctx_t)0x0218b5b0)
#define OV3_LAUNCH_CM       ((fn_ov3_launch_cm_t)0x0217e5dc)
#define OV9_SET_STATE       ((fn_ov9_set_state_t)0x021855dc)

#define SIDE_PTR            ((const volatile u8 *)0x023dbf00)
#define RELEASE_DATA_PTR    ((volatile u8 *)0x023dbf20)

#define LBL_MAKEOVER_SOLO   0x00d6
#define LBL_MAKEOVER_PARTY  0x00d7
#define SID_DROPOFF_TITLE   0x003b
#define SID_MAKEOVER_TITLE  0x00ca

#define CUSTOM_MSG_PICK     0x0101
#define CUSTOM_MSG_DONE     0x0102

/* Exact DQ9 equipment slot mappings (verified against ov005 & alchemy136.c) */
__attribute__((section(".ov9.rodata"))) static const u8 g_cat_to_slot[8] = {8, 9, 0, 1, 7, 5, 6, 10};
__attribute__((section(".ov9.rodata"))) static const u8 g_cat_to_save[8] = {7, 8, 0, 1, 6, 4, 5, 9};

/* Exact ov009@0x02188b14 forward maps (UI index -> raw model index) */
__attribute__((section(".ov9.rodata"))) static const u8 g_face_map_m[10] = {4, 0, 1, 2, 3, 5, 6, 7, 8, 9};
__attribute__((section(".ov9.rodata"))) static const u8 g_face_map_f[10] = {1, 0, 2, 3, 4, 5, 6, 7, 8, 9};
__attribute__((section(".ov9.rodata"))) static const u8 g_hair_map_m[10] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
__attribute__((section(".ov9.rodata"))) static const u8 g_hair_map_f[10] = {6, 0, 1, 2, 3, 4, 5, 7, 8, 9};

/* Exact ov009@0x0218aa70 body proportion tables: (height, width) for UI index 0..4 */
__attribute__((section(".ov9.rodata"))) static const s16 g_body_m[5][2] = {
    {3768, 4255}, {3637, 4136}, {3850, 4014}, {4132, 3891}, {3870, 3764}
};
__attribute__((section(".ov9.rodata"))) static const s16 g_body_f[5][2] = {
    {3768, 4177}, {3641, 4091}, {3809, 3973}, {4132, 3891}, {3768, 3764}
};

/* Runtime state placed in dedicated 256-byte BSS section at 0x027C1F00..0x027C2000 */
typedef struct {
    u8 mode;            /* 1 while picking an active party member in Patty state 3 */
    u8 active;          /* 1 while inside ov009 or returning to Patty state 0 */
    u8 target_pid;      /* Selected active member physical ID (0,1,2,3,233,234) */
    u8 unequipped_cnt;  /* Count of gender-locked equipment pieces returned to Bag */
    u8 confirmed;       /* 1 if user confirmed inside ov009 */
    u8 _pad[3];
    char msg_buf[232];  /* Dynamic bilingual confirmation message for Patty */
} makeover_state_t;

__attribute__((section(".bss.mkstate")))
static makeover_state_t g_mk;

static int valid_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u && (a & 3u) == 0u;
}

static int valid_cstr_ptr(const void *p) {
    u32 a = (u32)p;
    return a >= 0x02000000u && a < 0x027ff000u;
}

static u32 is_french(void) {
    u8 *gs = ARM9_GET_GS();
    if (valid_ptr(gs)) {
        return ARM9_GET_LANG(gs) == 2u ? 1u : 0u;
    }
    return 0u;
}

__attribute__((noinline))
static char *put_str(char *dst, char *end, const char *s) {
    while (*s && dst < end) {
        *dst++ = *s++;
    }
    return dst;
}

static u32 get_active_party_ids(u8 *inv_mgr, u8 out_ids[6]) {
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

__attribute__((section(".ov9.text"), noinline))
static u8 inv_map_10(const u8 tbl[10], s32 raw) {
    if (raw >= 0 && raw < 10) {
        for (u32 i = 0u; i < 10u; i++) {
            if ((s32)tbl[i] == raw) return (u8)i;
        }
    }
    return 0u;
}

__attribute__((section(".ov9.text"), noinline))
static u8 match_body_idx(u32 sex, s16 h, s16 w) {
    const s16 (*tbl)[2] = sex ? g_body_f : g_body_m;
    u32 best = 2u;
    u32 best_err = 0x7fffffffu;
    for (u32 i = 0u; i < 5u; i++) {
        s32 dh = (s32)h - (s32)tbl[i][0];
        s32 dw = (s32)w - (s32)tbl[i][1];
        if (dh < 0) dh = -dh;
        if (dw < 0) dw = -dw;
        u32 err = (u32)(dh + dw);
        if (err < best_err) {
            best_err = err;
            best = i;
        }
    }
    return (u8)best;
}

/* Hook 1 (ov003@0x02162154): Patty main menu option dispatch.
 * Returns 1 if Makeover was selected (caller jumps to 0x0216247c), 0 for vanilla switch. */
u32 mk139_on_menu_sel(u8 *patty, void *bm_mgr, s32 sel_lbl) {
    if (sel_lbl != LBL_MAKEOVER_SOLO && sel_lbl != LBL_MAKEOVER_PARTY) {
        g_mk.mode = 0u;
        return 0u;
    }
    if (!valid_ptr(patty) || !valid_ptr(bm_mgr)) return 0u;

    u8 *gs = ARM9_GET_GS();
    u8 *inv_mgr = valid_ptr(gs) ? ARM9_GET_INV(gs) : (u8 *)0;
    u8 ids[6];
    u32 n = get_active_party_ids(inv_mgr, ids);
    if (n == 0u) {
        g_mk.mode = 0u;
        return 0u;
    }

    /* Populate Patty's 6-party picker buffer (0x023DBF20) with ALL active members (Hero included!) */
    volatile u8 *rdata = RELEASE_DATA_PTR;
    for (u32 i = 0u; i < n; i++) {
        rdata[i] = ids[i];
    }
    for (u32 i = n; i < 6u; i++) {
        rdata[i] = 0u;
    }
    rdata[6] = 0u; /* Page 0 */
    rdata[7] = 0u;

    patty[0x4ad] = (u8)n;
    g_mk.mode = 1u;

    ARM9_BM_CLOSE_ALL(bm_mgr);
    *(s16 *)(patty + 0x484) = CUSTOM_MSG_PICK;
    patty[0x4a3] = 3u; /* Reuse Patty's paginated active-party picker! */
    patty[0x4a4] = 0u;
    return 1u;
}

/* Hook 2 (ov003@0x02162c08): State 3 sub 0 title window (Win 0x12, LBL 0x54).
 * Swaps LBL 0x54's native bm_lui str_id (+0x0e) to SID_MAKEOVER_TITLE ("Relooking"/"Makeover")
 * in Makeover mode and restores SID_DROPOFF_TITLE ("Laisser un ami"/"Drop Off...") otherwise. */
void mk139_state3_title(u8 *bm_mgr, u32 win_id) {
    if (valid_ptr(bm_mgr)) {
        u8 *l54 = ARM9_FIND_LBL(bm_mgr + 4, 0x54u);
        if (valid_ptr(l54)) {
            *(s16 *)(l54 + 0x0e) = g_mk.mode ? (s16)SID_MAKEOVER_TITLE : (s16)SID_DROPOFF_TITLE;
        }
    }
    ARM9_BM_REDRAW(bm_mgr, win_id);
}

/* Hook 3 (ov003@0x02162d3c): State 3 sub 1 right after picking a member from the 6-party list.
 * Returns 1 if Makeover launched ov009 (caller returns from state 3), 0 for vanilla Drop Off. */
u32 mk139_on_pick_member(u8 *patty, void *bm_mgr) {
    if (!g_mk.mode || !valid_ptr(patty)) return 0u;

    s16 pid_s = *(const s16 *)(patty + 0x482);
    u32 pid = (u32)(u8)pid_s;
    if (pid > 3u && pid != 233u && pid != 234u) {
        g_mk.mode = 0u;
        return 0u;
    }

    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return 0u;
    u8 *actor = ARM9_GET_ACTOR(gs, pid);
    if (!valid_ptr(actor)) return 0u;
    u8 *cdata = ARM9_GET_CHAR(actor);
    if (!valid_ptr(cdata)) return 0u;

    u32 voc = *(const u32 *)(cdata + 0x950);
    if (voc < 1u || voc > 12u) voc = 6u; /* Minstrel fallback */

    g_mk.mode = 0u;
    g_mk.active = 1u;
    g_mk.target_pid = (u8)pid;
    g_mk.unequipped_cnt = 0u;
    g_mk.confirmed = 0u;

    u8 *fctx = OV17_FIELD_CTX();
    OV3_LAUNCH_CM(fctx, voc);
    *(u32 *)(patty + 0x464) |= 0x80000u;
    if (valid_ptr(bm_mgr)) {
        ARM9_BM_CLOSE_ALL(bm_mgr);
    }
    patty[0x4a3] = 0x10u; /* Clean exit Patty menu task while Task 0x18 runs ov009 */
    patty[0x4a4] = (u8)(patty[0x4a4] + 1u);
    return 1u;
}

/* Hook 4 (ov003@0x02161e2c): Patty state 0 init (fresh entry or return from ov009).
 * Returns 1 if Makeover return was handled (caller jumps to 0x02161fc4), 0 for vanilla. */
u32 mk139_on_state0_ret(u8 *patty) {
    g_mk.mode = 0u;
    if (!g_mk.active || !valid_ptr(patty)) return 0u;

    u8 ret_code = patty[0x4a1]; /* 1 = confirmed ov009, 2 = cancelled ov009 */
    u8 did_confirm = g_mk.confirmed;
    u8 unemp = g_mk.unequipped_cnt;
    u32 pid = g_mk.target_pid;
    g_mk.active = 0u;
    g_mk.confirmed = 0u;

    if (ret_code == 1u && did_confirm) {
        const char *name = "???";
        u8 *gs = ARM9_GET_GS();
        if (valid_ptr(gs)) {
            u8 *actor = ARM9_GET_ACTOR(gs, pid);
            if (valid_ptr(actor)) {
                const char *nm = *(const char *const *)(actor + 0x134);
                if (valid_cstr_ptr(nm) && nm[0] != '\0') {
                    name = nm;
                }
            }
        }
        char *p = g_mk.msg_buf;
        char *end = g_mk.msg_buf + sizeof(g_mk.msg_buf) - 1;
        if (is_french()) {
            p = put_str(p, end, "//Tulipe// Et voil<`a><!> Le nouveau look de ");
            p = put_str(p, end, name);
            p = put_str(p, end, " est pr<^e>t<!>");
            if (unemp > 0u) {
                p = put_str(p, end, "<PAGE>//Tulipe// J<1>ai remis dans ton sac les pi<`e>ces r<'e>serv<'e>es <`a> l<1>autre sexe.");
            }
            p = put_str(p, end, "<PAD_WAIT><ADD>");
        } else {
            p = put_str(p, end, "//Patty// Ta-da! ");
            p = put_str(p, end, name);
            p = put_str(p, end, "<1>s brand-new look is all ready!");
            if (unemp > 0u) {
                p = put_str(p, end, "<PAGE>//Patty// I put any gender-specific gear back into your bag.");
            }
            p = put_str(p, end, "<PAD_WAIT><ADD>");
        }
        *p = '\0';

        *(s16 *)(patty + 0x484) = CUSTOM_MSG_DONE;
        *(s16 *)(patty + 0x486) = 2; /* "Need anything else?" */
    } else {
        *(s16 *)(patty + 0x484) = 2;
        *(s16 *)(patty + 0x486) = -1;
    }

    patty[0x4a3] = 1u; /* Return cleanly to Patty's main menu */
    patty[0x4a4] = 0u;
    patty[0x4a5] = 0u;
    return 1u;
}

/* Hook 5 (ov003@0x02161100 & 0x02161128): Patty str_lui message lookup */
const char *mk139_msg_lookup(void *msg_mgr, s32 msg_id) {
    if (msg_id == CUSTOM_MSG_PICK) {
        return is_french()
            ? "//Tulipe// Qui veux-tu relooker<,> mon chou<?><ADD>"
            : "//Patty// Who<1>s getting a makeover<,> sugar?<ADD>";
    }
    if (msg_id == CUSTOM_MSG_DONE) {
        return g_mk.msg_buf;
    }
    return ARM9_MSG_LOOKUP(msg_mgr, msg_id);
}

/* Hook 6 (ov009@0x02185940): Pre-populate ov009 UI state & name buffers from the target character! */
__attribute__((section(".ov9.text")))
void mk139_ov9_prefill(u8 *cm) {
    if (!g_mk.active || !valid_ptr(cm)) return;
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(gs)) return;
    u8 *actor = ARM9_GET_ACTOR(gs, g_mk.target_pid);
    if (!valid_ptr(actor)) return;
    u8 *cdata = ARM9_GET_CHAR(actor);
    if (!valid_ptr(cdata)) return;

    u8 b49c = cdata[0x49c];
    u8 b49d = cdata[0x49d];
    u32 sex = (u32)(b49c & 1u);
    u8 skin = (u8)((b49c >> 1) & 7u);
    u8 eye = (u8)((b49c >> 4) & 0x0fu);
    if (eye > 7u) eye = 0u;
    u8 hair_col = (u8)(b49d & 0x0fu);
    if (hair_col > 9u) hair_col = 0u;

    s32 raw_face = (s32)(*(const s16 *)(cdata + 0x48c)) - 0x233c;
    s32 raw_hair = (s32)(*(const s16 *)(cdata + 0x48e)) - 0x2328;
    u8 ui_face = inv_map_10(sex ? g_face_map_f : g_face_map_m, raw_face);
    u8 ui_hair = inv_map_10(sex ? g_hair_map_f : g_hair_map_m, raw_hair);

    s16 h = *(const s16 *)(cdata + 0x4a0);
    s16 w = *(const s16 *)(cdata + 0x4a2);
    u8 ui_body = match_body_idx(sex, h, w);

    /* Unlock all 8 customization tabs immediately for both sexes */
    cm[0xda0] = 8u;
    cm[0xda1] = 8u;
    cm[0xda3] = (u8)sex;

    /* Copy shared traits (body, eyes, skin, hair color) to BOTH sex slots so toggling sex keeps them! */
    cm[0xda4] = ui_body;
    cm[0xda5] = ui_body;
    cm[0xda8] = eye;
    cm[0xda9] = eye;
    cm[0xdaa] = skin;
    cm[0xdab] = skin;
    cm[0xdae] = hair_col;
    cm[0xdaf] = hair_col;

    /* Set exact face & hairstyle for the character's current sex */
    cm[0xda6 + sex] = ui_face;
    cm[0xdac + sex] = ui_hair;

    /* Pre-fill BOTH Male and Female name buffers with the character's current name */
    char **names = *(char ***)(cm + 0xdb0);
    if (valid_ptr(names)) {
        const char *src = (const char *)(cdata + 0x3c);
        for (u32 s = 0u; s < 2u; s++) {
            char *dst = names[s];
            if (!valid_cstr_ptr(dst)) continue;
            u32 k = 0u;
            while (k < 0x40u && src[k] != '\0') {
                dst[k] = src[k];
                k++;
            }
            dst[k] = '\0';
        }
    }
}

/* Hook 7 (ov009@0x021876a4): On confirm in Mode 1, apply ONLY appearance/sex/name to target_pid
 * and cleanly unequip any gender-locked equipment back into the Equipment Bag!
 * Returns 1 if Makeover handled commit (caller jumps to 0x02187b00), 0 for vanilla companion recruit. */
__attribute__((section(".ov9.text")))
u32 mk139_ov9_commit(u8 *cm) {
    if (!g_mk.active || !valid_ptr(cm)) return 0u;

    u8 *tmp = *(u8 **)(cm + 0xd88);
    u8 *gs = ARM9_GET_GS();
    if (!valid_ptr(tmp) || !valid_ptr(gs)) return 0u;
    u8 *inv_mgr = ARM9_GET_INV(gs);
    u8 *actor = ARM9_GET_ACTOR(gs, g_mk.target_pid);
    if (!valid_ptr(inv_mgr) || !valid_ptr(actor)) return 0u;
    u8 *dst = ARM9_GET_CHAR(actor);
    if (!valid_ptr(dst)) return 0u;

    /* 1. Copy ONLY appearance + sex bytes (never touches level/XP/vocations/skills/spells/inventory) */
    *(s16 *)(dst + 0x48c) = *(const s16 *)(tmp + 0x48c); /* Face model ID */
    *(s16 *)(dst + 0x48e) = *(const s16 *)(tmp + 0x48e); /* Hair model ID */
    dst[0x49c] = tmp[0x49c];                             /* Sex | Skin | Eyes */
    dst[0x49d] = (u8)((dst[0x49d] & 0xf0u) | (tmp[0x49d] & 0x0fu)); /* Hair color */
    *(s16 *)(dst + 0x4a0) = *(const s16 *)(tmp + 0x4a0); /* Body height */
    *(s16 *)(dst + 0x4a2) = *(const s16 *)(tmp + 0x4a2); /* Body width */

    /* Copy name if non-empty (max 31 bytes + NUL; actor+0x134 points directly into dst+0x3c) */
    if (tmp[0x3c] != '\0') {
        u32 k = 0u;
        while (k < 31u && tmp[0x3c + k] != '\0') {
            dst[0x3c + k] = tmp[0x3c + k];
            k++;
        }
        dst[0x3c + k] = '\0';
    }

    /* 2. Check all 8 equipment categories for strict gender incompatibility (ARM9_CAN_EQUIP bit 0x80).
     * Check Accessory (cat 7) FIRST in case an accessory itself affects gender equip rules, then 0..6. */
    __attribute__((section(".ov9.rodata"))) static const u8 check_order[8] = {7u, 0u, 1u, 2u, 3u, 4u, 5u, 6u};
    u32 unemp = 0u;
    for (u32 idx = 0u; idx < 8u; idx++) {
        u32 cat = check_order[idx];
        s16 save_id = *(const s16 *)(dst + 0x488u + ((u32)g_cat_to_save[cat] << 1));
        if (save_id <= 0) continue;
        u8 *slot_p = dst + 0x194u + ((u32)g_cat_to_slot[cat] << 5);
        u32 bag_cat = (*(const u32 *)(slot_p + 8)) & 0x0fu;
        if (bag_cat > 7u) continue;
        s16 item_id = *(const s16 *)(slot_p + 0x18);
        if (item_id <= 0 || item_id != save_id) continue;

        u32 rc = ARM9_CAN_EQUIP((s32)g_mk.target_pid, slot_p);
        if ((rc & 0x80u) != 0u) {
            ARM9_SET_EQ_SAVE(actor, (s32)g_cat_to_save[cat], -1);
            ARM9_UNEQUIP_CAT(dst, (s32)cat);
            if (cat == 2u) {
                *(s16 *)(dst + 0x49e) = -1;
            }
            ARM9_EQBAG_ADD(inv_mgr + 0x1d4, (s32)item_id, 1, (s32)bag_cat);
            unemp++;
        }
    }

    ARM9_RECALC_STATS(dst, (void *)0);
    g_mk.unequipped_cnt = (u8)unemp;
    g_mk.confirmed = 1u;

    /* Mark ov009 as confirmed (bit 0x400) and transition cleanly to exit state 0x0b */
    *(u32 *)(cm + 0xd9c) |= 0x400u;
    OV9_SET_STATE(cm, 0x0bu);
    return 1u;
}

extern u8 __bss_start[];
extern u8 __bss_end[];

__attribute__((section(".start"), used))
const u32 makeover139_api[] = {
    0x3933314du, /* 'M139' magic */
    (u32)mk139_on_menu_sel,
    (u32)mk139_state3_title,
    (u32)mk139_on_pick_member,
    (u32)mk139_on_state0_ret,
    (u32)mk139_msg_lookup,
    (u32)mk139_ov9_prefill,
    (u32)mk139_ov9_commit,
    (u32)&g_mk,
    (u32)__bss_start,
    (u32)__bss_end,
};
