/* Build 141 — Issue #12 (reported by @simplysanatori):
 * Armamentalist's +20% Magical Might passive was skipped when a landed physical
 * hit rolled 0 base damage against high Defence (ATK/2 <= DEF/4), because
 * combat79.inc's impact() returned early on n == 0 before adding the bonus.
 *
 * This wrapper (resident in autoload[7] @ 0x027C0A80..0x027C0F80, zero BSS)
 * tail-calls the original impact() @ 0x027B1AEC whenever base damage n > 0,
 * and when n == 0 applies ONLY the Armamentalist passive after verifying the
 * exact ov024 hit/immunity/non-miss conditions (hit landed, not evaded/blocked/
 * invulnerable, not Thunder Thrust/Hatchet Man critical-miss, not Metal, not
 * element-immune on either action element or weapon element). */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))

void impact141(u32 ctx, u32 f, u32 a, u32 count);
extern u8 __bss_start[], __bss_end[];
__attribute__((used, section(".start"))) static const u32 header[] = {
    0x31343141, (u32)impact141, (u32)__bss_start, (u32)__bss_end
};

static int elem_ok(u32 battle, u32 to, u32 elem) {
    u32 r = FN(0x02156B38, u32, u32, u32)(battle, to, elem);
    return (r & 0x7FFFFFFFu) != 0 && !(r & 0x80000000u);
}

__attribute__((used)) void impact141(u32 ctx, u32 f, u32 a, u32 count) {
    if (W(f, 0x54)) {
        ((void(*)(u32, u32, u32, u32))0x027B1AEC)(ctx, f, a, count);
        return;
    }
    if (!a || ((W(a, 24) >> 5) & 127) != 1 || !W(f, 0x48)) return;
    if (!(W(a, 16) & 8)) return;
    u32 id = W(a, 4) & 4095;
    if (id == 148 || id == 479 || id == 72 || id == 112) return;
    u32 r = W(ctx, 12);
    if (!r || (B(r, 0x1C) & 0x46)) return;
    if ((*(volatile u32*)0x027CC048) || !count || count >= 128) return;
    u32 src = H(f, 0xD2), to = H(f, 0xD0);
    if (!(src <= 3 || src == 233 || src == 234) || to - 192 >= 8) return;
    u32 gs = FN(0x0200F398, void)();
    if (!gs) return;
    u32 en = FN(0x0200FE78, u32, u32)(gs, to);
    if (en && W(en, 0x144) && (H(W(en, 0x144), 10) & 4096)) return;
    u32 act = FN(0x0200FE78, u32, u32)(gs, src);
    if (!act || W(act, 0x1C4)) return;
    u32 p = W(act, 0x150), s = W(act, 0x138);
    if (!p || !s) return;
    u32 mv = W(p, 0x950), sv = (u32)B(p, 0x193) - 0xD0;
    if (mv - 1 >= 12 || sv - 1 >= 12 || sv == mv) sv = 0;
    if (mv != 8 && sv != 8) return;
    u32 battle = W(ctx, 16);
    if (!battle) return;
    if (!elem_ok(battle, to, (W(a, 8) >> 22) & 0x1F)) return;
    u32 we = FN(0x02085758, u32)(p);
    if (!elem_ok(battle, to, we ? we : 8)) return;
    u32 magic = FN(0x0200CF44, u32, u32)((W(s, 16) >> 10) & 1023, 5);
    u32 part = FN(0x0200CF44, u32, u32)(magic, count);
    u32 n = part + (W(ctx, 0x18) < magic - part * count);
    if (n) W(f, 0x54) = n < 32767 ? n : 32767;
}
