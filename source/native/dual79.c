/* DQIX EU, v79. ARM946E-S freestanding, no heap, no file access.
 * Live 193 is the alignment byte between 13 revocations and the 194 array.
 * Packed 56..57 sits between the 54 mask and the first 58 seed word.
 * A matching tag AND a valid pair are required. No index by party order. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define KEEP __attribute__((used,noinline))
#define NUL 0u
static inline u32 min(u32 a,u32 b){return a<b?a:b;}
static inline int pc(u32 id){return id<=3||id==233||id==234;}
static inline int job(u32 v){return v-1<12;}
static inline u32 actor(u32 id){
    u32 gs=FN(0x200f398,void)();
    return gs?FN(0x200fe78,u32,u32)(gs,id):0;
}
static inline u32 active(u32 p){return p?W(p,0x950):0;}
static inline u32 level(u32 p,u32 v){return H(p,0x16c+v*2);}
static inline u32 sub(u32 p){
    u32 a=active(p);
    if(!job(a))return 0;
    u32 b=(u32)B(p,0x193)-0xd0;
    return job(b)&&b!=a?b:0;
}
static inline u32 abbey(void){
    // EU 02156278..02156284 calls 0205ec44, then 0206dfc0(bank,0x799).
    u32 triggers=FN(0x205ec44,void)();
    return triggers&&((B(triggers,0x8c+0x799/8)>>1)&1);
}
typedef struct {u32 xp; u16 sp; u8 bonus[9],pad;} Growth;
#define GROW ((const Growth (*)[99])0x27bc000)
#define LEARN ((const u8*)0x27c1000)
static void learn(u32 p,u32 b,u32 lv){
    for(const u8 *it=LEARN;*it;it+=3)
        if(it[0]==b&&it[2]<=lv) B(p,0x910+(it[1]>>3))|=1<<(it[1]&7);
}
KEEP void save_duo(u32 p,u32 out){
    u32 b=sub(p);
    H(out,0x56)=b?0x79d0+b:0;
}
KEEP void load_duo(u32 p,u32 in){
    u32 b=(u32)H(in,0x56)-0x79d0;
    B(p,0x193)=job(b)&&job(active(p))&&active(p)!=b?0xd0+b:0;
}
KEEP u32 add_growth(u32 p,u32 v,u32 dst){
    u32 b=sub(p);
    if(!b||!job(v))return dst;
    if(v==b)b=active(p);  // preview of a swap
    u32 k=level(p,b);
    if(k-1>=99)return dst;
    const u8 *q=GROW[b-1][k-1].bonus;
    for(int i=0;i<3;i++){
        u32 seed=W(dst,4*i),w=0;
        for(int j=0;j<3;j++,seed>>=10)
            w|=min((seed&1023)+*q++,999)<<(10*j);
        W(dst,4*i)=w;
    }
    return dst;
}
static u32 ratio(u32 current,u32 old,u32 next,int hp){
    if(!current||!old||!next)return 0;
    u32 v=FN(0x200cf44,u32,u32)(current*next,old);
    return min((!v&&hp)?1:v,next);
}
static void refresh(u32 p,int adjust){
    u32 h=H(p,0x6c),m=H(p,0x6e);
    FN(0x2083e38,u32,u32)(p,0);
    if(adjust){
        H(p,0x1c)=ratio(H(p,0x1c),h,H(p,0x6c),1);
        H(p,0x1e)=ratio(H(p,0x1e),m,H(p,0x6e),0);
    }
}
static void earned(u32,u32,u32,u32);
KEEP void award(u32 p,u32 xp){
    u32 b=sub(p);
    if(!b)return;
    u32 initial=W(p,0x138+b*4);
    earned(p,b,initial,initial);
    if(xp<2)return;
    u32 lv=level(p,b);
    if(!lv||lv>=99)return;
    const Growth *q=GROW[b-1];
    u32 base=W(p,0x138+b*4);
    if(base>=q[98].xp)return;
    u32 amount=base+min(xp/2,q[98].xp-base);
    earned(p,b,base,amount);
    W(p,0x138+b*4)=amount;
    u32 k=lv;
    while(k<99&&amount>=q[k].xp)k++;
    if(k==lv)return;
    H(p,0x16c+2*b)=k;
    H(p,0x564)=min(2600,H(p,0x564)+q[k-1].sp-q[lv-1].sp);
    learn(p,b,k);
    refresh(p,0);
}
KEEP void switch_main(u32 p,u32 v){
    if(sub(p)==v&&job(v))B(p,0x193)=0xd0+active(p);
    FN(0x2083cb0,u32,u32)(p,v);
}
// Only the mode-0 Alltrades service can assign/remove a secondary.
// The native choice and confirmation remain in charge of who and when.
static u32 client(u32 svc){
    u32 id=B(svc,0x1f7);
    if(!pc(id))return 0;
    u32 a=FN(0x200fe00,u32,u32)(FN(0x200f398,void)(),id);
    return a&&!W(a,0x1c4)?W(a,0x150):0;
}
typedef struct {u32 svc,p,job,old,operation;} Pending;
#define PEND (*(volatile Pending*)0x27cc000)
KEEP u32 request(u32 svc,u32 held){
    PEND.svc=0;
    if((W(svc,0x1fc)&1)||!(held&256)||!abbey())return 10;
    u32 p=client(svc);
    if(!p||!job(active(p)))return 10;
    u32 v=FN(0x2156034,u32)(svc);
    if(!job(v)||v==active(p))return 10;
    PEND.p=p;PEND.job=v;PEND.old=active(p);
    PEND.operation=(sub(p)==v)?69:68;PEND.svc=svc;
    return PEND.operation;
}
KEEP u32 confirm(u32 svc){
    if(PEND.svc!=svc)return 0;
    PEND.svc=0;
    u32 p=client(svc),v=PEND.job;
    if(!p||!abbey()||(W(svc,0x1fc)&1)||PEND.p!=p||PEND.old!=active(p)||
       FN(0x2156034,u32)(svc)!=v||!job(v)||v==active(p))return 11;
    int remove=PEND.operation==69;
    B(p,0x193)=remove?0:0xd0+v;
    if(!remove)learn(p,v,level(p,v));
    refresh(p,1);
    return remove?71:70;
}
KEEP u32 secondary_label(u32 svc,u32 line,u32 primary){
    if(line==9||line==11||line==70){
        u32 b=sub(client(svc));
        if(b)return 35+b;
        return 72;
    }
    return primary+52;
}
static u32 percent(u32 n,u32 pct,u32 cap){return min((n*pct+50)/100,cap);}
static inline int boss(u32 src){return !!(B(src,-5)&16);}
static inline int zone(void){return FN(0x23d2000,void)()!=0;}
static inline u32 mp(u32 n){return n>=255?n:percent(n,120,254);}
static void base_stats(u32 dst,u32 src,int raised){
    int elite=raised&&boss(src);
    H(dst,0)=percent(H(dst,0),raised?(elite?185:175):150,65535);
    H(dst,2)=mp(H(dst,2));
    H(dst,4)=percent(H(dst,4),raised?(elite?145:140):120,65535);
    H(dst,6)=percent(H(dst,6),raised?(elite?130:125):120,65535);
    H(dst,8)=percent(H(dst,8),raised?130:120,999);
    // Packed stats are zero for the EU monsters. Preserve v78's fallback.
    W(dst,12)=FN(0x23d27c8,u32)(W(dst,12));
}
KEEP u32 monster_init(u32 dst,u32 src,u32 arg){
    u32 r=FN(0x2089640,u32,u32,u32)(dst,src,arg);
    if(zone()){
        base_stats(dst+4,src,abbey());
        H(dst,0)=H(dst,4);
        H(dst,2)=H(dst,6);
    }
    return r;
}
KEEP u32 monster_copy(u32 src,u32 dst){
    for(u32 j=0;j<0x58;j+=4)W(dst,j)=W(src,j);
    base_stats(dst+0x30,src,abbey());
    return dst;
}
KEEP u32 monster_form(u32 obj,u32 rec){
    u32 r=FN(0x2048944,u32,u32)(obj,rec);
    if(zone()){
        H(obj,0x188)=percent(H(obj,0x188),abbey()?(boss(rec+0x2c)?185:175):150,65535);
        H(obj,0x18a)=mp(H(obj,0x18a));
        u32 index=W(obj,0x134)-0x23d2ce0;
        if(index<0x2c0)FN(0x23d2894,u32,u32,u32)(obj,rec+0x2c,index/0x58);
    }
    return r;
}
KEEP u32 monster_factor(u32 id){
    if(!abbey())return 0x3f99999a;
    u32 a=actor(id);
    return a&&W(a,0x148)&&(B(W(a,0x148),0x27)&16)?0x3fb9999a:0x3fb33333;
}
#include "combat79.inc"
#include "gauges79.inc"
