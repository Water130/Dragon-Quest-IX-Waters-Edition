/* How bosses choose in Rebal.+ and Reimagined. The game proposes one of an enemy's six moves and asks its own rule for that move.
 *   first()   before that: a move that fits the situation, sometimes, so it's never certain
 *   choose()  before the game's rule: no wasted moves, no big move twice in a row, a sensible opener
 *   chosen()  what they do, next() a new round, healed() who heals, aim() who gets hit
 * Bosses see what everybody sees: raised stats, tension, who healed in the last rounds and who was guarded in the round
 * before. They never look at the orders. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_rebalanced[],is_reimagined[],everyone[];
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define rebalanced() FN(far(is_rebalanced),void)()
#define reimagined() FN(far(is_reimagined),void)()
enum {ATTACK=1,HATCHET=112,PSYCHE=161,WAVE=189,SWIPE=244,HEAVY=245,EYES=251,LAUGH=577,BURST=583};
enum {ASLEEP=1<<4,PARALYSED=1<<3,STUNNED=1<<19,TENSION=1<<23|1<<24};
enum {ROUND=0x8e20};

static struct {
    u16 last[8],big[8];     /* The last move, and the last one on the whole party */
    u8 when[8];             /* The round of that one, from 1 */
    u8 wave,stop,now;       /* The round of the last Disruptive Wave, of the last move that stops several, and this one */
    u8 swung,other,asked;   /* One bit for each boss: a plain attack in this round, something else, if it thought of an answer */
    u8 swept;               /* and if it already hurt the whole party in this round */
    u8 opened;              /* and its first action */
    u8 heals[6],guarded;    /* Healing in the last rounds, counted down */
#ifdef BUILD163
    u8 spare[9];            /* 64 in all, friends.c sends it to somebody who joins later */
} s __attribute__((aligned(4)));
#else
} s;
#endif

static u32 game(void){return FN(0x200f398,void)();}
/* The battle's own dice: every console works out the whole battle, and these give all of them the same numbers. */
#ifdef BUILD163
static u32 random(u32 battle,u32 n){return FN(0x207430c,u32,u32)(battle,n);}
#else
static u32 rolled(u32 n){return FN(0x2032380,u32)(n);}
#define random(battle,n) rolled(n)
#endif
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
static u32 action(u32 move){return FN(0x2079e3c,u32,u32)(FN(0x20797ec,u32)(game()),move);}
static u32 kind(u32 a){return W(a,24)>>5&127;}
static u32 reach(u32 a){return W(a,20)>>28;}
static u32 against(u32 a){return (W(a,8)>>8&3)==1;}       /* A move on the party */
static u32 wide(u32 a){return against(a)&&reach(a)-3<2;}   /* on all of it */
static u32 sweeps(u32 a){return wide(a)&&kind(a)==1;}      /* and that hurts it */
/* Sleep, stun, confusion, paralysis. Morag's evil eyes hurt (kind 1) and paralyse as well. */
static u32 stops(u32 a){return wide(a)&&((kind(a)<25&&0x1200500>>kind(a)&1)||(W(a,4)&4095)==EYES);}
static u32 boss(u32 id){
    u32 a=id-192<8&&rebalanced()?actor(id):0;
    return a&&B(W(a,0x148),0x27)&16?a:0;
}
/* The strongest monsters of the grottoes, the same ones as in rebalance156.c's rates(). They only stop wasting moves. */
static u32 strong(u32 id){
    u32 a=id-192<8&&rebalanced()?actor(id):0,at=a?(H(W(a,0x148),0)&1023)-226:26;
    return at<26&&0x3f4fc3du>>at&1?a:0;
}
#ifdef BUILD163
/* Who's on the party's side, one bit for each place in the list of six. While friends are connected, characters 5 and 6
 * are only here if they're in the game's list of everyone. See multiplayer.py. */
static u32 here(void){
    register u32 r0 __asm__("r0"),r1 __asm__("r1");
    __asm__("blx %2":"=l"(r0),"=l"(r1):"l"(far(everyone)):"r2","r3","r12","lr","cc");
    const u8 *id=(const u8*)r0;
    u32 n=r1,bits=0;
    while(n--)bits|=1<<(id[n]<4?id[n]:id[n]-229);
    return bits;
}
#endif
/* The state of a living member, by place in the list of six */
static u32 member(u32 i){
#ifdef BUILD163
    u32 a=here()>>i&1?actor(i<4?i:229+i):0,x;
#else
    u32 a=actor(i<4?i:229+i),x;
#endif
    if(!a||W(a,0x1c4)||!(x=W(a,0x138))||!H(x,0))return 0;
    return x;
}
/* What a Disruptive Wave would take away: raised stages, tension (1 to 4), wards */
static u32 raised(void){
    u32 n=0;
    for(u32 i=0;i<6;i++){
        u32 x=member(i);
        if(!x)continue;
        for(u32 k=0,v=W(x,0x58);k<10;k++,v>>=3)if(!(v&4))n+=v&7;
        if(W(x,0x14)&TENSION)n+=B(x,0x24);
        for(u32 v=(W(x,0x14)&0x7c700200)|(W(x,0x18)&0x706);v;v&=v-1)n++;
    }
    return n;
}
/* If at least half of the living can still be stopped */
static u32 stoppable(u32 a){
    static const u8 resist[25]={[1]=0x4e,[8]=0x47,[10]=0x4c,[21]=0x4a,[24]=0x4e};
    u32 n=0,open=0;
    for(u32 i=0;i<6;i++){
        u32 x=member(i);
        if(!x)continue;
        n++;
        open+=!(W(x,0x14)&(ASLEEP|PARALYSED|STUNNED))&&B(x,resist[kind(a)]);
    }
    return open*2>=n;
}
/* The game's number for a round starts at 0 with every battle */
static void round(u32 battle){
    u32 now=(W(battle,ROUND)&0x7f)+1;
    if(now<s.now)for(u32 i=0;i<sizeof s;i++)((volatile u8*)&s)[i]=0;
    s.now=now;
}
USED u32 choose(u32 ctx,u32 battle,u32 move,u32 id){
    u32 b=boss(id),i=id&7,bit=1<<i,leads=b;
    (void)ctx;
    if(!b&&!(b=strong(id)))return move;
    round(battle);
    u32 x=W(b,0x138),a=action(move),half=H(x,0)*2<=H(x,4);
    if(move==ATTACK)return !leads?move:half&&(s.swung&~s.other)&bit?0:SWIPE;
    if(!a||kind(a)==34)return move;                /* 34 goes on to other moves */
    if(stops(a)&&((s.stop&&s.now-s.stop<2)||!stoppable(a)))return 0;
    if(move==WAVE&&((s.wave&&s.now-s.wave<2)||raised()<2))return 0;
    if(leads&&move==LAUGH&&half)return 0;
    u32 record=W(b,0x148),fixed=(B(record,0x10)>>5)==3;
    /* Only one that hurts everybody in a round, or a full party can be gone at once. Also in the second halves. */
    if(leads&&sweeps(a)&&s.swept&bit&&(!fixed||(H(record,0)&1023)-901<5u))return 0;
    if(fixed)return move;                          /* A fixed order stays as it is */
    if(wide(a)&&move==s.big[i]&&s.when[i]==s.now)return 0;
    if(!leads)return move;
    /* Not the same thing twice in a row, only something on everybody in the next round if someone was guarded */
    if(move==s.last[i]&&!(s.guarded&&wide(a)&&s.when[i]!=s.now))return 0;
    if(kind(a)!=1&&W(x,0x14)&TENSION)return 0;     /* First the attack that the tension is for */
    if(!(s.opened&bit)&&(move==SWIPE||move==HEAVY||move==HATCHET||move==BURST||move==LAUGH||stops(a)))return 0;
    return move;
}
USED void chosen(u32 a,u32 id){
    u32 i=id&7,move=W(a,4)&4095;
    if((!boss(id)&&!strong(id))||kind(a)==34)return;
    if(move==ATTACK)s.swung|=1<<i;
    else s.other|=1<<i;
    s.opened|=1<<i;
    s.last[i]=move==ATTACK?0:move;
    if(wide(a))s.big[i]=move,s.when[i]=s.now;
    if(sweeps(a))s.swept|=1<<i;
    if(move==WAVE)s.wave=s.now;
    if(stops(a))s.stop=s.now;
}
/* The end of a round, or the start of a battle: Whipping Boy and the like are still there to see */
USED void next(u32 battle){
    if(!W(battle,ROUND))s.now=127;    /* A new battle: round() clears everything */
    round(battle);
    s.swung=s.other=s.asked=s.swept=0;
    s.guarded=0;
    for(u32 i=0;i<6;i++){
        u32 x=member(i);
        if(x&&H(x,0x2c)!=0xffff)s.guarded=1;
        if(s.heals[i])s.heals[i]--;
    }
}
USED void healed(u32 ctx,u32 f,u32 a){
    u32 from=H(f,0xd2);
    (void)ctx;
    if(a&&kind(a)==2&&(from<4||from-233<2)&&H(f,0xd0)-192>=8u)s.heals[from<4?from:from-229]=3;
}
/* Tries one move before the game's own order, and gives it back if the game allows it */
USED u32 first(u32 ctx,u32 id,u32 count,u32 list){
    static const u8 self[]={3,4,5,22,31,47};
    u32 b=boss(id),i=id&7,battle=W(ctx,0),best=6,sum=0;
    if(!b)return 0;
    u32 record=W(b,0x148),x=W(b,0x138),luck=random(battle,100),want=0;
    /* Reimagined: the second half of a story boss starts at half of the HP, not when the move that goes on to it happens to come.
     * It has the number of one of boss_story.py's new records, or for Corvus of the lists with Magic Burst.
     * King Godwyn has to go back to his first list for it. */
    if(H(x,0)*2<=H(x,4)&&reimagined())for(u32 k=0;k<6;k++){
        u32 move=H(record,0x18+2*k),a=action(move);
        u32 to=a&&kind(a)==34?W(a,48):0;
        if((to-901<5||to==317||(to-754<2&&(H(record,0)&1023)-754>1u))&&FN(0x208a04c,u32,u32,u32,u32,u32)(ctx,k,id,count,list)){
            B(x,0x38)=0;    /* Where a fixed order is: from its start, so there's a warning */
            return move;
        }
    }
    if((W(record,0x10)>>5&7)==3)return 0;
    round(battle);
    u32 n=raised();
    if(W(x,0x14)&TENSION)want=luck<75?1:0;                          /* Something that hurts, not the plain attack */
    else if(!(s.opened>>i&1))want=luck<40?2:luck<75?1:0;             /* Get ready, or start with something big */
    else if(!(s.asked>>i&1)){                                        /* Only once in a round */
        s.asked|=1<<i;
        if(n>=4&&luck<(n<12?25+n*3:60))want=3;                       /* Wipe */
        else if(s.guarded&&random(battle,100)<40)want=4;             /* All of them, so nobody can stand in front */
    }
    if(!want)return 0;
    for(u32 k=0;k<6;k++){
        u32 move=H(record,0x18+2*k),a=action(move);
        if(!a||move==ATTACK)continue;
        u32 fits=want==3?move==WAVE:want==4?sweeps(a):want==1?against(a)&&kind(a)==1:0;
        if(want==2&&!against(a))for(u32 j=0;j<sizeof self;j++)fits|=kind(a)==self[j];
        if(want==2&&move==PSYCHE)fits=1;
        if(fits&&random(battle,++sum)==0)best=k;
    }
    return best<6&&FN(0x208a04c,u32,u32,u32,u32,u32)(ctx,best,id,count,list)?H(record,0x18+2*best):0;
}
/* One of the party, by chance: 2 in front and 1 in the back. Someone who healed lately or is full of tension counts one
 * more, but nobody who is nearly down. Gives back the sum. */
USED u32 aim(u32 who,u32 *chance,const u16 *list,u32 n){
    u32 sum=0,b=who?boss(H(who,4)):0;
    for(u32 i=0;i<n;i++){
        u32 id=list[i],k=id<4?id:id-229;
        if(b&&k<6){
            u32 x=member(k);
            if(x&&H(x,0)*4u>=H(x,4)&&(s.heals[k]||B(x,0x24)>=2))chance[i]++;
        }
        sum+=chance[i];
    }
    return sum;
}
USED __attribute__((section(".start"))) static const u32 header[]={
    (u32)choose,(u32)chosen,(u32)next,(u32)healed,(u32)first,(u32)aim,
#ifdef BUILD163
    (u32)&s
#endif
};
#ifdef BUILD163
_Static_assert(sizeof s==64,"friends.c");
#endif
