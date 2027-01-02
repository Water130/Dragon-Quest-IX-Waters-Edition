/* Whoever follows the hero keeps up when Walking Speed is above 1x, people from the story and a host's companions too. See
 * followers.py for the places.
 *
 * The game keeps the last 16 places where the one ahead was, about 9 m, and a follower walks from one to the next. Walls don't
 * stop them, and they only find ground that's less than 1 m above their feet. So somebody who's too far behind goes straight
 * through a hill and stays under the ground.
 *
 * Longer steps don't help much, because they go past the next place. So followers take the original game's step several times
 * for each picture: turn, walk, look for the ground, and where to go next. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(volatile u8*)((u32)(p)+(i)))
#define H(p,i) (*(volatile u16*)((u32)(p)+(i)))
#define W(p,i) (*(volatile u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}

enum {POSITION=0x44,FALLING=0xac,DOING=0xbe,WALKS=1,PLACE=0x1c9,FIRST=0x1ca,STAYS=0x1ce,GATHER=0x26c};
extern u8 walk147[];                            /* The Walking Speed row, see modifiers147.c */

static const u8 *now;                           /* Who takes several steps, and how long they are. 0x10000 is the original game's */
static u32 part;

USED u32 walk(u32 distance,const u8 *who){return who==now?distance*part>>16:FN(far(walk147),u32,const u8*)(distance,who);}

/* How fast the hero walks, in halves. 2 in scenes too, and while the others go to the first one and fade away */
static u32 speed(const u8 *who){
    u32 game=FN(0x200f398,void)(),first=FN(0x200fe00,u32,u32)(game,(signed char)B(who,FIRST));
    u32 hero=FN(0x200fe00,u32,u32)(game,FN(0x20100b8,u32)(game));
    return !first||B(first,GATHER)||!hero?2:FN(far(walk147),u32,u32)(2,hero);
}

static void remember(u32 *from,const u8 *who){for(u32 i=0;i<3;i++)from[i]=W(who,POSITION+4*i);}

/* The original game's step for somebody on the map, and then the others, as long as it moves them. It looks for the ground in two
 * ways, for the hero's own line and for the host's companions on a visitor's console. 0 is not at all. In the first one it also
 * looks for it after this, and `from` is where that begins. */
enum {OWN=1,HOSTS=2};
USED void step(const u8 *who,u32 ground,u32 *from){
    u32 halves=(signed char)B(who,PLACE)>0&&!(B(who,STAYS)&1)?speed(who):2,steps=(halves+1)>>1,here[3],hit[2];
    if(halves>2){now=who;part=halves==3?0xc000:halves==5?0xd555:0x10000;}
    if(ground!=OWN)from=here;
    remember(from,who);
    FN(0x2037d98,const u8*)(who);
    while(--steps&&B(who,DOING)==WALKS&&!H(who,FALLING)&&(W(who,POSITION)!=from[0]||W(who,POSITION+8)!=from[2])){
        if(ground==OWN)FN(0x219344c,const u8*,u32,const u32*,u32,u32*,u32*)(who,1,from,1,hit,hit+1);
        if(ground==HOSTS)FN(0x2193428,const u8*,u32)(who,0);
        remember(from,who);
        FN(0x2033720,const u8*)(who);
        FN(0x203349c,const u8*)(who);
        FN(0x20391bc,const u8*)(who);
    }
    now=0;
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)walk,(u32)step};
