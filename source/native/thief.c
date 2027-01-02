/* Rebal.+ and Reimagined: a Thief's ailments. The game has two ways to roll for them. Spells and the like roll when it looks if
 * they work at all, and ailment() in rebalance156.c gives a Thief 15% more there. Weapon skills roll after their damage, in
 * one step for each ailment or lowered stat (the table at 0x021FF450). Both multiply by the target's own number for that one,
 * in percent: 100 is the normal chance and 0 is immune. A Thief's target has 15% more of it during such a step.
 *
 * Itemised Kill, the Coup de Grace, also lets its Thief past all immunities for the next three rounds: every number below 100 counts as
 * 100 for this Thief's own moves. What an enemy with less than 50 got in that time ends with the
 * three rounds. Instant death is never part of any of this. Sleep, confusion, stun and paralysis cost turns: an enemy with less
 * than 50 gets each of them once at the most while an Itemised Kill counts, and it ends with the first round that it cost them
 * an action. See thief.py for the rest.
 *   lift()   before the game looks at the target's numbers, puts them up
 *   back()   after it, puts them back
 *   used()   somebody did a Coup de Grace
 *   count()  the end of a round
 *   stays()  a confused enemy on its own can't think of running away
 *   tells()  a text about the next three rounds, right after the move's own
 *   says()   the description in the battle's list of Coups de Grace
 *
 * With ARMAMENTALIST, also Voice of Experience, that vocation's Coup de Grace: every Fource of whoever used it is for the whole
 * party in the next three rounds. The game can already do that for who has the Armamentalist's Album in their pocket.
 *   all()    the game's question whether someone's Fource is for the whole party */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_rebalanced[],turns[];
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define rebalanced() FN(far(is_rebalanced),void)()

/* The console divides */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}

enum {THIEF=5,ITEMISED_KILL=509};
static u32 member(u32 id){return id<4||id-233<2;}
static u32 enemy(u32 id){return id-192<8;}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}
/* As one of the two vocations, like in rebalance156.c */
static u32 thief(u32 id){
    u32 a=actor(id),p=a&&!W(a,0x1c4)?W(a,0x150):0;
    return p&&(W(p,0x950)==THIEF||B(p,0x193)==0xd0+THIEF);
}

/* What's left is in the block of abilities.c, in what it keeps free of a fighter's eight bytes: a member's rounds, and an enemy's
 * ailments that end with them and the ones that it can't get again. A bit in the member's own conditions says that it counts, so
 * it's over when they fall. */
enum {FIGHTERS=16,LEFT=4,ONLY=4,HAD=6,ROUNDS=3,COUP=30};
static u8 *part(u32 id){return turns+FIGHTERS+8*(id<4?id:id-233<2?id-229:id-186);}
static u32 *conditions(u32 id){
    u32 a=member(id)?actor(id):0;
    return a?&W(W(a,0x138),0x18):0;
}
static u32 coup(u32 id){
    u32 *c=conditions(id);
    return c?*c>>COUP&1:0;
}

#ifdef ARMAMENTALIST
/* The same for the other Coup de Grace. Someone with both vocations can have both, so it has its own byte and bit */
enum {VOICE_OF_EXPERIENCE=512,VOICE_LEFT=5,VOICE=31};
static u32 voice(u32 id){
    u32 *c=conditions(id);
    return c?*c>>VOICE:0;
}
/* p is what the game keeps about a character, with their number at +0x568 */
USED u32 all(u32 p,u32 album){return FN(0x2083b10,u32,u32)(p,album)||(p&&voice(H(p,0x568)));}
#endif

/* The numbers: dazzle, sleep, instant death, MP loss, confusion, fizzle, stun, poison, paralysis, lowered Attack, Defence
 * and Agility, and lowered resistance to magic. Not the third and the fourth. */
enum {FROM=0x46,COUNT=13,KINDS=0x1ff3,SLEEP=1,CONFUSION=4,STUN=6,POISON=7,PARALYSIS=8,STATS=9};
enum {TURNS=1<<SLEEP|1<<CONFUSION|1<<STUN|1<<PARALYSIS};
static u32 has(u32 state,u32 kind){
    static const u32 bit[STATS]={0x40,0x10,0,0,0x20,0x100,0x80000,0,8};
    static const u8 stage[COUNT-STATS]={0,1,2,6};
    return kind==POISON?H(state,0x22)&3:kind<STATS?W(state,0x14)&bit[kind]:W(state,0x58)>>(3*stage[kind-STATS]+2)&1;
}
static struct {u32 state,target,tried;u8 was[COUNT];} kept;
/* One of the four that cost turns, for an enemy with n, less than 50: the number for this try */
static u32 once(u32 kind,u32 n){
    if(H(part(kept.target),HAD)>>kind&1)return 0;
    if(has(kept.state,kind))return n;           /* It's from someone else, and stays like that */
    kept.tried|=1<<kind;
    return 100;
}
USED void lift(u32 id,u32 target,u32 ability){
    u32 all,more;
    kept.state=0;
    if(!enemy(target)||!member(id)||!actor(target))return;
    all=coup(id);
    more=ability&&thief(id)&&rebalanced();
    if(!all&&!more)return;
    kept.state=W(actor(target),0x138);
    kept.target=target;
    kept.tried=0;
    for(u32 i=0;i<COUNT;i++){
        u8 *now=&B(kept.state,FROM+i);
        u32 n=kept.was[i]=*now;
        if(!(KINDS>>i&1))continue;
        if(all&&n<50&&TURNS>>i&1)n=once(i,n);
        else{
            if(all&&n<50&&!has(kept.state,i))H(part(target),ONLY)|=1<<i;
            if(all&&n<100)n=100;
        }
        if(more)n=n>221?255:(n*115+50)/100;
        *now=n;
    }
}
USED void back(void){
    if(kept.state)for(u32 i=0;i<COUNT;i++){
        B(kept.state,FROM+i)=kept.was[i];
        if(kept.tried>>i&1&&has(kept.state,i)){
            H(part(kept.target),HAD)|=1<<i;
            if(i!=STUN)H(part(kept.target),ONLY)|=1<<i; /* Stun already ends with the enemy's next action */
        }
    }
    kept.state=0;
}

/* The round it's used in counts as one more, they have had their turn */
USED void used(u32 f,u32 action){
    u32 id=H(f,0xd2),*c=conditions(id);
#ifdef ARMAMENTALIST
    if((W(action,4)&4095)==VOICE_OF_EXPERIENCE&&c&&rebalanced()){
        *c|=1u<<VOICE;
        part(id)[VOICE_LEFT]=ROUNDS+1;
    }
#endif
    if((W(action,4)&4095)!=ITEMISED_KILL||!c||!rebalanced())return;
    *c|=1<<COUP;
    part(id)[LEFT]=ROUNDS+1;
}

/* The round is a list of steps, and this one only shows a text, in the name of whoever did the last one. So it also comes when
 * there's nothing to loot. */
enum {JUST_TEXT=936,TEXT=911};
USED void tells(u32 battle,u32 last){
#ifdef ARMAMENTALIST
    u32 move=H(last,0),text=TEXT-ITEMISED_KILL+move,one=1;
    if((move!=ITEMISED_KILL&&move!=VOICE_OF_EXPERIENCE)||!rebalanced())return;
    FN(0x215cac8,u32,u32,u32,u32,u32*,u32*)(battle,W(last,0x10)+0x20,1,JUST_TEXT,&text,&one);
#else
    u32 id=H(W(last,0x10),0x20),text=TEXT,one=1;
    if(H(last,0)!=ITEMISED_KILL||!coup(id))return;
    FN(0x215cac8,u32,u32*,u32,u32,u32*,u32*)(battle,&id,1,JUST_TEXT,&text,&one);
#endif
}

/* It got one of the four after its last action of this round, so it's for the next one. The game counts these turns down from
 * three, one and three after each action. */
static u32 waits(u32 state,u32 kind){
    return kind==PARALYSIS?B(state,0x5c)==3:kind==SLEEP?B(state,0x5d)==1:kind==CONFUSION&&B(state,0x5e)==3;
}
USED void count(u32 battle){
    static const u32 over[COUNT]={0x2088884,0x20883a0,0,0,0x208840c,0x20888d4,0x2088508,0x2088654,0x20882ec,
                                  0x2087848,0x208793c,0x2087a30,0x2087e00};
    u32 any=0;
    for(u32 i=0;i<6;i++){
        u32 id=i<4?i:i+229;
        u8 *left=part(id)+LEFT;
        if(!coup(id))*left=0;
        else if(!*left||!--*left)*conditions(id)&=~(1u<<COUP);
        any|=*left;
#ifdef ARMAMENTALIST
        left=part(id)+VOICE_LEFT;
        if(!voice(id))*left=0;
        else if(!*left||!--*left)*conditions(id)&=~(1u<<VOICE);
#endif
    }
    for(u32 id=192;id<200;id++){
        u16 *only=&H(part(id),ONLY);
        u32 ends=any?*only&TURNS:*only,a=ends?actor(id):0,state=a?W(a,0x138):0;
        *only&=~ends;
        if(!any)H(part(id),HAD)=0;
        if(!state||!H(state,0))continue;
        /* One of the things that a confused enemy can do is paralyse itself, whatever its number says. That's over as well */
        u32 self=ends>>CONFUSION&1&&!(has(state,CONFUSION)&&waits(state,CONFUSION))&&B(state,FROM+PARALYSIS)<50;
        ends|=self<<PARALYSIS;
        for(u32 i=0;i<COUNT;i++)if(ends>>i&1&&has(state,i)){
            if(waits(state,i)&&!(self&&i==PARALYSIS))*only|=1<<i;
            else FN(over[i],u32)(state);
        }
        FN(0x2155e44,u32,u32)(battle,id);               /* The numbers that come from them */
    }
}

/* Running away is one of the things that a confused enemy can do alone, unless the battle is part of the story. Most bosses are only confused
 * because of this, so none of them may leave. */
USED u32 stays(u32 battle){
    u32 any=FN(0x20a36a4,u32)(battle);
    for(u32 id=192;id<200;id++)any|=H(part(id),ONLY)>>CONFUSION&1;
    return any;
}

/* The file with the descriptions is the same for all four difficulties. thief.py puts the longer ones for these two behind the
 * game's own, under the action's number plus this. */
enum {LONGER=0x800};
USED u32 says(u32 action,char *to){
    if((action==ITEMISED_KILL
#ifdef ARMAMENTALIST
        ||action==VOICE_OF_EXPERIENCE
#endif
        )&&rebalanced())action+=LONGER;
    return FN(0x20dd050,u32,char*)(action,to);
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)lift,(u32)back,(u32)used,(u32)count,(u32)stays,(u32)says,(u32)tells
#ifdef ARMAMENTALIST
    ,(u32)all
#endif
};
