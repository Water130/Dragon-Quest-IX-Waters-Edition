/* Moves that use Attack but only hit with the main hand, like Multislice, Miracle Slash and Fan Dango. With a second weapon,
 * each of their hits also does what that weapon's own hit would add, see one_hit.py: its Attack against the main hand's, and
 * half of it without Dually Deadly. In the ones with several hits, every second one has what the second weapon does, like its
 * poison, instead of the main one's.
 *
 * Persecutter and the others that hit with both hands aren't in the list, and neither are Assassin's Stab, Whopper Chop and
 * Gigathrow. Gigaslash and the like don't use Attack. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
#define member(id) ((id)<4||(id)-233<2)
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
static inline u32 divide(u32 a,u32 b){
    register u32 r0 __asm__("r0")=a,r1 __asm__("r1")=b;
    __asm__ volatile("swi #9":"+r"(r0),"+r"(r1)::"r3","cc");
    return r0;
}

extern u8 both[],second[],hand[],own[];     /* Of two_weapons156.c, and the Attack the off hand hits with, of off_hand.c */
enum {ATTACK=0x70,DEADLY=163,COUNTER=0x27cc048,METAL=4096,AGAIN=1<<20,MULTISLICE=962};
static const u16 moves[]={
    65,79,175,112,113,MULTISLICE,   /* Miracle Slash, HP Hoover, Double-Edged Slash, Hatchet Man, Axes of Evil, Multislice */
    99,107,                         /* Flailing Nails, Fan Dango */
    86,87,89,90,91,94,              /* Lashings of Love, Hit the Hay, Schadenfreude, Twin Dragon Lash, Serpent's Bite, Party Pooper */
    121,122,123,125,126};           /* Crosscutter, Power, Ooze Bruiser, Firebird and Metalicker, the throws */

static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}
/* Who does it with two weapons, if it's one of those */
static u32 person(u32 a,u32 id){
    u32 n=sizeof moves/sizeof *moves;
    if(!a||!member(id))return 0;
    while(n&&moves[n-1]!=(W(a,4)&4095))n--;
    u32 who=n?actor(id):0,p=who?W(who,0x150):0;
    return p&&FN(far(both),u32)(p)?p:0;
}

/* The last step behind a hit's damage */
USED void share(u32 ctx,u32 f,u32 a,u32 hits,u32 index){
    FN(far(second),u32,u32,u32,u32,u32)(ctx,f,a,hits,index);
    u32 n=W(f,0x54),to=H(f,0xd0),p=n?person(a,H(f,0xd2)):0;
    if(!p||W(COUNTER,0))return;
    u32 target=actor(to),kind=target&&to-192<8?W(target,0x144):0;
    if(!target||(kind&&H(kind,10)&METAL))return;
    u32 attack=H(p,ATTACK),more=FN(far(own),u32,u32)(p,attack);
    W(f,0x54)=n+divide(n*more,(FN(0x2083b10,u32,u32)(p,DEADLY)?attack:2*attack)+!attack);
}

/* Before each hit, behind hand(). That one only lends the second weapon to moves with the bit for it. It also keeps how many hits
 * there are for Falcon Slash's movement, which Multislice has too: that's always two, one cut with each hand, for any number of enemies. */
USED void turn(u32 index,u32 hits,u32 a,u32 id){
    if(!person(a,id))return;
    u32 move[5],other=index&1&&W(a,28)>>14&31;
    if((W(a,4)&4095)==MULTISLICE)hits=2;
    else if(!other)return;
    move[1]=W(a,4),move[4]=W(a,16)|(other?AGAIN:0);
    FN(far(hand),u32,u32,u32,u32)(other?2*hits:0,hits,(u32)move,id);    /* So far on that it's the second weapon's */
}
__attribute__((used,section(".start"))) static const u32 api[]={(u32)share,(u32)turn};
