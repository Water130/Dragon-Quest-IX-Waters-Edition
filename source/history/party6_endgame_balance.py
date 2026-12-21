# Historical Water’s Edition patch source. See README.md in this directory.
"""Player-only endgame arithmetic prototype on v16's resident combat code.

Reuse the game's RNG and float arithmetic. The original range/spread draws are
consumed in their original order, including the otherwise redundant fixed-base
draw. Final handlers, elements, resistance, tension, hit counts and caps remain
in the native combat pipeline. This module is not a release certification.
"""
import struct
from build_mod import asm

BASE = 0x023D4800
SIZE = 0x0800
ENTRY = BASE + 0x000
SELECT = BASE + 0x120
CURVE = BASE + 0x1E0
ARTISTIC = BASE + 0x230
JUGGLE_SCALE = BASE + 0x2E0
GIG_ENTRY = BASE + 0x328
AUTO_ENTRY = BASE + 0x380
GIG_ADD = BASE + 0x3D8
AUTO_ADD = BASE + 0x400
WOLF_COEFF = BASE + 0x428
MP_HELPER = BASE + 0x438
TABLE = BASE + 0x4A0
MP_TABLE = BASE + 0x680
MP_DISPATCH = BASE + 0x750
MP_DISPATCH_LIMIT = BASE + 0x7F0
# Relocated out of sec[6] 0x023D2CE0..0x023D2FA0 (which is party6_combat_resident's
# live 8-enemy CLONES runtime buffer!) into verified code-only padding in sec[5]:
#   wrappers 0..8:  0x023D3124..0x023D31FC (9 x 24 = 216 B, between exp_v20 INIT and ROW)
#   wrappers 9..12: 0x023D33D8..0x023D3438 (4 x 24 = 96 B, between exp_v20 BLIT_BARS and TICK)
MP_WRAPPER_STRIDE = 0x18
MP_WRAPPERS_SLOT0 = 0x023D3124
MP_WRAPPERS_SLOT0_COUNT = 9
MP_WRAPPERS_SLOT0_LIMIT = 0x023D3200
MP_WRAPPERS_SLOT1 = 0x023D33D8
MP_WRAPPERS_SLOT1_LIMIT = 0x023D3480
OLD_MP_WRAPPERS_V20 = 0x023D2CE0
OLD_MP_WRAPPER_STRIDE_V20 = 0x38
OLD_BASE_ENTRY = 0x023D2B18
GUARD = b"P6-ENDGAME-V17!!"


def wrapper_addr(index):
    if index < MP_WRAPPERS_SLOT0_COUNT:
        return MP_WRAPPERS_SLOT0 + index * MP_WRAPPER_STRIDE
    return MP_WRAPPERS_SLOT1 + (index - MP_WRAPPERS_SLOT0_COUNT) * MP_WRAPPER_STRIDE

# Weights: natural Strength/Deftness, battle Charm/Might/Mending/Agility.
# Numerator weights and scaled thresholds avoid intermediate half-stat loss.
SELECTORS = {
    "deftness": ((0, 1, 0, 0, 0, 0), 1),
    "deftness_half_might": ((0, 2, 0, 1, 0, 0), 2),
    "charm_might": ((0, 0, 7, 3, 0, 0), 10),
    "charm_deftness": ((0, 1, 1, 0, 0, 0), 1),
    "strength_half_agility": ((2, 0, 0, 0, 0, 1), 2),
    "strength_half_agility_deftness": ((2, 1, 0, 0, 0, 1), 2),
    "strength_might": ((1, 0, 0, 1, 0, 0), 1),
    "mending": ((0, 0, 0, 0, 1, 0), 1),
    "might": ((0, 0, 0, 1, 0, 0), 1),
    "charm": ((0, 0, 1, 0, 0, 0), 1),
}
# action, selector, low, high, base, peak, proposed MP, original draw count.
# Recalibrated V3 (2026-12-09): Gladiator stays #1 sustained physical leader;
# comparable offensive classes reach ~85-95% using their own signature skills.
ROWS = [
    (133, "deftness", 300, 950, 150, 680, 14, 2),
    (124, "deftness_half_might", 200, 1100, 105, 520, 6, 2),
    (167, "charm_might", 50, 720, 20, 250, 2, 2),
    (195, "charm_might", 200, 750, 210, 700, 15, 2),
    (479, "charm_deftness", 500, 1500, 550, 840, 0, 2),
    (102, "strength_half_agility", 300, 950, 220, 830, 14, 1),
    (144, "strength_half_agility_deftness", 500, 1350, 110, 540, 8, 1),
    (67, "strength_might", 500, 1450, 160, 580, 15, 1),
    (68, "strength_might", 500, 1450, 260, 840, 26, 1),
    (74, "strength_might", 500, 1450, 205, 680, 24, 1),
    (120, "strength_might", 500, 1550, 300, 680, 16, 2),
    (187, "mending", 200, 850, 195, 640, 22, 1),
    (11, "might", 220, 999, 190, 620, 18, 1),
    (15, "might", 225, 999, 150, 580, 20, 1),
    (17, "might", 200, 999, 92, 360, 20, 1),
    (20, "might", 200, 999, 130, 380, 22, 1),
    (23, "might", 250, 999, 140, 400, 24, 1),
    (779, "might", 480, 999, 292, 940, 34, 1),
    (781, "might", 480, 999, 285, 880, 34, 1),
    (780, "might", 400, 999, 185, 680, 36, 1),
    (782, "might", 400, 999, 200, 660, 36, 1),
    (783, "might", 400, 999, 210, 700, 38, 1),
    # Mode 0: a bonus added inside the original level-based handler.
    (127, "deftness", 200, 900, 0, 440, 16, 0),
    (477, "charm", 150, 750, 0, 380, 0, 0),
]
BY_ID = {row[0]: row for row in ROWS}
MP_CHANGES = {
    # Endgame cost reductions (12 actions)
    68: (30, 26), 74: (26, 24), 133: (18, 14), 187: (30, 22),
    17: (24, 20), 20: (26, 22), 23: (28, 24),
    779: (45, 34), 781: (45, 34),
    780: (50, 36), 782: (50, 36), 783: (56, 38),
    # Non-zero MP costs (2..18 MP scale) for all 40 formerly free combat abilities
    # (Exceptions kept at 0 MP: gold-cost 477/479, MP-drain/transfer 132/184, field-only 208/210/211)
    63: (0, 4),   # Lame du dragon
    64: (0, 4),   # Lame de métal
    69: (0, 4),   # Coup d'Hermès
    70: (0, 4),   # Coup bestial
    76: (0, 4),   # Besticide
    82: (0, 4),   # Lucifroid
    86: (0, 4),   # Lien de l'amour
    92: (0, 4),   # Croche-batte
    93: (0, 4),   # Délivrance
    94: (0, 6),   # Tir groupé
    98: (0, 4),   # Coupe-circuit
    99: (0, 4),   # Scratch
    100: (0, 10), # Téraflure
    105: (0, 4),  # Éventeau
    108: (0, 14), # Danse des soins
    109: (0, 7),  # Brise-casque
    110: (0, 4),  # Désherbache
    113: (0, 10), # Hache du Mal
    118: (0, 4),  # Carnage monstre
    123: (0, 4),  # Glane-gluant
    129: (0, 4),  # Carquoiseau
    140: (0, 2),  # Jet de pierre
    141: (0, 4),  # Vent coupant
    143: (0, 12), # Multipoing
    146: (0, 4),  # Bouclier humain
    147: (0, 2),  # Sifflet
    148: (0, 6),  # Écrasement
    160: (0, 6),  # Cri de guerre
    161: (0, 5),  # Tension
    165: (0, 3),  # Fauche
    166: (0, 2),  # Détectoc
    168: (0, 3),  # Accompagnement
    169: (0, 3),  # One-man-show
    173: (0, 12), # Coup double (Cran)
    175: (0, 8),  # Double-lame
    182: (0, 18), # Abnégation
    185: (0, 4),  # Altruisme
    197: (0, 2),  # Pitié
    476: (0, 6),  # Hérixe
    803: (0, 6),  # Claquettes
}
# (module, address, destination register, action-record register, source register,
#  source is an object). Each is an audited read of the action's cost word.
# ARM9 208A04C is creature action eligibility; r6 is its fetched creature.
MP_SITES = [
    (None, 0x0208A1E8, 3, 7, 6, True),
    (None, 0x0208A1FC, 3, 7, 6, True),
    (None, 0x0208A268, 2, 7, 6, True),
    (None, 0x0208A27C, 2, 7, 6, True),
    (None, 0x0208A2E8, 0, 7, 6, True),
    (None, 0x0208A2FC, 0, 7, 6, True),
    (0, 0x02153854, 0, 9, 6, False),  # payment before native discounts
    (0, 0x021538B8, 1, 9, 6, False),  # finite/all-MP check
    (24, 0x021EABE8, 0, 8, 7, False),  # action affordability
    (24, 0x021EAC3C, 0, 8, 7, False),
    (24, 0x021EBC10, 1, 4, 8, False),  # execution payment
    (24, 0x021F87E4, 1, 5, 0, True),   # general action cost evaluator
    (17, 0x021D2A74, 1, 6, 7, False),  # scripted field action payment
]


def central(aid, stats):
    _, selector, low, high, base, peak, _, mode = BY_ID[aid]
    weights, denominator = SELECTORS[selector]
    values = (stats.strength, stats.deftness, stats.charm, stats.might, stats.mending, stats.agility)
    numerator = sum(coefficient * value for coefficient, value in zip(weights, values))
    distance = (high - low) * denominator
    position = min(max(numerator - low * denominator, 0), distance)
    return base + (peak - base) * position // distance


def compiled():
    parts = []

    def emit(address, source, capacity):
        code = asm(source + "; .ltorg", address)
        assert len(code) <= capacity, (hex(address), len(code), capacity)
        assert all(address + len(code) <= at or address >= at + len(data) for at, data in parts)
        parts.append((address, code))

    emit(ENTRY, f"""
        push {{r0-r11,lr}}; sub sp,sp,#4;
        mov r4,r1; mov r5,r3; ldr r6,[sp,#56];
        cmp r6,#0; beq fallback;
        cmp r4,#3; bls player; cmp r4,#233; cmpne r4,#234; bne fallback;
      player:
        ldr r0,[r5,#4]; lsl r0,r0,#20; lsr r0,r0,#20;
        ldr r7,={TABLE}; mov r2,#{len(ROWS)};
      search:
        ldrh r1,[r7]; cmp r1,r0; beq found;
        add r7,r7,#20; subs r2,r2,#1; bne search; b fallback;
      found:
        ldrh r0,[r7,#16]; cmp r0,#0; beq fallback;
        mov r0,r4; mov r1,r7; bl {SELECT};
        cmp r1,#0; beq fallback;
        mov r1,r7; bl {CURVE}; mov r8,r0;
        ldr r9,[sp,#4]; ldr r9,[r9,#0x10];
        ldrh r0,[r7,#16]; cmp r0,#2; bne spread;
        ldr r0,[r6,#4]; lsl r0,r0,#12; lsr r0,r0,#22;
        bl 0x200c6b8; mov r1,r0; mov r2,r0; mov r0,r9;
        bl 0x2074398;
      spread:
        ldr r0,[r6]; lsl r0,r0,#14; lsr r0,r0,#22;
        bl 0x200c6b8; mov r2,r0; eor r1,r0,#0x80000000; mov r0,r9;
        bl 0x2074398; mov r4,r0;
        mov r0,r8; bl 0x200c6b8; mov r1,r4; bl 0x200b9bc; bl 0x200c5fc;
        add sp,sp,#8; pop {{r1-r11,lr}}; bx lr;
      fallback:
        add sp,sp,#4; pop {{r0-r11,lr}}; b {OLD_BASE_ENTRY};
    """, SELECT - ENTRY)
    emit(SELECT, """
        push {r4-r10,lr}; mov r4,r0; mov r5,r1;
        bl 0x200f398; mov r1,r4; bl 0x200ff2c; cmp r0,#0; beq missing;
        ldr r6,[r0,#0x150]; ldr r7,[r0,#0x138];
        cmp r6,#0; cmpne r7,#0; beq missing;
        ldr r8,=1023; mov r4,#0;
        ldr r0,[r6]; and r0,r0,r8; ldrb r1,[r5,#2]; mla r4,r0,r1,r4;
        ldr r0,[r6,#4]; and r0,r0,r8; ldrb r1,[r5,#3]; mla r4,r0,r1,r4;
        ldr r9,[r7,#0x10];
        and r0,r9,r8; ldrb r1,[r5,#4]; mla r4,r0,r1,r4;
        mov r0,r9,lsr #10; and r0,r0,r8; ldrb r1,[r5,#5]; mla r4,r0,r1,r4;
        mov r0,r9,lsr #20; and r0,r0,r8; ldrb r1,[r5,#6]; mla r4,r0,r1,r4;
        ldrh r0,[r7,#12]; ldrb r1,[r5,#7]; mla r4,r0,r1,r4;
        mov r0,r4; mov r1,#1; pop {r4-r10,pc};
      missing:
        mov r0,#0; mov r1,#0; pop {r4-r10,pc};
    """, CURVE - SELECT)
    emit(CURVE, """
        ldrh r2,[r1,#8]; cmp r0,r2; bls low;
        ldrh r3,[r1,#10]; cmp r0,r3; bhs high;
        push {r4,lr}; ldrh r4,[r1,#12]; ldrh ip,[r1,#14];
        sub r0,r0,r2; sub ip,ip,r4; mul r0,ip,r0;
        sub r1,r3,r2; bl 0x200cf44; add r0,r0,r4; pop {r4,pc};
      low: ldrh r0,[r1,#12]; bx lr;
      high: ldrh r0,[r1,#14]; bx lr;
    """, ARTISTIC - CURVE)
    emit(ARTISTIC, """
        push {r1-r3,r6,r7,ip,lr}; sub sp,sp,#4;
        mrs ip,cpsr; str ip,[sp];
        ldr r1,[r8,#4]; lsl r1,r1,#20; lsr r1,r1,#20;
        cmp r1,#804; bne done;
        ldrh r1,[r4,#4]; cmp r1,#3; bls player;
        cmp r1,#233; cmpne r1,#234; bne done;
      player:
        bl 0x200c5fc; mov r6,r0;
        ldr r1,[r4,#0x138]; ldr r2,[r1,#0x10]; ldr r3,=1023;
        and r2,r2,r3; rsb r7,r2,r2,lsl #3;
        ldr r1,[r4,#0x150]; ldr r2,[r1,#4]; and r2,r2,r3;
        add r7,r7,r2,lsl #1; mov r7,r7,lsr #3;
        cmp r6,r7; movlo r6,r7; ldr r1,=999; cmp r6,r1; movhi r6,r1;
        mov r0,r6; bl 0x200c6b8;
      done:
        ldr ip,[sp]; msr cpsr_f,ip; add sp,sp,#4;
        pop {r1-r3,r6,r7,ip,lr}; ldr r1,[r5,#0x1c]; bx lr;
    """, JUGGLE_SCALE - ARTISTIC)
    emit(JUGGLE_SCALE, """
        push {r4,lr}; bl 0x20744d0;
        ldr r1,[r8,#4]; lsl r1,r1,#20; lsr r1,r1,#20;
        cmp r1,#804; bne jdone;
        ldrh r1,[r4,#4]; cmp r1,#3; bls jplayer;
        cmp r1,#233; cmpne r1,#234; bne jdone;
      jplayer:
        ldr r1,=0x3fa00000; bl 0x200c7d4;
      jdone:
        pop {r4,pc};
    """, GIG_ENTRY - JUGGLE_SCALE)
    for address, original, aid in ((GIG_ENTRY, 0x021D90C8, 127),
                                   (AUTO_ENTRY, 0x021D951C, 477)):
        pointer = TABLE + next(index for index, row in enumerate(ROWS) if row[0] == aid) * 20
        emit(address, f"""
            push {{r3-r5,lr}}; push {{r0-r3,ip,lr}};
            cmp r1,#3; bls player; cmp r1,#233; cmpne r1,#234; bne zero;
          player:
            mov r0,r1; ldr r1,={pointer}; bl {SELECT};
            cmp r1,#0; beq zero; ldr r1,={pointer}; bl {CURVE}; b store;
          zero: mov r0,#0;
          store:
            str r0,[sp,#24]; pop {{r0-r3,ip,lr}}; b {original + 4};
        """, 0x58)
    emit(GIG_ADD, """
        ldr r1,[sp]; push {r2-r4,lr}; mov r4,r0; mov r0,r1;
        bl 0x200c6b8; mov r1,r4; bl 0x200b9bc;
        pop {r2-r4,lr}; mov r1,r4; bx lr;
    """, AUTO_ADD - GIG_ADD)
    emit(AUTO_ADD, """
        push {r0-r3,ip,lr}; ldr r0,[sp,#24];
        bl 0x200c6b8; mov r1,r5; bl 0x200b9bc; mov r5,r0;
        pop {r0-r3,ip,lr}; ldr r0,[r4]; bx lr;
    """, WOLF_COEFF - AUTO_ADD)
    emit(WOLF_COEFF, """
        ldr r0,=0x3eb00000; bx lr;
    """, MP_HELPER - WOLF_COEFF)
    data = bytearray()
    for aid, selector, low, high, base, peak, cost, mode in ROWS:
        weights, denominator = SELECTORS[selector]
        assert 0 <= base <= peak and low < high and 0 <= cost <= 255
        data.extend(struct.pack("<H6B6H", aid, *weights, low * denominator,
                                high * denominator, base, peak, mode, 0))
    parts.append((TABLE, bytes(data)))
    emit(MP_HELPER, f"""
        push {{r4-r6,lr}}; ldr r4,[r1,#8];
        cmp r0,#3; bls done; cmp r0,#233; cmpne r0,#234; beq done;
        ldr r1,[r1,#4]; lsl r1,r1,#20; lsr r1,r1,#20;
        ldr r5,={MP_TABLE}; mov r6,#{len(MP_CHANGES)};
      loop:
        ldrh r2,[r5]; cmp r2,r1; beq found;
        add r5,r5,#4; subs r6,r6,#1; bne loop; b done;
      found:
        ldrb r2,[r5,#2]; bic r4,r4,#255; orr r4,r4,r2;
      done:
        mov r0,r4; pop {{r4-r6,pc}};
    """, TABLE - MP_HELPER)
    parts.append((MP_TABLE, b"".join(struct.pack("<HBB", aid, old, new)
                                    for aid, (old, new) in sorted(MP_CHANGES.items()))))
    # Shared MP wrapper dispatcher (72 bytes, inside BASE+0x750..BASE+0x7F0):
    #   Called from each 24-byte trampoline right after `push {r0-r12, lr}`:
    #     r0 = (dest << 4) | record, r1 = (owner << 1) | object_source
    #   Preserves NZCV flags & every register except saved_regs[dest].
    emit(MP_DISPATCH, f"""
        mrs ip, cpsr
        push {{r4, r5, ip, lr}}
        and r4, r0, #0xF
        lsr r5, r0, #4
        lsr r2, r1, #1
        add r3, sp, #16
        ldr r0, [r3, r2, lsl #2]
        tst r1, #1
        beq md_no_obj
        cmp r0, #0
        ldrhne r0, [r0, #4]
      md_no_obj:
        ldr r1, [r3, r4, lsl #2]
        bl {MP_HELPER}
        add r3, sp, #16
        str r0, [r3, r5, lsl #2]
        pop {{r4, r5, ip, lr}}
        msr cpsr_f, ip
        bx lr
    """, MP_DISPATCH_LIMIT - MP_DISPATCH)
    for index, (_, at, dest, record, owner, object_source) in enumerate(MP_SITES):
        assert 0 <= dest <= 12 and 0 <= record <= 12 and 0 <= owner <= 12
        w_at = wrapper_addr(index)
        arg0 = (dest << 4) | record
        arg1 = (owner << 1) | (1 if object_source else 0)
        emit(w_at, f"""
            push {{r0-r12, lr}}
            mov r0, #{arg0}
            mov r1, #{arg1}
            bl {MP_DISPATCH}
            pop {{r0-r12, lr}}
            b {at + 4}
        """, MP_WRAPPER_STRIDE)
    for at, code in parts:
        if BASE <= at < BASE + SIZE:
            assert at + len(code) <= BASE + SIZE - len(GUARD), (hex(at), len(code))
        elif MP_WRAPPERS_SLOT0 <= at < MP_WRAPPERS_SLOT0_LIMIT:
            assert at + len(code) <= MP_WRAPPERS_SLOT0_LIMIT, (hex(at), len(code))
        else:
            assert MP_WRAPPERS_SLOT1 <= at and at + len(code) <= MP_WRAPPERS_SLOT1_LIMIT, (hex(at), len(code))
    return parts


def payload():
    out = bytearray(SIZE)
    for address, data in compiled():
        if BASE <= address < BASE + SIZE:
            offset = address - BASE
            assert not any(out[offset:offset + len(data)])
            out[offset:offset + len(data)] = data
    out[-len(GUARD):] = GUARD
    return bytes(out)


def wrapper_blobs():
    """Return list of (ram_addr, bytes) for all 13 relocated 24-byte MP wrappers in sec[5]."""
    return [
        (address, data)
        for address, data in compiled()
        if not (BASE <= address < BASE + SIZE)
    ]


def patches():
    changes = [
        (0x021E7BC0, f"b {ENTRY}", f"b {OLD_BASE_ENTRY}"),
        (0x021E80B4, f"bl {ARTISTIC}", "ldr r1,[r5,#0x1c]"),
        (0x021E80CC, f"bl {JUGGLE_SCALE}", "bl 0x20744d0"),
        (0x021D90C8, f"b {GIG_ENTRY}", "push {r3-r5,lr}"),
        (0x021D951C, f"b {AUTO_ENTRY}", "push {r3-r5,lr}"),
        (0x021D9158, f"bl {GIG_ADD}", "mov r1,r4"),
        (0x021D95A8, f"bl {AUTO_ADD}", "ldr r0,[r4]"),
        (0x021DA460, f"bl {WOLF_COEFF}", "mov r0,#0x3e800000"),
    ]
    result = [(24, at, asm(new, at), asm(old, at)) for at, new, old in changes]
    result.extend((module, at, asm(f"b {wrapper_addr(index)}", at),
                   asm(f"ldr r{dest},[r{record},#8]", at))
                  for index, (module, at, dest, record, _, _) in enumerate(MP_SITES))
    return result
