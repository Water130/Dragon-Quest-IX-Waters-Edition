/* What the guests on the inn's upper floors say about themselves. See inn_guests.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define USED __attribute__((used))
#define GAME W(0x0200f3a0,0)
enum {GUESTS=0x020fbc30,END=GUESTS+30*232,SIZE=232,OURS=0x58d9,LENGTH=10,
      NEW=1<<27,OLD=1<<28};                         /* Two bits the game doesn't use. Older builds set both for every guest. */

USED void guests(void);
USED const char *pick(u32 woman,u32 count,u32 self);
__attribute__((section(".start"),used)) static const void *const api[]={guests,pick};

/* From the titles a player can choose, as far above 800, all with a word for men and one for women, 100 further on:
 * dreamer, musician, explorer, nurse, charmer, poet, angel, free agent, researcher, baddie, artist, faerie, sportsperson,
 * composer, demon, bodybuilder */
static const u8 titles[16]={28,12,18,14,43,11,47,8,17,45,9,46,10,51,48,39};
extern const char names[5][2][32][9];               /* English, French, German, Italian, Spanish, each for men and for women */

static u32 language(void){
    u32 n=((u32(*)(u32))0x0200fb10)(GAME)-1;
    return n<5?n:0;
}
/* The number in the save every guest of ours has, as in reputation58.c. The last 14 bits count the guests. */
static u32 save(void){
    u32 s=GAME+0x7500,v=H(s,-2)^(u32)H(s,0)<<16^H(s,2);
    v^=v>>16;v*=0x7feb352d;v^=v>>15;v*=0x846ca68b;
    return (v^v>>16)>>14;
}
static u8 letter(char c){return c?c>='a'?c-'a'+44:c-'A'+18:0;}
static void write(u32 p,const char *s){for(u32 i=0;i<LENGTH;i++){B(p,i)=letter(*s);if(*s)s++;}}
static u32 taken(const char *s,u32 self){
    for(u32 p=GUESTS;p<END;p+=SIZE){
        u32 i=0;
        if(W(p,16)<4||p==self)continue;
        while(s[i]&&B(p,i)==letter(s[i]))i++;
        if(!s[i]&&!B(p,i))return 1;
    }
    return 0;
}
/* A name nobody else in the inn has. At most 30 guests stay there, and there are 32 names. */
USED const char *pick(u32 woman,u32 count,u32 self){
    const char (*list)[9]=names[language()][woman];
    while(taken(list[count&31],self))count++;
    return list[count&31];
}
/* Older builds put names together from two halves. Those on -a, -ine, -is and -yn are for women. */
static u32 female(u32 p){
    u32 n=0;
    while(n<LENGTH&&B(p,n))n++;
    u32 last=B(p,n-1),before=B(p,n-2);
    return last==44||(last==48&&before==57)||(last==62&&before==52)||(last==57&&before==68);
}
/* Runs with the reputation, which has just added new guests, and settles each one once. Their count decides, so the guests in an
 * older save get the same as new ones would. */
USED void guests(void){
    u32 mine=save();
    for(u32 p=GUESTS;p<END;p+=SIZE){
        u32 count=W(p,20)&0x3fff,woman=B(p,46)&1,now=W(p,108),title;
        if(W(p,16)<4||H(p,24)!=OURS||W(p,20)>>14!=mine||!(now&NEW))continue;
        if(now&OLD&&female(p)!=woman){
            const char *s=pick(woman,count,p);
            write(p,s);
            if(B(p,11)&128)write(p+81,s);           /* The treasure map they still have */
        }
        /* One has their vocation as a title, the next one something from the list */
        title=(count^mine)&1?700+(B(p,12)&15)+50*woman:800u+titles[((count>>1)+mine)&15]+100*woman;
        H(p,76)=title;
        W(p,112)=(W(p,112)&~(0x7ffu<<19))|title<<19;
        W(p,108)=(now&~(OLD|NEW|0x1fu<<21))|(((count+(count>>3)+(mine>>3))&7)*2+woman)<<21|woman<<25;
    }
}
