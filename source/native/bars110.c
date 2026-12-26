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
KEEP void init110(u32 widget){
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
KEEP u32 progress110(Gauge*g,u32 animate){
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
#include "badges110.h"
#if BUILD >= 149    /* Thumb, to make room */
#pragma clang attribute push(__attribute__((target("thumb"))), apply_to = function)
#endif
// Six scanlines per glyph. The ten digit shapes match the native EXP
// amount, including the flat 4 and the asymmetric 1.
static const u32 font[]={
    0x19294a4c,0x1842108e,0x3822221e,0x3826085c,0x214a53c4,
    0x3d0e085c,0x190e4a4c,0x3c221108,0x19264a4c,0x1929384c,
    0x2108421e,0x118a944,0x10,0x0427c84
};
static inline u8 *pixel(u8 *base,u32 pitch,u32 x,u32 y){
    return base+32*((x>>3)+pitch*(y>>3))+4*(y&7)+((x&7)>>1);
}
static inline void set(u8 *base,u32 pitch,u32 x,u32 y,u32 ink){
    u8 *p=pixel(base,pitch,x,y);
    u32 shift=(x&1)*4;
    *p=(*p&~(15<<shift))|(ink<<shift);
}
static __attribute__((noinline)) void glyph(u8 *base,u32 pitch,u32 x,u32 y,u32 code,u32 ink){
    u32 bits=font[code];
    for(u32 j=0;j<6;j++){
        for(u32 k=0;k<5;k++){
            if(bits&0x20000000)set(base,pitch,x+k,y+j,ink);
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
    // 48 interior pixels. Preserve the two borders and the untouched
    // right-hand EXP column even on the longest awards.
#if BUILD >= 149    /* The same number. Thumb has no short way to divide. */
    u32 end=1+((pixels*48+36)*233017>>24);
#else
    u32 end=1+(pixels*48+36)/72;
#endif
    if(pixels&&end<2)end=2;
    if(pixels<72&&end>48)end=48;
    u32 *r=(u32*)pixel(base,pitch,112,y);
    for(u32 i=0;i<56;i+=8,r+=8){
        u32 fill=i>=end?0:end-i>=8?~0u:(1u<<(4*(end-i)))-1;
        u32 v=0x11111111u|(ink*0x11111111u&fill);
        if(!i)v=(v&~15u)|3;
        if(i==48)v=(*r&~255u)|(v&15u)|0x30;
        *r=v;
    }
}
static void lane(u8 *base,u32 pitch,u32 y,u32 j,Gauge*g,u32 ink){
    Lane s=META[j];
    if(!s.first)return;
    for(u32 i=0;i<3;i++)line(base,pitch,y+2+i,ink,g->width);
#if BUILD < 149
    // The table belongs to this particular gauge, even after swapping
    // vocations or reordering the party. Use no actor or save offsets.
    u32 delta=g->table-0x23d3900u;
    if(delta<12*300){
        const u32 *badge=badges[delta/300];
        for(u32 r=0;r<8;r++)*(u32*)pixel(base,pitch,64,y+r)=badge[r];
    }
#endif
    ++y;
#if BUILD >= 149
    // One pixel over for the wider icons, except from level 10 or more with +10 or more.
    u32 x=s.first<10||s.last<s.first+10;
#else
    const u32 x=0;
#endif
    glyph(base,pitch,74+x,y,10,15);
    glyph(base,pitch,78+x,y,11,15);
    glyph(base,pitch,84+x,y,12,15);
    number(base,pitch,(s.first>9?91:86)+x,y,s.first,15);
    if(s.shown){
        // Erase the previous counter before +9 becomes +10.
        for(u32 r=0;r<6;r++){
            u32 *p=(u32*)pixel(base,pitch,96,y+r);
            p[0]=p[8]=0x11111111;
        }
        u32 plus=s.shown<10?97:96;
        glyph(base,pitch,plus,y,13,ink);
        number(base,pitch,s.shown<10?103:107,y,s.shown,ink);
    }
}
#if BUILD >= 149
/* The skill point page's 9x9 icons (SMALL149 in mod.py), without the empty line above or below. */
static __attribute__((noinline)) void icon(u8 *base,u32 pitch,u32 y,u32 j,Gauge*g){
    static const u8 inks[]={2,15,1,3,4,3,6,7,8,9,10,11,12,13,14,15};
    if(!META[j].first)return;
    // The table belongs to this particular gauge, even after swapping
    // vocations or reordering the party. Use no actor or save offsets.
    u32 table=0x23d3900;
    for(u32 i=1;i<13;i++,table+=300){
        if(g->table!=table)continue;
        for(u32 r=0;r<8;r++)
            for(u32 x=0;x<9;x++){
                if(!(x&7)&&(!r||r==7))continue;    // Round corners
                u32 ink=*pixel((u8*)0x27ae800+128*i,2,x,r+(i==3))>>4*(x&1)&15;
                set(base,pitch,64+x,y+r,i==6&&ink==9?5:inks[ink]);    // The Minstrel's red
            }
    }
}
/* Columns 8 and 9 of the window have nothing but the icons and the start of "Lv.", so their tiles get
 * palette 14, where only the first four colours are in use. White is 15 there too, but the window's
 * background is 2, not 1. The game fills in the window's map after the first pictures, so the icons
 * wait for that, and then they're drawn once. */
static void column(u32 win,u8 *base,u32 pitch,u32 rows){
    static const u16 colours[]={    // From 4
        0x4631,0x2091,0x08aa,0x1152,0x265a,0x09d5,0x351c,0x3f9f,0x65a6,0x7ef0,0x2228,0x7fff};
    u16 *map=*(u16**)(win+0xd4);
    if(!map||!map[pitch*2+8]||map[pitch*2+8]>>12)return;
    *(u16*)(win+0xc2)=0xffff;    // Every tile has its own palette
    for(u32 i=0;i<12;i++)((volatile u16*)0x50005c8)[i]=colours[i];
    for(u32 r=2;r<=(20*rows+14)>>3;r++){
        u32 *tile=(u32*)(base+32*(8+pitch*r));
        for(u32 i=0;i<16;i++)tile[i]=r==2&&!(i&7)?~0u:0x22222222;    // The line under the title
        map[pitch*r+8]|=14<<12;
        map[pitch*r+9]|=14<<12;
    }
    for(u32 i=0;i<rows;i++){
        u32 dual=BLUE[i].table!=0;
        u32 y=20*i+(dual?18:22);
        icon(base,pitch,y,i,GREEN+i);
        if(dual)icon(base,pitch,y+9,i+6,BLUE+i);
    }
}
#pragma clang attribute pop
#endif
static void frame(u32 list,u32 y){
    FN(0x2041bbc,u32,u32,u32,u32,u32,u32)(list,3,112,y+1,50,5);
    FN(0x2041bbc,u32,u32,u32,u32,u32,u32)(list,1,113,y+2,48,3);
}
KEEP void row110(u32 list,u32 i){
    if(i>=6)return;
    u32 dual=BLUE[i].table!=0;
    u32 y=20*i+(dual?18:22);
    frame(list,y);
    if(dual)frame(list,y+9);
}
KEEP void paint110(u32 win,u32 rows){
    u8 *base=*(u8**)(win+8);
    u32 pitch=*(u16*)(win+0xa8);
    if(!base||pitch<20||pitch>64||rows>6)return;
#if BUILD >= 149
    column(win,base,pitch,rows);
#endif
    for(u32 i=0;i<rows;i++){
        u32 dual=BLUE[i].table!=0;
        u32 y=20*i+(dual?18:22);
        lane(base,pitch,y,i,GREEN+i,5);
        if(dual)lane(base,pitch,y+9,i+6,BLUE+i,7);
    }
}
