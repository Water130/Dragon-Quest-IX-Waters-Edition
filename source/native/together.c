/* Six characters while friends are connected. See together.py for the places in the game.
 *
 * Friends are 1 to 3, and the host's companions are 5 and 6 (233 and 234) first, so those numbers stay free for friends. Where
 * the host has no companions, a fourth and fifth friend are 5 and 6 (consoles.c). So 5 and 6 can be companions or players. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(volatile u8*)((u32)(p)+(i)))
#define W(p,i) (*(volatile u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
enum {SEND=0x205e340,CREATE=0x218f064,RENUMBER=0x21c32b0,OPENING=0x2195748};
enum {MORE=233,PLAYER=0x200,COMPANION=0x1000};
static u32 game(void){return FN(0x200f398,void)();}
static u32 field(void){return FN(0x218b5b0,void)();}
static u32 connection(void){return FN(0x202ae28,void)();}
static u32 online(void){return FN(0x202b7e8,u32)(connection());}
static u32 host(void){return FN(0x202c518,u32)(connection());}
static u32 object(u32 id){return FN(0x200fd80,u32,u32)(game(),id);}
static u32 companion(u32 id){return FN(0x200ff68,u32,u32)(game(),id);}
static u32 record(u32 body){return body?FN(0x2053c7c,u32)(body):0;}      /* Vocation, skills and tactics */
static const u8 COMPANIONS[]={1,2,3,MORE,MORE+1},PLAYERS[]={0,1,2,3,MORE,MORE+1};
static u32 player_there(u32 id){return FN(0x202c1d0,u32,u32)(connection(),id);}
enum {SIDE=0x23dbf00};                                  /* The mod's list of the player's own characters */

/* What's known about a person (0x964 bytes) is in one of six places. The game has four and saves those, 5 and 6 have the mod's two,
 * which are saved separately. So nobody else can be there, and 5 and 6 not in the game's. */
enum {PLACES=0x23de400,PLACE=0xa00,PERSON=0x964,NUMBER=0x568};
USED u32 place(u32 game_,u32 id){
    u32 own=PLACES+(id-MORE)*PLACE,to=(id==MORE||id==MORE+1)&&B(own,NUMBER+1)&128?own:FN(0x2010964,u32)(game_);
    /* A friend's data only comes in parts. The rest starts the way the game does it with its own places. */
    if(to>=PLACES&&online())FN(0x2082838,u32)(to);
    return to;
}
static void move(u32 body,u32 to){
    u32 from=record(body);
    for(u32 i=0;i<PERSON;i+=4)W(to,i)=W(from,i);
    for(u32 i=0x194;i<0x2f4;i+=32)for(u32 k=0;k<8;k+=4)W(to,i+k)+=to-from;      /* These point into the same place */
    FN(0x2053c5c,u32,u32)(body,to);
    FN(0x2082838,u32)(from);
}
/* The host opens their world: companions make room for friends */
USED void make_room(u32 map){
    u8 pairs[4];
    u32 n=0;
    FN(OPENING,u32)(map);
    for(u32 id=1;id<4&&n<2;id++){
        if(!companion(id))continue;
        for(u32 to=MORE;to<MORE+2;to++)if(!object(to)&&!(n&&pairs[1]==to)){pairs[2*n]=id;pairs[2*n+1]=to;n++;break;}
    }
    if(n)FN(RENUMBER,const u8*,u32)(pairs,n);
    for(u32 i=0;i<2;i++){
        u32 body=companion(MORE+i),to=PLACES+i*PLACE;
        if(body&&record(body)&&record(body)!=to&&B(to,NUMBER+1)&128)move(body,to);
    }
}

/* Everyone in line, the same on each console: every player with their companions. all has up to six like the mod's list of the
 * player's own, the game's two lists only get those from 0 to 3. */
static struct {u8 id[6],count,valid;} all;
USED void line_up(u32 map){
    u8 four[4],own[4];
    u32 n=0,f=0,o=0,me=FN(0x20100b8,u32)(game());
    for(u32 p=0;p<sizeof PLAYERS;p++){
        u32 player=PLAYERS[p];
        if(!player_there(player))continue;
        for(u32 rank=0;rank<8;rank++)for(u32 k=0;k<sizeof COMPANIONS;k++){
            u32 id=COMPANIONS[k];
            if(rank){
                u32 body=companion(id);
                if(!body||B(body,0x2d0)!=player||B(body,0x2d2)!=rank)continue;
            }else{
                if(k)break;
                id=player;
                /* Every player has "Follow Orders". In the mod's places for 5 and 6 somebody new starts with another one. */
                u32 friend=record(object(id));
                if(friend&&id!=me&&!companion(id))W(friend,0x94c)=5;    /* A visitor's own companion can still have the number */
            }
            if(n<6)all.id[n++]=id;
            if(id<4&&f<4)four[f++]=id;
            if((id<4||id==me)&&player==me&&o<4)own[o++]=id;
        }
    }
    for(u32 i=n;i<6;i++)all.id[i]=0xff;             /* The small name bar goes through all six places */
    all.count=n;all.valid=1;
    FN(0x2026358,u32,const u8*,u32)(W(map,0x36d0),four,f);
    FN(0x20114d0,u32,u32,const u8*)(game(),f,four);
    FN(0x2011478,u32,u32,const u8*)(game(),o,own);
}

/* Who's there (message 0x2E), for somebody who arrives: 5 and 6 come after the game's four. 1 is a player, 2 a companion. */
static u8 there[2];
USED void send_who(u32 to,u8 *message,u32 nothing){
    for(u32 i=0;i<2;i++)message[8+i]=there[i];
    FN(SEND,u32,const u8*,u32)(to,message,nothing);
}
USED void who(u32 from,const u8 *message,u32 game_,u32 map){
    (void)from;(void)game_;
    if(host())return;
    for(u32 i=0;i<4;i++)B(W(map,0x3b30),0x1b+i)=message[4+i];
    for(u32 i=0;i<2;i++)there[i]=message[8+i];
}
USED u32 create(void){
    for(u32 i=0;i<2;i++){
        if(there[i]&&!object(MORE+i))FN(CREATE,u32,u32,u32,u32,u32)(field(),MORE+i,there[i]==1?PLAYER:COMPANION,0,0);
        if(there[i]==1)FN(0x202c1f8,u32,u32)(connection(),MORE+i);
    }
    return connection();
}
/* The host works out who's there, and with whoever arrives */
void gone(u32,u32,u32);
USED void states(u32 arrival){
    for(u32 i=0;i<2;i++){
        u32 body=object(MORE+i);
        there[i]=!body?0:B(body,1)&PLAYER>>8?1:2;
    }
    gone(arrival,B(arrival,0xc),1);
}
/* Somebody left meanwhile (0), or is new (1) */
USED void gone(u32 arrival,u32 id,u32 what){
    if(id<4)B(arrival,0x1b+id)=what;
    else there[id-MORE]=what;
}
USED void nobody(void){there[0]=there[1]=0;}
/* Has every player done that part? One bit each. */
USED u32 all_did(u32 arrival,u32 who){
    for(u32 i=1;i<6;i++)if((i<4?B(arrival,0x1b+i):there[i-4])==1&&!(who>>i&1))return 0;
    return 1;
}
USED void one_did(u32 arrival,u32 id){                  /* Bit 4 says that all have, so 5 and 6 are the next ones there */
    u32 did=B(arrival,0x27)|(id<4?1u<<id:32u<<(id-MORE));
    if(all_did(arrival,(did&15)|(did>>1&48)))did|=16;
    B(arrival,0x27)=did;
}
/* Is that character of a player's own on this console? */
USED u32 mine(u32 id){return companion(id)?host():id==FN(0x20100b8,u32)(game());}
/* The host sends everything about everyone to them: 0 to 3 like the game does it, then 5 and 6 */
USED u32 next(u8 *step){
    while(B(step,0x24)<6){
        u32 id=B(step,0x24)++;
        if(id>3){
            if(there[id-4]&&id+MORE-4!=B(step,0xc)&&object(id+MORE-4))return id+MORE-4;
        }else if(id!=B(step,0xc)&&B(step,0x1b+id)&&B(step,0x1b+id)!=3)return id;
    }
    return -1;                                          /* That was everyone */
}
/* Somebody's battle begins. players says who fights, 5 and 6 are the last two of six (consoles.c). With them or more than four, the
 * battle screen for six opens. */
static u32 count(u32 bits){u32 n=0;for(;bits;bits&=bits-1)n++;return n;}
USED void fighters(volatile u8 *who,const u8 *players){
    for(u32 i=0;i<2;i++)if(players[4+i]&&object(MORE+i))*who|=16<<i;
    u32 n=count(*who&63);
    W(0x26edc1c,0)=n;                                   /* friends.c */
    if(n>4||*who&48){B(0x23d6aa4,0)=n;B(0x23d6aa5,0)=*who;}      /* Like the mod does it alone */
}
/* Tactics (message 0x76): the game has four places for them, and four for something that every player sends about their own.
 * 5 and 6 are in the two bytes behind each. */
USED void tell_tactics(u8 *message){
    for(u32 i=0;i<2;i++){
        u32 p=host()?record(companion(MORE+i)):0;
        message[12+i]=p?W(p,0x94c):255;
        message[14+i]=p?W(p,0x78)>>30&1:255;
    }
}
USED void take_tactics(const u8 *message){
    for(u32 i=0;i<2;i++){
        u32 p=record(companion(MORE+i));
        if(!p||message[12+i]==255)continue;
        W(p,0x94c)=message[12+i];
        W(p,0x78)=(W(p,0x78)&~(1u<<30))|(message[14+i]&1u)<<30;
    }
}
/* The battle screen for six was loaded. Its rows and the results are everyone instead of the player's own, and 5 and 6 only get
 * commands from whom they belong to. The screen changes a few things of the game's own one (ui). They're kept, for more_rows. */
enum {SCREEN=0x23d6a88,ROWS=0x23d6aa4,ROW=0x448};
static u32 before[3],again;
USED void screen(u32 code,u32 size,u32 ui){
    if(!again){before[0]=W(ui,0x15c);before[1]=W(ui,0x168);before[2]=W(ui,0x170);}
    else {                                              /* 5 or 6 can have their row already: mov r0,#(who needs one) */
        u32 need=B(ROWS,1);
        if(W(0x23d7000+4*ROW,0x4c)==MORE)need&=~16;
        if(W(0x23d7000+5*ROW,0x4c)==MORE+1)need&=~32;
        W(code,0x1d60)=0xe3a00000|need;
    }
    if(online()){
        W(code,0x1e7c)=W(code,0x134c)=(u32)&all;        /* In the battle and in the results */
        u32 five=mine(MORE),six=mine(MORE+1);           /* r6 is their number: mov r0,#1; rsb r0,r6,#234; sub r0,r6,#233; mov r0,#0 */
        W(code,0x1db0)=five?six?0xe3a00001:0xe26600ea:six?0xe24600e9:0xe3a00000;
    }
    FN(0x20c8300,u32,u32)(code,size);
}
/* The screen is open. Tactics, Equipment and Line-Up go through its two lists (the rows, then the IDs), which have everyone now.
 * Like in the original game only a player's own characters are there, the rows of the others come after them. */
USED void menus(u32 code){
    if(!online())return;
    u32 rows=W(code,0x1e84),ids=W(code,0x1e88),count=W(code,0x1e94),n=0,own=0,me=FN(0x20100b8,u32)(game());
    u8 row[6],id[6];
    for(u32 i=0;i<6;i++){row[i]=B(rows,i);id[i]=B(ids,i);}
    for(u32 others=0;others<2;others++)for(u32 i=0;i<B(count,0)&&i<6;i++){
        u32 body=companion(id[i]),mine=id[i]==me||(body&&B(body,0x2d0)==me);
        if(mine==others)continue;
        B(rows,n++)=row[i];
        if(mine)B(ids,own++)=id[i];
    }
    for(u32 i=own;i<6;i++)B(ids,i)=255;
    B(count,0)=own;
}
/* L and R in Attributes go through everyone, but when skills are learned (3) only through the player's own. The mod has one list for
 * both. It's put here before the buttons are asked. */
static struct {u8 id[6],count;} pages;
USED void turn(u32 window){
    const u8 *from=online()&&B(window,0x4e5)!=3?all.id:(const u8*)SIDE;
    for(u32 i=0;i<7;i++)((volatile u8*)&pages)[i]=from[i];
    FN(0x21e4c18,u32)(window);
}
/* Somebody joined a running battle, or left it. The screen is made for one number of rows, so it closes and opens again with the
 * new one, the way the mod does both itself. It can also be the first time, when 5 and 6 come into a battle of up to four. */
USED void more_rows(u32 manager){
    u32 ui=manager+0x3760,code=W(SCREEN,0),old=B(ROWS,1),who=B(W(manager,0x2a0),0x34)&63,n=count(who);
    if(code?W(SCREEN,4)!=2||who==old:!(who&48))return;
    if(code){
        FN(W(code,0x34),void)();
        W(ui,0x15c)=before[0];W(ui,0x168)=before[1];W(ui,0x170)=before[2];
        again=1;
    }else{
        old=0;
        if(!(code=FN(0x23dc2c0,u32,u32)(0x2114e20,0x1e000)))return;
        W(SCREEN,0)=code;
    }
    B(ROWS,0)=n;B(ROWS,1)=who;
    u32 name=0x23d6ab0+(FN(0x200fb10,u32)(game())==2?0x14:0),size=SCREEN+0x18,open=0;
    B(name,9)='0'+n;
    if(FN(0x20750a8,u32,u32,u32)(name,code,size)==code&&FN(0x23dad90,u32,u32)(code,W(size,0))==1){
        screen(code,W(size,0),ui);
        open=FN(W(code,0x10),u32)(ui)==1;
        if(open)menus(code);
    }
    again=0;
    W(SCREEN,4)=2-!open;
    if(!open){FN(0x2012db4,u32,u32)(0x2114e20,code);W(SCREEN,0)=0;return;}
    for(u32 i=0;i<2;i++)if(who&~old&16<<i)              /* Their spells and abilities, like the game does it for the others */
        FN(0x21dc8fc,u32,u32,u32,u32,u32,u32,u32)(manager,W(manager,0x29c),W(manager,0x2a0),ui,manager+0xe98,manager+0xea0,MORE+i);
}
/* Who joins a running battle. The game's queue has three places, so only players wait there and their companions follow them. */
static u8 player=255,following;
USED int next_joiner(u32 battle){
    if(player<4)while(following<sizeof COMPANIONS){
        u32 id=COMPANIONS[following++],body=companion(id);
        if(body&&B(body,0x2d0)==player)return id;
    }
    int id=FN(0x215fad4,u32)(battle);
    player=id;following=0;
    return id;
}
/* Whose battle moves are being loaded after joining. Four places in the game, five can come at once. */
static u16 arrivals[18];
USED void arrived(u32 manager,u32 id){
    u32 n=B(manager,0x77ee),to=0;
    for(u32 i=0;i<n;i++){
        if(B(arrivals,6*i)==id)continue;
        for(u32 k=0;k<3;k++)((volatile u16*)arrivals)[3*to+k]=arrivals[3*i+k];
        to++;
    }
    B(manager,0x77ee)=to;
}
/* EXP: only the console of whoever started the battle works it out, and its message has it for 0 to 3. The mod's results for six
 * keep it in a place of their own that the message doesn't know. So it goes there and back, and 5 and 6 come in another
 * message, one that the game never sends. */
enum {EXP=0x51};
static struct {u16 battle,none;u32 exp[2];} earned;
static u32 exp_of_six(void){                            /* Where it is, or 0 if these aren't the results for six */
    u32 jump=W(0x21ee144,0);
    return jump>>24==0xea?W(0x21ee14c+((int)(jump<<8)>>6),12)+0x5758:0;
}
USED void tell_exp(u32 battle,u32 exp,u32 left,u32 nothing){
    u32 six=exp_of_six();
    if(six&&online()){
        u32 message[5]={EXP,battle,W(six,4*MORE),W(six,4*MORE+4),0};
        for(u32 i=0;i<4;i++)W(exp,4*i)=W(six,4*i);
        FN(SEND,u32,const u32*,u32)(FN(0x202ae34,void)(),message,0);
    }
    FN(0x21cd590,u32,u32,u32,u32)(battle,exp,left,nothing);
}
/* The vocation service at Alltrades is done. For a skill tree that was reset (74) the game's messages aren't enough, they can only add
 * skills. So the others call the mod's own function for it, with the same tree and points. No type is left for that, but the last
 * word of the EXP message was free. After that and after a change of the second vocation (70 and 71), HP and MP go along like the
 * game does it with the first one. */
enum {TREE=0x27bbb00,RESET=0x27b60d0,STATUS=0x21c9e00};
USED u32 service(u32 done,u32 window){
    u32 id=B(window,0x1f7);
    if(online()&&(done==74||done-70<2)){
        if(done==74){
            u32 message[5]={EXP,0,0,0,id|W(TREE,8)<<8|W(TREE,12)<<16};
            FN(SEND,u32,const u32*,u32)(FN(0x202ae34,void)(),message,0);
        }
        FN(STATUS,u32,u32,u32,u32)(id,1,0,1);
    }
    return done;
}
USED void hear_exp(u32 from,const u8 *message){
    (void)from;
    u32 tree=W(message,16);
    if(tree){FN(RESET,u32,u32,u32)(record(FN(0x200ff2c,u32,u32)(game(),tree&255)),tree>>8&255,tree>>16);return;}
    earned.battle=W(message,4);
    for(u32 i=0;i<2;i++)earned.exp[i]=W(message,8+4*i);
}
USED u32 exp_there(u32 results,u32 flag){
    u32 there=FN(0x2160fd4,u32,u32)(results,flag),six=exp_of_six();
    if(there&&six){
        u32 known=earned.battle==(W(W(results,0x2a0),8)&0xffff);
        for(u32 i=0;i<4;i++)W(six,4*i)=W(results,0x5758+4*i);
        for(u32 i=0;i<2;i++)W(six,4*(MORE+i))=known?earned.exp[i]:0;
    }
    return there;
}
/* A visitor's companions wait at Patty's. They leave in the order they walk in, because they come back in the order they left. The
 * game has three places for what they carry (eight items each), so the fourth and fifth have theirs here. If the visitor saves
 * meanwhile, it's in the mod's part of the save, where 5 and 6 would be. */
enum {KEPT=0x54504b57};
static u8 leaving[8];
static struct {u16 who,item[8];} kept[2];               /* The number at Patty's, plus 1 */
static void forget(void){kept[0].who=kept[1].who=0;}
static void items(volatile u16 *to,const volatile u16 *from){for(u32 i=0;i<8;i++)to[i]=from[i];}
USED u8 *leave(void){
    for(u32 i=0;i<8;i++)leaving[i]=B(SIDE,i);
    for(u32 i=1;i<leaving[6];i++)for(u32 k=i;k>1;k--){
        u8 a=leaving[k-1],b=leaving[k];
        u32 first=companion(a),second=companion(b);
        if(!first||!second||B(first,0x2d2)<=B(second,0x2d2))break;
        leaving[k-1]=b;leaving[k]=a;
    }
    return leaving;
}
USED void waits(u32 patty,u32 who,const u16 *carries){
    if(FN(0x2087520,u32,u32,const u16*)(patty,who,carries))return;
    for(u32 i=0;i<2;i++)if(!kept[i].who){kept[i].who=who+1;items(kept[i].item,carries);return;}
}
USED void returns(u32 patty,u32 who,u32 id){
    FN(0x20875d4,u32,u32,u32)(patty,who,id);
    u32 p=record(companion(id));
    if(p)for(u32 i=0;i<2;i++)if(kept[i].who==who+1){items((volatile u16*)(p+0x454),kept[i].item);kept[i].who=0;}
}
USED void saves(u32 part){                              /* part is all zero before */
    if(!kept[0].who&&!kept[1].who)return;
    W(part,0x20)=KEPT;
    for(u32 i=0;i<sizeof kept;i++)B(part,0x24+i)=((const volatile u8*)kept)[i];
}
USED void loads(u32 part){
    forget();
    if(W(part,0)==0x57395144&&!B(part,0x10)&&W(part,0x20)==KEPT)for(u32 i=0;i<sizeof kept;i++)((volatile u8*)kept)[i]=B(part,0x24+i);
}
USED void parting(u32 patty){forget();FN(0x2087638,u32)(patty);}
/* The name bars. With 5 and 6 or more than four, the mod's own one shows everyone. It draws the mod's list, so that one holds
 * everyone meanwhile. */
USED u32 many(void){return online()&&(all.count>4||companion(MORE)||companion(MORE+1));}
USED void name_bar(u32 scene){
    u32 own[2]={W(SIDE,0),W(SIDE,4)},change=many();
    if(change){W(SIDE,0)=W(&all,0);W(SIDE,4)=W(&all,4);}
    FN(0x2027110,u32)(scene);
    if(change){W(SIDE,0)=own[0];W(SIDE,4)=own[1];}
}
/* A player and their companions, in a scene or on a ladder: the game has found those from 0 to 3 */
USED u32 group(u8 *to,u32 n,u32 leader){
    if(online())for(u32 i=0;i<2;i++){
        u32 body=companion(MORE+i);
        if(!body||B(body,0x2d0)!=leader)continue;
        if(to)to[n]=MORE+i;
        n++;
    }
    return n;
}
/* Somebody stays at Patty's: who's behind them moves up */
USED void move_up(void){
    for(u32 p=0;p<sizeof PLAYERS;p++){
        u32 leader=PLAYERS[p],place=1;
        for(u32 rank=1;rank<8;rank++)for(u32 k=0;k<sizeof COMPANIONS;k++){
            u32 body=companion(COMPANIONS[k]);
            if(body&&B(body,0x2d0)==leader&&B(body,0x2d2)==rank){B(body,0x2d2)=place++;break;}
        }
    }
}
/* How many friends are in the host's world. 5 and 6 can be friends too. */
USED u32 friends(void){
    u32 n=0;
    for(u32 id=1;id<MORE+2;id=id==3?MORE:id+1)if(object(id)&&!companion(id))n++;
    return n;
}
USED __attribute__((section(".start"))) static const u32 header[]={
    (u32)make_room,(u32)line_up,(u32)send_who,(u32)who,(u32)create,(u32)fighters,(u32)&all,(u32)next,(u32)screen,(u32)tell_tactics,(u32)take_tactics,
    (u32)more_rows,(u32)next_joiner,(u32)arrivals,(u32)arrived,(u32)leave,(u32)waits,(u32)returns,(u32)saves,(u32)loads,(u32)parting,
    (u32)many,(u32)name_bar,(u32)group,(u32)move_up,(u32)place,(u32)menus,(u32)pages.id,(u32)turn,
    (u32)states,(u32)gone,(u32)nobody,(u32)all_did,(u32)one_did,(u32)mine,(u32)tell_exp,(u32)hear_exp,(u32)exp_there,(u32)service,(u32)friends};
