/* Rebal.+ and Reimagined: a party of five meets at least one enemy more than a party of four would, a party of six at least two
 * more. more_enemies.py calls this in the game's routine for normal battles, before and after history/party6_enemy_density.py has
 * raised the numbers and the game has kept them to what the place allows. Nothing here throws dice, so the battles stay the same
 * on every console, and in the other difficulties nothing changes. */
typedef unsigned char u8;
typedef unsigned int u32;
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
extern u8 is_rebalanced[];              /* Rebal.+ or Reimagined. While visiting it's the host's difficulty */
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}

enum {PARTY=0x023DBF06,CHEST=38,GROUPS=3,MOST=7};
/* What a battle is made of: up to three kinds of enemies, and how many of each */
struct battle {short kind[GROUPS],count[GROUPS];};
static u8 least;

/* The DS has its own function to divide. */
__attribute__((naked,used)) void __aeabi_uidiv(void){__asm__("swi #9\n bx lr");}

/* Metal slimes stay as rare as they are, or it would be extra EXP for nothing */
static u32 metal(u32 kind){
    static const unsigned short kinds[]={3,27,76,181,184,185,242,294,295,296,297};
    for(u32 i=0;i<sizeof kinds/sizeof *kinds;i++)if(kinds[i]==kind)return 1;
    return 0;
}
/* How many a party of four would meet: what's too much goes in the same order as at 0x0209B2A4 */
static int four(const short *count,int most){
    int n[GROUPS],all=0,each;
    for(u32 i=0;i<GROUPS;i++)all+=n[i]=count[i];
    each=all-most>5?(u32)(all-most)/3:1;
    for(u32 i=0;all>most;i=i==GROUPS-1?0:i+1){
        int left=n[i]>each?n[i]-each:0;
        if(!i&&!left)left=1;
        all-=n[i]-left;
        n[i]=left;
    }
    return all;
}
USED void before(const struct battle *b,int most){
    u32 party=*(const u8*)PARTY;
    least=party>4&&(u32)b->kind[0]-CHEST>2&&FN(far(is_rebalanced),void)()?four(b->count,most)+party-4:0;
    if(least>MOST)least=MOST;
}
USED void after(struct battle *b){
    for(int all=b->count[0]+b->count[1]+b->count[2];all<least;all++){
        short *few=0;
        for(u32 i=0;i<GROUPS;i++)
            if(b->count[i]>0&&!metal(b->kind[i])&&(!few||b->count[i]<*few))few=&b->count[i];
        if(!few)return;
        ++*few;
    }
}
USED __attribute__((section(".start"))) static const u32 header[]={(u32)before,(u32)after};
