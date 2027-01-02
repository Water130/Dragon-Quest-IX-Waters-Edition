/* The first five bosses of the story in Reimagined. first_bosses.py puts this in its own part of the extra memory, in front of
 * what boss_brain156.c, rebalance156.c and abilities.c do at the same places, and has the numbers, moves, messages and pictures.
 * In the other difficulties, and for everybody else, everything here only goes on to them.
 *
 * The first four do their six moves in the same order every time, around one that needs an answer:
 *   Hexagoon          raises its Defence by two stages, and breaks its own armour when it brings the rubble down
 *   Wight Knight      only has eyes for the one he attacked, for his next three turns. That's the game's own rage.
 *   Morag             evil eyes, and in the next round Victimiser on someone who is still paralysed
 *   Ragin' Contagion  makes the party ill, and in the next round goes for those who still are
 * The Master of Nu'un has a stance for each of the six starting vocations, three rounds each. The Warrior comes first, the others
 * in any order, and none a second time before all six had their turn. Each one starts with a move that only shows its message,
 * so there's a round to answer it:
 *   Warrior         hits hard, weapons do half          Priest    heals himself, everything does more
 *   Mage            Bounce and spells, weapons do more  Martial Artist  builds up tension, the big hit is in the last round
 *   Thief           acts first and drains MP            Minstrel  raises his Defence and Swoosh on everybody
 * He keeps his model and gets an outline and a light tint in the vocation's colour when the message shows.
 *
 * Every console works out the whole battle. So only the battle's own dice count, only the party that's the same everywhere, and
 * everything that has to be remembered is in boss_brain156.c's memory, which somebody who joins later gets. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_reimagined[],everyone[];
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define reimagined() FN(far(is_reimagined),void)()

enum {HEXAGOON,KNIGHT,MORAG,CONTAGION,MASTER,NOBODY,NUMBER=300};
enum {ATTACK=1,DEFEND=3,FRIZZLE=10,CRACKLE=16,SWOOSH=19,BUFF=41,KASAP=44,VICTIMISER=77,PSYCHE=161,SWEET=228,POISON=229,SWIPE=244,
      EYES=251,PUNISH=275,LIGHTNING=285,DRAIN=469,RUBBLE=546,SHOW=902};
enum {POISONED=1<<1,PARALYSED=1<<3,ASLEEP=1<<4,TENSION=1<<23|1<<24,ENRAGED=1<<12,SAPPED=1<<5};
enum {ROUND=0x8e20,ONCE_MASK=0x81bf,GO_ON=0x1000,ID=192};
enum {WARRIOR,PRIEST,MAGE,MARTIAL,THIEF,MINSTREL,STANCES};
enum {WEAPON=7,STUN=14,SLOW=19,AMOUNTS};

/* In percent: his Attack and Agility, how much spells and weapons do to him, and how often War Cry stops him and
 * Deceleratle works (0: as always) */
static const struct {u8 attack,agility,spells,weapons,stun,slow;u16 moves[4];} stance[STANCES]={
    [WARRIOR]={150,100,200,50,0,0,{ATTACK,ATTACK,ATTACK,ATTACK}},
    [PRIEST]={100,100,175,175,0,0,{32,ATTACK,32,ATTACK}},                 /* Moreheal */
    [MAGE]={100,100,50,200,0,0,{55,LIGHTNING,FRIZZLE,CRACKLE}},           /* Bounce */
    [MARTIAL]={100,100,100,100,250,0,{PSYCHE,DEFEND,ATTACK,ATTACK}},
    [THIEF]={100,250,100,100,0,250,{DRAIN,ATTACK,DRAIN,ATTACK}},
    [MINSTREL]={100,100,100,100,0,0,{BUFF,SWOOSH,ATTACK,SWOOSH}},
};
/* The vocations' colours, some above 31 because they're only mixed in, and how many of 16 parts they get */
static const u8 colour[STANCES][4]={{29,0,0,5},{2,14,42,4},{54,42,0,4},{56,20,0,4},{0,34,4,4},{66,14,19,5}};

/* boss_brain156.c's 64 bytes. It empties them when a battle begins, and friends.c sends them. The last ten are only used here. */
extern struct {
    u8 own[41],stop,now,more[12];   /* The round of the last move that stops several, and this one */
    u8 harmed;                      /* The round in which one of them last made someone ill or paralysed */
    u8 stance,since,step;           /* The Master of Nu'un's, from 1 on, and the round it started in */
    u8 seen,wide;                   /* The ones he had, the last round with a hit on everybody */
    u8 hit,in;                      /* Who he hit alone, and in which round */
    u8 focus;                       /* The Martial Artist's third round: 1 before the first hit, 2 after it */
} s;
_Static_assert(sizeof s==64,"boss_brain156.c");

/* Only for this console: what it shows, what it's just working out, and the numbers the Master of Nu'un has without a stance */
static struct {
    u16 attack,agility,trying;      /* The move that the game is looking at */
    u16 mix[4],line;                /* For blend: the colour's share, and how much of his own stays. And the outline's colour */
    u8 amount[AMOUNTS];
    u8 drains;                      /* While the game looks for someone for Drain Magic */
    u8 look,gone;                   /* The stance that shows, from 1, and for how many pictures he's been gone */
} own;

/* The DS has its own function to divide. */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}
static u32 game(void){return FN(0x200f398,void)();}
static u32 random(u32 battle,u32 n){return FN(0x207430c,u32,u32)(battle,n);}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
static u32 action(u32 move){return FN(0x2079e3c,u32,u32)(FN(0x20797ec,u32)(game()),move);}
static u32 number_of(u32 a){return W(a,4)&4095;}
static u32 this_round(u32 battle){return (W(battle,ROUND)&0x7f)+1;}     /* The game's number starts at 0 with every battle */
static u32 enemy(u32 id){return id-192<8&&reimagined()?actor(id):0;}
/* Which of the five */
static u32 early(u32 a){
    u32 k=a?(H(W(a,0x148),0)&1023)-NUMBER:NOBODY;
    return k<NOBODY?k:NOBODY;
}
static u32 master(void){
    u32 a=enemy(ID);
    return early(a)==MASTER?a:0;
}
/* Who's on the party's side, one bit for each place in the list of six. See multiplayer.py. */
static u32 here(void){
    register u32 r0 __asm__("r0"),r1 __asm__("r1");
    __asm__("blx %2":"=l"(r0),"=l"(r1):"l"(far(everyone)):"r2","r3","r12","lr","cc");
    const u8 *id=(const u8*)r0;
    u32 n=r1,bits=0;
    while(n--)bits|=1<<(id[n]<4?id[n]:id[n]-229);
    return bits;
}
/* The state of a living member, by place in the list of six */
static u32 member(u32 i){
    u32 a=here()>>i&1?actor(i<4?i:229+i):0,x;
    if(!a||W(a,0x1c4)||!(x=W(a,0x138))||!H(x,0))return 0;
    return x;
}

/* Who the Ragin' Contagion goes for: 2 is poisoned or with lowered Defence, 1 is asleep */
static u32 ill(u32 x){return x?(W(x,0x14)&POISONED||W(x,0x58)&SAPPED?2:0)|(W(x,0x14)&ASLEEP?1:0):0;}
static u32 sick(void){
    u32 n=0;
    for(u32 i=0;i<6;i++)n|=ill(member(i));
    return n;
}
/* If someone is paralysed. Morag's evil eyes never catch more than half of those who stand */
static u32 held(u32 eyes){
    u32 n=0,up=0;
    for(u32 i=0;i<6;i++){
        u32 x=member(i);
        if(x)up++,n+=W(x,0x14)>>3&1;
    }
    W(eyes,20)=0x30000000|(2*n+2>up?0:35*0x4081);
    return n;
}

/* The Master of Nu'un's numbers in his stance. Every console has its own copy of his data, and the game reads it again for each
 * battle. So does the console of somebody who joins later, and then this comes once more, see begin(). */
static u32 wears(u32 a){
    u32 n=H(W(a,0x148),0x22)-SHOW;
    return n<STANCES?n+1:0;
}
static void put(u32 a,u32 battle){
    u32 record=W(a,0x148),x=W(a,0x138),base=W(a,0x134)+0x30,n=s.stance-1,broken=W(x,0x18)>>28&3;    /* Fource Break, abilities.c */
    if(!wears(a)){
        own.attack=H(base,4);
        own.agility=H(base,8);
        for(u32 i=0;i<AMOUNTS;i++)own.amount[i]=B(record,0x6c+i);
    }
    H(base,4)=own.attack*stance[n].attack/100;
    H(base,8)=own.agility*stance[n].agility/100;
    for(u32 i=0;i<AMOUNTS;i++){
        u32 much=own.amount[i];
        if(i<=WEAPON)much=much*(i==WEAPON?stance[n].weapons:stance[n].spells)/100;
        else if(i==STUN&&stance[n].stun)much=stance[n].stun;
        else if(i==SLOW&&stance[n].slow)much=stance[n].slow;
        else if(i!=STUN&&i!=SLOW)continue;
        if(much>250)much=250;
        B(record,0x6c+i)=much;
        if(broken&&i<WEAPON&&much&&much<150)much=much>130?150:much+20;
        B(x,62+i)=much;
    }
    for(u32 i=0;i<4;i++)H(record,0x18+2*i)=stance[n].moves[i];
    H(record,0x20)=ATTACK;
    H(record,0x22)=SHOW+n;
    FN(0x2155e44,u32,u32)(battle,ID);       /* The game works out what he has now, with everything that lowered or raised it */
}
static void change(u32 a,u32 battle,u32 now){
    u32 x=W(a,0x138),n=WARRIOR,left=0;
    if(s.stance){
        if((s.seen&63)==63)s.seen=1<<(s.stance-1);
        for(u32 i=0;i<STANCES;i++)if(!(s.seen>>i&1)&&random(battle,++left)==0)n=i;
    }
    s.stance=n+1;
    s.seen|=1<<n;
    s.since=now;
    s.step=s.focus=0;
    W(x,0x14)&=~TENSION;            /* A focus that War Cry broke is gone */
    B(x,0x24)=n==MARTIAL;            /* He starts with a little of it */
    if(n==MARTIAL)W(x,0x14)|=1<<23;
    put(a,battle);
}

/* A round begins, right before the game works out everybody's numbers again */
USED void begin(u32 battle){
    u32 a=s.stance?master():0;
    if(a&&wears(a)!=s.stance)put(a,battle);
}

/* If the game allows one of the six moves now */
#define may(slot) FN(0x208a04c,u32,u32,u32,u32,u32)(ctx,slot,id,count,list)
static u32 stances(u32 a,u32 ctx,u32 id,u32 count,u32 list){
    u32 battle=W(ctx,0),now=this_round(battle),x=W(a,0x138),record=W(a,0x148);
    if(!s.stance||now-s.since>=3){
        change(a,battle,now);
        if(may(5))return SHOW+s.stance-1;
    }
    for(u32 n=0;n<4;n++){
        u32 slot=s.step++&3;
        /* The tension in the first two rounds, also twice in a round but never more than 50. In the third both hits have it */
        if(s.stance==MARTIAL+1){
            slot=now-s.since>1?2:B(x,0x24)>2;
            if(slot==2&&!s.focus)s.focus=1;
            B(battle+ONCE_MASK+24*B(a,0x17c),0)&=~1;
        }
        u32 move=H(record,0x18+2*slot),wide=move==SWOOSH||move==LIGHTNING||move==CRACKLE||move==FRIZZLE;
        if(wide&&s.wide==now)continue;          /* Only one on everybody in a round, and Frizzle counts as one */
        own.drains=move==DRAIN;
        u32 yes=may(slot);
        own.drains=0;
        if(!yes)continue;
        if(wide)s.wide=now;
        return move;
    }
    return may(4)?ATTACK:0;
}
/* Before the game chooses: their own move, if the game allows it. Otherwise 0, and boss_brain156.c goes on */
USED u32 first(u32 ctx,u32 id,u32 count,u32 list){
    /* The places in their list, one after the other, and what they do when the game says no to it. A turn is never left out,
     * so the answer always has the same time. */
    static const u8 order[MASTER][2][6]={
        {{0,1,2,3,4,5},{1,1,1,1,1,1}},
        {{0,1,2,3,4,5},{0,0,0,0,0,4}},
        {{0,1,2,4,5,0},{0,0,3,0,0,0}},      /* Nobody paralysed: HP Hoover */
        {{0,1,2,3,4,5},{1,1,1,1,1,1}},
    };
    u32 a=enemy(id),k=early(a);
    if(k==NOBODY)return 0;
    if(k==MASTER)return stances(a,ctx,id,count,list);
    u32 x=W(a,0x138),record=W(a,0x148),at=B(x,0x38)%6,next=H(record,0x18+2*at);
    /* There's always time for an answer: the hit that follows an ailment waits for the next round. Only the Ragin' Contagion
     * doesn't wait any more from half of his HP on. */
    u32 wait=s.harmed==this_round(W(ctx,0))&&(next==VICTIMISER||(next==PUNISH&&H(x,0)*2>H(x,4)));
    for(u32 n=0;n<2;n++){
        u32 slot=wait?k==MORAG?0:1:order[k][n][at];
        if(!may(slot))continue;
        if(!wait)B(x,0x38)=(at+1)%6;
        return H(record,0x18+2*slot);
    }
    return 0;
}
/* If they may use a move. Gives back the move whose rule the game should ask, 0 for no, or GO_ON for boss_brain156.c */
USED u32 choose(u32 ctx,u32 battle,u32 move,u32 id){
    u32 k=early(enemy(id));
    (void)ctx;
    (void)battle;
    if(k==NOBODY)return GO_ON;
    if(k==MASTER)return s.stance?move:GO_ON;
    own.trying=move;
    if(move==ATTACK)return SWIPE;
    if(k==MORAG&&move==EYES&&held(action(move)))return 0;      /* Not while someone is still paralysed */
    if(k==CONTAGION){
        /* Sleep comes less often than the rest, not in the first rounds and only when nobody is asleep. Nobody ill,
         * nobody to go for. */
        if(move==SWEET&&(sick()&1||s.now-s.stop<5))return 0;
        if(move==PUNISH&&!sick())return 0;
    }
    return GO_ON;
}
USED void chosen(u32 a,u32 id){
    u32 b=enemy(id),k=early(b),move=number_of(a);
    if(k==NOBODY)return;
    if(move==EYES||move==SWEET||move==POISON||move==KASAP)s.harmed=s.now;
    if(k==CONTAGION&&move==POISON)W(a,20)=0x30000000|50*0x4081;    /* 25 percent before. The next battle reads the moves again */
    if(k==HEXAGOON&&move==BUFF){            /* Its Buff counts for two */
        u32 x=W(b,0x138);
        W(x,0x58)=(W(x,0x58)&~(7<<3))|1<<3;
    }
}
/* One of n in a list, by chance like in the game. The Thief drains the one with the most MP */
USED u32 pick(u32 battle,u32 n,const u16 *list){
    u32 best=random(battle,n),most=0;
    if(own.drains)for(u32 i=0;i<n;i++){
        u32 a=actor(list[i]),mp=a?H(W(a,0x138),2):0;
        if(mp>most)most=mp,best=i;
    }
    return best;
}
/* One of the party, after boss_brain156.c has worked out everybody's chance. Gives back the sum, or 0 if it stays as it was */
USED u32 aim(u32 who,u32 *chance,const u16 *list,u32 n){
    u32 a=who?enemy(H(who,4)):0,k=early(a),sum=0,want=0;
    if(k==NOBODY)return 0;
    if(k==CONTAGION&&own.trying==PUNISH)want=sick()&2?2:1;     /* For the ill: poison and lowered Defence before sleep */
    for(u32 i=0;i<n;i++){
        u32 id=list[i],place=id<4?id:id-229,x=place<6?member(place):0;
        if(want&&!(ill(x)&want))chance[i]=0;
        if(k==KNIGHT&&x&&H(x,10)<H(W(a,0x138),8))chance[i]+=2;  /* He would rather duel someone without much Defence */
        sum+=chance[i];
    }
    /* The Master of Nu'un's second hit in a round goes to someone else, or it would be the end for a Mage or a Priest with full HP */
    if(k==MASTER&&s.in==s.now)for(u32 i=0;i<n;i++)if(list[i]==s.hit&&sum>chance[i]){
        sum-=chance[i];
        chance[i]=0;
    }
    if(!sum)for(u32 i=0;i<n;i++)sum+=chance[i]=1;
    return sum;
}
/* After a hit that has taken HP. `event` is what the game shows for it */
USED void struck(u32 by,u32 to,u32 ctx,u32 a,u32 event){
    u32 b=enemy(by),k=early(b),move=number_of(a);
    if(k==NOBODY)return;
    u32 x=W(b,0x138);
    if(k==HEXAGOON&&move==RUBBLE&&(int)(W(x,0x58)<<26)>>29>0){
        FN(0x208793c,u32)(x);               /* The armour is broken: its Defence is as always again, and the game says so */
        FN(0x2155e44,u32,u32)(W(ctx,0x10),by);
        FN(0x215a88c,u32,u32,u32)(W(ctx,0x10),event,463);
    }
    if(k==MORAG&&move==EYES)held(a);
    if(k==MASTER&&(move==ATTACK||move==FRIZZLE))s.hit=to,s.in=s.now;
    /* The Wight Knight's duel starts with a plain attack that hurts. The rage ends after his next three turns. */
    if(k!=KNIGHT||move!=ATTACK||(to>3&&to-233>1)||W(x,0x18)&ENRAGED)return;
    H(x,0x2e)=to;
    FN(0x2088e58,u32,u32)(x,4);    /* This turn counts too */
    FN(0x20488bc,u32,u32)(b,1);
    FN(0x215a908,u32,u32)(W(ctx,0x10),by);    /* "He now only has eyes for..." */
}
/* If a hit ends the tension. The Master of Nu'un keeps it for his second hit as the Martial Artist */
USED u32 spends(u32 ctx,u32 by){
    u32 n=B(ctx,0x47);
    if(!n||by!=ID||s.stance!=MARTIAL+1||s.focus!=1||!master())return n;
    s.focus=2;
    return 0;
}
/* A hit's damage, before the abilities and passives */
USED void hurt(u32 ctx,u32 f,u32 a){
    u32 b=a?enemy(H(f,0xd2)):0,k=early(b),to=H(f,0xd0),n=W(f,0x54),move;
    (void)ctx;
    if(k==NOBODY||(int)n<=0||(to>3&&to-233>1))return;
    u32 who=actor(to),x=who?W(who,0x138):0,poison=x?W(x,0x14)&POISONED:0;
    if(!x)return;
    move=number_of(a);
    /* Six times as much from someone who is slower than he is */
    if(k==MASTER&&move==DRAIN&&H(W(b,0x138),12)>H(x,12))n*=6;
    if(k==MORAG&&move==VICTIMISER&&(poison||W(x,0x14)&PARALYSED))n=n*4/3;      /* It's 1.5 times already */
    if(k==CONTAGION&&move==PUNISH)n=n*(poison?5:W(x,0x58)&SAPPED?3:2)/2;     /* Poison can be cured in time, Kasap's effect can't */
    W(f,0x54)=n;
}
/* If a boss with these numbers has no second turn yet: that starts in round 3, so nobody falls before the party could do anything */
USED u32 waits(const u8 *monster){
    return (H(monster,0)&1023u)-NUMBER<NOBODY&&reimagined()&&this_round(W(W(0x2184224,0),0x29c))<3;
}

static void paint(void){
    u32 a=FN(0x200fd80,u32,u32)(game(),ID),model=a?W(a,8):0,line=0;
    if(!model||!own.look)return;
    const u8 *c=colour[own.look-1];
    for(u32 i=0;i<3;i++){
        own.mix[i]=c[i]*c[3];
        line|=(c[i]>31?31:c[i])<<5*i;
    }
    own.mix[3]=16-c[3];
    own.line=line;
    FN(0x20b72fc,u32,u32)(W(model,0x54),0x11);                          /* Polygons 16 to 23 have their own outline, nobody else uses them */
    FN(0x2191aac,u32,u32,u32,u32)(FN(0x218b5b0,void)(),1,ID,4);          /* Draw his colours again, the way tension does */
}
/* A move's own script starts: the round is already decided by then, so this is what the player sees */
USED void shows(u32 move){
    if(!master())return;
    own.look=move-SHOW+1;
    paint();
}
/* The game puts everybody back after a round. Somebody who has just joined sees the colour from here on */
USED void again(u32 id){
    if(id!=ID||!s.stance||!master())return;
    if(!own.look)own.look=s.stance;
    paint();
}
/* The outline's eight colours, for every picture. Also notices when he's gone */
USED void outline(u32 from,u32 to,u32 size){
    FN(0x20ca3c8,u32,u32,u32)(from,to,size);
    if(!own.look)return;
    if(master())own.gone=0;
    else if(++own.gone>60){
        own.look=0;
        return;
    }
    *(volatile u16*)0x4000334=own.line;
}
USED __attribute__((section(".start"))) static const u32 header[]={
    (u32)first,(u32)choose,(u32)chosen,(u32)pick,(u32)aim,(u32)struck,(u32)hurt,(u32)waits,(u32)begin,(u32)shows,(u32)again,(u32)outline,(u32)spends,
    (u32)&s.stance,(u32)&own.look,(u32)own.mix};
