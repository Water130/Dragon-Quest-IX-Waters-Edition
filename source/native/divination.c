/* Divination in battle, Reimagined only: what the enemy that a Priest looked at does in the next round is settled when this
 * round is over, and then it does exactly that.
 *   known()   the battle list of somebody with Divination gets the one for battles
 *   ended()   after a round: picks the moves and targets with the game's own choice, once for every turn
 *   begins()  the start of a round: what these moves use up (once in a round, what the bosses remember) counts already
 *   turns()   how many more turns an enemy gets
 *   level()   at an enemy's turn: does it still have to pick?
 *   pick()    before the game's own choice: hands out the move for this turn
 *   sentence() what the window says about it
 *   joins()   somebody joins: nothing is kept any more on any console, theirs doesn't have it
 * All of this happens while the round is worked out, which every console does for itself with the battle's own dice, so they
 * all see the same. An enemy that nobody looked at picks at its turn as always, and no dice are rolled for it. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
#define SECOND __attribute__((noinline,section(".second")))     /* In the other part of the memory */
extern u8 is_reimagined[];
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
enum {ROUND=0x8e20,OVER=0x8e14,MARKS=0x81bf,GROUPS=3,GROUP=0x18,ROWS=0x8e18};
enum {SWITCH=34,PLAIN=2,LATE=128,DONE=64,PICKS=32,TURNS=4,MEMORY=64};
enum {TENSION=1<<23,SUPER=1<<24,BOUNCE=1<<9,BURN=1<<28};    /* What's on a fighter, in +0x14. +0x24 is the stage of the tension */
enum {FIELD=208,DIVINATION=971,STEPS=0x821c,STEP=0x28,COUNT=0x8e24};    /* A round's steps: what was done, who did it and to whom */
enum {PICK=10,SENTENCE=1023,PARTY=285,JUST_TEXT=936};   /* A sentence's number here: the move's own one, and above it the
                         * pick + 1. 285 and 287 say who's hit. 936 is the game's step for an effect that ends */
enum {BRAIN=0x26f3c00};                 /* boss_brain156.c's list: 2 is next(), 6 is what the bosses remember */

static struct {
    u8 looked;                          /* One bit for each enemy that somebody looked at in this round */
    u8 count;                           /* How many picks there are */
    u16 round;                          /* The round they are for, 0 if nobody was looked at */
    u8 more[8];                         /* Turns after the first, by enemy, 255 for those that pick as always */
    /* A move of the kind 34 goes on to another list. In `turn`, LATE: picked at the turn itself, not when the round begins,
     * DONE: already handed out. `mark`: its bit, if it's a move that comes only once in a round */
    struct {u8 who,turn;u16 move,record;u8 targets,mark,to[8];} picks[PICKS];
    u32 memory[MEMORY/4];
} s __attribute__((aligned(4)));

static __attribute__((noinline)) void copy(u32 to,u32 from){for(u32 i=0;i<MEMORY;i+=4)W(to,i)=W(from,i);}
static u32 game(void){return FN(0x200f398,void)();}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(game(),id);}
static u32 action(u32 move){return FN(0x2079e3c,u32,u32)(FN(0x20797ec,u32)(game()),move);}
static u32 kind(u32 a){return W(a,24)>>5&127;}
/* If a move goes on to another list */
static __attribute__((noinline)) u32 goes_on(u32 move){
    u32 a=action(move);
    return a&&kind(a)==SWITCH?a:0;
}
static __attribute__((noinline)) u8 *marks(u32 battle,u32 x){return &B(battle,MARKS+GROUP*B(x,0x17c));}
static u32 record(u32 x){return H(W(x,0x148),0)&1023;}
static u32 row(u32 battle,u32 n){return FN(0x2070fe0,u32,u32)(W(battle,ROWS)+0x684,n);}
static u32 ai(u32 battle,u32 id){return FN(0x2159d94,u32,u32)(battle,id);}
static void empty(u16 *list){for(u32 i=0;i<8;i++)list[i]=0xffff;}
/* Which of its turns in this round `step` is */
static u32 turn_of(u32 battle,u32 id,u32 step){
    u32 turn=0;
    for(u32 p=W(battle,0x8e70);p<W(step,16);p+=0x34)turn+=H(p,0x20)==id;
    return turn;
}
/* The moves that count as used, from this pick on. The game starts anew with them when it goes on to another list. */
static u32 used_up(u32 id,u32 i){
    u32 bits=0;
    for(;i<s.count;i++)if(s.picks[i].who==id){
        if(goes_on(s.picks[i].move))break;
        bits|=s.picks[i].mark;
    }
    return bits;
}
/* It had to pick anew and went on to another list: what still waits there counts as used too, so it doesn't come twice. */
static void waiting(u32 battle,u32 id,u32 x){
    u32 r=W(x,0x148);
    for(u32 i=0;i<s.count;i++)if(s.picks[i].who==id&&!(s.picks[i].turn&DONE)&&s.picks[i].mark&&s.picks[i].record!=record(x))
        for(u32 k=0;k<6;k++)if(H(r,0x18+2*k)==s.picks[i].move)*marks(battle,x)|=W(r,0x10)>>20&1<<k;
}
static u32 planned(u32 battle){return s.round&&s.round==H(battle,ROUND);}

USED u32 known(u16 *list,u32 n){
    while(n--)if(list[n]==FIELD&&FN(far(is_reimagined),void)())list[n]=DIVINATION;
    return 0;
}
USED void joins(void){s.looked=s.count=s.round=0;}
/* Everyone who was looked at in the round that's just been worked out */
static u32 seen(u32 battle){
    u32 bits=s.looked;
    for(u32 i=0;i<W(battle,COUNT);i++){
        u32 step=battle+STEPS+STEP*i,to=W(step,0x14);
        if(H(step,0)==DIVINATION&&to&&H(to,14)-192<8u)bits|=1<<(H(to,14)&7);
    }
    return bits;
}

static __typeof__(*s.picks) *add(u32 x,u32 id,u32 turn,u32 move){
    __typeof__(*s.picks) *p=s.picks+s.count++;
    p->who=id;p->turn=turn;p->mark=0;p->move=move;p->record=record(x);
    return p;
}
static __attribute__((noinline)) __typeof__(*s.picks) *last(u32 id,u32 turn){
    for(u32 i=s.count;i--;)if(s.picks[i].who==id&&s.picks[i].turn==turn)return s.picks+i;
    return 0;
}
/* What the game picks at the turn goes behind the targets that it picked for it when the round began, so those come first. */
static void targets(__typeof__(*s.picks) *p,u32 n,const u16 *list){
    __typeof__(*s.picks) *old=p->turn&LATE?last(p->who,p->turn&~LATE):0;
    u32 from=old?old->targets:0;
    p->targets=n;
    for(u32 i=0;i<8;i++)p->to[i]=i<from?old->to[i]:list[i-from];
}
/* What a move changes about the enemy itself, so its next turn is picked like in any other round: without this a boss still had
 * the tension that its first attack uses up, and went for its strongest moves twice. */
SECOND static void acted(u32 id,u32 x,__typeof__(*s.picks) *p){
    u32 a=action(p->move),state=W(x,0x138),mp=H(state,2),cost,now;
    if(!a)return;
    cost=FN(0x23d4c38,u32,u32)(id,a)&255;
    H(state,2)=cost<mp?mp-cost:0;
    if(W(a,16)&0x2000)W(state,0x14)&=~(TENSION|SUPER),B(state,0x24)=0;
    if((W(a,8)>>8&3)==1||(p->targets&&p->to[0]!=id))return;
    switch(kind(a)){
        case 2: now=H(state,0)+500;H(state,0)=now<H(state,4)?now:H(state,4);break;     /* Meditation's 500, the others are close enough */
        case 15: W(state,0x14)|=TENSION;B(state,0x24)+=B(state,0x24)<3;break;
        case 31: W(state,0x14)|=BOUNCE;break;
        case 47: W(state,0x14)|=BURN;
    }
}
/* One enemy: all of its turns, or nothing at all. The same as the game does: with AI 0 and 1 it picks for all of them when the
 * round begins, with AI 2 at the turn itself. Another list can have another AI. An enemy that goes from 2 to a lower one in
 * the middle of a round hasn't picked for the turns behind it, and the game lets it attack there. */
static void plan(u32 battle,u32 id,u32 x){
    u32 from=s.count,before=W(x,0x148),more=FN(0x215f57c,u32,u32)(battle,id),state=W(x,0x138);
    u32 life=W(state,0),on=W(state,0x14);
    u16 first=H(state,0x36);
    u8 tension=B(state,0x24);
    for(u32 n=0;n<=2*more+1;n++){
        u32 late=n>more,turn=late?n-more-1:n,a;
        u16 list[8];
        if((ai(battle,id)==2)!=late){
            if(!late||last(id,turn))continue;
            if(s.count==PICKS)goto full;
            empty(list);
            __typeof__(*s.picks) *p=add(x,id,turn|LATE,PLAIN);
            targets(p,FN(0x2154a04,u32,u32,u32,u16*)(battle,id,PLAIN,list),list);
            continue;
        }
        do{
            u32 ctx=0,count=0;
            if(s.count==PICKS||turn==TURNS){full:s.count=from;goto done;}
            empty(list);
            __typeof__(*s.picks) *p=add(x,id,late?turn|LATE:turn,0);
            u32 was=*marks(battle,x);
            p->move=FN(0x208a92c,u32*,u32,u32,u32*,u16*)(&ctx,battle,id,&count,list);
            p->mark=*marks(battle,x)&~was;
            targets(p,count,list);
            a=goes_on(p->move);
            if(!a){
                if(late)acted(id,x,p);
                break;
            }
            /* The same as the game does then. It gets its old list back below, the change comes at its turn. */
            u32 to=row(battle,H(a,0x30));
            if(to)FN(0x204888c,u32,u32)(x,to);
        }while(1);
    }
    s.more[id&7]=more;
done:
    W(x,0x148)=before;
    H(state,0x36)=first;
    W(state,0)=life;
    W(state,0x14)=on;
    B(state,0x24)=tension;
}
/* Against one of the party, and it's known who: moves with several hits roll that when they hit */
SECOND static u32 single(__typeof__(*s.picks) *p,u32 a){
    u32 reach=W(a,20)>>28;
    return p->targets&&(W(a,8)>>8&3)==1&&(reach==2||reach==5)&&!(0xdb8>>(W(a,28)>>14&31)&1);
}
/* A sentence for every turn, as the last steps of the round. The names in it are the step's: who does it, and the targets. */
SECOND static void tell(u32 battle){
    for(u32 i=0;i<s.count&&i<PICKS-1;i++){
        __typeof__(*s.picks) *p=s.picks+i;
        u32 a=action(p->move),n=W(battle,COUNT),many=0,who;
        u16 to[8],text;
        u8 texts[8];
        if(!a||goes_on(p->move)||(!(p->turn&LATE)&&last(p->who,p->turn|LATE)))continue;
        text=(i+1)<<PICK|(W(a,32)>>10&SENTENCE);
        /* A friend of its own is named as well, in "eggs X on" */
        if(single(p,a)||(text&SENTENCE&~2)==PARTY||(p->targets==1&&(W(a,8)>>8&3)==2))for(;many<p->targets&&many<8;many++)to[many]=p->to[many],texts[many]=!many;
        if(!many)to[0]=p->who,texts[0]=many=1;
        FN(0x215cac8,u32,u16*,u32,u32,u16*,u8*)(battle,to,many,JUST_TEXT,&text,texts);
        if(W(battle,COUNT)==n)return;           /* The list is full */
        who=W(battle+STEPS+STEP*n,16);
        H(who,0x20)=p->who;
        H(who,0x22)=H(W(actor(p->who),0x138),0);
        H(who,0x24)=H(W(actor(p->who),0x138),2);
    }
}
typedef struct {const char *first,*then,*on[3],*target,*colon;const u8 *pages;} words_t;
static const words_t words[2]={             /* This build's language and French */
#include "divination.inc"
};
SECOND static char *put(char *to,const char *from,u32 n){
    while(n--&&*from)*to++=*from++;
    *to=0;
    return to;
}
/* The game's own sentence for the move, with when it happens and who it's for. `to` has 512 bytes on the game's stack. */
USED SECOND const char *sentence(u32 texts,u32 number,u32 names,char *to){
    u32 i=number>>PICK,a,at,all,n=0;
    const char *own=(const char*)FN(0x216fcfc,u32,u32)(texts,number&=SENTENCE);
    if(!i||!own)return own;
    __typeof__(*s.picks) *p=s.picks+i-1;
    a=action(p->move);
    if(i>s.count||!a)return 0;
    FN(0x20e4e48,u32,u32)(W(names,8),a);    /* What <ACTION> is, it has the step's at this point */
    const words_t *w=words+(FN(0x200fb10,u32)(game())==2);
    const char *stop=".";
    char *end=to;
    for(at=0;own[n];n++)at|=own[n]=='A'&&own[n+1]=='U';
    all=n;
    /* These are only an announcement, so they end with a full stop: it's "!", "<!>" in French, and "<^!>" in front of it in
     * Spanish. Sentences with a pause (<AUTO=30>) and another one behind it stay as they are. */
    if(!at){
        if(own[n-1]=='!'){
            n--;
            if(own[1]=='^')own+=4,n-=4,all-=4;
        }else if(own[n-2]=='!')n-=3;
        if(own[n-1]=='.')n--;               /* "...!" gets "..." */
    }
    if(n==all)stop="";
    end=put(end,p->turn&~(LATE|DONE)?w->then:w->first,99);
    i=0;                                    /* Too long for two lines? It gets its own page then */
    for(const u8 *q=w->pages;*q&&i!=number;)i+=*q++;
    i=i==number;
    if(end[-2]!=':'){                       /* A capital letter only comes behind a colon */
        if(own[1]=='C'&&!i)own+=5,n-=5;
        else end=put(end-(end[-2]=='>'?4:1),w->colon,99);
    }
    if(i)end=put(end,w->target,9);          /* <AUTO=30>, which waits and then begins a new page */
    at=number==1?0:number==11||number==13||number==231?1:number==46?2:3;
    if(single(p,a)){
        if(at==3){
            for(i=0;i<n;i++)if(own[i]=='T'&&own[i+1]=='A'&&own[i+2]=='R')break;
            if(i==n){                       /* It doesn't name them already */
                end=put(put(end,own,n),stop,1);
                own=w->target;
                n=99;
                stop="<TARGET>.";
            }
        }else{                              /* In front of the German "an" or "ein" */
            i=0;
            if(own[n-1]=='n')i=own[n-2]=='a'?3:own[n-2]=='i'?4:0;
            end=put(put(end,own,n-i),w->on[at],99);
            end=put(end," <TARGET>",99);
            own+=n-i;
            n=i;
        }
    }
    put(put(end,own,n),stop,99);
    return to;
}
USED void ended(u32 battle){
    u32 looked=seen(battle);
    /* Somebody who was called in this round and took the place of one that fell isn't the one that was looked at */
    for(u32 i=0;i<8;i++){
        u32 x=looked>>i&1?actor(192+i):0;
        if(x&&B(W(x,0x138),0x3b)&1)looked&=~(1<<i);
    }
    FN(0x215e6e8,u32)(battle);          /* What the game does here: poison, healing, the number of the round */
    s.looked=s.count=s.round=0;
    if(!looked||B(battle,OVER)||!FN(far(is_reimagined),void)())return;
    s.round=H(battle,ROUND);
    W(s.more,0)=W(s.more,4)=~0u;
    /* The new round has to have begun for the choice. What comes after this pick is kept until it really does. */
    FN(W(BRAIN,8),u32)(battle);
    for(u32 i=0;i<GROUPS;i++)B(battle,MARKS+GROUP*i)=0;
    for(u32 i=0;i<8;i++){
        u32 x=looked>>i&1?actor(192+i):0;
        if(x&&H(W(x,0x138),0)&&!(W(W(x,0x138),0x14)&1)&&!FN(0x2153c0c,u32)(x))plan(battle,192+i,x);
    }
    copy((u32)s.memory,W(BRAIN,24));
    tell(battle);
}
USED void begins(u32 battle){
    if(!W(battle,ROUND))s.looked=s.count=s.round=0;     /* A new battle */
    if(!planned(battle))return;
    for(u32 i=0;i<8;i++){
        u32 x=actor(192+i);
        if(x)*marks(battle,x)|=used_up(192+i,0);
    }
    copy(W(BRAIN,24),(u32)s.memory);
}
USED u32 turns(u32 battle,u32 id){
    if(planned(battle)&&id-192<8u&&s.more[id&7]!=255)return s.more[id&7];
    return FN(0x215f57c,u32,u32)(battle,id);
}
/* What the game asks for when it lets an enemy choose: sealed, and enough MP. How much an enemy thinks of that goes by its AI. */
static u32 possible(u32 battle,u32 id,u32 x,u32 a){
    u32 state=W(x,0x138),level=ai(battle,id),flags=W(a,16),cost=FN(0x23d4c38,u32,u32)(id,a)&255,mp=H(state,2);
    u32 kinds=flags&3?flags&3:4;
    if(!level||(level==1&&!(B(state,0x3c)>>3&kinds)))return 1;
    if(kinds&1&&W(state,0x14)&0x100)return 0;
    return !cost||(mp&&(cost==255||mp>=cost));
}
/* The AI at an enemy's turn. 2 makes the game ask for a move, so it also gets the one where it would just attack. */
USED u32 level(u32 battle,u32 id){
    u32 step;
    __asm__("mov %0,r9":"=l"(step));
    if(planned(battle)&&H(step,0)==PLAIN){
        __typeof__(*s.picks) *p=last(id,turn_of(battle,id,step)|LATE);
        if(p&&p->move==PLAIN)return 2;
    }
    return ai(battle,id);
}
/* Gives back 0 if the game should choose. `back` is where it was asked: for the first turn and the ones after it when a round
 * begins, `extra` counts those, or at the turn itself, where `step` is the turn. */
USED u32 pick(u32 *ctx,u32 battle,u32 id,u32 *count,u32 extra,u32 step,u16 *list,u32 back){
    u32 turn,x=actor(id),a,late=0;
    (void)ctx;
    if(!planned(battle)||!x||id-192>7u)return 0;
    if(back==0x215dc18||back==0x215dca4)turn=0;
    else if(back==0x215defc||back==0x215df84)turn=extra+1;
    else if(back==0x2157984||back==0x2157a14){
        turn=turn_of(battle,id,step);
        late=LATE;
    }else return 0;
    for(u32 i=0;i<s.count;i++){
        __typeof__(*s.picks) *p=s.picks+i;
        u32 its=p->turn&~LATE;
        if(p->who!=id||p->turn&DONE||its>turn)continue;
        a=action(p->move);
        u32 on=goes_on(p->move);
        if(!on&&(its<turn||(late&&last(id,turn|LATE)&&!(p->turn&LATE))))continue;    /* That turn was lost, or it picked anew */
        p->turn|=DONE;
        u32 was=row(battle,p->record);          /* All lists of a monster have its HP. If not, it has become another one */
        if(!was||H(was,8)!=H(W(x,0x148),8))continue;
        if(on)*marks(battle,x)=used_up(id,i+1);
        if(a&&!on&&!possible(battle,id,x,a))continue;
        for(u32 k=0;k<8;k++)list[k]=p->to[k]==255?0xffff:p->to[k];
        *count=p->targets;
        /* Enraged at one of the party since then. The game looks at that when it picks a target for a single one. */
        if(W(W(x,0x138),0x18)&0x1000)*count=FN(0x2154a04,u32,u32,u32,u16*)(battle,id,p->move,list);
        return p->move;
    }
    waiting(battle,id,x);
    return 0;
}
USED __attribute__((section(".start"))) static const u32 header[]={(u32)ended,(u32)begins,(u32)turns,(u32)pick,(u32)&s,(u32)level,(u32)known,(u32)joins,(u32)sentence};
