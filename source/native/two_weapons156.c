/* Two weapons, or two shields, Build 161 by @simplysanatori.
 *
 * The second weapon goes in the shield's place. With the Rebal.+ and Reimagined difficulties it hits too, for about half, and its own
 * Attack counts for that hit only. Whoever has learned the skill for 100 points in Acquisitiveness, the Thief's own
 * tree, does full damage with it while Thief is one of their two vocations (Dually Deadly).
 * Each weapon also does its own thing: a Falcon blade hits twice in either hand, and poison or more damage to dragons
 * only comes with the hits of the weapon that has it. With a sword or knife in the main hand both hands cut in turns,
 * see left_hand.py.
 *
 * The main hand has one of the vocation's own weapons, so one of its three skill trees. The other hand can have:
 *  - the same kind, for the vocations it suits: swords for Minstrels, knives for Thieves, axes and hammers for
 *    Gladiators, wands for Priests and Sages, fans for Minstrels and Luminaries, and boomerangs for
 *    Rangers and Luminaries
 *  - another kind, once they have 100 points in that weapon's skill
 * Spears, staves and bows take both hands. Someone with two vocations has the weapons of both.
 *
 * Paladins can hold a second shield in the weapon's place, only with Rebal.+ and Reimagined. Both count for
 * Defence and blocking, their shield skills give twice the Block Chance, and without a weapon their normal hits are
 * weak. Their Blockenspiel uses Defence instead of Attack: three quarters of a hit, and a full one with two shields.
 *
 * The game already saves, loads and shows a weapon in that place. What's new: the Shield tab of the Equip
 * screen also lists the second weapons and the Weapon tab the second shields, the first two icons of the Equip and
 * Attributes screens show what is in those places, and it goes back in the bag when the rest doesn't match. */
typedef unsigned char u8;
typedef signed char s8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define RESIDENT __attribute__((noinline,used,section(".resident")))
#define OTHER __attribute__((noinline,used,section(".other")))      /* Behind the small steps */
#define SOME __attribute__((noinline,used,section(".some")))        /* In the extra memory too, before the second models */
#define FAR __attribute__((noinline,used,section(".far")))          /* In the extra memory */
#define OTHER_DATA __attribute__((section(".other.data")))
#define SCREEN __attribute__((used,section(".screen")))
#define STATUS __attribute__((used,section(".status")))    /* The Attributes screen's overlay */
#define HERE __attribute__((section(".status.tables")))

extern u8 rebalanced[],refresh[],damage[],bonus[];    /* Of the other parts of Build 161 */
/* Hidden from the compiler, which would call these directly and never leave the short form of instructions */
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
/* Someone's data: their weapon, the shield's place, and those two items */
enum {WARRIOR=1,PRIEST,MAGE,MARTIAL_ARTIST,THIEF,MINSTREL,GLADIATOR,ARMAMENTALIST,PALADIN,SAGE,LUMINARY,RANGER};
enum {KNIVES=19050,HAMMERS=19150,SWORDS=20000,SHIELDS_START=20992,WEAPON=0x294,SHIELD=0x2b4,ID=0x18};
/* The Equip screen: which tab, its page, how many pages each tab has, and the 16 places of the list */
enum {TAB=0x3dbc,PAGE=0x3dbd,PAGES=0x3df4,LIST=0x2e70,SHIELDS=1};
/* What it still has to draw, and the next picture of the list when that's one of those things */
enum {TO_DO=0x3dcc,PICTURES=0x40,NEXT=0x3daa};

#define weapon(id) ((u32)(id)-KNIVES<SHIELDS_START-KNIVES)
#define shield(id) ((s16)(id)>=SHIELDS_START)
#define member(id) ((id)<4||(id)-233<2)
RESIDENT static u32 on(void){return FN(far(rebalanced),void)();}
RESIDENT static u32 game(void){return FN(0x200f398,void)();}
RESIDENT static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
RESIDENT static u32 bag(void){return FN(0x2010838,u32)(game())+0x1d4;}
/* The kinds of weapons, in the order of their numbers: each has its own hundred. `own` are the vocations with a skill
 * tree for them, `same` the ones that can use two, and `mastered` is what 100 points in that tree give. All are 0 for
 * spears, staves and bows, which take both hands. */
enum {KNIFE=11,HAMMER};
#define V(who) (1<<(who))
OTHER_DATA static const struct {u16 own,same;u8 mastered;} kinds[]={{0,0,0},
    {V(WARRIOR)|V(MINSTREL)|V(ARMAMENTALIST),V(MINSTREL),9},                             /* Sword */
    {V(MARTIAL_ARTIST)|V(MINSTREL)|V(LUMINARY),V(MINSTREL)|V(LUMINARY),130},             /* Fan */
    {V(WARRIOR)|V(GLADIATOR)|V(PALADIN),V(GLADIATOR),185},                               /* Axe */
    {V(MINSTREL)|V(ARMAMENTALIST)|V(LUMINARY),0,97},                                     /* Whip */
    {V(PRIEST)|V(MAGE)|V(SAGE),V(PRIEST)|V(SAGE),64},{0,0,0},{0,0,0},                    /* Wand, spear, staff */
    {V(THIEF)|V(LUMINARY)|V(RANGER),V(LUMINARY)|V(RANGER),251},                          /* Boomerang */
    {V(MARTIAL_ARTIST)|V(GLADIATOR)|V(RANGER),0,119},{0,0,0},                            /* Claws, bow */
    {V(MAGE)|V(THIEF)|V(SAGE),V(THIEF),31},                                              /* Knife */
    {V(PRIEST)|V(GLADIATOR)|V(PALADIN),V(GLADIATOR),196}};                               /* Hammer */
OTHER static u32 kind(u32 id){
    u32 n=id-SWORDS;
    return id-KNIVES<50?KNIFE:id-HAMMERS<50?HAMMER:n<1000?(n*41>>12)+1:0;
}
/* The number of the picture for their main weapon or the shield's place: 0 for a sword, 12 for a shield */
enum {SHIELD_ART=12};
SOME static u32 look(u32 p,u32 place){
    u32 item=p+(place?SHIELD:WEAPON);
    return p&&weapon(H(item,ID))?W(item,8)>>4&15:place||(p&&shield(H(item,ID)))?SHIELD_ART:0;
}
RESIDENT static u32 fits(u32 p,u32 other){    /* If they can have that kind in the other hand */
    u32 first=W(p,0x950),second=B(p,0x193)-0xd0,main=kind(H(p,WEAPON+ID)),row=kinds[other].mastered;
    u32 who=(first<13?1<<first:0)|(second<13?1<<second:0);
    if(!(kinds[main].own&who))return 0;
    return main==other?kinds[main].same&who:row&&FN(0x2083b10,u32,u32)(p,row);
}
RESIDENT u32 both(u32 p){return fits(p,kind(H(p,SHIELD+ID)))&&on();}
/* A Paladin with a shield: they can hold another one instead of a weapon. */
SOME static u32 tank(u32 p){
    return p&&(W(p,0x950)==PALADIN||B(p,0x193)==0xd0+PALADIN)&&shield(H(p,SHIELD+ID))&&on();
}
static inline u32 divide(u32 a,u32 b){
    register u32 r0 __asm__("r0")=a,r1 __asm__("r1")=b;
    __asm__ volatile("swi #9":"+r"(r0),"+r"(r1)::"r3","cc");
    return r0;
}

/* What a weapon can do is in a block for each place, and the game only looks at the main weapon's. So the second
 * weapon's is put there while it hits. `lent` is whose that is, and `kept` their main weapon's. */
enum {POWERS=0x2f4,OTHERS=0x34c,LENGTH=11,FALCON=4};
__attribute__((used,section(".resident.data"))) u32 lent=0,kept[LENGTH]={0};
/* How often they hit with one of their hands, more often with a Falcon blade */
RESIDENT static u32 times(u32 p,u32 place){return W(place?p+OTHERS:lent==p?(u32)kept:p+POWERS,0)&FALCON?2:1;}
/* How often in total, for each time the game would hit. 0 is only once. */
RESIDENT u32 twice(u32 p){
    u32 n=(s16)H(p,WEAPON+ID)>0?times(p,0)+(both(p)?times(p,1):0):0;
    return n>1?n:0;
}
/* The game goes through all targets again for each of those, and the main weapon goes first. But another kind behind a
 * boomerang or whip only hits the first target, like it does behind a sword. */
enum {REACH=3,ATTACK=1,FALCON_SLASH=66};    /* A group or all of them, and two moves */
FAR static u32 narrow(u32 p,u32 a){
    return (W(a,4)&4095)==ATTACK&&W(lent==p?(u32)kept:p+POWERS,0)&REACH&&kind(H(p,WEAPON+ID))!=kind(H(p,SHIELD+ID));
}
/* With a sword or knife in the main hand both hands hit in turns, like the movement shows it, and the right one always
 * starts. Only for normal attacks (the move after ATTACK is one too) and Falcon Slash, up to eight hits. With one Falcon
 * blade it's right left right or right left left, and twice that for Falcon Slash. */
FAR static u32 turns(u32 p,u32 hits,u32 a){
    u32 move=W(a,4)&4095,main=kind(H(p,WEAPON+ID));
    return hits<=8&&(move-ATTACK<2||move==FALCON_SLASH)&&(main==1||main==KNIFE);
}
/* A bit for each hit, 1 for those of the left hand */
RESIDENT static u32 hands(u32 n,u32 m){return n==m?0xaa:n>m?0x12:0x36;}
RESIDENT static u32 later(u32 p,u32 index,u32 hits,u32 a){
    u32 n=times(p,0),m=times(p,1);
    if(!a||!(W(a,16)>>20&1)||!both(p))return 0;
    if(narrow(p,a))return index+m>=hits;
    if(!turns(p,hits,a))return index*(n+m)>=hits*n;
    return hands(n,m)>>index&1;
}
__attribute__((used,section(".far.data"))) u32 first=0,rest=0;
FAR u32 reach(u32 p,u32 a,u32 targets){    /* When the game makes its list of targets, */
    first=both(p)&&narrow(p,a)?targets*times(p,0):0,rest=times(p,1);
    return twice(p);
}
FAR u32 shorter(u32 all,s16 *list){    /* and when it's done */
    u32 n=first;
    if(!n)return all;
    first=0;
    list[n+rest-1]=list[0];    /* For a Falcon blade */
    return n+rest;
}
RESIDENT void back(void){
    if(lent)for(u32 i=0;i<LENGTH;i++)W(lent+POWERS,4*i)=kept[i];
    lent=0;
}
/* How often each of the six hits with what they do now, for the movement */
__attribute__((used,section(".far.data"))) u8 strokes[8]={0};
FAR static u8 *own_strokes(u32 p){u32 n=H(p,0x568);return strokes+(n>3?n-229:n);}
RESIDENT void hand(u32 index,u32 hits,u32 a,u32 id){    /* Before each hit */
    back();
    u32 who=member(id)?actor(id):0,p=who?W(who,0x150):0;
    if(!p)return;
    *own_strokes(p)=hits>8?8:hits;
    if(!later(p,index,hits,a))return;
    for(u32 i=0;i<LENGTH;i++)kept[i]=W(p+POWERS,4*i),W(p+POWERS,4*i)=W(p+OTHERS,4*i);
    lent=p;
}

/* Nobody counters a boomerang or whip, so not the strike behind it either. Only that check sees it as one of them. */
FAR u32 counter(u32 powers,u32 a){return W(powers,0)|(lent&&lent==powers-POWERS&&narrow(lent,a)?kept[0]&REACH:0);}
/* They also roll only once for all their hits whether those are critical. The strike behind them rolls for itself. The
 * game splits the chance between the hits, and here that's the hits of both hands, however many enemies there are. */
FAR u32 alone(u32 a){return lent&&narrow(lent,a)?times(lent,0)+times(lent,1):0;}

/* The battle shows that with one of six movements, see left_hand.py. Eight hits are the one with four cuts, with its
 * second and third cut twice more. `cutter` is who does it, someone's character on the
 * screen: MOTION is what they do, TIME the picture of it they're at, in 4096ths, and PART how much of it that is. */
enum {TWO,LEFT_TWICE,THREE,FOUR,SIX_RIGHT,SIX_LEFT,MOTION=0x14,TIME=0x1c,PART=0x24,SKILL=0x6c696b73};
enum {TRAILS=0x21079f4,TRAILS_END=0x2108734,TRAILS_LENGTH=0x17000};
extern const u32 cut_files[][2];
__attribute__((used,section(".far.data"))) u32 cutter=0,trail=0,sides=0,count=0,laps=0,back_by=0;
FAR static u32 named(u32 o){return W(o,MOTION)&&W(W(o,MOTION),0)==SKILL;}
FAR u32 choose(u32 o,u32 file){    /* When a movement was loaded. No file: another one than the game's two cuts */
    u32 p=W(o,0x150);
    if(!file||!p||!both(p)){if(cutter==o)cutter=0;return 0;}
    u32 n=times(p,0),m=times(p,1);
    count=*own_strokes(p);
    if(count<2)count=2;    /* When the first one was enough */
    u32 shape=count==2?TWO:count==6?m>n?SIX_LEFT:SIX_RIGHT:count>=4?FOUR:m>n?LEFT_TWICE:THREE;
    sides=hands(n,m);
    cutter=o,trail=0,laps=count>6?2:0,back_by=0;
    W(file,4)+=cut_files[shape][0],W(file,8)=cut_files[shape][1];
    return 1;
}
/* After each step of someone's movement. In the one with four cuts the pictures from 24 to 33 are the same as those from 11
 * to 20, so going back from 33 to 20 shows the third and fourth cut once more, without a jump. */
enum {LAP=13*4096,LAP_AT=33*4096};
FAR void lap(u32 o){
    if(!laps||!named(o)||W(o,TIME)<LAP_AT)return;
    W(o,TIME)-=LAP,back_by+=LAP,laps--;
}
/* The first hit comes at 40% of the movement. The longer ones have the first cut at the same time as the game's, which has
 * thirty steps. */
FAR u32 part(u32 o){return o==cutter&&named(o)?(W(o,TIME)>>4)*2185>>12:W(o,PART);}
/* The white trails are one more thing with a movement of its own: the right hand's starts at 13, the left hand's at 20, and
 * at 23 it's gone. Each cut gets the one of its hand. */
FAR void clock(u32 o){
    __attribute__((section(".far.data"))) static u8 when[8]={12,19,25,32,38,45,51,58};
    if(!trail&&o-TRAILS<TRAILS_END-TRAILS&&W(o,MOTION)&&W(W(o,MOTION),0x14)==TRAILS_LENGTH)trail=o;
    if(o!=trail||!named(cutter))return;
    u32 now=W(cutter,TIME)+back_by,k=0;
    if(now<0x2000)return;
    while(k<count&&now>=when[k]*4096u+0x24cc)k++;    /* 2.3 after each cut */
    if(k==count){if(!(sides>>(k-1)&1))W(o,TIME)=TRAILS_LENGTH;cutter=0;return;}    /* Or the left hand's would follow */
    W(o,TIME)=now+(sides>>k&1?20:13)*4096-when[k]*4096;
}

/* On the field and in battle a shield's model gets half the memory of a weapon's, so the second weapon's model
 * goes here instead, one place for each of the six. `made` starts at 0 whenever the game starts. */
enum {MODEL=0xaac,HEAP=0x46524d48};
extern u8 models[];
__attribute__((used,section(".resident.data"))) u32 made=0;
RESIDENT void model(u32 memory,u32 p){
    u32 n=H(p,0x568);
    if(n>3)n-=229;
    if(n<6&&weapon(H(p,SHIELD+ID))&&W(memory,0)){
        u32 at=(u32)models+MODEL*n;
        if(made>>n&1&&W(at,0)==HEAP)W(memory,0)=W(memory,8)=at;
        else FN(0x2032500,u32,u32,u32)(memory,at,MODEL),made|=1<<n;
    }
    FN(0x2032698,u32)(memory);
}

/* A boomerang does less to each next target. The game counts on for the second one, which starts over here. */
RESIDENT u32 order(u32 index,u32 hits,u32 a,u32 id){
    u32 who=W(a,16)>>20&1&&member(id)?actor(id):0,p=who?W(who,0x150):0;
    if(!p||!both(p))return index;
    u32 one=narrow(p,a);
    if(one&&later(p,index,hits,a))return 0;
    for(hits=one?divide(hits-times(p,1),times(p,0)):divide(hits,twice(p));hits&&index>=hits;)index-=hits;
    return index;
}

/* What a hit is worked out from: the Attack of who does it, or a Paladin's Defence for Blockenspiel */
enum {BLOCKENSPIEL=134,DEADLY=163};    /* A move, and what 100 points in Acquisitiveness give */
enum {COUNTER=0x27cc048};    /* Water's: this hit is a Martial Artist's counter. It's with the main hand, and already half as strong */
SOME static u32 bash(u32 a,u32 p){return (W(a,4)&4095)==BLOCKENSPIEL&&tank(p);}
OTHER u32 strength(u32 state,u32 a,u32 who){    /* Enemies have that skill too */
    u32 id=H(who,4);
    return H(state,member(id)&&bash(a,W(who,0x150))?10:8);
}

SOME void second(u32 ctx,u32 f,u32 a,u32 hits,u32 index){
    FN(far(damage),u32,u32,u32,u32)(ctx,f,a,hits);
    u32 n=W(f,0x54),id=H(f,0xd2);
    if(!n||!a||!member(id))return;
    u32 who=actor(id),target=actor(H(f,0xd0)),p=who?W(who,0x150):0;
    if(!p||!target||((u32)H(f,0xd0)-192<8&&W(target,0x144)&&H(W(target,0x144),10)&4096))return;    /* Metal monsters */
    if(bash(a,p)){W(f,0x54)=n*(shield(H(p,WEAPON+ID))?4:3)/2;return;}    /* The game made it half a hit */
    if(W(COUNTER,0)||!later(p,index,hits,a))return;
    u32 attack=H(p,0x70),own=attack-(W(W(p,WEAPON),8)&1023)+(W(W(p,SHIELD),8)&1023);
    if(own>attack)own=attack;    /* Never more than half of the main hand's, or all of it with Dually Deadly */
    n=divide(n*own,FN(far(bonus),u32,u32)(p,DEADLY)?attack+!attack:2*attack+!attack);
    W(f,0x54)=n?n:1;
}

/* Someone's stats are worked out again after every change of equipment or vocation. The bag holds 99 of a kind, so with
 * that many there the item stays on. It doesn't hit or add its Attack then. */
SOME void tidy(u32 p){
    u32 id=H(p,0x568);
    if(member(id))for(u32 place=0;place<2;place++){
        u32 item=H(p,(place?SHIELD:WEAPON)+ID),who;
        if(place?!weapon(item)||both(p):!shield(item)||tank(p))continue;
        who=actor(id);
        if(who&&W(who,0x150)==p&&!FN(0x202b7e8,u32)(FN(0x202ae28,void)())){    /* Not with others online */
            int has=FN(0x207cab4,u32,u32,u32)(bag(),item,!place);
            if(has>=0&&B(W(bag(),0xbf0+4*!place),has)>98)continue;
            FN(0x2083748,u32,u32)(p,place);
            FN(0x207c388,u32,u32,u32,u32)(bag(),item,1,place);
        }
    }
    FN(far(refresh),u32)(p);
}

/* While the list has both: 1 on the Shield tab, 2 on the Weapon tab, and where the screen keeps its data */
__attribute__((used,section(".screen.data"))) u32 mixed[2]={0};
/* The same number while someone chooses from that list. The screen's code is only there while it's open. */
enum {MODE=0x3db8,OPEN_WORD=0xebfaec99};
SOME static u32 choosing(void){return W(0x21555cc,0)==OPEN_WORD&&mixed[0]&&B(mixed[1],MODE)?mixed[0]:0;}
/* The information on the top screen: which place an item is compared with, by its kind, */
SOME u32 compared(u32 type){u32 list=choosing();return list&&type<2?2-list:type;}
/* and if they're wearing it. Another one of the same item can still go in the other hand. */
SOME u32 worn(u32 person,u32 id){
    const u16 *saved=(u16*)FN(0x2052e24,u32)(FN(0x200ff2c,u32,u32)(game(),person));
    u32 list=choosing();
    if(list)return saved[9-list]==(u16)id;
    for(u32 i=0;i<10;i++)if(saved[i]==(u16)id)return 1;
    return 0;
}

/* The first two tabs show what's in those places: the kind of weapon, or the shield. Each tab's picture is in
 * the video memory in grey and once more for the open tab, and the edge of an open tab is part of the tiles next
 * to it. Only the picture inside changes, ten pixels wide and twelve high. The game's own sword and shield are
 * read from there the first time and the others are `art`, two bits a pixel. */
extern const u32 art[][12];
#define TILE(n,row) W(0x6000000+32*(n),4*((row)&7))
enum {TOP=4,ROWS=12};
SCREEN static void icon(u32 tab,u32 kind){
    static const u16 parts[2][6][2]={    /* Left and right half: grey, open, grey next to an open tab */
        {{0xc0,0xcf},{0xc1,0xd0},{0x102,0x120},{0x103,0x121},{0xc0,0xcf},{0x105,0x123}},
        {{0xc2,0xd1},{0xc3,0xd2},{0x106,0x124},{0x107,0x125},{0x104,0x122},{0x109,0x127}}};
    __attribute__((section(".screen.data"))) static u32 own[2][ROWS]={{0}},last[2]={99,99},seen[2]={0};
    u32 *middle=&TILE(parts[tab][0][1],8);    /* In every picture this row is different from the game's own */
    if(last[tab]==kind&&seen[tab]==*middle)return;
    if(!own[1][ROWS-1])for(u32 i=0;i<4;i++)for(u32 n=0;n<ROWS;n++)for(u32 x=i&1?4:0;x<(i&1?10:4);x++){
        u32 c=TILE(parts[i>>1][i&1][(n+TOP)>>3],n+TOP)>>(4*(x+4&7))&15;
        if(c>5&&c<9)own[i>>1][n]|=(c-5)<<2*x;
    }
    const u32 *rows=!kind?own[0]:kind==SHIELD_ART?own[1]:art[kind-1];
    for(u32 i=0;i<6;i++)for(u32 n=0;n<ROWS;n++){
        u32 *to=&TILE(parts[tab][i][(n+TOP)>>3],n+TOP),row=*to;
        for(u32 x=i&1?4:0;x<(i&1?10:4);x++){
            u32 c=rows[n]>>2*x&3,at=4*(x+4&7);
            row=(row&~(15<<at))|(i>>1==1?c+10:c?c+5:1)<<at;
        }
        *to=row;
    }
    last[tab]=kind,seen[tab]=*middle;
}
SCREEN static u32 shown(void){return actor(W(FN(0x21a193c,u32)(W(FN(0x218b5b0,void)(),0x3708)),0x4fc));}
/* Each time the screen sends its changes to the video memory: someone else, or something else equipped */
SCREEN void tabs(void){
    u32 who=shown(),p=who?W(who,0x150):0;
    icon(0,look(p,0)),icon(1,look(p,1));
}

/* The same two pictures next to the names on the Attributes screen, each time it shows someone. The Equip screen's
 * code isn't there then, so nothing here may go through it, also not the jumps the linker adds to far calls. */
extern const u32 status_art[][12];
STATUS void names(void){
    HERE static const u8 parts[2][2][2]={{{0x33,0x42},{0x34,0x43}},{{0x57,0x62},{0x58,0x63}}};    /* Left and right half */
    HERE static const u8 light[4]={7,8,10,14};    /* The background and the three greys of the game's own sword */
    __attribute__((section(".status.data"))) static u32 own[2][2][ROWS]={{{0}}},have=0;
    FN(0x215ef14,void)();
    u32 who=FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),W(0x21707e8,0x1c)),p=who?W(who,0x150):0;
    for(u32 all=have;all<2;all++)for(u32 i=0;i<4;i++)for(u32 n=0;n<ROWS;n++){
        u32 place=i>>1,right=i&1,at=n+(place?0:TOP),inside=right?0xfffff:0xfffff000,kind=FN(far(look),u32,u32)(p,place),row=0;
        u32 *to=&W(0x6008000+32*parts[place][right][at>>3],4*(at&7));
        if(!all){own[place][right][n]=*to&inside;continue;}
        if(!kind||kind==SHIELD_ART)row=own[!!kind][right][n];
        else for(u32 x=0;x<5;x++)row|=light[status_art[kind-1][n]>>2*(x+5*right)&3]<<4*(x+3-3*right);
        *to=(*to&~inside)|row;
    }
    have=1;
}

/* The list of the Shield tab: all shields, then the weapons. On the Weapon tab it's the other way around.
 * Returns 0 to leave it to the game. */
SCREEN u32 grid(u32 s){
    mixed[0]=0;
    u32 who=shown(),p=who?W(who,0x150):0,items=bag(),tab=B(s,TAB);
    if(tab>SHIELDS||B(0x27c6d02,0))return 0;    /* Another tab, or Transmog */
    if(on())W(s,TO_DO)|=PICTURES,B(s,NEXT)=0;    /* More than one item can go back in the bag at once */
    u32 mix=tab?p&&on():tank(p),total=0;
    for(u32 write=0;write<2;write++){
        u32 n=0,from=(u32)B(s,PAGE)*16;
        if(write){
            u32 pages=total?(total+15)>>4:1;
            B(s,PAGES+tab)=pages;
            if(B(s,PAGE)>=pages)B(s,PAGE)=0,from=0;
            if(!mix)return 0;
            for(u32 i=0;i<16;i++)H(s,LIST+28*i)=0xffff,B(s,LIST+28*i+2)=0;
        }
        for(u32 more=0;more<=mix;more++){
            const u16 *ids=(u16*)FN(0x207c608,u32,u32)(items,tab^more);
            const s8 *counts=(s8*)FN(0x207c61c,u32,u32)(items,tab^more);
            for(u32 i=0,size=FN(0x207c630,u32,u32)(items,tab^more);i<size;i++){
                if(counts[i]<=0||(more&&tab&&!fits(p,kind(ids[i]))))continue;
                if(write&&n-from<16){
                    u32 to=s+LIST+28*(n-from);
                    H(to,0)=ids[i],B(to,2)=counts[i];
                }
                n++;
            }
        }
        total=n;
    }
    for(u32 i=0;i<16;i++)B(s,LIST+28*i+3)=H(s,LIST+28*i)==H(s,LIST+28*i+ID);
    mixed[1]=s;
    return mixed[0]=2-tab;
}
/* The game picks the place from the kind of item, so a weapon passes for a shield on that tab, and a shield for
 * a weapon on the other one. */
SCREEN void equip(u32 p,u32 item,u32 other,u32 s){
    u32 tab=B(s,TAB),type=W(item,8)&15,swap=tab<=SHIELDS&&type<=SHIELDS&&type!=tab;
    W(item,8)^=swap;
    FN(0x208359c,u32,u32,u32)(p,item,other);
    W(item,8)^=swap;
    if(swap){
        u32 *copy=&W(p,(tab?SHIELD:WEAPON)+8);
        *copy=(*copy&~15u)|type;
    }
}
