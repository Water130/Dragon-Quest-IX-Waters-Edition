/* Build 160: what the Rebal.+ and Reimagined difficulties do on top of their tables. Everything here asks the Modifiers menu
 * for the choice when it's needed, so switching works right away and the others stay as they were. rebalanced() is both,
 * and reimagined() only the fourth one.
 *
 * Bosses with four to six members have more HP and a bit more Defence, but the Attack and spells of the original.
 * They sometimes act once more in a round, more often with a bigger party and with every member who has a second
 * vocation.
 * They think a bit more too, see boss_brain156.c, and difficulties.py puts most of them on the game's highest AI
 * level. So do allies on tactics, see finish() and raise().
 *
 * In Reimagined they have more Attack and Defence, and some have other moves, see boss_story.py.
 *
 * The passives are Water's (combat79.inc) with these changes:
 *   Warrior            takes some hits for an ally in danger, but no longer 10% less damage
 *   Priest             a third of a healing spell for a second ally, not half
 *   Mage               one spell in ten is stronger, not 15%
 *   Thief              ailments also work more often, and Persecutter uses the Thief's own stats
 *   Minstrel           buffs for one ally reach a second one, instead of lasting one more turn
 *   Gladiator          deals and takes 10% more instead of ignoring some Defence
 *   Paladin            protects a bit more
 *   Ranger             also stronger against enemies with an ailment or a lowered stat
 * Four passives from the vocations' own skill trees only count while their vocation is one of someone's two, see bonus().
 * What Water's had instead is off in rebalance.py. Higher Attack also helps skills with their own damage, and
 * Victimiser, Hustle Dance and Magic Burst are worked out in damage(). */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))

extern u8 is_rebalanced[],is_reimagined[];    /* In the Modifiers menu */
/* Hidden from the compiler, which would call these directly and never leave the short form of instructions */
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define rebalanced() FN(far(is_rebalanced),void)()
#define reimagined() FN(far(is_reimagined),void)()
enum {WARRIOR=1,MAGE=3,THIEF=5,MINSTREL,GLADIATOR,SAGE=10,RANGER=12};
enum {MAGIC_BURST=28,VICTIMISER=77,PERSECUTTER=80,HUSTLE_DANCE=108};
/* In someone's state: the ailments an enemy can have (poison, paralysis, sleep, confusion, dazzle, fizzle, stun),
 * and the bit of each stat's stage that says it's lowered */
enum {POISON=1<<1,PARALYSIS=1<<3,AILMENTS=0x8017a,LOWERED=0x24924924};

/* The DS has its own function to divide. */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}
__attribute__((naked,used)) void __aeabi_idiv(void){__asm__("swi #9\n bx lr");}
static u32 game(void){return FN(0x200f398,void)();}
static u32 random(u32 n){return FN(0x2032380,u32)(n);}
static u32 min(u32 a,u32 b){return a<b?a:b;}
static u32 member(u32 id){return id<4||id-233<2;}
static u32 enemy(u32 id){return id-192<8;}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
static u32 live(u32 a){return a&&!W(a,0x1c4)?W(a,0x150):0;}
static u32 second(u32 p){return B(p,0x193)-0xd0;}
/* As one of the two vocations */
__attribute__((noinline)) static u32 has(u32 p,u32 vocation){return p&&(W(p,0x950)==vocation||second(p)==vocation);}
static u32 kind(u32 a){return W(a,24)>>5&127;}

/* If enemies' stats change at all: 1 to 3 for four to six members, and for bosses in Reimagined always */
USED u32 tier(void){u32 n=FN(0x23d2004,void)();return n?n:reimagined();}
/* The first five bosses, Hexagoon to Master of Nu'un, have numbers of their own: HP in 1/20 of the table, how hard they
 * hit in percent, and how many more turns they get in 12 rounds. For one to three members, four, five and six, in Rebal.+
 * and then in Reimagined. The Hexagoon fights the Hero alone, so only his first ones count. */
enum {FIRST=300};
static const u8 first[5][2][4][3]={
    {{{20,100,0},{20,100,0},{20,100,0},{20,100,0}},{{23,108,0},{23,108,0},{23,108,0},{23,108,0}}},
    {{{20,92,0},{56,94,7},{69,94,10},{82,94,12}},{{24,94,2},{72,94,8},{92,94,11},{112,94,12}}},
    {{{20,100,0},{60,116,10},{82,116,11},{104,116,12}},{{22,100,0},{68,116,10},{96,116,11},{122,116,12}}},
    {{{20,100,0},{72,114,0},{95,114,0},{118,114,0}},{{24,112,0},{100,132,0},{130,132,0},{156,132,0}}},
    {{{20,100,0},{68,132,7},{82,132,7},{98,132,7}},{{24,112,2},{94,136,7},{118,136,7},{144,136,7}}},
};
static const u8 *numbers(u32 id){
    return id-FIRST<5&&rebalanced()?first[id-FIRST][reimagined()][FN(0x23d2004,void)()]:0;
}
/* If enemies' stats can change in this place. Not in Angel Falls, its region and the Hexagon, but the Hexagoon himself has
 * his own numbers there. */
USED u32 place(const u8 *stats){
    return FN(0x23d2000,void)()||((H(stats,-0x2c)&1023)==FIRST&&rebalanced());
}
/* Bosses: HP, MP, Attack, Defence and Agility in 1/400, for four, five and six members. MP and Agility
 * grow like in the table of Build 85, and so does everything of the other monsters. Only the strongest
 * ones in the grottoes get more HP, they'd be over too soon. */
USED const u16 *rates(const u16 *table,u32 row,const u8 *stats){
    static const u16 hp[3]={800,1040,1280},defence[3]={400,420,440};
    static const u8 more[4]={115,115,120,125};    /* Reimagined, in percent */
    static u16 own[5]={1};
    u32 n=FN(0x23d2004,void)();    /* 0 is one to three members, only in Reimagined */
    for(u32 i=0;i<5;i++)own[i]=n?table[row+i]:400;
    const u8 *mine=numbers(H(stats,-0x2c)&1023);
    if(mine)own[0]=mine[0]*20,own[2]=own[3]=400;    /* How hard they hit is in damage() */
    else if(stats[-5]&16){
        if(n){
            u32 at=W(0x26f1c00,0);    /* boss_endgame.c, it lowers the HP of some bosses */
            own[0]=at-0x26f1c00<0x1000?FN(at,u32,const u8*,u32)(hp[n-1],stats,n-1):hp[n-1];
            own[2]=400,own[3]=defence[n-1];
        }
        if(reimagined())for(u32 i=2;i<4;i++)own[i]=own[i]*more[n]/100;
    }else if(n){
        u32 at=(H(stats,-0x2c)&1023)-226;    /* The ones of level 77 to 99 from this number on */
        if(at<26&&0x3f4fc3du>>at&1)own[0]=own[0]*(n+11)/10;    /* 1.2 to 1.4 */
    }
    return own;
}
/* One more turn, this often in 12 rounds. Members with a second vocation are a lot stronger, so they count:
 * with four from 0 to 4, with five from 4 to 6 and with six from 6 to 9. count is how many turns the boss has after
 * its first, 2 at most, and one more on top of that is meant too: up to four turns in a round. */
USED u32 turns(u32 count,const u8 *monster){
    u32 id=H(monster,0)&1023;
    if(id-509<2||id-776<4)return count;    /* Mortamor's claws, he has turns of his own */
    const u8 *mine=numbers(id);
    if(mine)return count?count:(mine[2]+random(12))/12;    /* On top of the first one, so two at most */
    if(!(monster[0x27]&16)||!rebalanced()||!FN(0x23d2000,void)())return count;
    u32 size=FN(0x23d2004,void)(),both=0;    /* 1 is four members */
    for(u32 i=0;i<6;i++){
        u32 p=live(actor(i<4?i:229+i));
        both+=p&&second(p)-1<12;
    }
    return random(12)<(size>1?size*2+both/2:both)?count+1:count;
}
static u32 boss(u32 id){
    u32 a=enemy(id)&&rebalanced()?actor(id):0;
    return a&&B(W(a,0x148),0x27)&16?a:0;
}
/* Allies on tactics give every move points: for each enemy the share of its HP they expect to take, up to 100. Knocking
 * one out counts 30 more. */
USED u32 finish(u32 total,u32 share,u32 damage,u32 foe){
    if(rebalanced()&&damage>=FN(0x200c670,u32)(H(W(foe,0x138),0)))share=FN(0x200b9bc,u32,u32)(share,0x41f00000);
    return FN(0x200b9bc,u32,u32)(total,share);
}
/* In the original they only raise a stat that isn't raised yet. Against a boss they also go for the second and last
 * stage of Attack (17) and Defence (18). */
USED u32 raise(u32 wanted,u32 a,u32 effect){
    u32 i=192,state=W(a,0x138);
    if(!wanted&&effect-17<2&&(W(state,0x58)>>(effect-17)*3&7)==1&&H(state,effect==17?8:10)<999)
        for(;i<200;i++)if(boss(i))return 1;
    return wanted;
}
USED u32 protection(void){return rebalanced()?85:92;}

/* Vocation, spell and level of what doesn't fit in the game's own table, only for Rebal.+ and Reimagined */
USED const void *spell_list(void){
    static const u8 spells[][4]={{2,65,55},{3,0x47,10},{3,0x19,34},{3,0x44,66},{10,0x42,46},{10,0x45,72},{2,0x46,68},{0}};
    return spells[B(0x27cffc7,0)-4u<2?7:0];
}
/* The game works out someone's stats again, and where Build 97 gave Mages their new spells: now in difficulty156.c */
USED void refresh(u32 p){FN(W(0x2700000,4),u32)(p);}

/* Four passives from the vocations' own skill trees only count while their vocation is one of the two someone has now, and
 * are back with it: a Mage's critical spells, a Thief's Dually Deadly, a Minstrel's Spry in a Crisis and a Sage's lower MP
 * costs. Natural stats, moves, weapon trees and scrolls stay with everyone, as in the original game. The game asks here
 * where it uses one of the four, and for the list of traits. */
enum {CRITICAL_SPELLS=103,DEADLY=163,SPRY=166,CHEAPER=262};
USED u32 bonus(u32 p,u32 skill){
    u32 vocation=skill==CRITICAL_SPELLS?MAGE:skill==DEADLY?THIEF:skill==SPRY?MINSTREL:skill==CHEAPER?SAGE:0;
    return vocation&&rebalanced()&&!has(p,vocation)?0:FN(0x2083b10,u32,u32)(p,skill);
}
/* The game has a list of skills for max. HP and one for max. MP, and doesn't look at what its table says. The Luminary's
 * at 32 points raises HP, but MP in the patch's table, so that one is in both lists now. A skill only counts for what the
 * table of the difficulty has. */
enum {MAX_HP=11,MAX_MP};
static u32 raises(u32 p,u32 skill,u32 stat){
    u32 row=FN(0x209a5a4,u32,u32)(game()+0x572c,skill);
    return row&&(W(row,0)>>11&31)==stat?FN(0x2083b10,u32,u32)(p,skill):0;
}
USED u32 health(u32 p,u32 skill){return raises(p,skill,MAX_HP);}
USED u32 magic(u32 p,u32 skill){return raises(p,skill,MAX_MP);}
/* For the Attributes page of a vocation someone doesn't have now: what that vocation's seeds give, as the page had it, and
 * the share of the second vocation, which only the page at Alltrades had. */
USED u32 seeds(u32 p,u32 vocation){
    u32 list=0x23d1e60;
    FN(0x23d1b20,u32,u32)(p+0x850,list);
    if(rebalanced())FN(0x27b00b8,u32,u32,u32)(p,vocation,list);
    return list;
}
/* The spells on the Attributes page are grey for every vocation but the first. Those of the second one can be used too, so
 * while its page is drawn, that one counts as the first. */
USED void bright(u32 on){
    u32 page=0x21707e8,who=FN(0x200ff2c,u32,u32)(game(),W(page,0x1c)),p=who?W(who,0x150):0;    /* As the page does it */
    if(p&&rebalanced()&&W(0x2170854+4*B(page,8),0)==second(p))B(page,2)=on?second(p):W(p,0x950);
}

/* The place of a buff in the list of stages */
static u32 stage(u32 state,u32 i){return W(state,0x58)>>i*3&7;}
static u32 buff(u32 a){
    static const u8 kinds[8]={3,4,5,50,42,38,22,23};
    for(u32 i=0;i<8;i++)if(kind(a)==kinds[i]&&(s16)H(a,48)>0)return i;
    return 8;
}
/* Who an action is for: the game has the list, and this can add to it. The Minstrel's buffs for one ally,
 * or for themselves, are also for the ally with the lowest stage of the same buff. */
USED u32 targets(u32 count,u32 order,u16 *list){
    u32 id=H(W(order,16),32);
    if(count!=1||!member(id)||!member(list[0])||!has(live(actor(id)),MINSTREL)||!rebalanced())return count;
    u32 a=FN(0x2079e3c,u32,u32)(FN(0x20797ec,u32)(game()),H(order,0)),i=a?buff(a):8,best=8;
    if(i==8)return count;
    for(u32 k=0;k<6;k++){
        u32 other=k<4?k:229+k,who=actor(other);
        if(other==list[0]||!live(who)||!W(who,0x138)||!H(W(who,0x138),0))continue;
        u32 now=stage(W(who,0x138),i)+4&7;    /* Lowered ones come first */
        if(now<best)best=now,list[1]=other,count=2;
    }
    return count;
}
/* An enemy's physical attack on one member with less than a quarter of their HP: a Warrior with more HP who can act
 * takes the hit instead, 35 times out of 100. */
USED u32 cover(u32 target,u32 from,u32 a,u32 battle){
    u32 reach=W(a,20)>>28,who=member(target)&&enemy(from)?actor(target):0,hurt=who?W(who,0x138):0;
    if(!hurt||kind(a)!=1||!(W(a,16)&8)||(reach!=2&&reach!=5)||!H(hurt,0)||H(hurt,0)*4u>=H(hurt,4)||!rebalanced())return target;
    for(u32 k=0;k<6;k++){
        u32 id=k<4?k:229+k;
        who=actor(id);
        if(id==target||!has(live(who),WARRIOR)||H(W(who,0x138),0)<=H(hurt,0)||FN(0x2155f9c,u32,u32,u32)(battle,id,0))continue;
        return random(100)<35?id:target;
    }
    return target;
}
enum {MORE=0x3f933333};    /* 1.15, as the game has it */
/* How often an ailment or a lowered stat works */
USED u32 ailment(u32 chance,u32 id,u32 target){
    return enemy(target)&&member(id)&&has(live(actor(id)),THIEF)&&rebalanced()?FN(0x200c7d4,u32,u32)(chance,MORE):chance;
}
/* After everything else has changed the damage. Healing comes through here too. */
USED void damage(u32 ctx,u32 f,u32 a,u32 hits){
    u32 plus=rebalanced(),*echo=&W(0x27cc040,0);    /* If this spell is one of the Mage's stronger ones: 0 is not known yet */
    if(plus&&!*echo)*echo=1+(random(100)<10);
    if(plus)FN(0x27c0a90,u32,u32,u32,u32)(ctx,f,a,hits);    /* Water's passives */
    u32 n=W(f,0x54),from=H(f,0xd2),to=H(f,0xd0);
    if(!plus||!a||!n)return;
    u32 who=actor(from),target=actor(to),p=member(from)?live(who):0,move=W(a,4)&4095;
    if(!who||!target)return;
    u32 own=W(who,0x138),state=W(target,0x138);
    if(!own||!state)return;
    if(kind(a)==2&&p&&move==HUSTLE_DANCE)n=min(70+(W(own,16)&1023)*35/100,300)*(95+random(11))/100;
    if(kind(a)!=1)goto end;
    if(member(to)){
        const u8 *mine=enemy(from)?numbers(H(W(who,0x148),0)&1023):0;
        if(mine)n=n*mine[1]/100;
        if(enemy(from)&&has(live(target),GLADIATOR))n=n*11/10;
        goto end;
    }
    if(!p||!enemy(to)||(W(target,0x144)&&H(W(target,0x144),10)&4096))return;    /* Metal monsters */
    u32 formula=W(a,24)>>18&511,up=stage(own,0),bad=W(state,0x14);
    if(move==MAGIC_BURST)n=min(n*5/3,9999);    /* 2.5 times the MP, 1.5 in the game */
    if(move==VICTIMISER&&bad&(POISON|PARALYSIS))n=min(n*7/3,1499);    /* 3.5 times the damage, also 1.5 in the game */
    if(move==PERSECUTTER&&has(p,THIEF)){
        u32 thief=min(((W(p,4)&1023)+(H(own,12)&1023)/2)*5/8,700)*(95+random(11))/100;
        if(thief>n)n=thief;
    }
    /* Damage of its own, or only from the level, but no spells */
    if(up-1<2&&!(W(a,16)&1)&&(formula?formula>40&&formula!=45&&formula!=57:W(a,8)>>14&255))n=n*(10+up)/10;
    if(has(p,GLADIATOR))n=n*11/10;
    if(has(p,RANGER)&&(bad&AILMENTS||W(state,0x58)&LOWERED))n=n*6/5;
    if(move==VICTIMISER)n=min(n,1499);
end:
    W(f,0x54)=min(n,32767);
}

USED __attribute__((section(".start"))) static const u32 header[]={
    (u32)rates,(u32)turns,(u32)protection,(u32)spell_list,(u32)refresh,(u32)targets,(u32)damage,
    (u32)cover,(u32)ailment,(u32)finish,(u32)raise,(u32)tier,(u32)bonus,(u32)seeds,(u32)bright,(u32)place,
    (u32)health,(u32)magic};
