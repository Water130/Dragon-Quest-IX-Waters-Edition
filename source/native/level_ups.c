/* After a battle, the page that says what somebody learned also has what their second vocation learned. See level_ups.py
 * for the places.
 *
 * The game fills a list with the first vocation's spells and abilities.c adds its ability. That list has room for 20, so it
 * stays as it is. What comes after its end is looked up here each time the page asks for the next line. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}

enum {ID=0x568,LEVELS=0x16c,SPELLS=0x910,BYTES=9,GAINED=128,NONE=255};    /* GAINED plus a place is an ability, see abilities.c */
/* What levels93.c keeps of everyone's last battle. In phase 2 the page has shown that the second vocation rose. */
typedef struct {u32 person,first,second,low,high,before,after,points,more,phase;u16 stats[27];} change;
#define CHANGES ((const volatile change*)0x27c7000)
typedef struct {u16 move;u8 vocation,level;} ability;
extern const u8 spells[];                       /* Vocation, spell and level, up to a 0. Those of the difficulty, see difficulty156.c */
extern const ability abilities[];               /* One for each vocation, in order */
extern u8 seen[],is_reimagined[];

static u8 known[6][BYTES],count;                /* Which spells everyone could use before the battle's EXP. How long the game's list is */

/* Somebody is about to get EXP, and no level has changed yet */
USED void before(u32 p){
    u32 id=p?H(p,ID):NONE,row=id-233<2?id-229:id;
    if(row>5||(id>3&&id<233))return;
    u32 from=FN(far(seen),u32)(p);
    for(u32 i=0;i<BYTES;i++)known[row][i]=B(from,SPELLS+i);
}

/* Only what's new: not what they had before, and not what the first vocation has just learned too */
static u32 had(const volatile change *c,u32 row,u32 spell){
    if(known[row][spell>>3]>>(spell&7)&1)return 1;
    for(const u8 *s=spells;*s;s+=3)
        if(*s==c->first&&s[1]==spell&&s[2]<=H(c->person,LEVELS+2*c->first))return 1;
    return 0;
}

/* What the second vocation learned, one by one: the spells, then the ability */
static u32 learned(u32 row,u32 n){
    const volatile change *c=CHANGES+row;
    if(row>5||c->phase!=2||c->second-1>=12)return NONE;
    for(const u8 *s=spells;*s;s+=3)
        if(*s==c->second&&s[2]>c->before&&s[2]<=c->after&&!had(c,row,s[1])&&!n--)return s[1];
    const ability *a=abilities+c->second-1;
    return a->level>c->before&&a->level<=c->after&&FN(far(is_reimagined),void)()&&!n?GAINED+c->second-1:NONE;
}

/* How many lines the page has */
USED u32 lines(u32 first,u32 row){
    u32 n=0;
    count=first;
    while(learned(row,n)!=NONE)n++;
    return first+n;
}
USED u32 line(u32 row,u32 n,u32 first){return n<count?first:learned(row,n-count);}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)before,(u32)lines,(u32)line};
