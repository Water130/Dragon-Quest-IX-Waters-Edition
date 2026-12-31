/* The questions about the game's settings in a new game with the four difficulties, Build 161 by @simplysanatori.
 * They come right after the character is confirmed. new_game.py draws the pages and puts them in water/new_game.
 * Each part of such a file is an address, a size and what goes there.
 *
 * All pages go into picture memory that the character creator leaves free, so a page only needs its map.
 * The descriptions have their own layer. Three lines show at a time, and longer ones move up slowly. Those of the
 * difficulties start with the full name. On the Message Speed page they appear as fast as the game's messages do at
 * that speed, and from then on too.
 *
 * The character shows the first two choices with a copper sword, what a new game starts with: a slice as fast as
 * in a battle at that speed, then a run. For Rebal.+ and Reimagined it's one cut with each hand. hero_moves.py makes the movements. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(volatile u8*)((u32)(p)+(i)))
#define H(p,i) (*(volatile u16*)((u32)(p)+(i)))
#define W(p,i) (*(volatile u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define PRESSED(keys) FN(0x02012454,u32,u32)(0x02114e30,keys)
#define SOUND() FN(0x0205eab0,u32,u32,u32)(0x02108760,1,0)
#define USED __attribute__((used))
#define MORE __attribute__((noinline,section(".more")))

enum {PAGES=4,MAP=0x600,ROW=72};
enum {MAIN=0x06000000,SUB=0x06200000,SCREEN=0x04000000,SCREEN2=0x04001000};
/* The maps of all pages and the rows of the list */
enum {STORE=SUB+0x18c00,STORED_LETTERS=STORE+17*MAP};
/* The layer of the descriptions, see new_game.py: its map, where they are and their colour, and its tiles. 42 rows of pixels
 * show at a time, so there are only tiles for 64, and the map repeats them. */
enum {TALK=2,LAYER=SUB+0xd000,ABOUT=LAYER+0x7a0,COLOUR=ABOUT+68,TILES=SUB+0x15400,WIDE=28,RING=63};
/* A line has 10 rows of pixels, 14 with the space under it, and 3 more under the full name of a difficulty */
enum {TOP=84,LETTERS=10,LINE=14,GAP=3,SHOWN=3*LINE,LEFT=16,RIGHT=LEFT+8*WIDE,ALL=3*8*WIDE,WAIT=150,SLOW=8,ABOUT_ON=0x200};
enum {STEP=0xc59,OWN_STEP=0x10,WINGS=10};    /* Of the creator */
/* The creator has two figures. It loads changes into the one that doesn't show, and then they change places. */
enum {FIGURE=0x7f8,NEXT=0x7fc,PERSON=0xd88,FLAGS=0xd9c,ANGLE=0x804,LOADING=4,TURN=8};
/* Of a figure: its parts, the memory for each part's model, and of the first part the movement and its picture */
enum {PART=0xac,ID=2,MODEL=8,ROOMS=0x6b8,ROOM=0x14,HEADGEAR=7,WEAPON=8,SHIELD=9,MOVE=0x14,PICTURE=0x1c,OPTIONS=0x6c,STILL=0x20};
enum {LOOK=0x488,LOOK_WEAPON=LOOK+14,LOOK_SEX=LOOK+0x14,COPPER_SWORD=20004,NOTHING=0xffff};
enum {FRONT=0x1eb,ASIDE=0xc00,PLUS=2};

static const u8 choices[PAGES]={5,5,3,4},first[PAGES]={0,5,10,13};
static struct {u32 screen,screen2;u16 back,letters,shown,time;u8 page,flip,at[PAGES],ready,up;u32 beat;u8 *creator;} now;
/* In hero_moves.py's files: the first picture of the slice, the run, the standing and the two cuts, how long they are
 * before they start again, how far they move, and how much of a picture each step is at half speed. The game's own
 * speeds. The two cuts are in a file of their own, behind the standing. They end standing again, so the face shows. */
static const struct {u8 first,pictures,moves;u16 speed;} moves[]={{8,18+12,18,497},{27,12,12,795},{1,6,6,159},{8,30+12,30,497}};
static const char files[4][27] __attribute__((section(".more.data")))={"water/new_game/male.gp2","water/new_game/female.gp2",
    "water/new_game/male2.gp2","water/new_game/female2.gp2"};

static void copy(u32 from,u32 to,u32 size){
    for(u32 i=0;i<size;i+=4)W(to,i)=W(from,i);
}
static u32 about(void){return W(ABOUT+4*(first[now.page]+now.at[now.page]),0);}
/* Which of the movements the character does now */
static u32 which(void){return now.page<TALK?now.page:now.page==PAGES-1&&now.at[PAGES-1]>=PLUS?3:TALK;}
/* The first now.shown pixels of the lines, one line after the other, and only of the rows that show now. The rows right above
 * and below are empty, because finish() takes whole tiles. */
MORE static void draw(void){
    u32 from=about()&~15,lines=about()&15;
    for(int y=now.up-4;y<now.up+SHOWN+2;y++){
        int at=y-(now.page==PAGES-1&&y>=LINE?GAP:0),line=at*147>>11,row=at-line*LINE;    /* A 14th, there's no code to divide */
        u32 to=TILES+(((y+4)&RING)>>3)*WIDE*32+((y+4)&7)*4,there=y>=now.up&&y<now.up+SHOWN&&row<LETTERS&&line<(int)lines;
        for(u32 u=0;u<WIDE;u++,to+=32){
            int here=now.shown<ALL?now.shown-8*(int)(u+line*WIDE):8;
            u32 pixels=0,dots=there?B(from+(line*LETTERS+row)*WIDE+u,0):0;
            for(int i=8;i--;)pixels=pixels<<4|(i<here&&dots>>i&1?W(COLOUR,0):0);
            W(to,0)=pixels;
        }
    }
    W(SCREEN2,0)|=ABOUT_ON;
}
/* How far up the text is by now */
static void move(u32 changed){
    int more=((about()&15)-3)*LINE+GAP,up=((int)now.time-WAIT)/SLOW;
    if(more<=GAP||up<0)up=0;
    else if(up>more){
        up=more;
        if(now.time>more*SLOW+2*WAIT)now.time=0;
    }
    if(changed||up!=now.up){
        now.up=up;
        draw();
    }
    W(SCREEN2,0x14)=(-LEFT&511)|(((up&RING)+4-TOP)&511)<<16;
}
static void show(void){
    u32 page=now.page,flip=now.flip^=1;
    copy(STORE+(first[page]+now.at[page])*MAP,SUB+0x6000+flip*0x800,MAP);
    for(u32 row=0;row<PAGES;row++)for(u32 i=0;i<ROW;i+=2)
        H(MAIN+0xd800+flip*0x800+(6+2*row+i/(ROW/2))*64+26,i%(ROW/2))=
            H(STORED_LETTERS+((first[row]+now.at[row])*2+(row==page))*ROW,i);
    H(SCREEN,0xc)=1<<2|(27+flip)<<8;
    H(SCREEN2,8)=2|(page==PAGES-1?4:2)<<2|(12+flip)<<8;
    now.shown=page<TALK?ALL:0;
    W(SCREEN2,0)&=~ABOUT_ON;    /* Until the new text is there */
    now.time=now.beat=0;
    W(now.creator,ANGLE)=which()==TALK?FRONT:ASIDE;
    W(now.creator,FLAGS)|=TURN;
    move(1);
}
/* The other figure gets two copper swords, only until these pages close. */
MORE static void arm(u8 *creator){
    u8 *person=(u8*)W(creator,PERSON);
    u32 look=W(person,LOOK_WEAPON&~3),look2=W(person,(LOOK_WEAPON&~3)+4);
    H(person,LOOK_WEAPON)=H(person,LOOK_WEAPON+2)=COPPER_SWORD;
    FN(0x021e5974,u32,u8*,int,u32,u32)(W(creator,NEXT),person,(short)H(person,0x568),0,0);
    W(person,LOOK_WEAPON&~3)=look,W(person,(LOOK_WEAPON&~3)+4)=look2;
    W(creator,FLAGS)|=LOADING;
}
/* When it's there, it gets the movements it needs now. They fit where the model of headgear would be, and nobody has any yet. */
MORE static void act(u8 *creator){
    u8 *figure=(u8*)W(creator,FIGURE),*room=figure+ROOMS+HEADGEAR*ROOM;
    u32 n=which(),both=n==3;
    if(W(creator,FLAGS)&LOADING)return;
    H(figure,SHIELD*PART+ID)=both?COPPER_SWORD:NOTHING;
    if(now.ready!=both+1){
        u32 size,own=W(figure,MOVE),data=FN(0x0207569c,const char*,const char*,u32*)
            (files[2*both+(B(W(creator,PERSON),LOOK_SEX)&1)],"hero.pac",&size);
        if(!data||!own)return;
        /* The ones before could be there, and all clothes follow the body's. */
        for(u32 i=0;i<HEADGEAR;i++)if(W(figure,i*PART+MODEL))FN(0x0207ec38,u32)(W(figure,i*PART+MODEL));
        FN(0x02032698,u8*)(room);
        FN(0x020361b4,u8*,u32,u8*,u32,u32)(figure,0,room,data,size);
        FN(0x02036e44,u8*,u32,u32)(figure,own,0);
        W(figure,OPTIONS)|=STILL;
        now.ready=both+1;
    }
    u32 end=moves[n].pictures<<12,last=moves[n].moves<<12;
    now.beat+=moves[n].speed*(n==TALK?2:now.at[both?0:n]+2);    /* The two cuts at the battle speed from before */
    if(now.beat>=end)now.beat-=end;
    W(figure,PICTURE)=(moves[n].first<<12)+(now.beat<last?now.beat:last);
}
MORE static void disarm(u8 *creator){
    for(u32 i=0;i<8;i+=4)H(W(creator,FIGURE+i),WEAPON*PART+ID)=H(W(creator,FIGURE+i),SHIELD*PART+ID)=NOTHING;
    W(W(creator,FIGURE),OPTIONS)&=~STILL;
    W(W(creator,FIGURE),PICTURE)=moves[TALK].first<<12;     /* Not the rest of the two cuts */
    W(creator,ANGLE)=FRONT;
    W(creator,FLAGS)|=TURN;
}
USED void start(u8 *creator){
    u32 size,data=FN(0x0207569c,const char*,const char*,u32*)
        (FN(0x0200fb10,u32)(FN(0x0200f398,void)())==2?"water/new_game/fr.gp2":"water/new_game/en.gp2","pages.pac",&size);
    if(!data){FN(0x021855dc,u8*,u32)(creator,WINGS);return;}
    now.screen=W(SCREEN,0),now.back=H(SCREEN,0xa),now.letters=H(SCREEN,0xc);
    for(u32 to;(to=W(data,0));data+=size+8){
        size=W(data,4);
        copy(data+8,to,size);
    }
    for(u32 i=0;i<PAGES;i++)now.at[i]=i==PAGES-1?PLUS:0;    /* And the usual speeds */
    now.page=now.ready=0;
    now.creator=creator;
    arm(creator);
    H(SCREEN,0xa)=3|1<<2|26<<8;
    /* No small pictures, none of the creator's letters, and only one layer on the lower screen. The game
     * keeps writing to the layers it uses, so the letters are on the one it doesn't. */
    W(SCREEN,0)&=~0x1800;
    W(SCREEN2,0)=(W(SCREEN2,0)&~0x1e00)|0x2000;
    H(SCREEN2,0x40)=LEFT<<8|RIGHT;
    H(SCREEN2,0x44)=TOP<<8|(TOP+3*LINE);
    H(SCREEN2,0xa)=1|4<<2|26<<8;
    W(SCREEN2,0x48)=0x303|1<<16;
    show();    /* Last, so the descriptions only show with their own map and window */
    B(creator,STEP)=OWN_STEP;
}
static void finish(u8 *creator){
    extern u8 choice[];
    for(u32 i=0;i<PAGES;i++)choice[i]=now.at[i];
    u32 difficulty=now.at[PAGES-1];
    choice[PAGES-1]=difficulty<2?difficulty+4:difficulty==3?2:0;    /* The way modifiers147.c keeps it */
    FN(W(0x2700000,8),void)();
    /* The page stays on the lower screen, so the first three lines move to its own map. */
    now.time=0,now.shown=ALL;
    move(1);
    for(u32 i=0;i<6*32*2;i+=2)if((i>>1&31)<WIDE)H(SUB+0x6000+now.flip*0x800+10*64+4,i)=H(LAYER,i);
    W(SCREEN2,0)&=~0x2200;
    W(SCREEN2,0x14)=0;
    disarm(creator);
    FN(0x021855dc,u8*,u32)(creator,WINGS);
}
/* A few pictures after finish() the game puts its empty background on the upper screen, wherever the layers are.
 * They only go back right before that, or the creator's own list would show again. */
USED void closed(void){
    if(!now.creator)return;
    now.creator=0;
    H(SCREEN,0xa)=now.back,H(SCREEN,0xc)=now.letters;
    W(SCREEN,0)=now.screen;
}
USED void step(u8 *creator){
    u32 page=now.page,value=now.at[page],to=page,fast=now.at[TALK],more=now.shown<ALL;
    if(more)now.shown+=fast?fast==1?30:ALL:10;
    now.time++;
    move(more);
    act(creator);
    if(B(0x02114e54,0x55)){
        int x,y;
        FN(0x02012a94,u32,int*,int*)(0x02114e54,&x,&y);
        if(y>=54&&y<82){
            int wide=choices[page]==5?42:choices[page]==4?54:70;
            for(u32 n=0;n<choices[page];n++)if(x>=23+wide*(int)n&&x<23+wide*(int)(n+1))value=n;
        }else if(y>=166&&y<188)to+=x>=140&&x<198?1:x>=198&&x<240&&page?-1:0;
        else if(y>=6&&y<26&&x>=184&&(u32)(x-184)>>4<page)to=(x-184)>>4;
    }else if(PRESSED(0x401))to++;
    else if(PRESSED(2))to-=page!=0;
    else if(PRESSED(0x20))value-=value!=0;
    else if(PRESSED(0x10))value+=value+1<choices[page];
    if(to==page&&value==now.at[page])return;
    SOUND();
    now.at[page]=value;
    if(to==PAGES){finish(creator);return;}
    now.page=to;
    show();
}
USED __attribute__((section(".start"))) const u32 api[]={(u32)start,(u32)step,(u32)closed};
