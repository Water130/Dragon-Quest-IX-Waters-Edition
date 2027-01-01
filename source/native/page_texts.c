/* The Spells and Abilities pages of Attributes say what the chosen line does and what it costs, like the lists in battle. See
 * page_texts.py for the places.
 *
 * This is behind the menu's own code, in the same overlay, so it's only there while the menu is. The game draws the page with
 * all names first, then paint() adds the line and the text below them. The hand is the one from the field's menu: its picture
 * stays in memory all the time, but not in the one of this screen's sprites. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef signed short s16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define V(p) (*(volatile u32*)(p))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))

/* What the menu shows: the vocation they have, how many vocations or pages there are, the page, the vocation's place in the
 * list below, the page's number, and whose it is */
#define S 0x21707e8
enum {BUSY=0,NOW=2,FIRST=3,VOCATIONS=5,PAGES=6,PAGE=7,PLACE=8,NUMBER=0xb,WHO=0x1c};
#define VOCATION(place) W(0x2170854,4*(place))
#define TREES 0x2170b90                         /* Seven skills for each, up to one below 0 */
#define TREE(name) W(0x216fe90,4*(name))        /* The trees in the order of their names, from 1 on */
enum {SPELLS=0x65,ABILITIES=0x66};
enum {WINDOW=3,TEXTS=6,LEFT=0xd,ROW=0xf,TITLE_LINE=0x64,NAMES=0x19f,SPELL_NAMES=63,MAX_MP=54};    /* Numbers of the menu's parts and texts */
enum {GREY=3,BLUE=7,WHITE=15};
enum {LEVELS=0x16c,MP=0x1e};                    /* In a person */
enum {UP=0x40,DOWN=0x80,KEYS=0x2114e30};
/* The same as in page_texts.py: eight lines, and the middle line ends at the one above the text */
enum {SIDE=8,ROWS=2*SIDE,HEIGHT=12,SPELLS_TOP=21,ABILITIES_TOP=35,LINE=121,END=161,RIGHT=253};
enum {TEXT_X=8,TEXT_Y=123,TEXT_WIDTH=244,LAST_Y=147,MIDDLE=128,MP_END=247,FONT=10};
static const u8 HAND_X[]={2,129};
enum {NONE=255,ALL=255,KERPLUNK=40,LEAST=20};    /* Kerplunk and Magic Burst take all MP, and Kerplunk needs 20 */
enum {OWN=956,OWN_END=968,ORIGINAL=4};          /* The abilities of Reimagined are in the trees with the move's number */

/* The console divides */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}

#include "page_texts.inc"                       /* spell_moves, skill_moves and costs */
extern const u8 spells[];                       /* Vocation, spell and level, up to a 0. Those of the difficulty, see difficulty156.c */
extern volatile u8 visit[];                     /* And the host's difficulty for a visitor, see there too */

static struct {u8 part,x,y;u16 move;} rows[ROWS];
static struct {u8 ready,blue_x,mp_x;char words[160],blue[56],mp[12];} texts[ROWS];
static u32 count,at,drawn=NONE,second,turned,filled;
static u32 look,since,held,touched;

static u32 game(void){return FN(0x200f398,void)();}
static u32 who(void){return FN(0x200ff2c,u32,u32)(game(),W(S,WHO));}
static u32 parts(u32 menu){return FN(0x21849c8,u32)(menu);}
static u32 find(u32 list,u32 number){return FN(0x21f6880,u32,u32)(list,number);}
static u32 ours(void){u32 page=B(S,PAGE);return count&&(page==SPELLS||page==ABILITIES);}

/* How many spells they know with the vocation there, and how many pages those need */
static u32 known(u32 place){
    u32 n=0,v=VOCATION(place),x=who();
    if(x)for(const u8 *s=spells;*s;s+=3)n+=*s==v&&s[2]&&s[2]<=H(W(x,0x150),LEVELS+2*v);
    return n;
}
static u32 pages(u32 place){return known(place)>ROWS?2:1;}
static u32 next(u32 menu,u32 whose,u32 place,u32 right){return FN(0x215e9dc,u32,u32,u32,u32)(menu,whose,place,right);}

/* Left and Right on the Spells page: the other page of the same vocation, or the next vocation. Going back, that starts with its last one. */
USED u32 turn(u32 menu,u32 whose,u32 place,u32 right){
    turned=1;
    if(second!=right&&(!right||pages(place)>1)){second=right;return place;}
    place=next(menu,whose,place,right);
    second=!right&&pages(place)>1;
    return place;
}

/* A text goes from the file into two lines that are as wide as the page, and the blue part into the one below */
static u32 width(const char *text){return FN(0x20420f8,const char*,u32)(text,FN(0x20421a0,u32)(FONT));}
static void convert(const char *from,char *to,u32 wide){
    FN(0x2046618,u32,u32,const char*,char*,u32,u32,u32)(FN(0x20421b0,void)(),FONT,from,to,wide,0,0);
}
static u32 mode(void){
    u32 now=visit[0]?visit[1+7]:*(volatile u8*)0x27cffc7;
    return now-ORIGINAL<2;
}
/* What battle shows. The move's record is only in memory there, so this reads it from the file, which is another one in some
 * difficulties. So its place can be one of a few. */
static u32 price(u32 move){
    u32 file[19],record[3]={0},person=who(),mp,base=ALL+1;
    const place *from=costs;
    while(from->move!=move)if(!(from++)->move)return 0;
    FN(0x20d8a58,u32*)(file);
    if(FN(0x20d8ba4,u32*,const char*,u32)(file,from->second?"data/prm/actdt_b.gp2":"data/prm/actdt_a.gp2",0))
        for(u32 i=0;i<PLACES&&base>ALL;i++){
            FN(0x20d8af8,u32*,u32)(file,from->at[i]);
            FN(0x20d8c88,u32*,u32*,u32)(file,record,sizeof record);
            if((record[1]&4095)==move)base=record[2]&255;
        }
    FN(0x20d8b5c,u32*)(file);
    mp=H(W(person,0x150),MP);
    if(move==KERPLUNK&&mp<LEAST)return LEAST;
    return base>=ALL?mp:FN(0x20dd2a0,u32,u32)(person,base);
}
static void load(u32 menu){
    static char raw[256],words[2][256];
    char *to=words[0],*end;
    const char *from=raw;
    if(texts[at].ready)return;
    FN(0x20dd050,u32,char*)(rows[at].move,raw);
    words[1][0]=0;
    while(*from){
        if(from[0]=='<'&&from[1]=='P'&&from[2]=='L'){           /* <PLTT=7> and <PLTT=15> */
            if(from[6]=='7'){while(to>words[0]&&to[-1]==' ')to--;*to=0;to=words[1];}
            while(*from++!='>');
        } else {
            char c=*from++;
            if(c=='\n')c=' ';
            if(c!=' '||(to!=words[0]&&to!=words[1]&&to[-1]!=' '))*to++=c;
        }
    }
    *to=0;
    convert(words[0],texts[at].words,TEXT_WIDTH);
    convert(words[1],texts[at].blue,1024);
    texts[at].blue_x=MIDDLE-width(texts[at].blue)/2;
    /* "MP" or "PM", out of the name of their most, then the number */
    to=texts[at].mp;
    from=(const char*)FN(0x2072a78,u32,u32)(FN(0x21fa598,u32)(find(parts(menu),TEXTS)),MAX_MP);
    while(from[1]&&!((from[0]=='M'&&from[1]=='P')||(from[0]=='P'&&from[1]=='M')))from++;
    *to++=*from++,*to++=*from,*to++=' ';
    u32 n=price(rows[at].move);
    end=to+(n>99?3:n>9?2:1);
    for(*(to=end)=0;to[-1]!=' ';n/=10)*--to='0'+n%10;
    texts[at].mp_x=MP_END-width(texts[at].mp);
    texts[at].ready=1;
}

static void start(u32 menu){
    at=0;drawn=NONE;
    for(u32 i=0;i<ROWS;i++)texts[i].ready=0;
    if(count)load(menu);
}
static void row(u32 part,u32 column,u32 line,u32 top,u32 move){
    rows[count].part=part;rows[count].x=column;rows[count].y=top+HEIGHT*line;rows[count++].move=move;
}

/* The names of a vocation's spells. The game's own code only has room for 20. */
USED u32 fill(u32 menu){
    u32 place=B(S,PLACE),v=VOCATION(place),x=who(),n=0,list=parts(menu);
    if(!turned)second=0;
    turned=0;count=0;filled=1;
    if(!x)return 0;
    for(const u8 *s=spells;*s;s+=3){
        if(*s!=v||!s[2]||s[2]>H(W(x,0x150),LEVELS+2*v)||n++/ROWS!=second)continue;
        u32 name=find(list,ROW+count);
        FN(0x215e49c,u32,u32,u32)(menu,ROW+count,SPELL_NAMES+s[1]);
        if(name)FN(W(W(name,0),0xd8),u32,u32)(name,v==B(S,NOW)?WHITE:GREY);
        row(ROW+count,count/SIDE,count%SIDE,SPELLS_TOP,spell_moves[s[1]]);
    }
    return count;
}
/* After the Spells page: a vocation with two pages counts twice */
USED void numbers(u32 menu,u32 number,u32 all,u32 grey){
    u32 place=B(S,FIRST),n=0;
    if(!filled)count=second=turned=0;
    filled=0;
    for(u32 i=B(S,VOCATIONS);i--;place=next(menu,W(S,WHO),place,1)){
        if(place==B(S,PLACE))number=n+second;
        n+=pages(place);
    }
    if(n)all=n;
    B(S,NUMBER)=number;B(S,PAGES)=all;
    FN(0x215f6f4,u32,u32,u32,u32)(menu,number,all,grey);
    start(menu);
}
/* And after the Abilities page */
USED void abilities(u32 menu,u32 number,u32 all,u32 grey){
    u32 list=parts(menu);
    count=0;
    for(u32 column=0;column<2;column++){
        u32 part=find(list,LEFT+column),name=part?H(part,0x38)-NAMES:NONE;
        if(name>=26)continue;
        const s16 *skills=(const s16*)(TREES+22*(TREE(name)-1));
        for(u32 i=0;i<7&&skills[i]>=0;i++){
            u32 skill=skills[i];
            row(ROW+7*column+i,column,i,ABILITIES_TOP,skill-OWN<OWN_END-OWN?skill:skill<SKILLS?skill_moves[mode()][skill]:0);
        }
    }
    FN(0x215f6f4,u32,u32,u32,u32)(menu,number,all,grey);
    start(menu);
}

/* The page's names are in the window, and it isn't on the screen yet */
static void write(u32 window,u32 x,u32 y,const char *text,u32 colour){
    s16 size[2];
    if(*text)FN(0x204f42c,u32,u32,u32,const char*,u32,u32,s16*,s16*,u32)(window+0x20,x,y,text,FONT,colour,size,size+1,0);
}
static void rule(u32 window,u32 colour,u32 y){FN(0x204f924,u32,u32,u32,u32,u32,u32)(window+0x20,colour,2,y,RIGHT,y+1);}
USED void paint(u32 window,u32 menu){
    if(H(window,6)!=WINDOW||!ours())return;
    u32 line=find(parts(menu),TITLE_LINE),colour=line?B(line,0x2e):WHITE;
    rule(window,colour,LINE);
    if(B(S,PAGE)==SPELLS)rule(window,colour,END);
    H(window,0xd4)=H(window,0x10c)+FONT;H(window,0xd6)=H(window,0x10e)+FONT;
    write(window,TEXT_X,TEXT_Y,texts[at].words,WHITE);
    write(window,texts[at].blue_x,LAST_Y,texts[at].blue,BLUE);
    write(window,texts[at].mp_x,LAST_Y,texts[at].mp,WHITE);
    drawn=at;
}
/* The hand is where the chosen line's small icon would be */
USED int icon(u32 window,const char *text,u32 part){
    if(ours()&&H(part,6)==rows[at].part)return -1;
    return ((int(*)(u32,const char*))0x2790390)(window,text);
}

static void hand(void){
    static const u8 TIMES[]={8,6,8,6,8,6};
    enum {TILE=444,COLOURS=9,ENTRY=127,VBLANKS=0x27ffc3c};
    u32 picture=W(W(0x20f33d8,0),0x30),now=V(VBLANKS);
    if(W(picture,0)!=0x5f6a626f||W(W(0x20f33d8,0),0x34)!=0x670)return;     /* obj_ */
    if(now-since>60)since=now;
    while(now-since>=TIMES[look])since+=TIMES[look],look=look==5?0:look+1;
    for(u32 i=0;i<32;i++)V(0x6600000+32*TILE+4*i)=W(picture,0x270+128*look+4*i);
    for(u32 i=0;i<8;i++)V(0x5000600+32*COLOURS+4*i)=W(picture,0x5e8+4*i);
    u32 sprite=0x21056b4+8*ENTRY;
    H(sprite,0)=rows[at].y-2;H(sprite,2)=1<<14|HAND_X[rows[at].x];H(sprite,4)=COLOURS<<12|TILE;
}
static u32 down(u32 key){return FN(0x2012440,u32,u32)(KEYS,key);}
static void choose(void){
    u32 pen=W(0x20fb3cc,0),to=at,touch=H(pen,0x24);
    for(u32 key=UP;key<=DOWN;key<<=1){
        u32 now=0,passed=FN(0x2010218,u32)(game());
        if(FN(0x2012454,u32,u32)(KEYS,key))now=1,held=500;
        else if(down(key)){if(held<passed)now=1,held=100;else held-=passed;}
        if(now)to=key==UP?(to?to:count)-1:to+1==count?0:to+1;
    }
    if(touch&&!touched)for(u32 i=0;i<count;i++)
        if(H(pen,0x22)+1u-rows[i].y<HEIGHT&&H(pen,0x20)-HAND_X[rows[i].x]<122u)to=i;
    touched=touch;
    at=to;
}
/* The figure on the other screen asks for Up and Down on every picture, to get closer and further away. It doesn't here. */
USED u32 keys(u32 from,u32 key,u32 menu){
    u32 page=B(S,PAGE);
    if(page!=SPELLS&&page!=ABILITIES)return FN(0x2012440,u32,u32)(from,key);
    if(key==UP&&count){
        if(!B(S,BUSY))choose();
        hand();
        u32 window=FN(0x215e4c0,u32,u32)(menu,WINDOW);
        if(drawn!=at&&!B(S,BUSY)&&window&&FN(0x204c7f0,u32)(window+0x20)){
            load(menu);
            FN(0x21f809c,u32,u32)(window,menu);
        }
    }
    return 0;
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)turn,(u32)fill,(u32)numbers,(u32)abilities,(u32)paint,(u32)icon,(u32)keys};
