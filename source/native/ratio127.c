/* v127: the fraction before a change of vocation survives round trips.
 * 2 x 20 bits (current / maximum) and 2 x 8 bits (low byte of last max)
 * per physical member. Always re-anchor a pool when its value has changed. */
typedef unsigned int u32;
typedef unsigned short u16;
typedef unsigned char u8;
#define H(p,d) (*(volatile u16 *)((p)+(d)))
#define W(p,d) (*(volatile u32 *)((p)+(d)))
#define B(p,d) (*(volatile u8 *)((p)+(d)))
#define KEEP __attribute__((used,noinline))
#define RAM 0x027ccf00u
#define TAIL 0x4b8
#define MARK 0x7f52u

static u32 scale(u32 token,u32 maximum){
    u32 value=token&1023, base=(token>>10)&1023;
    if(!value || !maximum || !base)return 0;
    if(value>=base)return maximum;
    u32 t=((u32 (*)(u32,u32))0x0200cf44)(value*maximum+(base>>1),base);
    return t?t:1;
}
static u32 pair(u32 p,u32 k){
    return H(p,0x1c+k*2) | (H(p,0x6c+k*2)<<16);
}
static __attribute__((noinline)) void apply(u32 p,u32 k,u32 pair0){
    u32 current=pair0&65535,old=pair0>>16,next=H(p,0x6c+k*2);
    u32 pid=H(p,0x568);
    if(pid==233 || pid==234) pid-=229;
    else if(pid>=4)pid=6;
    if(current>old)current=old;
    u32 token=current|(old<<10);
    if(pid<6 && old<=1023 && next<=1023){
        u32 rec=RAM+7*pid, a=rec+2*k, shift=4*k;
        u32 kept=B(a,0)|(B(a,1)<<8)|(((B(rec,4)>>shift)&15)<<16);
        if(current && B(rec,5+k)==(old&255) && (kept&1023)<=(kept>>10)
                && scale(kept,old)==current) token=kept;
        B(a,0)=token;
        B(a,1)=token>>8;
        B(rec,4)=(B(rec,4)&~(15<<shift))|((token>>16)<<shift);
        B(rec,5+k)=next;
    }
    H(p,0x1c+2*k)=scale(token,next);
}
/* Jack's Knack used two floats here, keep the same eight service bytes.
 * The Abbey's native full recovery bypasses both hooks. */
KEEP void capture127(u32 actor,u32 svc){
    u32 p=W(actor,0x150);
    W(svc,0x330)=pair(p,0);
    W(svc,0x334)=pair(p,1);
}
KEEP void restore127(u32 actor,u32 svc){
    u32 p=W(actor,0x150);
    apply(p,0,W(svc,0x330));
    apply(p,1,W(svc,0x334));
}
KEEP void refresh127(u32 p,u32 adjust){
    u32 hp=pair(p,0),mp=pair(p,1);
    ((void (*)(u32,u32))0x02083e38)(p,0);
    if(adjust){
        apply(p,0,hp);
        apply(p,1,mp);
    }
}
/* 44 previously zeroed bytes, inside the existing extended bank CRC. */
static int valid(u32 a){
    return W(a,0)==0x57395144 && W(a,4)==0x31565336 && B(a,15)==1 &&
        B(a,14)>=1 && B(a,14)<=6;
}
KEEP void save127(u32 a){
    if(!valid(a))return;
    u32 any=0;
    for(u32 i=0;i<42;i++){
        u8 v=B(RAM,i);
        B(a,TAIL+2+i)=v;
        any|=v;
    }
    H(a,TAIL)=any?MARK:0;
}
KEEP void load127(u32 a){
    int ok=valid(a) && H(a,TAIL)==MARK;
    for(u32 i=0;i<42;i++)B(RAM,i)=ok?B(a,TAIL+2+i):0;
}
