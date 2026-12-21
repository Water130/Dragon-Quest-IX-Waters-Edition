# Historical Water’s Edition patch source. See README.md in this directory.
"""Clamp battle spell/skill/item description window Y so it never clips off
the top edge of the bottom screen for party slots 3-6 (placed at 0x023D1F40).

Hooks ov0 0x02176288 inside the companion-window layout routine (0x02176210):
  - r4 = list window ([r4+0xaa] = list_h, [r4+0xae] = list_y)
  - r0 = description window (r6 = desc_h, r2 = desc_x, r3 = desc_y)
When the description box is flipped above the list (for slots 3-6) and lands
at y < 1 (which gets clipped by y < 0 or BG2 fine-scroll), clamp desc_y to 1
(when desc_h + list_h <= 23) or 0 (when == 24) and nudge list_y cleanly below
it without ever overflowing the 24-tile (192px) screen height.
"""
from build_mod import asm

BASE = 0x023D1F40
LIMIT = 0x023D1FE8
HOOK_ADDR = 0x02176288


def compiled():
    code = asm(
        f"""
            cmp r3, #1
            bge ok
            ldrsh r1, [r4, #0xaa]
            add ip, r6, r1
            cmp ip, #23
            movle r3, #1
            movgt r3, #0
            add ip, r3, r6
            rsb r1, r1, #24
            cmp ip, r1
            movgt ip, r1
            strh ip, [r4, #0xae]
          ok:
            strh r2, [r0, #0xac]
            b {HOOK_ADDR + 4}
        """,
        BASE,
    )
    assert len(code) <= LIMIT - BASE, (len(code), LIMIT - BASE)
    return [(BASE, code)]


def patches():
    return [
        (
            "overlay0",
            HOOK_ADDR,
            asm(f"b {BASE}", HOOK_ADDR),
            asm("strh r2, [r0, #0xac]", HOOK_ADDR),
            "ov0 clamp battle description window Y >= 0/1 for slots 3-6",
        ),
    ]
