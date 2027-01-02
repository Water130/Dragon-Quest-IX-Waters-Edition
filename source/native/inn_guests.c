/* What the guests on the inn's upper floors say about themselves. See inn_guests.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define USED __attribute__((used))
#define GAME W(0x0200f3a0,0)
enum {GUESTS=0x020fbc30,END=GUESTS+30*232,SIZE=232,OURS=0x58d9,
      NEW=1<<27,OLD=1<<28};                         /* Two bits the game doesn't use. Older builds set both for every guest. */

USED void guests(void);
__attribute__((section(".start"),used)) static const void *const api[]={guests};

/* From the titles a player can choose, as far above 800, all with a word for men and one for women, 100 further on:
 * dreamer, musician, explorer, nurse, charmer, poet, angel, free agent, researcher, baddie, artist, faerie, sportsperson,
 * composer, demon, bodybuilder */
static const u8 titles[16]={28,12,18,14,43,11,47,8,17,45,9,46,10,51,48,39};

/* The number in the save every guest of ours has, as in reputation58.c. The last 14 bits count the guests. */
static u32 save(void){
    u32 s=GAME+0x7500,v=H(s,-2)^(u32)H(s,0)<<16^H(s,2);
    v^=v>>16;v*=0x7feb352d;v^=v>>15;v*=0x846ca68b;
    return (v^v>>16)>>14;
}
/* Runs with the reputation, which has just added new guests, and settles each one once. Their count decides, so the guests in an
 * older save get the same as new ones would. */
USED void guests(void){
    u32 mine=save();
    for(u32 p=GUESTS;p<END;p+=SIZE){
        u32 count=W(p,20)&0x3fff,woman=B(p,46)&1,now=W(p,108),title;
        if(W(p,16)<4||H(p,24)!=OURS||W(p,20)>>14!=mine||!(now&NEW))continue;
        /* One has their vocation as a title, the next one something from the list */
        title=(count^mine)&1?700+(B(p,12)&15)+50*woman:800u+titles[((count>>1)+mine)&15]+100*woman;
        H(p,76)=title;
        W(p,112)=(W(p,112)&~(0x7ffu<<19))|title<<19;
        W(p,108)=(now&~(OLD|NEW|0x1fu<<21))|(((count+(count>>3)+(mine>>3))&7)*2+woman)<<21|woman<<25;
    }
}
