/* Reimagined: twelve abilities, one for each vocation. Nobody learns them for good and nothing is saved: a character has one
 * from a level of its vocation on, while that's one of their two, or with any vocation if Spells is on Permanent on the
 * Carry Over page of the Modifiers menu. See abilities.py for the rest.
 *   add()   puts them at the end of a character's list in battle
 *   row()   the game looks an ability up in the skill trees to see which weapon it needs, these need none
 *   gain()  the ones that come with a new level, for the level-up page's list of spells
 *   hit()   a hit's damage, before Water's passives
 *   after() the same hit when it has worked
 *   ripple() takes an enemy's raised stats away
 *   stance() and breath()  where a hit or a breath goes, for Cop Out and Backdraft
 *   trap()  Rubblerouser's, after an enemy's turn
 *   heal() and number()  HP Regen after a round, with Reheal's animation for who has it from there
 *   fallen() who Song of Salvation is for
 *   round() a new round or battle, and count() the end of a round, for the turns that are left
 *   tokens() what the SELECT page shows of these
 *   judge() and early()  allies on tactics
 *   page(), caption() and colour()  the Abilities page of Attributes */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_reimagined[],equipped[],counts[],turns[],trees[];     /* equipped() and counts(): vocation_rules162.c */
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
#define reimagined() FN(far(is_reimagined),void)()

/* The console divides */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}

typedef struct {u16 move;u8 vocation,level;} ability;
static const ability abilities[]={
#include "abilities.inc"
};
enum {COUNT=sizeof(abilities)/sizeof(*abilities),FIRST=956,NUMBERS=12,GAINED=128,SPELL=2};
enum {COP_OUT=956,REHEAL,DRAIN_MAGIC,RIPPLE,RUBBLEROUSER,MULTISLICE=962,FOURCE_BREAK,ABSORB_MAGIC=965,SALVATION,BACKDRAFT,
      RIGHT_AS_RAIN=188};

/* The block with what's left and what was used, 128 bytes, so another console can get it with one message. Byte 0 is the
 * number of this layout, 1 who used Song of Salvation (from 1 on). Every fighter has eight bytes from 16 on, the six
 * members first and then the eight enemies. */
enum {LAYOUT=1,SUNG=1,FIGHTERS=16};
enum {COPS_OUT,BACKDRAFTED,ABSORBS,FROM_REHEAL};    /* A member's. The first three are turns. */
enum {TRAPPED,BROKEN,STRENGTH,DRAINED};             /* An enemy's. The first two are turns. */
enum {ROUND=0x8e20};
static u32 place(u32 id){return id<4?id:id-233<2?id-229:id-192<8?id-186:14;}
static u8 *left(u32 id){return turns+FIGHTERS+8*place(id);}      /* 14 would be behind the block */
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}
static u32 number_of(u32 a){return W(a,4)&4095;}

/* The turns are also in the fighter's own conditions, two bits each in a part of +0x18 that the game never uses. So they're
 * gone when somebody falls, a new enemy starts without them, and the cards and the SELECT page change in time. */
enum {BITS=20,MEMBERS=3};
static u32 bits(u32 id,u32 kind){return BITS+2*(place(id)<6?kind:MEMBERS+kind);}
static u32 lasting(u32 id,u32 kind){
    u32 x=actor(id);
    return x?W(W(x,0x138),0x18)>>bits(id,kind)&3:0;
}
static void last(u32 id,u32 kind,u32 count){
    u32 *word=(u32*)(W(actor(id),0x138)+0x18),at=bits(id,kind);
    *word=(*word&~(3u<<at))|count<<at;
    left(id)[kind]=count;
}

/* For the SELECT page's list: a name, a stage, turns, a colour and a picture. The first 64 pictures are the page's own. */
typedef struct {const char *name[2][2];} label_t;
typedef struct {const label_t *label;u8 stage,turns,colour,picture;} token_t;
enum {GOOD=3,BAD,PICTURES=64};
USED token_t *tokens(u32 s,token_t *to){
    static const label_t labels[5]={
#include "ability_labels.inc"
    };
    for(u32 i=0;i<5;i++){
        u32 n=W(s,0x18)>>(BITS+2*i)&3;
        if(n)*to++=(token_t){labels+i,0,n,i<MEMBERS?GOOD:BAD,PICTURES+i+1};
    }
    return to;
}

enum {SPELLS=8,RULES=16};                           /* Spells on Equipped, and if the page counts in this difficulty */
static u32 has(u32 p,const ability *a){
    return H(p,0x16c+2*a->vocation)>=a->level&&(W(p,0x950)==a->vocation||B(p,0x193)==0xd0+a->vocation||
        (FN(far(equipped),void)()&(SPELLS|RULES))==RULES);
}

USED u32 add(u32 p,u16 *list,u32 count){
    if(p&&reimagined())
        for(u32 i=0;i<COUNT;i++)if(has(p,abilities+i))list[count++]=abilities[i].move;
    return count;
}

/* round() empties the block when the first round begins. At the menu before that the last battle's song is still in it. */
USED const u32 *row(u32 move){
    static const u32 any[2]={0,31};
    return move-FIRST<NUMBERS&&!(move==SALVATION&&turns[SUNG]&&W(W(W(0x2184224,0),0x29c),ROUND))?any:0;
}

USED u32 gain(u32 count,u32 actor,u8 *list,u32 before){
    u32 p=FN(0x2053c7c,u32)(actor);
    if(p&&reimagined())
        for(u32 i=0;i<COUNT&&count<20;i++)
            if(W(p,0x950)==abilities[i].vocation&&abilities[i].level>before&&has(p,abilities+i))list[count++]=GAINED+i;
    return count;
}

static void say(u32 ctx,u32 x,u32 text){
    FN(0x215cd44,u32,u32,u32,u32,u32,u32,u32)(W(ctx,0x10),FN(0x21e8ca0,u32,u32)(ctx,text),x,0,0,0,0);
}

/* The damage, or the MP, and if it works at all, right before the game uses them */
USED void hit(u32 ctx,u32 f,u32 a){
    static const u8 share[4]={100,80,70,50};
    u32 n=W(f,0x54),at=W(ctx,0x18),to=H(f,0xd0),move=number_of(a);
    if(place(to)==14)return;
    if(move==MULTISLICE&&(int)n>0){                     /* The first enemy the hardest */
        n=n*share[at<3?at:3]/100;
        W(f,0x54)=n?n:1;
    }
    if(move==DRAIN_MAGIC&&(int)n>0&&W(f,0x48)){         /* 12 MP at most, and three times from each */
        u8 *times=left(to)+DRAINED;
        u32 x=actor(to);
        if(*times>2)n=0;
        else if(x&&H(W(x,0x138),2))++*times;
        W(f,0x54)=n<12?n:12;
    }
    if(move==SALVATION){                                /* Once: somebody else's in the same round does nothing */
        u32 who=1+place(H(f,0xd2));
        if(!turns[SUNG])turns[SUNG]=who;
        if(turns[SUNG]!=who)W(f,0x48)=0;
    }
    if(W(f,0x48)){
        if(move==COP_OUT)last(to,COPS_OUT,1);
        if(move==BACKDRAFT)last(to,BACKDRAFTED,3);
        if(move==ABSORB_MAGIC)last(to,ABSORBS,3);
        if(move==RUBBLEROUSER){
            u32 thief=actor(H(f,0xd2)),p=thief?FN(0x2053c7c,u32)(thief):0;
            last(to,TRAPPED,3);
            left(to)[STRENGTH]=5+(p?H(p,0x16c+2*5):0);
        }
    }
    if(to<192||to>199){
        if((move==REHEAL||move==RIGHT_AS_RAIN)&&W(f,0x48))left(to)[FROM_REHEAL]=move==REHEAL;
        /* Half of what an enemy's spell costs, 12 at most */
        if((W(a,0x18)>>12&15)==SPELL&&(W(a,8)>>8&3)==1&&place(H(f,0xd2))-6<8&&lasting(to,ABSORBS)){
            u32 x=actor(to),s=W(x,0x138),mp=(W(a,8)&255)/2,most=H(s,6)-H(s,2);
            if(mp>12)mp=12;
            if(mp>most)mp=most;
            H(s,2)+=mp;
            if(mp)say(ctx,x,579);
        }
    }
}

/* The elements' resistances are the first seven, in percent */
static void normal(u32 x){
    for(u32 i=0;i<7;i++)B(W(x,0x138),0x3e +i)=B(W(x,0x148),0x6c+i);
}
#ifdef BUILD163
static void lower(u32 x){
    normal(x);
    for(u32 i=0;i<7;i++){
        u8 *part=&B(W(x,0x138),0x3e +i);
        if(*part&&*part<150)*part=*part>130?150:*part+20;
    }
}
/* On the console of a friend who has just joined: the game brings the enemies' conditions along, but not these numbers.
 * Gives back 0 as long as no enemy is there yet. */
USED u32 joined(void){
    u32 seen=0;
    for(u32 id=192;id<200;id++){
        u32 x=actor(id);
        if(!x||!W(x,0x138))continue;
        seen=1;
        if(lasting(id,BROKEN))lower(x);
    }
    return seen;
}
#endif
USED void after(u32 to,u32 a,u32 ctx){
    u32 x=actor(to),s=x?W(x,0x138):0;
    u8 *results=&B(W(ctx,0x10),0x8e02);
    if(number_of(a)!=FOURCE_BREAK||place(to)-6>7||!s||!H(s,0))return;
#ifdef BUILD163
    lower(x);
#else
    normal(x);
    for(u32 i=0;i<7;i++){
        u8 *part=&B(s,0x3e +i);
        if(*part&&*part<150)*part=*part>130?150:*part+20;
    }
#endif
    last(to,BROKEN,3);
    ++*results;             /* The game counts the hit's own only after this, and the sentence would take its place */
    say(ctx,x,524);
    --*results;
}

/* 5 is the game's own stance that sends a hit to somebody on the other side. All hits of one action go to the same enemy, so
 * that one is kept, for the first four members on the game's stack and for the others in battle142.c's block, where 0 is
 * nobody yet. The game takes 0 for the leader. trap() empties it after every turn. */
#define SENT 0x27d4d50
USED u32 stance(u32 to,u32 now,u32 battle,u16 *sent){
    if(place(to)<6&&lasting(to,COPS_OUT)&&FN(0x207430c,u32,u32)(battle,5)<3)now=5;
    if(now==5&&to-192>7&&*sent<192)*sent=0xffff;
    return now;
}
USED u32 breath(u32 to){
    if(place(to)>5||!lasting(to,BACKDRAFTED))return 0;
    last(to,BACKDRAFTED,0);
    return 1;
}

/* Only what's raised, lowered stats stay */
USED void ripple(u32 ctx,u32 to){
    static const u32 reset[10]={0x2087848,0x208793c,0x2087a30,0x2087b24,0x2087c18,0x2087d0c,0x2087e00,0x2087f0c,0x20880f4,0x2088000};
    static const u16 text[10]={75,62,80,0,439,0,174,431,0,0};
    u32 x=actor(to),s=x?W(x,0x138):0,told=0,other=0;
    if(!s)return;
    for(u32 i=0;i<10;i++)
        if((int)(W(s,0x58)<<(29-3*i))>>29>0){
            FN(reset[i],u32)(s);
            if(text[i]){say(ctx,x,text[i]);told=1;}
            else other=1;
        }
    FN(0x2155e44,u32,u32)(W(ctx,0x10),to);              /* The numbers that come from them */
    if(!told)say(ctx,x,other?241:621);
}

/* Song of Salvation only goes through who's fallen. If nobody is, one is enough for the sentence that nothing happens. */
USED u32 fallen(u16 *list,u32 n,u32 a){
    u32 k=0;
    if(number_of(a)!=SALVATION)return n;
    for(u32 i=0;i<n;i++)if(FN(0x2010098,u32)(actor(list[i])))list[k++]=list[i];
    return k?k:n!=0;
}

static u8 other;                                        /* How far the numbers above are from the game's */
USED void number(u16 *move){*move+=other;}
/* Everyone who gets HP after a round is in four lists: who, a place, how much and eight more bytes. The ones with Reheal go to
 * the front, and the game shows them first. */
USED void heal(u32 battle,u16 *who,u32 n,u32 kind,u16 *a,u16 *b,u32 (*c)[2]){
    u32 k=0;
    for(u32 i=0;i<n;i++){
        u32 x=actor(who[i]);
        if(kind||!x||!((int)W(W(x,0x138),0x14)<0)||!left(who[i])[FROM_REHEAL])continue;
#define SWAP(l,t) {t v=l[i];l[i]=l[k];l[k]=v;}
        SWAP(who,u16) SWAP(a,u16) SWAP(b,u16)
        for(u32 j=0;j<2;j++){u32 v=c[i][j];c[i][j]=c[k][j];c[k][j]=v;}
        k++;
    }
#define SHOW(from,count) FN(0x215c758,u32,u16*,u32,u32,u16*,u16*,u32(*)[2])(battle,who+from,count,kind,a+from,b+from,c+from)
    other=968-930;
    if(k)SHOW(0,k);
    other=0;
    if(k<n)SHOW(k,n-k);
}

/* What an action looks like, in overlay 25. Its number is the first thing in what the battle hands over for showing it. */
static u32 shown(void){return H(FN(0x2160f20,u32)(FN(0x2160130,void)()),0);}
/* A member's movement and the signs around them for casting: the game only loads those for its spells, and for two more */
USED u32 casts(u32 move){return move==REHEAL||move==DRAIN_MAGIC;}
/* How long a sentence stays when another one waits. The game's own ones only have 100 ms, too short for one after the other. */
USED u32 reading(u32 ms){return shown()==RIPPLE?1200:ms;}
/* Everyone who gets up from Song of Salvation does it like from Zing: the light, white after half a second, and half a second
 * for each way. The game's own way for more than one, Kerplunk's, is over in a quarter of a second. */
static u8 white;
USED void bright(u32 screen,u32 level,u32 frames){
    if(shown()==SALVATION){
        if(level){white=15;return;}                     /* Every second picture */
        frames=30;
    }
    FN(0x203b120,u32,u32,u32)(screen,level,frames);
}
USED u32 frame(void){
    u32 screen=FN(0x218b5b0,void)();
    if(white&&!--white)FN(0x203b120,u32,u32,u32)(screen,16,30);
    return screen;
}

/* What it says when HP Regen ends. Its own sentence is about Right as Rain. */
USED u32 over(u32 x){return left(H(x,4))[FROM_REHEAL]?521:588;}

/* The way the game lets poison hurt after a round. Whoever can't act this time doesn't set the trap off. The game has already
 * looked whether anybody is left at this point, so that comes again for one that falls. */
USED void trap(u32 battle,u32 id){
    u32 x=place(id)-6<8?actor(id):0,s=x?W(x,0x138):0,how[2]={0,0};
    u16 who=id,much,hp;
    W(SENT,0)=H(SENT,4)=0;
    if(!s||!lasting(id,TRAPPED)||!H(s,0)||W(s,0x14)&(1|3<<3|1<<19)||FN(0x2153c0c,u32)(x))return;
    much=left(id)[STRENGTH];
    much=(much-much/8+FN(0x207430c,u32,u32)(battle,much/4+1))*B(s,0x3e +4)/100;
    if(!much)return;
    hp=FN(0x215a004,u32,u32,u32,u32,u32*,u32,u32,u32)(battle,id,id,much,how,0,0,1);
    other=970-934;
    FN(0x215c758,u32,u16*,u32,u32,u16*,u16*,u32*)(battle,&who,1,2,&hp,&much,how);
    other=0;
    if(!hp)FN(0x2157d3c,u32,u32,u32)(battle,0,1);
}

/* The game's number for a round starts at 0 with every battle */
USED void round(u32 battle){
    if(W(battle,ROUND))return;
    for(u32 i=0;i<128;i++)turns[i]=0;
    turns[0]=LAYOUT;
}
/* The end of one, right before the game does this with its own */
USED void count(void){
    for(u32 i=0;i<14;i++){
        u32 id=i<4?i:i<6?i+229:i+186,x=actor(id),kinds=i<6?MEMBERS:2;
        if(!x)continue;
        for(u32 k=0;k<kinds;k++){
            u32 now=lasting(id,k);
            last(id,k,now?now-1:0);
            if(now==1&&i>5&&k==BROKEN)normal(x);
        }
        if(i>5&&!H(W(x,0x138),0))left(id)[DRAINED]=0;
    }
}

/* Allies on tactics: what the new ones are worth to them. The game does that for every move of a member, with a routine for
 * each kind of move, but has none for these. An attack is worth the share of an enemy's HP that it takes, in percent. */
enum {TACTIC=6,HITS=0xc,ON=0x10,WEIGHT=0x54,ENEMIES=0x7c,ENEMY_COUNT=0x9c,PLAIN=0xe4,SLOT=0x648,COST=0x650};
enum {BEST=0x3a8,NO_DAMAGE=0x3d8,DAMAGE=0x408,REVIVE=0x498};        /* Its lists of the four best moves */
enum {NO_MERCY,WISELY,MIX,HEALING,NO_MP};
enum {AILMENTS=1,WARDS=3};                                          /* Whether a kind is an option this time, and how much so */
static void worth(u32 c,u32 list,u32 value,u32 group,u32 to){
    struct {u16 move;u8 place,item;u32 score;u16 mp;u8 group,to;} one;
    u32 slot=W(c,SLOT),mp=W(c,COST);
    one.move=H(slot,0);one.place=B(slot,2);one.item=B(slot,3);one.mp=mp;one.group=group;one.to=to;
    /* In hundredths. An MP is a tenth as for the others, or a hundredth where only damage counts. */
    one.score=FN(0x200c7d4,u32,u32)(FN(0x200c670,u32)(value-(list==DAMAGE?mp:10*mp)),0x3c23d70a);
    FN(0x21f6830,u32,void*)(c+list,&one);
}
static void option(u32 c,u32 kind,u32 value,u32 group,u32 to){
    if(!value||!B(c,ON+kind))return;
    value=value*B(c,WEIGHT+kind);
    worth(c,BEST,value,group,to);
    worth(c,NO_DAMAGE,value,group,to);
}
/* Does an enemy have a move like that? */
static u32 knows(u32 x,u32 spell){
    for(u32 i=0;i<6;i++){
        u32 move=H(W(x,0x148),0x18+2*i),a=move?FN(0x2079e3c,u32,u32)(FN(0x20797ec,void)(),move):0;
        if(a&&(spell?(W(a,0x18)>>12&15)==SPELL&&(W(a,8)>>8&3)==1:W(a,0x10)&4))return 1;
    }
    return 0;
}
/* The elements that the party can use at the moment, for the weapons, the Fources, the spells and everything else they know.
 * The first bit is the first of the resistances. */
static u32 elements(void){
    u32 all=0,party=FN(0x200f398,void)(),menus=FN(0x2160f08,u32)(FN(0x2160130,void)());
    for(u32 i=0;i<6;i++){
        u32 id=i<4?i:i+229,x=FN(0x200ff2c,u32,u32)(party,id),s=x?W(x,0x138):0,list;
        if(!s||!H(s,0))continue;
        if(W(s,0x18)&0x80)return 127;
        all|=1<<FN(0x2085758,u32)(W(x,0x150));
        list=FN(0x21f69b4,u32,u32)(menus,id);
        if(!B(0x2200154,id))FN(0x217c32c,u32)(list);                /* Which of them can be used, if nobody has looked yet */
        for(u32 k=0;k<147;k++){
            u32 a=W(list,0x1a4+4*k),e=a?W(a,8)>>22&31:0;
            if(e&&e<8&&(W(a,0x18)>>5&127)==1&&FN(0x217c4e8,u32,u32)(list,k))all|=1<<e;
        }
    }
    return all>>1;
}
/* Is it still there after one and a half rounds, if everybody took as much as the game reckons with for a plain hit? That
 * number is a bit different for each member who asks, and there are no spells in it. */
static u32 stays(u32 c,u32 i,u32 s){
    u32 n=0;
    for(u32 k=0;k<6;k++){
        u32 x=actor(k<4?k:k+229);
        if(x&&H(W(x,0x138),0))n++;
    }
    return 2*H(s,0)>=3*n*FN(0x200c5fc,u32)(W(c,PLAIN+4*i));
}
USED u32 judge(u32 c){
    u32 move=H(W(c,SLOT),0),own=H(c,4),me=W(W(c,8),0x138),n=W(c,ENEMY_COUNT),tactic=B(c,TACTIC),best=0,at=0,group=0,found=0;
    if(move-FIRST>=NUMBERS||move==961||move==962||move==964)return 0;   /* The game's routines know what these three do */
    if(tactic>NO_MP||(tactic==NO_MERCY&&move!=RUBBLEROUSER&&move!=FOURCE_BREAK))return 1;      /* Only damage without mercy */
    if(move==FOURCE_BREAK){                 /* Show No Mercy and Fight Wisely: once in a while, and then before anything else */
        if(tactic>WISELY||FN(0x207430c,u32,u32)(W(c,0),3))return 1;
        found=elements();
    }
    for(u32 i=0;i<n;i++){                                           /* The enemy that's best for it */
        u32 x=W(c,ENEMIES+4*i),s=W(x,0x138),id=H(x,4),value=0,hp=H(s,0)*100/(H(s,4)+1);
        if((move==ABSORB_MAGIC||move==BACKDRAFT)&&knows(x,move==ABSORB_MAGIC))found=1;
        if(hp>=25){                                                 /* Nothing lasting on one that's nearly beaten */
            if(move==DRAIN_MAGIC&&H(me,2)*2<H(me,6)&&H(s,2)&&B(s,0x3e +11)&&left(id)[DRAINED]<3)value=65-H(me,2)*100/H(me,6);
            if(move==RIPPLE)for(u32 k=0;k<10;k++){
                int up=(int)(W(s,0x58)<<(29-3*k))>>29;
                if(up>0)value+=12*up;
            }
        }
        if(move==RUBBLEROUSER&&!lasting(id,TRAPPED)&&stays(c,i,s)){
            value=hp*B(s,0x3e +4)/600;
            /* As damage: two of the three turns, in hundredths of a percent of its HP */
            if(tactic==NO_MERCY)value=200*(5+H(FN(0x2053c7c,u32)(W(c,8)),0x16c+2*5))*B(s,0x3e +4)/(H(s,4)+1);
        }
        if(move==FOURCE_BREAK&&!lasting(id,BROKEN)&&stays(c,i,s))   /* One with something left to lower */
            for(u32 k=0;k<7;k++)if(found>>k&1&&B(s,0x3e +k)&&B(s,0x3e +k)<150)value=1+H(s,0);
        if(value>best){best=value;at=id;group=B(x,0x17c);}
    }
    if(best&&(tactic==NO_MERCY||move==FOURCE_BREAK)){
        if(move==FOURCE_BREAK)best=30000;
        worth(c,tactic==NO_MERCY?DAMAGE:BEST,best,group,at);
        if(tactic!=NO_MERCY)worth(c,NO_DAMAGE,best,group,at);
        return 1;
    }
    if(best){option(c,AILMENTS,best,group,at);return 1;}
    for(u32 i=0;i<6;i++){                                           /* The ally that needs it most */
        u32 id=i<4?i:i+229,x=actor(id),s=x?W(x,0x138):0,value=0,hp;
        if(!s)continue;
        if(!H(s,0)){if(move==SALVATION&&!turns[SUNG])best+=50;at=own;continue;}
        hp=H(s,0)*100/(H(s,4)+1);
        if(move==REHEAL&&hp<70&&(int)W(s,0x14)>=0)value=20+(70-hp)/5;
        if(move==BACKDRAFT&&found&&!lasting(id,BACKDRAFTED)&&!(W(s,0x14)&0x4000000))value=15+(100-hp)/10;
        if(move==ABSORB_MAGIC&&found&&id==own&&!lasting(id,ABSORBS)&&H(s,2)*5<H(s,6)*4)value=15;
        if(value>best){best=value;at=id;}
    }
    if(move==SALVATION){if(best)worth(c,REVIVE,100*best,0,own);}
    else option(c,WARDS,best,0,at);
    return 1;
}

/* Cop Out has to be chosen before anybody acts. The game does that for some of its own moves, 1 is when it chose nothing. */
USED void early(u32 battle,u32 id,u16 *move){
    u32 x=actor(id),s=x?W(x,0x138):0,p=x?FN(0x2053c7c,u32)(x):0,tactic=p?B(p,0x94c):NO_MP,turn;
    if(*move!=1||!s||!has(p,abilities)||!reimagined()||tactic==NO_MERCY||tactic>=NO_MP||H(s,2)<3||H(s,0)*2>=H(s,4)
        ||FN(0x2155f9c,u32,u32,u32)(battle,id,0)||FN(0x207430c,u32,u32)(battle,2))return;
    turn=FN(0x2053dd0,u32)(x);
    *move=H(turn,0)=COP_OUT;
    B(turn,3)=0;
    B(turn,2)=id;
}

/* The Abilities page of Attributes. Its list has 26 trees with room for seven skills each and what they cost, for the order.
 * Behind the skills of a vocation comes its ability, with the move's number, which no skill has. */
enum {TREES=26,ROWS=7,TREE=0x16,COSTS=0xe,HAVE=0x15};
enum {SOME=0x23d,HIGHEST,PAGES};
#define LIST 0x2170b90
USED void page(void){
    if(reimagined())for(u32 i=0;i<COUNT;i++){
        u32 tree=B(trees,4+5*abilities[i].vocation),to=LIST+TREE*(tree-1),n=B(to,HAVE);
        if(tree-1>=TREES||n>=ROWS)continue;
        H(to,2*n)=abilities[i].move;
        B(to,COSTS+n)=255;
        B(to,HAVE)=n+1;
        if(n)continue;                                              /* A tree that wasn't there, two of them are a page */
        if(++B(LIST,SOME)&1)B(LIST,PAGES)++;
        if(B(LIST,HIGHEST)<tree)B(LIST,HIGHEST)=tree;
    }
}
/* The game has no text for these here. A row takes this instead of its text's number, if it's there. */
USED void caption(u32 row,u32 id){
    static const char *const names[NUMBERS][2]={
#include "ability_names.inc"
    };
    if(row&&FN(0x21f6f10,u32)(row)==8)
        W(row,0x20)=id-FIRST<NUMBERS?(u32)names[id-FIRST][FN(0x200fb10,u32)(FN(0x200f398,void)())==2]:0;
}
/* In the place of the one in vocation_rules162.c: what can't be used is grey, and a tree's name, line 7, if all of it is */
USED u32 colour(u32 tree,u32 line,u32 usual){
    u32 p=FN(0x2053c7c,u32)(FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),W(0x21707e8,0x1c)));
    u32 i=line<ROWS?line:0,end=line<ROWS?line+1:B(tree,HAVE);
    for(;i<end;i++){
        u32 id=H(tree,2*i),k=0;
        while(k<COUNT&&abilities[k].move!=id)k++;
        if(k<COUNT?has(p,abilities+k):FN(far(counts),u32,u32)(p,id))return usual;
    }
    return 3;
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)add,(u32)row,(u32)gain,(u32)hit,(u32)ripple,(u32)heal,(u32)number,(u32)round,(u32)fallen,(u32)over,(u32)casts,(u32)reading,(u32)bright,(u32)frame,
    (u32)after,(u32)stance,(u32)breath,(u32)trap,(u32)count,(u32)tokens,(u32)judge,(u32)early,(u32)page,(u32)caption,(u32)colour,
#ifdef BUILD163
    (u32)joined,
#endif
    (u32)abilities};
