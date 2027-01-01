/* Rebal.+ and Reimagined: HP of the legacy bosses with four to six members, by boss and level, and of Corvus. rates() in
 * rebalance156.c asks for it. Up to level 75 nothing changes for legacy bosses. From there to level 99 it goes down to
 * the numbers below, step by step. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define B(p,o) (*(const u8*)((u32)(p)+(o)))
#define H(p,o) (*(const u16*)((u32)(p)+(o)))

/* Dragonlord, Malroth, Baramos, Zoma, Psaro, Estark, Nimzo, Murdaw, Mortamor, Orgodemir, Dhoulmagus, Rhapthorne and
 * Nokturnus: their records from level 41 on */
static const u16 ids[13]={601,604,608,612,618,624,630,635,641,647,652,658,773};
/* HP in 1/400 for four, five and six members at level 99: about 20 rounds of the damage that a party of level 99 did
 * in the game, but never more than all bosses have (800, 1040 and 1280). Dragonlord has less for five and six: six
 * members never beat him with 1280, 5 fights */
static const u16 table[13][3]={
    {724,760,800},{796,1040,1280},{800,1040,1280},{592,1040,1280},{700,1040,1280},{800,1040,1280},{800,988,952},
    {800,1040,1280},{800,1040,1280},{800,1040,1280},{800,1040,1244},{800,996,1064},{800,1040,1280},
};

/* The HP factor for this monster: `factor` or less. `n` is 0 to 2 for four to six members. */
static u32 boss_hp(u32 factor,const u8 *stats,u32 n){
    /* Where the game has the level of a legacy boss's map, see 0x2159e48 */
    u32 id=H(stats,-0x2c)&1023,level=B(FN(0x2012ff4,void)()+0x2442,0),i=0;
    /* Corvus, the second battle: he hits everybody so hard that a bigger party falls first */
    if(id==320)return 800+120*n;
    while(i<13&&ids[i]!=id)i++;
    if(i==13||level<=75||level>99)return factor;
    return factor-((factor-table[i][n])*(level-75)*10923>>18);    /* Divided by 24, this code has no division */
}
/* At the start of the block, where rebalance156.c looks for it */
__attribute__((section(".start"),used)) static u32 (*const entry)(u32,const u8*,u32)=boss_hp;
