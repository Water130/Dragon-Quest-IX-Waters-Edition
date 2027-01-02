/* What the Modifiers menu needs while friends are connected. See friends.py for the places in the game.
 *
 * Every console works out the whole battle, so everyone plays with the host's difficulty, and with the host's choices in all
 * other rows that change the game (SHARED). The host sends them again and again. A visitor has them in a place of their own, so
 * the visitor's own choices stay where they are, also in the save, and count again when the visit is over.
 *
 * How strong enemies are goes by the number of fighters when the battle began. It's apart from the one that is used alone,
 * because that one also opens the battle screen for six. Somebody who joins later gets it, what the bosses remember
 * (boss_brain156.c) and what's left of the vocation abilities (abilities.c) from whoever lets them in. */
typedef unsigned char u8;
typedef unsigned int u32;
#define B(p,i) (*(volatile u8*)((u32)(p)+(i)))
#define W(p,i) (*(volatile u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
enum {CHOICES=0x27cffc0};                   /* One byte for each row, see modifiers147.c */
extern volatile u8 visit[];                 /* 1 while a visitor plays with the host's choices, and those are behind it */
enum {CHANGED=0x2700008,BRAIN_AT=0x26f3c18};    /* The addresses of difficulty156.c's step after another choice, and of that memory */
enum {SEND=0x205e340,RECEIVE=0x21d48f0};
/* Types of messages that the game never sends. From 0x45 on there's one for each part of what somebody gets who joins: first
 * what's left of the vocation abilities (TURNS, abilities.c), then what the bosses remember. */
enum {RULES=0x44,FIRST=0x45,ABILITIES=8,PARTS=ABILITIES+4,PART=16,KNOWN=0x52};
enum {OWN=0x23dbf00,SPELLS=0x910};          /* The player's own characters, their number behind them. The spells someone knows */

extern u32 header[];
#define FIGHTERS (((volatile u32*)header)[7])      /* modifiers147.c reads it too */
static u32 connection(void){return FN(0x202ae28,void)();}
static u32 online(void){return FN(0x202b7e8,u32)(connection());}
static u32 host(void){return FN(0x202c518,u32)(connection());}
static u32 fighting(void){
    u32 scene=FN(0x218b5b0,void)(),map=scene?W(scene,0x3718):0;
    return map&&W(map,0x6b0);
}
static __attribute__((noinline)) void copy(u32 to,u32 from,u32 n){while(n--)B(to,n)=B(from,n);}
static void send(u32 type,u32 from){
    u32 message[5];
    message[0]=type;
    copy((u32)(message+1),from,PART);
    FN(SEND,u32,const u32*,u32)(FN(0x202ae34,void)(),message,0);
}
static u32 game(void){return FN(0x200f398,void)();}
static u32 person(u32 id){
    u32 a=FN(0x200fe78,u32,u32)(game(),id);
    return a?W(a,0x150):0;
}
static u8 count,late,joining,fresh,rows[PART];
/* With Spells on Permanent, somebody still has those of other vocations. The game doesn't tell friends about them, and their
 * consoles have to know what a companion could cast. One character at a time, again and again. */
static void spells(u32 turn){
    u32 p=turn<B(OWN,6)?person(rows[0]=B(OWN,turn)):0;
    if(!p)return;
    copy((u32)rows+1,p+SPELLS,9);
    send(KNOWN,(u32)rows);
}
/* Nobody else can change the player's own characters: somebody who joins still has their party from home for a moment, with
 * the numbers from home. A visitor's message is only about themselves. */
USED void known(u32 from,const u8 *message){
    u32 id=message[4],p=person(id);
    for(u32 i=0;i<B(OWN,6);i++)if(B(OWN,i)==id)return;
    if(p&&(!from||from==id))copy(p+SPELLS,(u32)message+5,9);
}
/* While friends are connected, for every picture: the game's messages, then this */
USED void talk(void){
    FN(RECEIVE,void)();
    if(fresh&&FN(W(JOINED,0),void)())fresh=0;           /* abilities.c */
    if(!online())return;
    if((++count&15)==8)spells(count>>4&7);
    if(!host()||count&31)return;
    u8 *to=rows;
    for(u32 i=0;SHARED>>i;i++)if(SHARED>>i&1)*to++=B(CHOICES,i);
    send(RULES,(u32)rows);
}
/* In the field and in battle, for every picture, alone too. A battle ends the way it began, also when the connection is lost
 * in the middle of it. */
USED void tick(void){
    if((!visit[0]||online())&&!late)return;
    if(fighting())return;
    if(!online())visit[0]=0;
    late=0;
    FN(W(CHANGED,0),void)();
}
USED void told(u32 from,const u8 *message){
    if(from||host())return;
    message+=4;
    for(u32 i=0;SHARED>>i;i++)if(SHARED>>i&1){
        if(visit[1+i]!=*message)late=1;
        visit[1+i]=*message++;
    }
    if(!visit[0])visit[0]=late=1;
}
static u32 part(u32 i){return (i<ABILITIES?TURNS:W(BRAIN_AT,0)-ABILITIES*PART)+i*PART;}
/* Somebody is let into a battle */
USED void let_in(u32 to,u8 *message,u32 nothing){
    message[17]=FIGHTERS;
    FN(SEND,u32,const u8*,u32)(to,message,nothing);
    for(u32 i=0;i<PARTS;i++)send(FIRST+i,part(i));
}
/* The same message arrives everywhere, also for those who are in the battle already (6). The game leaves them out, and then
 * their number of fighters and their bosses stay as they are too. */
USED void joins(u32 map){
    u32 state=W(map,0x6b4)&0xffff;
    joining=state&&state!=4&&state!=6?PARTS:0;
}
USED void joined(const u8 *message){if(joining)FIGHTERS=message[17];}
/* A battle begins here. The lowest six bits are who fights. */
USED void count_fighters(u32 who){
    u32 n=0;
    for(who&=63;who;who&=who-1)n++;
    FIGHTERS=n;
}
USED void remember(u32 from,const u8 *message){
    (void)from;
    if(!joining)return;
    joining--;
    fresh=1;
    copy(part(message[0]-FIRST),(u32)message+4,PART);
}
USED __attribute__((section(".start"))) u32 header[]={
    (u32)talk,(u32)told,(u32)let_in,(u32)joins,(u32)joined,(u32)remember,(u32)count_fighters,0,(u32)tick,(u32)known};
