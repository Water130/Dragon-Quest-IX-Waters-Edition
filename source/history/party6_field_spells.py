# Historical Water’s Edition patch source. See README.md in this directory.
"""Six native field spellcasters, preserving physical actor identities."""
from build_mod import ROOT,asm
from party6_object_probe import canonical
from party6_field_inventory import ORDER,COUNT,SELECT_BASE
BASE=0x217cbe0
SIZE=0x1000
GUARD=b'P6-SPELLS-END!!!'


def build():
    code=[];patch=[];cursor=BASE
    def direct(at,old,new):patch.append(('overlay2',at,asm(new,at),asm(old,at)))
    def hook(at,old,body):
        nonlocal cursor
        data=asm(body+f'; b {at+4}; .ltorg',cursor)
        code.append((cursor,data));direct(at,old,f'b {cursor}');cursor+=len(data)
    def canon(at,reg,ptr,off):
        old=f'ldrsb {reg},[{ptr},#{off}]'
        hook(at,old,f'{old}; push {{ip}}; mrs ip,cpsr; {canonical(reg)}; msr cpsr_f,ip; pop {{ip}}')
    hook(0x2165378,'push {r3,r4,r5,lr}',f'''push {{r0-r12,lr}}; bl {SELECT_BASE+0x800}
        pop {{r0-r12,lr}}; push {{r3,r4,r5,lr}}''')
    for at,reg,ptr in ((0x2162058,'r5','r0'),(0x215eaa8,'r0','r5'),(0x215eac8,'r0','r5')):
        hook(at,f'ldrsb {reg},[{ptr},#0x73]',f'ldr {reg},={COUNT}; ldrb {reg},[{reg}]')
    hook(0x215ea40,'add r7,r0,#0x1c00',f'ldr r7,={ORDER}')
    for at in (0x215ea50,0x215ea6c):direct(at,'ldrsb r1,[r7,r8]','ldrb r1,[r7,r8]')
    for at,reg in ((0x21653bc,'r1'),(0x2165404,'r3')):
        hook(at,f'ldrsb {reg},[r0,#0x6e]',f'ldr {reg},={ORDER}; ldrb {reg},[{reg}]')
    hook(0x2165504,'ldrsb r0,[r0,#0x6e]',f'''sub r0,r0,r5; sub r0,r0,#0x1c00
        push {{ip}}; ldr ip,={ORDER}; ldrb r0,[ip,r0]; pop {{ip}}''')
    hook(0x215ed04,'cmp r2,#3','cmp r2,#233; cmpne r2,#234; moveq r0,#1; beq 0x215ed14; cmp r2,#3')
    hook(0x215ecf4,'cmp r2,#0',f'{canonical("r2")}; cmp r2,#0')
    # The native MP animation cache has only four rows. Read the actual MP of
    # each extra caster; retain the animated value for the original four.
    hook(0x215f11c,'ldr r2,[r8,#4]',f'''push {{r0,r1,r3,r4,ip,lr}}
        add r1,r6,#0x1c00; ldrb r4,[r1,#0x20]
        cmp r4,#233; cmpne r4,#234; bne original_mp
        bl 0x0200f398; mov r1,r4; bl 0x0200fe00
        ldr r0,[r0,#0x130]; ldrh r2,[r0,#6]; b mp_done
      original_mp:
        ldr r2,[r8,#4]
      mp_done:
        pop {{r0,r1,r3,r4,ip,lr}}''')
    # Six rows no longer fit below the caster window. Use the native item
    # target popup's upper-right position, with its HP box immediately below.
    hook(0x215ceec,'add r0,r6,#0x1000',f'''push {{r1,ip}}
        ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls target_position_done
        add r1,r6,#0x1c00; ldrsh r1,[r1,#0x26]; cmp r1,#0
        movge r4,#22; movge r5,#1
      target_position_done:
        pop {{r1,ip}}; add r0,r6,#0x1000''')
    hook(0x215d080,'strh r3,[r0,#0xac]',f'''push {{r1,ip}}
        ldr ip,={COUNT}; ldrb ip,[ip]; cmp ip,#4; bls target_hp_done
        add r1,r6,#0x1c00; ldrsh r1,[r1,#0x26]; cmp r1,#0; blt target_hp_done
        mov r3,#22; add r2,ip,ip; add r2,r2,#2
      target_hp_done:
        pop {{r1,ip}}; strh r3,[r0,#0xac]''')
    # The spell page, its execution and its target-change handlers read the
    # same two signed-byte fields. Only aliases -23/-22 become 233/234.
    for at,reg,ptr,off in (
        (0x2157d80,'r1','r1',0x20),(0x2157e64,'r3','r2',0x20),
        (0x2157eac,'r3','r1',0x20),(0x2157f50,'r0','r2',0x20),
        (0x2157f94,'r2','r0',0x20),(0x2158090,'r1','r2',0x20),
        (0x21583dc,'r0','r0',0x20),(0x2158660,'r1','r0',0x20),
        (0x215869c,'r1','r1',0x20),(0x2158978,'r2','r0',0x20),
        (0x2158a24,'r2','r0',0x20),(0x2158c54,'r1','r0',0x20),
        (0x2158ce0,'r3','r2',0x20),(0x2158d48,'r3','r1',0x20),
        (0x2158d54,'r1','r1',0x21),(0x2158e14,'r0','r0',0x20),
        (0x2158f54,'r3','r1',0x20),(0x2158f60,'r2','r1',0x21),
        (0x21590e4,'sb','r3',0x21),(0x215911c,'r1','r0',0x20),
        (0x2159120,'r2','r0',0x21),(0x21591b4,'r1','r0',0x21),
        (0x215920c,'r0','r0',0x21),(0x21592e4,'r0','r0',0x21),
        (0x21592f4,'r0','r0',0x21),(0x215931c,'r1','r1',0x21),
        (0x2159374,'r1','r0',0x21),(0x21594a8,'r0','r0',0x20),
        (0x215f0a0,'r1','r1',0x20),(0x216542c,'r2','r2',0x20),
        (0x216551c,'r1','r0',0x20),(0x216554c,'r2','r1',0x20),
        (0x216567c,'r1','r1',0x20),(0x2165904,'r1','r1',0x20),
        (0x2165c0c,'r1','r1',0x20),(0x2165d7c,'r1','r0',0x20),
        (0x2165db8,'r1','r1',0x20),(0x2165de8,'r0','r0',0x20)):
        canon(at,reg,ptr,off)
    assert cursor<BASE+SIZE-16
    code.append((BASE+SIZE-16,GUARD))
    return code,patch


def run(emu):
    def read(a,n):return bytes(emu.memory.read(a,a+n,1,False))
    def write(a,b):emu.memory.write(a,a+len(b),1,b)
    code,patch=build()
    for _,a,new,old in patch:assert read(a,len(old))==old,hex(a)
    for a,b in code:write(a,b)
    for _,a,new,old in patch:write(a,new)
    return {'experimental':True,'installed':False,'pending':['native menu and effect regression','all-target effects','ROM integration']}
