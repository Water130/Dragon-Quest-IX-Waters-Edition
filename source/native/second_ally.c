/* Build 173: the second ally of a Minstrel's buff and a Priest's healing, and buffs at their highest stage. See second_ally.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))

extern u8 is_rebalanced[],everyone[];
/* Hidden from the compiler, which would call these directly and never leave the short form of instructions */
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define rebalanced() FN(far(is_rebalanced),void)()    /* Rebal.+ or Reimagined */
enum {MINSTREL=6,TWO=1000};

USED u32 targets(u32 count,u32 order,u16 *list);
USED u32 look(u32 record,u32 move);
USED u32 renewed(u32 state);
__attribute__((section(".start"),used)) static const void *const api[]={targets,look,renewed};

/* Everyone on the party's side, the same on every console, see multiplayer.py */
typedef struct {const u8 *id; u32 count;} List;
static inline List party(void){
    register u32 r0 __asm__("r0"),r1 __asm__("r1");
    __asm__("blx %2":"=l"(r0),"=l"(r1):"l"(far(everyone)):"r2","r3","r12","lr","cc");
    return (List){(const u8*)r0,r1};
}
static u32 game(void){return FN(0x200f398,void)();}
static u32 member(u32 id){return id<4||id-233<2;}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
static u32 live(u32 a){return a&&!W(a,0x1c4)?W(a,0x150):0;}
/* The place of a buff in the list of stages */
static u32 buff(u32 a){
    static const u8 kinds[8]={3,4,5,50,42,38,22,23};
    for(u32 i=0;i<8;i++)if((W(a,24)>>5&127)==kinds[i]&&(s16)H(a,48)>0)return i;
    return 8;
}
/* Who an action is for. This is rebalance156.c's, with one more rule: the Minstrel's second buff goes to the lowest stage,
 * and among allies with the same raised stage to the one whose buff ends first. */
USED u32 targets(u32 count,u32 order,u16 *list){
    u32 id=H(W(order,16),32),best=8,fewest=0;
    if(count!=1||!member(id)||!member(list[0])||!rebalanced())return count;
    u32 from=live(actor(id));
    if(!from||(W(from,0x950)!=MINSTREL&&B(from,0x193)-0xd0!=MINSTREL))return count;
    u32 a=FN(0x2079e3c,u32,u32)(FN(0x20797ec,u32)(game()),H(order,0)),i=a?buff(a):8;
    if(i==8)return count;
    List all=party();
    for(u32 k=0;k<all.count;k++){
        u32 other=all.id[k],who=actor(other);
        if(other==list[0]||!live(who)||!W(who,0x138)||!H(W(who,0x138),0))continue;
        u32 state=W(who,0x138),now=(W(state,0x58)>>i*3)+4&7,turns=now>4?B(state,0x6e + i):0;    /* 4 is a stat that isn't changed */
        if(now<best||(now==best&&turns<fewest))best=now,fewest=turns,list[1]=other,count=2;
    }
    return count;
}
/* The number of a move's script. With two allies in its result it's the one second_ally.py adds, which shows both. */
USED u32 look(u32 record,u32 move){
    static const u8 moves[]={30,31,32,33,41,45,49,56,60,151,156,158,163,173,192};
    u32 one=W(record,20),other=one?W(one,32):0;
    if(other&&member(H(one,14))&&member(H(other,14))&&H(one,14)!=H(other,14))
        for(u32 i=0;i<sizeof moves;i++)if(moves[i]==move)return move+TWO;
    return move;
}
/* If a buff works on someone at its highest stage: for the party in Rebal.+ and Reimagined. Its turns start over then. */
USED u32 renewed(u32 state){
    if(rebalanced()){
        List all=party();
        for(u32 k=0;k<all.count;k++){
            u32 who=actor(all.id[k]);
            if(who&&W(who,0x138)==state)return 1;
        }
    }
    return 0;
}
