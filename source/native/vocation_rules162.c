/* Build 162: what stays with someone who changes vocation in Rebal.+ and Reimagined, set on the Carry Over page of the
 * Modifiers menu. Abilities, stats and passives from the vocations' own skills are here, spells are in difficulty156.c.
 *
 * The game has one function that says if someone has learned a skill, and asks it everywhere. It also asks here now.
 * Whatever is off is still learned and in the save, and is back as soon as the vocation or the setting is. Weapon skills,
 * shields, fisticuffs, what scrolls teach and Jack's Knack aren't in the table, see ../vocation_rules.py, and always stay. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))

extern u8 equipped[];        /* In the Modifiers menu: a bit for every row on Equipped, and 16, or 0 in other difficulties */
extern const u8 skills[];    /* Vocation * 4 + the row, for the skills of the vocations' own trees. 0 for the others */
enum {ABILITY,STAT,PASSIVE,SPELL};
enum {FIRST=0x950,SECOND=0x193,ID=0x568,POINTS=0x464,TREE=14};    /* Vocation 1 has tree 15 */

static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}
static u32 game(void){return FN(0x200f398,void)();}
static u32 second(u32 p){return B(p,SECOND)-0xd0;}
static u32 member(u32 p){return H(p,ID)<4||H(p,ID)-233u<2;}
static u32 shown=0;          /* The vocation a page is about, as if they had already changed to it */

/* If someone can use a skill they have learned */
USED u32 counts(u32 p,u32 skill){
    u32 what=skill<SKILLS?skills[skill]:0,vocation=what>>2,row=what&3,other,rules;
    if(!what||!p||!member(p))return 1;
    other=second(p);
    if(vocation==other||vocation==(shown&&shown!=other?shown:W(p,FIRST)))return 1;
    rules=FN(far(equipped),void)();
    if(!rules)return 1;
    if(rules>>row&1)return 0;
    return row!=PASSIVE||B(p,POINTS+TREE+vocation)>=100;
}
/* Before such a page asks for the stats, and with 0 after it. The answer is what that vocation's seeds give, as the
 * Attributes page had it, and the share of the second vocation, which only the page at Alltrades had. */
USED u32 as(u32 p,u32 vocation){
    u32 seeds=0x23d1e60;
    shown=vocation;
    if(!vocation)return 0;
    FN(0x23d1b20,u32,u32)(p+0x850,seeds);
    if(FN(far(equipped),void)())FN(0x27b00b8,u32,u32,u32)(p,vocation,seeds);
    return seeds;
}
static u32 reader(void){     /* Whose Attributes page it is, asked for as the page does it */
    u32 who=FN(0x200ff2c,u32,u32)(game(),W(0x2170804,0));
    return who?W(who,0x150):0;
}
/* The Abilities and Traits pages list everything someone has learned, and what's off is grey. A tree there is up to seven
 * skills, and how many at +0x15. Its name, line 7, is grey if all of them are. */
USED u32 colour(u32 tree,u32 line,u32 usual){
    u32 p=reader(),i=line<7?line:0,end=line<7?line+1:B(tree,0x15);
    for(;i<end;i++)if(counts(p,H(tree,2*i)))return usual;
    return 3;
}
/* The spells on the Attributes page are grey for every vocation but the first. While the page of one whose spells can be
 * used is drawn, that one counts as the first. */
USED void bright(u32 on){
    u32 page=0x21707e8,p=reader();
    u32 vocation=W(0x2170854+4*B(page,8),0),rules=FN(far(equipped),void)();
    if(p&&rules&&(vocation==second(p)||!(rules>>SPELL&1)))B(page,2)=on?vocation:W(p,FIRST);
}

USED __attribute__((section(".start"))) static const u32 header[]={(u32)counts,(u32)as,(u32)bright,(u32)colour};
