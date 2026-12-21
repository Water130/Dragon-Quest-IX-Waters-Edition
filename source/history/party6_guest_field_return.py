# Historical Water’s Edition patch source. See README.md in this directory.
"""Restore an attending fighter's field position, never its battle pose."""
from build_mod import asm
import party6_battle_guest as guest

CAPTURE_HOOK=0x023D6F98
SAVE_POSITION=guest.CAPTURE+240
POSITION=guest.STATE+0x50  # Existing unused 12 bytes within the 96-byte state.


def patches():
    save=asm(f'''
        add r0,r5,#0x44; ldm r0,{{r1-r3}};
        add r0,r4,#0x50; stm r0,{{r1-r3}};
        str r7,[r4,#0x2c]; bx lr
    ''',SAVE_POSITION)
    assert len(save)<=guest.SLOTS[guest.CAPTURE]-240
    restore=asm(f'''
        push {{r0-r6,lr}}; bl 0x02191508; ldr r4,={guest.STATE};
        ldr r0,[r4,#12]; cmp r0,#3; bne done;
        ldr r0,[sp]; cmp r0,#206; bne done; ldr r1,[sp,#4];
        ldrb r0,[r1,#0x10]; and r0,r0,#7; ldr r1,[r4,#0x2c]; cmp r0,r1; bne done;
        bl 0x0200f398; mov r1,#206; bl 0x0200ff2c;
        cmp r0,#0; beq done; mov r5,r0;
        ldr r0,[r5,#0x130]; add r1,r4,#0x30;
        mov r2,#0x18; bl 0x02001a40;
        add r0,r5,#0x44; add r1,r4,#0x50; bl 0x02013b64;
        mov r0,#4; str r0,[r4,#12];
      done: pop {{r0-r6,lr}}; b 0x021c214c; .ltorg
    ''',guest.RETURN_STATUS)
    size=guest.SLOTS[guest.RETURN_STATUS];assert len(restore)<=size
    old=dict(guest.compiled())[guest.RETURN_STATUS]
    return [(CAPTURE_HOOK,asm(f'bl {SAVE_POSITION}',CAPTURE_HOOK),asm('str r7,[r4,#0x2c]',CAPTURE_HOOK)),
        (SAVE_POSITION,save,bytes(len(save))),
        (guest.RETURN_STATUS,restore.ljust(size,b'\0'),old.ljust(size,b'\0'))]
