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
KEEP void init109(u32 widget){
    FN(0x27b1ee4,u32)(widget);
    u32 rows=*(u32*)0x23d4718;
    for(u32 j=0;j<12;j++){
        Lane *s=META+j;
        *s=(Lane){0,0,0,0};
        u32 i=j<6?j:j-6;
        Gauge *g=(j<6?GREEN:BLUE)+i;
        if(i>=rows||!g->table)continue;
        u32 first=levelFor(g,g->start),last=levelFor(g,g->goal);
        if(first!=g->level){
            g->level=first;
            FN(0x23d3680,Gauge*,u32)(g,0);
        }
        s->first=first;
        if(last>first)s->last=last;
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
    if(g->hold&&g->width==72&&s->last>s->first)
        s->shown=g->level+1-s->first;
    return done&&g->level>=s->last;
}
KEEP u32 progress109(Gauge*g,u32 animate){
    u32 i=((u32)g-(u32)GREEN)>>5;
    if(i>=6)return FN(0x23d35a0,Gauge*,u32)(g,animate);
    u32 a=one(g,META+i,animate);
    if(!BLUE[i].table)return a;
    u32 b=one(BLUE+i,META+i+6,animate);
    return a&&b;
}
/* The labels use the compact Lv. notation in both locales. A row is
 * twenty pixels tall. Reserve the complete bonus column from the start
 * so no names, bars or native EXP strings move during the presentation. */
static const u32 font[]={
    0x6999996,0x2622227,0x691248f,0xe11611e,0x1359f11,
    0xf88e11e,0x688e996,0xf112244,0x6996996,0x6997116,
    0x888888f,0,0x0000008,0x0027200
};
static inline u8 *pixel(u8 *base,u32 pitch,u32 x,u32 y){
    return base+32*((x>>3)+pitch*(y>>3))+4*(y&7)+((x&7)>>1);
}
static inline void set(u8 *base,u32 pitch,u32 x,u32 y,u32 ink){
    u8 *p=pixel(base,pitch,x,y);
    u32 shift=(x&1)*4;
    *p=(*p&~(15<<shift))|(ink<<shift);
}
static void glyph(u8 *base,u32 pitch,u32 x,u32 y,u32 code,u32 ink){
    u32 bits=font[code];
    for(u32 j=0;j<7;j++){
        for(u32 k=0;k<4;k++){
            if(bits&0x8000000)set(base,pitch,x+k,y+j,ink);
            bits<<=1;
        }
    }
}
static void number(u8*base,u32 pitch,u32 x,u32 y,u32 value,u32 ink){
    u32 tens=0;
    while(value>=10){value-=10;++tens;}
    if(tens)glyph(base,pitch,x-5,y,tens,ink);
    glyph(base,pitch,x,y,value,ink);
}
static void line(u8 *base,u32 pitch,u32 y,u32 ink,u32 pixels){
    // x 104..157, 52px inside the two border pixels. Scale only the
    // picture. The animation keeps all 72 steps of the original meter.
    u32 end=1+(pixels*52+36)/72;
    if(pixels&&end<2)end=2;
    if(pixels<72&&end>52)end=52;
    u32 *r=(u32*)pixel(base,pitch,104,y);
    for(u32 i=0;i<56;i+=8,r+=8){
        u32 fill=i>=end?0:end-i>=8?~0u:(1u<<(4*(end-i)))-1;
        u32 v=0x11111111u|(ink*0x11111111u&fill);
        if(!i)v=(v&~15u)|3;
        if(i==48)v=(*r&0xff000000)|(v&0xfffff)|0x300000;
        *r=v;
    }
}
static void lane(u8 *base,u32 pitch,u32 y,u32 j,Gauge*g,u32 ink){
    Lane s=META[j];
    if(!s.first)return;
    for(u32 i=0;i<3;i++)line(base,pitch,y+2+i,ink,g->width);
    // Keep digits crisp over the native dark background.
    u32 white=15;
    glyph(base,pitch,66,y,10,white);
    // A five-column v has a single tip even at native resolution.
    for(u32 j=0;j<5;j++){
        u32 k=j>>1;
        set(base,pitch,71+k,y+2+j,white);
        set(base,pitch,75-k,y+2+j,white);
    }
    glyph(base,pitch,77,y,12,white);
    u32 x=s.first>9?84:79;
    number(base,pitch,x,y,s.first,white);
    if(s.shown){
        u32 plus=s.shown<10?91:88;
        for(u32 i=0;i<7;i++)for(u32 k=88;k<102;k++)set(base,pitch,k,y+i,1);
        if(s.shown<10){
            for(u32 j=0;j<5;j++){
                set(base,pitch,plus+j,y+3,ink);
                set(base,pitch,plus+2,y+1+j,ink);
            }
        }else glyph(base,pitch,plus,y,13,ink);
        number(base,pitch,97,y,s.shown,ink);
    }
}
static void frame(u32 list,u32 y){
    FN(0x2041bbc,u32,u32,u32,u32,u32,u32)(list,3,104,y+1,54,5);
    FN(0x2041bbc,u32,u32,u32,u32,u32,u32)(list,1,105,y+2,52,3);
}
KEEP void row109(u32 list,u32 i){
    if(i>=6)return;
    u32 dual=BLUE[i].table!=0;
    u32 y=20*i+(dual?18:22);
    frame(list,y);
    if(dual)frame(list,y+9);
}
KEEP void paint109(u32 win,u32 rows){
    u8 *base=*(u8**)(win+8);
    u32 pitch=*(u16*)(win+0xa8);
    if(!base||pitch<20||pitch>64||rows>6)return;
    for(u32 i=0;i<rows;i++){
        u32 dual=BLUE[i].table!=0;
        u32 y=20*i+(dual?18:22);
        lane(base,pitch,y,i,GREEN+i,5);
        if(dual)lane(base,pitch,y+9,i+6,BLUE+i,7);
    }
}
