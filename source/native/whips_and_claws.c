/* Two whips, and two claws, Build 183.
 *
 * Claws only go together with other claws, for everyone who can hold them. One of them already shows on both hands in the game, so
 * each hand's hit only does SHARE of a normal attack with its own claws. Like with other weapons, that's never with more Attack than the
 * main hand has. Dually Deadly changes nothing for them. Each hit still has what its own claws do, like poison.
 *
 * Two whips hit like two swords, but only in a normal attack: the whips' own moves stay as they are with one.
 *
 * A whip that hits isn't the one in the hand. The game hides that one, and shows object WHIP instead: another model with a movement of its
 * own, at the place of whoever attacks. With a whip in each hand there's a second one, which waits as PARKED, where the game
 * doesn't draw or move it. A command of the battle scripts switches between the two. The left one is the same movement in a mirror. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
#define SHOW __attribute__((used,section(".show")))     /* Only there while a battle shows an attack */
#define member(id) ((id)<4||(id)-233<2)
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
static inline u32 divide(u32 a,u32 b){
    register u32 r0 __asm__("r0")=a,r1 __asm__("r1")=b;
    __asm__ volatile("swi #9":"+r"(r0),"+r"(r1)::"r3","cc");
    return r0;
}

/* Of two_weapons156.c, off_hand.c and one_hit.c. `kinds` has what each kind of weapon needs, see there. */
extern u8 both[],kind[],reach[],damage[],own[],share[];
extern const struct {u16 own,same;u8 mastered;} kinds[];
enum {SHARE=75,                                     /* Of a hundred, for each hand's claws */
    WHIPS=4,CLAWS=9,WEAPON=0x294,SHIELD=0x2b4,ID=0x18,ATTACK=0x70,
    HYPNOWHIP=85,TRAMMEL_LASH=88,AGAIN=1<<20,METAL=4096,COUNTER=0x27cc048,LEARNED=0x2083b10};

static u32 held(u32 p,u32 place){return FN(far(kind),u32)(H(p,place+ID));}
/* Instead of the one in two_weapons156.c: if they can have that kind in the other hand */
USED u32 fits(u32 p,u32 other){
    u32 first=W(p,0x950),second=B(p,0x193)-0xd0,main=held(p,WEAPON),skill=kinds[other].mastered;
    u32 who=(first<13?1<<first:0)|(second<13?1<<second:0);
    if(main==CLAWS||other==CLAWS)return main==other;
    if(!(kinds[main].own&who))return 0;
    return main==other?kinds[main].same&who:skill&&FN(LEARNED,u32,u32)(p,skill);
}
/* off_hand.c and one_hit.c ask whether the two match, and then for Dually Deadly */
static u32 claws=0;
USED u32 match(u32 p){
    u32 two=FN(far(both),u32)(p);
    claws=two&&held(p,WEAPON)==CLAWS;
    return two;
}
USED u32 deadly(u32 p,u32 skill){return claws?0:FN(LEARNED,u32,u32)(p,skill);}

/* How often an attack hits, 0 for once. The whips' moves against one enemy would do that with each hand. */
USED u32 often(u32 p,u32 a,u32 targets){
    u32 move=W(a,4)&4095;
    if((move==HYPNOWHIP||move==TRAMMEL_LASH)&&held(p,WEAPON)==WHIPS&&held(p,SHIELD)==WHIPS)return 0;
    return FN(far(reach),u32,u32,u32)(p,a,targets);
}

static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}
/* The last step behind a hit's damage. The main hand's claws have the first half of the hits. Metal monsters and a Martial Artist's
 * counter are like with other weapons. */
USED void split(u32 ctx,u32 f,u32 a,u32 hits,u32 index){
    u32 id=H(f,0xd2),to=H(f,0xd0),who=a&&member(id)?actor(id):0,p=who?W(who,0x150):0;
    if(!p||!(W(a,16)&AGAIN)||W(COUNTER,0)||!match(p)||!claws){
        FN(far(share),u32,u32,u32,u32,u32)(ctx,f,a,hits,index);
        return;
    }
    FN(far(damage),u32,u32,u32,u32)(ctx,f,a,hits);
    u32 n=W(f,0x54),target=actor(to),monster=target&&to-192<8?W(target,0x144):0;
    if(!n||!target||(monster&&H(monster,10)&METAL))return;
    u32 attack=H(p,ATTACK),power=2*index<hits?attack:FN(far(own),u32,u32)(p,attack);
    n=divide(n*power*SHARE,100*attack+!attack);
    W(f,0x54)=n?n:1;
}

/* The objects of a battle: each one on the field has twelve, and two of those are what they hold */
enum {WHIP=200,PARKED=201,HELD=0x1c,NUMBER=2,TIME=0x1c,TURN=0x54,HALF=0x3244,JOINT=0x92,RIGHT_ARM=7};
USED u32 left=0;            /* If WHIP is the left hand's */
static u32 moved=0,before;  /* The main hand's while it's there and not at the hip, and the joint it was on */
SHOW static u32 thing(u32 id){return FN(0x200fd80,u32,u32)(FN(0x200f398,void)(),id);}
SHOW static void put(u32 id,u32 o){
    u32 all=FN(0x200f398,void)();
    if(o)FN(0x200fd48,u32,u32,u32)(all,id,o);
    else FN(0x200fd58,u32,u32)(all,id);
}
/* The command: a hand, and then the picture of the attacker's movement where that whip's own one starts, or 0. From that on, the
 * other whip stays in the right hand until the attack ends. */
SHOW u32 other_hand(u32 command,u32 attack){
    u32 hand=H(command,8),start=H(command,10),now=thing(WHIP);
    if(left!=hand){
        u32 parked=thing(PARKED);
        put(WHIP,parked),put(PARKED,now),left=hand,now=parked;
    }
    u32 who=FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),H(W(attack,16),0x20));
    if(start&&now&&who){
        u32 id=HELD+12*H(now,NUMBER),main=thing(id),time=W(who,TIME);
        W(now,TIME)=time>start<<12?time-(start<<12):0;
        if(main&&!moved)moved=id,before=H(main,JOINT),H(main,JOINT)=RIGHT_ARM,W(main,TURN)=HALF;    /* Like the left one, turned around */
    }
    return 1;
}
/* The whip to make a model for */
SHOW u32 item(u32 who){
    u32 main=FN(0x2054010,u32)(who);
    return main&&left?main+SHIELD-WEAPON:main;
}
/* When an attack ends, also in the middle of it: the game does this for the whip it knows, and shows the main hand's again */
SHOW void clean(void){
    u32 now=thing(WHIP),parked=thing(PARKED),o=now?now:parked,main=moved?thing(moved):0;
    if(main)H(main,JOINT)=before,W(main,TURN)=0;
    if((left||parked)&&o&&(o=thing(HELD+1+12*H(o,NUMBER))))FN(0x2037408,u32)(o);
    if(parked)FN(0x20378ec,u32)(parked),put(PARKED,0);
    left=moved=0;
}

__attribute__((used,section(".start"))) static const u32 api[]={
    (u32)fits,(u32)match,(u32)deadly,(u32)often,(u32)split,(u32)&left,(u32)other_hand,(u32)item,(u32)clean};
