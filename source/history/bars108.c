/* Reward widget only. No actor, save, language or XP bank writes.
 * Calls the existing award-independent gauge routine and its shared SFX.
 * Metadata is cleared for all twelve lanes when the widget opens. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct {u32 start,current,goal,table,level,increment,width,hold;} Gauge;
typedef struct {u8 first,last,shown,empty;} Lane;
#define META ((Lane*)0x27c5f00)
#define GREEN ((Gauge*)0x23d4730)
#define BLUE ((Gauge*)0x27cc200)
#define FN(addr,...) ((u32(*)(__VA_ARGS__))(addr))
#define KEEP __attribute__((used,noinline))
static u32 threshold(Gauge*g,u32 level){
    const u8 *p=(const u8*)g->table+3*(level-1);
    return p[0]|(p[1]<<8)|(p[2]<<16);
}
static u32 levelFor(Gauge*g,u32 xp){
    u32 a=1,b=100;
    while(a+1<b){
        u32 v=(a+b)>>1;
        if(threshold(g,v)<=xp)a=v;else b=v;
    }
    return a;
}
KEEP void init108(u32 widget){
    FN(0x27b1ee4,u32)(widget);
    u32 rows=*(u32*)0x23d4718;
    for(u32 j=0;j<12;j++){
        Lane *s=META+j;
        *s=(Lane){0,0,0,0};
        u32 i=j<6?j:j-6;
        Gauge *g=(j<6?GREEN:BLUE)+i;
        if(i>=rows||!g->table||g->start>=g->goal)continue;
        u32 first=levelFor(g,g->start),last=levelFor(g,g->goal);
        if(first!=g->level){
            g->level=first;
            FN(0x23d3680,Gauge*,u32)(g,0);
        }
        if(last>first){s->first=first;s->last=last;}
    }
}
static u32 one(Gauge *g,Lane *s,u32 animate){
    if(animate&&s->empty){
        --s->empty;
        return 0;
    }
    u32 was=g->level;
    u32 done=FN(0x23d35a0,Gauge*,u32)(g,animate);
    if(!animate||!s->last)return done;
    // The full gauge must be displayed for each threshold. Resume exactly
    // at that threshold before taking any XP into the next level.
    if(g->level!=was){
        if(g->level==99){
            g->width=72;
            return 1;
        }
        if(g->level<s->last){
            g->current=threshold(g,g->level);
            g->width=0;
            s->empty=3;
        }
    }
    if(g->hold&&g->width==72&&s->last>s->first+1)
        s->shown=g->level+1-s->first;
    return done&&g->level>=s->last;
}
KEEP u32 progress108(Gauge*g,u32 animate){
    u32 i=((u32)g-(u32)GREEN)>>5;
    if(i>=6)return FN(0x23d35a0,Gauge*,u32)(g,animate);
    u32 a=one(g,META+i,animate);
    if(!BLUE[i].table)return a;
    u32 b=one(BLUE+i,META+i+6,animate);
    return a&&b;
}
// 3x5 glyphs. Each number sits just left of its own frame.
// The guard protects very wide names. No glyph ever touches the bar.
static const u16 digits[]={0x7b6f,0x2c97,0x73e7,0x73cf,0x5bc9,0x79cf,0x79ef,0x7249,0x7bef,0x7bcf,0x5d0};
static inline u8 *pixel(u8 *base,u32 pitch,u32 x,u32 y){
    return base+32*((x>>3)+pitch*(y>>3))+4*(y&7)+((x&7)>>1);
}
static void count(u8*base,u32 pitch,u32 y,u32 ink,u32 n){
    if(!n||n>98)return;
    u32 tens=0;
    while(n>=10){n-=10;++tens;}
    u32 x0=tens?70:74;
    for(u32 j=0;j<5;j++)for(u32 x=x0;x<81;x++){
        u8 c=(*pixel(base,pitch,x,y+j)>>((x&1)*4))&15;
        if(c!=ink&&c!=1&&c!=0)return;
    }
    for(u32 j=0;j<5;j++)for(u32 x=x0;x<81;x++){
        u32 ch=x<x0+4?10:x<78?tens:n;
        u32 k=(x-x0)&3;
        u32 on=k!=3&&(digits[ch]&(1u<<(14-3*j-k)));
        u8*p=pixel(base,pitch,x,y+j);
        u32 shift=(x&1)*4;
        *p=(*p&~(15<<shift))|((on?ink:1)<<shift);
    }
}
KEEP void paint108(u32 win,u32 rows){
    FN(0x27b2274,u32,u32)(win,rows);
    u8*base=*(u8**)(win+8);
    u32 pitch=*(u16*)(win+0xa8);
    if(!base||pitch<20||pitch>64||rows>6)return;
    for(u32 i=0;i<rows;i++){
        u32 both=BLUE[i].table!=0;
        u32 y=22+20*i-2*both;
        count(base,pitch,y,5,META[i].shown);
        if(both)count(base,pitch,y+7,7,META[i+6].shown);
    }
}
