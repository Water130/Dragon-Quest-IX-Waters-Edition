/* The burst behind a damage number glows when an enemy takes more because of what it is. See damage_colours.py for the rest.
 *   mark()  after a hit, when its result is ready: bit 0 of the result's second flag word, which the game never uses
 *   load()  a battle has loaded its numbers: room for one more palette
 * What counts is what the game itself multiplies the damage with: the enemy's resistance to the element of the move, the
 * weapon or the attacker's Fource, the weapon's bonus against its family, and a move for that family like Dragon Slash.
 * They're multiplied with each other here too, and from 150% up the hit counts. Most early enemies take 125% from nearly
 * everything and most weapons have 10 or 20% against a family, that would be nearly every hit. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))

extern const u16 colours[16];       /* From damage_colours.py */
__attribute__((used,section(".data"))) u32 palette=0;      /* Where they are in the 3D palette memory, 0 = nowhere */

/* The game's own numbers with a point. Positive ones can be compared like whole numbers. */
enum {ONE=0x3f800000,QUARTER_MORE=0x3fa00000,HALF_MORE=0x3fc00000,LIMIT=HALF_MORE-64,FOURCE=0x3f8ccccd,HUNDRED=0x42c80000};     /* LIMIT: 150%, minus what rounding can take */
static u32 times(u32 a,u32 b){return FN(0x200c7d4,u32,u32)(a,b);}
static u32 percent(u32 n){return FN(0x200c1c0,u32,u32)(FN(0x200c6b8,u32)(n),HUNDRED);}
static u32 actor(u32 id){return FN(0x200fe78,u32,u32)(FN(0x200f398,void)(),id);}

enum {WIND=3,WEAPON=8,METAL=4096,METAL_SLASH=2,LASHINGS_OF_LOVE=16,MP=0x2a,BOLT_CUTTER=249,NEEDLE_SHOT=130};

static u32 better(u32 ctx,u32 f,u32 a){
    /* Slimes, beasts, dragons, bugs, birds, plants, materials, machines, undead, demons, elementals, humanoids, aquatics:
     * the formula of the move against them, and which of the game's functions has the weapon's bonus (none for slimes) */
    static const u8 formulas[16]={28,10,1,12,30,23,26,20,18,0,32,16,22},bonuses[16]={0,6,0,9,10,8,7,5,1,4,11,3,2};
    u32 to=H(f,0xd0),from=H(f,0xd2),who=actor(from),target=actor(to),move=W(a,4)&4095,formula=W(a,24)>>18&511;
    if(!who||!target||!W(target,0x144)||W(f,0x40))return 0;       /* The last hit of Crosscutter Throw only adds up the others */
    u32 own=W(who,0x138),state=W(target,0x138),kind=H(W(target,0x144),10),family=kind>>7&15;
    u32 p=(from<4||from-233<2)&&W(a,16)>>18&1?W(who,0x150):0;     /* With the weapon */
    if(kind&METAL)return formula==METAL_SLASH;     /* Also Metalicker. They and some weapons add 1, the weapons alone don't count */
    if(W(f,0x44))return FN(0x2156b38,u32,u32,u32)(W(ctx,16),to,WIND)>LIMIT;     /* Propeller Blade, from the second enemy on */
    if(move==NEEDLE_SHOT||(p&&FN(0x20851e8,u32)(p)))return 0;     /* Always 1 */
    u32 element=W(a,8)>>22&31,n=ONE,best=0;
    if(element-1<7)n=FN(0x2156b38,u32,u32,u32)(W(ctx,16),to,element);
    if(p){
        u32 e=FN(0x2085758,u32)(p);
        if(e-1<7)best=FN(0x2156b38,u32,u32,u32)(W(ctx,16),to,e);
    }
    if(element==WEAPON&&own&&W(own,0x18)&128&&move!=BOLT_CUTTER&&move!=BOLT_CUTTER+12){
        /* Fire, Frost, Gale, Funereal and Life Fource: a tenth more, and the better one of two elements */
        static const u8 first[8]={0,0,1,2,4,6},second[8]={0,0,1,3,5,6};
        u32 k=H(own,0x22)>>9&7,x=B(state,0x3e + first[k]),y=B(state,0x3e + second[k]);
        x=percent(x>y?x:y);
        if(k-1<5&&times(FOURCE,x)>best)best=x;
    }
    if(best)n=times(n,best);
    if(p&&family-1<12)n=times(n,FN(0x2085828+0x38*bonuses[family],u32)(p));
    if(formula&&formula==formulas[family])n=times(n,formula==LASHINGS_OF_LOVE?QUARTER_MORE:HALF_MORE);
    return n>LIMIT;
}

USED void mark(u32 ctx,u32 f,u32 a){
    u32 result=W(f,0x34);
    if(a&&(u32)H(f,0xd0)-192<8&&(short)H(result,12)>0&&!FN(0x215fd90,u32,u32)(result,MP)&&better(ctx,f,a))W(result,4)|=1;
}

USED void load(void){
    u32 key=FN(0x20bb7dc,u32,u32,u32)(32,0,0);
    palette=key>>16?(key&0xffff)<<3:0;
    if(palette)FN(0x20dc0f0,u32,const u16*,u32,u32,u32,u32)(0,colours,palette,32,0,1);
}
