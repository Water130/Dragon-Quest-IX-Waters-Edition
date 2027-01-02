/* Rebal.+ and Reimagined: a Thief's ailments. The game has two ways to roll for them. Spells and the like roll when it looks if
 * they work at all, and ailment() in rebalance156.c gives a Thief 15% more there. Weapon skills roll after their damage, in
 * one step for each ailment or lowered stat (the table at 0x021FF450). All of those go by the target's resistance, so a
 * Thief's target has more of it for the time of that step. See thief.py for the rest.
 *   lift()   before one of these steps, puts up the resistances
 *   back()   after it, puts them back */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_rebalanced[];
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define rebalanced() FN(far(is_rebalanced),void)()

/* The console divides */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}

enum {THIEF=5};
static u32 member(u32 id){return id<4||id-233<2;}
static u32 enemy(u32 id){return id-192<8;}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}
/* As one of the two vocations, like in rebalance156.c */
static u32 thief(u32 id){
    u32 a=actor(id),p=a&&!W(a,0x1c4)?W(a,0x150):0;
    return p&&(W(p,0x950)==THIEF||B(p,0x193)==0xd0+THIEF);
}

/* Resistances in percent: dazzle, sleep, instant death, MP loss, confusion, fizzle, stun, poison, paralysis, lowered Attack, Defence
 * and Agility, and lowered resistance to magic. Not the third and the fourth. */
enum {FROM=0x46,COUNT=13,KINDS=0x1ff3};
static struct {u32 state;u8 was[COUNT];} kept;
USED void lift(u32 id,u32 target){
    kept.state=0;
    if(!enemy(target)||!member(id)||!thief(id)||!rebalanced()||!actor(target))return;
    kept.state=W(actor(target),0x138);
    for(u32 i=0;i<COUNT;i++){
        u8 *part=&B(kept.state,FROM+i);
        u32 n=kept.was[i]=*part;
        if(KINDS>>i&1)*part=n>221?255:(n*115+50)/100;
    }
}
USED void back(void){
    if(kept.state)for(u32 i=0;i<COUNT;i++)B(kept.state,FROM+i)=kept.was[i];
    kept.state=0;
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)lift,(u32)back};
