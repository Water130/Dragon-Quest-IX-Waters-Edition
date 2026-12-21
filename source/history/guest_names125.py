# Historical Water’s Edition patch source. See README.md in this directory.
"""Recognise NPC slot 206 in the four message lookups and script name slot.
No guest becomes playable. The formatter reads actor+0x134 via 020E4C04
for a valid ally instead of leaving the message name uninitialised when
the monster-only lookup 0200FEB4 fails for a guest.
"""
from build_mod import asm
SITES=((0x21edc54,'r6'),(0x21edcd4,'r7'),(0x21edd58,'r7'),(0x21ede5c,'r6'),(0x21e5ed8,'r6'))

def patches():
    result=[]
    for j,(site,src) in enumerate(SITES):
        start=0x023d11a0 if j==4 else 0x023d10e0+j*32
        old=asm(f'push {{ip}}; mov ip,{src}; cmp ip,#233; cmpne ip,#234; moveq ip,#0; cmp ip,#3; pop {{ip}}; b {site+4}',start)
        # Each caller has already rejected negative values. Both instructions
        # at the return site use LE. An exact match on any sparse ID sets Z.
        new=asm(f'cmp {src},#206; cmpne {src},#233; cmpne {src},#234; cmpne {src},#3; b {site+4}; nop; nop; nop',start)
        assert len(new)==len(old)==32
        result.append((start,old,new))
    return result
