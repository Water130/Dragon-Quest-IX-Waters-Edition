/* Lower-screen port of the game's HP recovery pop-up.
 * cloud104.h is generated locally from the input ROM's battle sprites.
 * The underlying HUD refresh resets BG3 priority each time it draws.
 */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#include "cloud104.h"

typedef struct {
    u32 remaining, actor;
    const u32 *record;
    u32 top;
    volatile u16 *map;
    u32 fresh, hp, count;
    u8 digit[4];
} Popup;
#define state ((Popup *)0x027c9500)
#define screen (*(volatile u32 *)0x04001000)
#define bg3 (*(volatile u16 *)0x0400100e)
#define mapbase ((volatile u16 *)0x0620b800)
#define tiles ((volatile u32 *)0x0620b600)
#define pal ((volatile u16 *)0x050004b2)
#define ENTRY (0x5000+432)
#define raster ((u8 *)0x027c9600)

void prepare(u32 y, u32 hp) {
    u32 n=0;
    for (unsigned j=0; j<4; j++) {
        unsigned d=0;
        while (hp>=places[j]) { hp-=places[j]; ++d; }
        if (d || n) state->digit[n++]=(u8)d;
    }
    state->count=n;
}

static void erase(volatile u16 *map) {
    for (int j=0; j<16; j++) {
        volatile u16 *m=map+(j/4)*32+(j%4);
        if (*m==ENTRY+j) *m=256;
    }
}

static void draw(int age,int dy) {
    /* Precomputed source indices follow the original damped spring.
     * Each row starts on an eight-pixel boundary or four pixels below it.
     * Limit the bounce to this actor's 28-pixel card. */
    const u8 *xy=sample[age];
    for (int y=0;y<32;y++) {
        const u8 *src=puff+32*xy[(y+34-dy)&31];
        for (int x=0;x<32;x++) raster[y*32+x]=src[xy[x]];
    }
    /* Original left-to-right digit delay, pop and settling. */
    for (int i=0;i<state->count;i++) {
        int phase=age-3*i;
        if (phase<0) break;
        unsigned zoom=phase<5?pulse[phase]:0;
        int w=8+zoom*2, h=12+zoom*3;
        int x0=16-(int)state->count*4+8*i-(int)zoom;
        int y0=dy+13-(h>>1);
        const u8 *d=digits[state->digit[i]];
        for (int y=0;y<h;y++) {
            const u8 *line=d+8*sy[zoom][y];
            for (int x=0;x<w;x++) {
                int px=x0+x;
                u8 color=line[sx[zoom][x]];
                if (color && (unsigned)px<32) raster[(y+y0)*32+px]=color;
            }
        }
    }
    /* Use the seven unused entries at the end of the buff badge palette.
     * Apply the original fade only to our colours. Upload full words to VRAM. */
    for (int i=0;i<7;i++) pal[i]=fade[age<25?0:age-24][i];
    for (int j=0;j<128;j++) {
        const u8 *row=raster+(j/32)*256+((j/8)&3)*8+(j&7)*32;
        u32 word=0;
        for (int k=7;k>=0;k--) word=(word<<4)|row[k];
        tiles[j]=word;
    }
}

void animate(void) {
    Popup *p=state;
    volatile u16 *prev=p->map;
    if (!p->remaining && !prev) return;
    if (bg3!=0x170a && (screen&0x800)) {
        /* The buff pop-up owns and rebuilds the map while open. */
        p->remaining=0; p->map=0; return;
    }
    if (!p->remaining || p->remaining>29 || !(screen&0x800) ||
        p->record[0x4c/4]!=p->actor || p->record[0x48/4]!=p->top ||
        p->top>164 || (p->record[0x24/4]&4)) {
        if (prev && (bg3==0x170a || bg3==0x1708)) {
            erase(prev);
            for (int j=0;j<7;j++) pal[j]=0;
        }
        p->remaining=0; p->map=0; return;
    }
    volatile u16 *map=mapbase+32*(p->top>>3)+3;
    if (prev && prev!=map) erase(prev);
    draw(29-p->remaining,p->top&7);
    /* Show the effect in front of the bottom line of the card. The
     * normal HUD writes 0x170a again before every call to animate. */
    bg3=0x1708;
    for (int j=0;j<16;j++) {
        volatile u16 *cell=map+(j/4)*32+j%4;
        if (*cell==256) *cell=ENTRY+j;
    }
    p->map=map;
    p->fresh=0;
    --p->remaining;
}
