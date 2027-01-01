/* The Modifiers menu in Misc., Build 147 by @simplysanatori. Builds 150 and 151 add three rows to Battle,
 * Build 155 a page for the quest markers, and Build 156 a row there for the sparkle over items. Build 161 has a
 * page for vocations, and Build 162 has pages for alchemy and for what stays with someone who changes vocation (Carry Over).
 * Build 170 has a third row on the page for alchemy, for the markers at bookshelves.
 *
 * .text, .more, .rest and .bss.mods stay in memory: the choices, what goes into the save, and the
 * places in the game that ask for a choice. .page and .names are the page and only exist while
 * overlay 2 is loaded. .extra is the Vocations page's own part and .block has the pages for alchemy and Carry Over. Both
 * stay in memory too.
 *
 * A choice is kept as its number XOR the number of the normal choice, so zero is always normal. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef unsigned long long u64;
typedef signed short s16;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(s16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define FORMAT(o,...) ((o)+((int(*)(char*,const char*,...))0x02003ce8)(o,__VA_ARGS__))
#define WIDTH(s) ((int)FN(0x020420f8,const char*,u32)(s,0))
#define MENU __attribute__((section(".page")))
#define MORE __attribute__((section(".more")))
#define PART(name) __attribute__((section(name)))
#ifdef BUILD150
#define REST PART(".rest")    /* Less room for .text since Build 149 */
#else
#define REST
#endif
#define EXTRA PART(".extra")
#define BLOCK PART(".block")
#ifdef BUILD162    /* .text and .page are full */
#define BLOCK_WORDS PART(".block.words")
#define LATER BLOCK
#define FULL BLOCK __attribute__((noinline))
#else
#define BLOCK_WORDS
#define LATER
#define FULL MENU
#endif
#define USED __attribute__((used))

enum {EXP,GOLD,DROP_CHANCE,DROP_COUNT,BATTLE_SPEED,WALK_SPEED,TEXT_SPEED,
      DIFFICULTY,ENCOUNTERS,
#ifdef BUILD150
      ICON_TIME,ICON_TURNS,    /* Read by battle_icons150.c */
#endif
#ifdef BUILD151
      SCROLLING,    /* Read by effects151.c */
#endif
#ifdef BUILD155
      WORLD_MAP,LOCAL_MAPS,PEOPLE,REPEATABLE,    /* Read by the steps in quest_markers.py */
#endif
#ifdef BUILD156
      SPARKLES,    /* Read by the loop in item_sparkles.py */
#endif
#ifdef BUILD161
      ALL_VOCATIONS,SECOND_VOCATION,    /* For all_vocations and knack below */
#endif
#ifdef BUILD162
      INGREDIENTS,ALL_RECIPES,
      ABILITIES,STATS,PASSIVES,SPELLS,    /* What stays with someone who changes vocation, read by vocation_rules162.c */
#endif
#ifdef BUILD170
      BOOKSHELVES,    /* Read by the step in quest_bubbles.py */
#endif
      ROWS};
#ifdef BUILD162
enum {PAGES=7,TITLES=4};    /* The last three pages have their text in lists of their own */
#elif defined(BUILD161)
enum {PAGES=5,TITLES=4};    /* The Vocations page has its text in its own list */
#elif defined(BUILD155)
enum {PAGES=4,TITLES=PAGES};
#else
enum {PAGES=3,TITLES=PAGES};
#endif
enum {PAGE=0x40,MISC=0x15,TIP=0x16,CONFIRM=1};

typedef struct {u8 choices,normal;} Rule;
#ifdef BUILD162
enum {ORIGINAL,REBALANCED,PLUS,REIMAGINED,DIFFICULTIES,USUAL_DIFFICULTY=PLUS,ORIGINAL_SAVED=4,REIMAGINED_SAVED=2};
#else
enum {DIFFICULTIES=3,USUAL_DIFFICULTY=0};
#endif
static const Rule rules[ROWS]={{5,2},{5,2},{5,2},{5,1},{5,0},{5,0},{3,0},{DIFFICULTIES,USUAL_DIFFICULTY},{3,0},
#ifdef BUILD150
                              {4,2},{2,0},
#endif
#ifdef BUILD151
                              {4,2},
#endif
#ifdef BUILD155
                              {2,0},{2,0},{2,0},{2,0},
#endif
#ifdef BUILD156
                              {2,0},
#endif
#ifdef BUILD161
                              {2,0},{2,0},    /* Always, see usual() */
#endif
#ifdef BUILD162
                              {4,0},{2,0},
                              {2,0},{2,0},{2,1},{2,1},    /* Permanent or Equipped */
#endif
#ifdef BUILD170
                              {2,0},
#endif
};
#ifdef BUILD162
/* Where each page starts and how many rows it has. The order in the save isn't the one of the pages. */
#ifdef BUILD170
enum {ON_ALCHEMY=3};
#else
enum {ON_ALCHEMY=2};
#endif
BLOCK_WORDS static const u8 first[PAGES]={0,4,7,WORLD_MAP,INGREDIENTS,ALL_VOCATIONS,ABILITIES},shown_on[PAGES]={4,3,5,5,ON_ALCHEMY,2,4};
#elif defined(BUILD161)
static const u8 first[PAGES+1]={0,4,7,WORLD_MAP,ALL_VOCATIONS,ROWS};
#elif defined(BUILD155)
static const u8 first[PAGES+1]={0,4,7,WORLD_MAP,ROWS};
#else
static const u8 first[PAGES+1]={0,4,7,ROWS};    /* Where each page starts */
#endif

#ifdef BUILD163
__attribute__((section(".bss.mods"))) static struct {u8 choice[ROWS],phase,page,half,visit,host[ROWS];} mods;
#elif defined(BUILD161)    /* The battle writes the phase, see modifiers.py */
__attribute__((section(".bss.mods"))) static struct {u8 choice[ROWS],phase,page,half;} mods;
#elif defined(BUILD156)    /* The phase stays where the battle writes it, see modifiers.py */
__attribute__((section(".bss.mods"))) static struct {u8 choice[17],phase,page,half;} mods;
#else
__attribute__((section(".bss.mods"))) static struct {u8 choice[16],page,phase,half;} mods;
#endif

/* The choices of a row. Up to Build 162 every row is on its normal choice in multiplayer. Since Build 163 they all count
 * there too. The rows in SHARED have to be the same for everyone, so a visitor plays with the host's: `visit` is 1 then and
 * `host` has them, see friends.c. The visitor's own ones stay where they are, and that's what is saved. */
static u32 multiplayer(void){return FN(0x0202b7e8,u32)(FN(0x0202ae28,void)());}
#ifdef BUILD163
enum {SHARED=1<<EXP|1<<GOLD|1<<DROP_CHANCE|1<<DROP_COUNT|1<<BATTLE_SPEED|1<<WALK_SPEED|1<<DIFFICULTY|1<<ENCOUNTERS|
      1<<INGREDIENTS|1<<ALL_RECIPES|1<<ABILITIES|1<<STATS|1<<PASSIVES|1<<SPELLS};
_Static_assert(__builtin_offsetof(__typeof__(mods),host)==__builtin_offsetof(__typeof__(mods),visit)+1,"friends.c");
static u32 counting(u32 row){
    volatile u8 *from=mods.visit&&SHARED>>row&1?mods.host:mods.choice;
    return from[row];
}
#endif
#ifdef BUILD162
/* In the save 4 is Original, 5 is Rebal. and 2 is Reimagined, which was Hard in Water's releases. Everything else is Rebal.+. */
PART(".gap_code") __attribute__((noinline))
#ifdef BUILD163
static u32 named(u32 value){
#else
static u32 mode(void){
    u32 value=mods.choice[DIFFICULTY];
#endif
    return value-ORIGINAL_SAVED<2?value-ORIGINAL_SAVED:value==REIMAGINED_SAVED?REIMAGINED:PLUS;
}
#ifdef BUILD163
static u32 mode(void){return named(counting(DIFFICULTY));}
#endif
/* The rows of the Vocations page start on Story in Reimagined, and on Always in the others. They keep 0 for that, 1 for
 * Story, and 2 for Always where that isn't the usual one. A visitor's go by their own difficulty. */
static u32 vocations_row(u32 row){return row-ALL_VOCATIONS<2;}
#ifdef BUILD163
static u32 usual(void){return named(mods.choice[DIFFICULTY])==REIMAGINED;}
#else
static u32 usual(void){return mode()==REIMAGINED;}
#endif
__attribute__((noinline))
#endif
static u32 chosen(u32 row){
#ifdef BUILD162
    if(row==DIFFICULTY)return mode();
    if(vocations_row(row))return mods.choice[row]-1u<2?mods.choice[row]&1:usual();
#endif
#ifdef BUILD163
    u32 value=counting(row)^rules[row].normal;
#else
    u32 value=mods.choice[row]^rules[row].normal;
#endif
    return value<rules[row].choices?value:rules[row].normal;
}
#ifdef BUILD163
#define mod chosen
#else
static u32 mod(u32 row){return multiplayer()?rules[row].normal:chosen(row);}
#endif

/* Saving: in the 44 bytes that the save extension (DQ9W6SV1) leaves at zero behind the sixth member.
 * The bank's own checksum covers them, and older saves have zeros there, so everything is normal.
 * Every save clears that part first, so this runs right before the checksum. The last twelve are for more than eight
 * quests since Build 151, see journal151.py. */
enum {EXTENSION=0x7000,CHOICES=0x74b8,QUESTS=0x74d8};
_Static_assert(CHOICES+ROWS<=QUESTS,"room in the save");
extern void transmog_load(const u8*);
static u32 extended(const u8 *bank){
    return (u32)bank>=0x02000000&&W(bank,EXTENSION)==0x57395144&&W(bank,EXTENSION+4)==0x31565336;
}
#ifdef BUILD163    /* .rest is full */
EXTRA
#else
REST
#endif
USED void save(u8 *bank){
    if(extended(bank))for(u32 i=0;i<ROWS;i++)bank[CHOICES+i]=mods.choice[i];
}
USED REST void load(const u8 *data){
    transmog_load(data);
    const u8 *bank=data-0x88;
    u32 good=extended(bank);
    for(u32 i=0;i<ROWS;i++)mods.choice[i]=good?bank[CHOICES+i]:0;
#ifdef BUILD163
    mods.visit=0;
#endif
#ifdef BUILD162
    FN(W(0x2700000,36),void)();
#endif
}

/* At power on, before the title. A console's memory isn't empty then. */
USED void clear(void){
    for(u32 i=0;i<ROWS;i++)mods.choice[i]=0;
#ifdef BUILD163
    mods.visit=0;
#endif
}

/* Rewards */
static u32 scaled(u32 value,u32 row){
    static const u8 halves[5]={0,1,2,4,6};
    return (value*halves[mod(row)]+1)>>1;
}
USED u32 battle_exp(u32 number){return scaled(FN(0x0200c630,u32)(number),EXP);}
#ifdef BUILD163
LATER
#endif
USED u32 battle_gold(u32 number){
    u32 gold=scaled(FN(0x0200c630,u32)(number),GOLD);
#ifdef BUILD163    /* The message to friends has 16 bits for it */
    if(gold>0xffff&&multiplayer())return 0xffff;
#endif
    return gold;
}
/* Two rolls: a drop below 2 out of n, and one below twice the item's percentage. */
static u32 roll(u32 value){
    u32 chance=mod(DROP_CHANCE);
    if(!chance||!mod(DROP_COUNT))return 0x7fff;
    if(chance==4)return 0;
#ifdef BUILD162    /* Water's chances are twice as high. Not at 100%, that's below 128 of 256. */
    if(mode()<PLUS)value<<=1;
#endif
    return chance==1?value<<1:chance==3?value>>1:value;
}
USED u32 drop_roll(u32 n){return roll(FN(0x02032380,u32)(n));}
#ifdef BUILD162
REST
#endif
USED u32 percent_roll(u32 random,u32 n){return roll(FN(0x0207430c,u32,u32)(random,n));}
LATER USED u32 drop_count(void){return 1<<(mod(DROP_COUNT)-1);}

/* Battle */
#ifdef BUILD162
REST
#endif
USED u32 difficulty(void){
#ifdef BUILD162
#ifdef BUILD163    /* friends.c counts them with friends */
    u32 members=multiplayer()?B(0x026edc1c,0):B(0x023d6aa4,0);
#else
    u32 members=B(0x023d6aa4,0);
#endif
    return mode()<PLUS||members<3||members>6?0:members-3;
}
USED REST u32 rebalanced(void){return mode()>=PLUS;}
/* The fourth difficulty, where bosses have other moves. In Build 162 it's Rebal.+ online, like Hard was in Water's releases. */
#ifdef BUILD163
USED BLOCK u32 reimagined(void){return mode()==REIMAGINED;}
#else
USED BLOCK u32 reimagined(void){return mode()==REIMAGINED&&!multiplayer();}
#endif
#else
    u32 members=B(0x023d6aa4,0),mode=mod(DIFFICULTY);
    return mode==1?0:mode==2?3:members<3||members>6?0:members-3;
}
#endif

/* Speed. Only the party walks faster, and only while the player has control, so scenes keep their
 * timing. Fast shows three times as many letters each time, Instant all of them. */
static u32 member(u32 id){return id<4||id-233<2;}
USED u32 walk(u32 distance,const u8 *who){
#ifdef BUILD163    /* The others' characters walk on their own consoles. Only a companion (0x0200ff68) has its player here. */
    u32 id=(u16)H(who,4),game=FN(0x0200f398,void)();
    if(multiplayer()&&FN(0x020100b8,u32)(game)!=(FN(0x0200ff68,u32,u32)(game,id)?B(who,0x2d0):id))return distance;
#endif
    if(!member((u16)H(who,4))||!FN(0x020100cc,u32)(FN(0x0200f398,void)())||W(0x020fb3f0,0x424))return distance;
    return distance*(2+mod(WALK_SPEED))>>1;
}
USED u32 letters(u32 count){
    u32 speed=mod(TEXT_SPEED);
    return speed==2?0x7fff:speed?count*3:count;
}

#define PRESSED(keys) FN(0x02012454,u32,u32)(0x02114e30,keys)
/* Battle Speed: the game's own step more than once for each picture, but only while a round plays
 * out (phase 8, noted by the battle itself in each step). No clock changes, so everything in battle
 * gets faster together. Choosing the orders, the results and a pressed button keep the normal
 * speed. A step takes time too, which is why 2.5x needs three and 3x four of them. */
USED MORE void step(void *map){
    u32 choice=mod(BATTLE_SPEED);
    mods.half=!mods.half;
    u32 more=choice==1?mods.half:choice?choice-1:0;
    do{
        mods.phase=0;
        FN(0x0218cbd4,void*)(map);
    }while(more--&&mods.phase==8&&!PRESSED(0xfff));
}

/* Monsters on the map: how far one sees (0 = never notices the party), and the flags of one that
 * touches the party (1 = no battle). 8 marks the ones that belong to the story. */
USED u32 sight(const u8 *monster){return mod(ENCOUNTERS)?0:B(monster,0x13a);}
USED u32 touch(const u8 *monster){
    u32 flags=B(monster,0x17d);
    return mod(ENCOUNTERS)==2&&!(flags&8)?flags|1:flags;
}

/* The page's text. The first string of a row is its name, its choices follow. */
#define X5 "None\0" "0.5x\0" "1x\0" "2x\0" "3x\0"
#define S5 "1x\0" "1.5x\0" "2x\0" "2.5x\0" "3x\0"
PART(".names") static const char names_en[]=
    "Modifiers\0" "Confirm\0" "Rewards\0" "Speed\0" "Battle\0"
#ifdef BUILD155
    "Markers\0"
#endif
    "EXP\0" X5 "Gold\0" X5 "Item Drops (%)\0" "None\0" "0.5x\0" "1x\0" "2x\0" "Always\0"
    "Item Drops (#)\0" "None\0" "1x\0" "2x\0" "4x\0" "8x\0"
    "Battle Speed\0" S5 "Walking Speed\0" S5 "Message Speed\0" "Normal\0" "Fast\0" "Instant\0"
#ifdef BUILD162
    "Difficulty\0" "Original\0" "Rebal.\0" "Rebal.+\0" "Reimag.\0"
#else
    "Difficulty\0" "Auto\0" "Original\0" "Hard\0"
#endif
    "Encounters\0" "Normal\0" "No Chase\0" "Off\0"
#ifdef BUILD150
    "Effect Icons\0" "Static\0" "1 sec.\0" "2 sec.\0" "3 sec.\0" "Icon Turns\0" "Each Card\0" "Together\0"
#endif
#ifdef BUILD151
    "Effect Scrolling\0" "Off\0" "Slow\0" "Normal\0" "Fast\0"
#endif
#ifdef BUILD155
    "World Map\0" "On\0" "Off\0" "Local Maps\0" "On\0" "Off\0" "People\0" "On\0" "Off\0"
    "Repeatable\0" "On\0" "Off\0"
#endif
#ifdef BUILD156
    "Item Sparkles\0" "On\0" "Off\0"
#endif
    ;
PART(".names") static const char names_fr[]=
    "Modificateurs\0" "Confirmer\0" "Gains\0" "Vitesse\0" "Combat\0"
#ifdef BUILD155
    "Marqueurs\0"
#endif
    "Exp.\0" "Rien\0" "0.5x\0" "1x\0" "2x\0" "3x\0" "Or\0" "Rien\0" "0.5x\0" "1x\0" "2x\0" "3x\0"
    "Objets (%)\0" "Rien\0" "0.5x\0" "1x\0" "2x\0" "Tout\0"
    "Objets (#)\0" "Rien\0" "1x\0" "2x\0" "4x\0" "8x\0"
    "Combat\0" S5 "Marche\0" S5 "Messages\0" "Normal\0" "Rapide\0" "Direct\0"
#ifdef BUILD162
    "Difficult<'e>\0" "Origine\0" "<'E>quil.\0" "<'E>quil.+\0" "Reimag.\0"
#else
    "Difficult<'e>\0" "Auto\0" "Origine\0" "Difficile\0"
#endif
    "Rencontres\0" "Normal\0" "Calme\0" "Non\0"
#ifdef BUILD150
    "Ic<^o>nes d<1>effet\0" "Fixes\0" "1 s\0" "2 s\0" "3 s\0" "Alternance\0" "Par cadre\0" "Ensemble\0"
#endif
#ifdef BUILD151
    "D<'e>filement\0" "Non\0" "Lent\0" "Normal\0" "Rapide\0"
#endif
#ifdef BUILD155
    "Carte du monde\0" "Oui\0" "Non\0" "Cartes locales\0" "Oui\0" "Non\0" "Personnages\0" "Oui\0" "Non\0"
    "<`A> refaire\0" "Oui\0" "Non\0"
#endif
#ifdef BUILD156
    "Scintillement\0" "Oui\0" "Non\0"
#endif
    ;
#define REWARD(q) "Battles give no " q ".\0" "Battles give half the " q ".\0" "Battles give normal " q ".\0" \
    "Battles give double " q ".\0" "Battles give triple " q ".\0"
#define SPEED(q) q " at normal speed.\0" q " at 1.5x speed.\0" q " at 2x speed.\0" q " at 2.5x speed.\0" q " at 3x speed.\0"
PART(".tips") static const char tips_en[]=
    REWARD("EXP") REWARD("gold")
    "Monsters never drop items.\0" "Half the chance of a drop.\0" "Normal chance of a drop.\0"
    "Double the chance of a drop.\0" "Monsters always drop items.\0"
    "Monsters never drop items.\0" "Each drop gives one item.\0" "Each drop gives two items.\0"
    "Each drop gives four items.\0" "Each drop gives eight items.\0"
    SPEED("Battles play") SPEED("You walk")
    "Text appears at normal speed.\0" "Text appears faster.\0" "Text appears all at once.\0"
#ifdef BUILD162
    "The original game<1>s stats, spells and enemies.\0" "Balance fixes by Einlanzer0 (patch 2.2). Four members, one vocation each.\0"
    "Six members, two vocations and two weapons. Enemies get stronger from four on.\0"
    "Rebalanced+, with new move sets for bosses.\0"
#else
    "Enemies get stronger with a party of four or more.\0" "Enemies keep their original stats.\0"
    "Enemies are always as strong as for a party of six.\0"
#endif
    "Monsters chase you as usual.\0" "Monsters never chase you.\0" "Monsters on the map don<1>t start battles.\0"
#ifdef BUILD150
    "All effect icons at once, or + if there are more.\0" "Effect icons change every second.\0"
    "Effect icons change every two seconds.\0" "Effect icons change every three seconds.\0"
    "Cards only take turns if their icons don<1>t fit.\0" "All cards show the same kind of effect together.\0"
#endif
#ifdef BUILD151
    "Short names on the SELECT page if they don<1>t fit.\0" "Effects scroll slowly on the SELECT page.\0"
    "Effects scroll at normal speed on the SELECT page.\0" "Effects scroll faster on the SELECT page.\0"
#endif
    ;
#undef REWARD
#undef SPEED
#define REWARD(q) "Les combats ne donnent pas " q ".\0" "Moiti<'e> moins " q ".\0" "Quantit<'e> normale " q ".\0" \
    "Deux fois plus " q ".\0" "Trois fois plus " q ".\0"
#define SPEED(q) q " <`a> la vitesse normale.\0" q " 1.5x plus vite.\0" q " 2x plus vite.\0" q " 2.5x plus vite.\0" q " 3x plus vite.\0"
PART(".tips_fr") static const char tips_fr[]=
    REWARD("d<1>exp") REWARD("d<1>or")
    "Les monstres ne laissent jamais d<1>objets.\0" "Moiti<'e> moins de chances.\0" "Chances normales.\0"
    "Deux fois plus de chances.\0" "Les monstres laissent toujours un objet.\0"
    "Les monstres ne laissent jamais d<1>objets.\0" "Un objet <`a> la fois.\0" "Deux objets <`a> la fois.\0"
    "Quatre objets <`a> la fois.\0" "Huit objets <`a> la fois.\0"
    SPEED("Les combats se jouent") SPEED("Vous marchez")
    "Le texte d<'e>file normalement.\0" "Le texte d<'e>file plus vite.\0" "Le texte s<1>affiche d<1>un coup.\0"
#ifdef BUILD162
    "Comme le jeu original.\0" "Patch d<1><'e>quilibrage 2.2 d<1>Einlanzer0. Quatre h<'e>ros, une vocation.\0"
    "6 h<'e>ros, 2 vocations, 2 armes. Ennemis plus forts d<`e>s 4.\0"
    "<'E>quilibr<'e>+, boss aux nouveaux coups.\0"
#else
    "Les ennemis sont plus forts d<`e>s quatre h<'e>ros.\0" "Les ennemis gardent leurs stats d<1>origine.\0"
    "Les ennemis sont toujours aussi forts que pour six h<'e>ros.\0"
#endif
    "Les monstres vous poursuivent.\0" "Les monstres ne vous poursuivent pas.\0"
    "Les monstres ne lancent plus de combat.\0"
#ifdef BUILD150
    "Toutes les ic<^o>nes <`a> la fois, + s<1>il y en a d<1>autres.\0" "Les ic<^o>nes changent toutes les secondes.\0"
    "Les ic<^o>nes changent toutes les deux secondes.\0" "Les ic<^o>nes changent toutes les trois secondes.\0"
    "Un cadre n<1>alterne que si ses ic<^o>nes manquent de place.\0" "Tous les cadres montrent le m<^e>me type d<1>effet.\0"
#endif
    ;
#ifdef BUILD151    /* The last row's didn't fit there */
#ifdef BUILD155
#define MORE_TIPS PART(".old")
PART(".gap") static const char tips_more_en[]=
    "The world map shows quest markers.\0" "The world map doesn<1>t show quest markers.\0"
    "Local maps show quest markers.\0" "Local maps don<1>t show quest markers.\0"
    "Quest markers appear over people<1>s heads.\0" "Quest markers don<1>t appear over people<1>s heads.\0"
    "Quests you can do again have markers.\0" "Quests you can do again don<1>t have markers.\0"
#ifdef BUILD156
    "Pots, barrels and wardrobes with an item sparkle.\0" "Pots, barrels and wardrobes don<1>t sparkle.\0"
#endif
    ;
#else
#define MORE_TIPS PART(".tips_more")
#endif
MORE_TIPS static const char tips_more_fr[]=
    "Noms abr<'e>g<'e>s sur la page SELECT s<1>il le faut.\0" "Les effets d<'e>filent lentement sur la page SELECT.\0"
    "Les effets d<'e>filent normalement sur la page SELECT.\0" "Les effets d<'e>filent plus vite sur la page SELECT.\0"
#ifdef BUILD155
    "La carte du monde montre les marqueurs de qu<^e>tes.\0" "La carte du monde ne montre pas les marqueurs de qu<^e>tes.\0"
    "Les cartes locales montrent les marqueurs de qu<^e>tes.\0" "Les cartes locales ne montrent pas les marqueurs de qu<^e>tes.\0"
    "Des marqueurs de qu<^e>tes au-dessus des personnages.\0" "Pas de marqueurs de qu<^e>tes au-dessus des personnages.\0"
    "Les qu<^e>tes <`a> refaire ont des marqueurs.\0" "Les qu<^e>tes <`a> refaire n<1>ont pas de marqueurs.\0"
#endif
#ifdef BUILD156
    "Les jarres, tonneaux et armoires avec un objet scintillent.\0" "Les jarres, tonneaux et armoires ne scintillent pas.\0"
#endif
    ;
#endif
#ifdef BUILD162    /* Doesn't fit there any more */
BLOCK_WORDS static const char menu_tip_en[]=
#else
PART(".names") static const char menu_tip_en[]=
#endif
    "Allows you to change settings such as EXP, speed and difficulty.";
#ifdef BUILD162
BLOCK_WORDS static const char menu_tip_fr[]=
#elif defined(BUILD156)    /* Doesn't fit there any more */
PART(".tips_page") static const char menu_tip_fr[]=
#elif defined(BUILD155)
MORE_TIPS static const char menu_tip_fr[]=
#else
PART(".names") static const char menu_tip_fr[]=
#endif
    "Permet de r<'e>gler l<1>exp., la vitesse et la difficult<'e>.";
#ifdef BUILD161
/* The Vocations page: its title, each row with its choices, then what every choice does */
enum {VOCATIONS_ROW=1,VOCATIONS_TIP=7};
PART(".extra_text") static const char pages_en[]=
    "Vocations\0" "All Vocations\0" "Always\0" "Story\0" "Second Vocation\0" "Always\0" "Story\0"
    "Every vocation is available from the start.\0" "Vocations are only available once their quest is completed.\0"
    "Jack<1>s Knack and a second vocation are available from the start.\0"
    "Jack<1>s Knack and a second vocation unlock at Alltrades Abbey.\0";
PART(".extra_fr") static const char pages_fr[]=
    "Vocations\0" "Toutes\0" "Toujours\0" "Histoire\0" "Secondaire\0" "Toujours\0" "Histoire\0"
    "Toutes les vocations sont disponibles d<`e>s le d<'e>but.\0"
    "Les vocations ne sont disponibles qu<1>une fois leur qu<^e>te termin<'e>e.\0"
    "Reconversion et une vocation secondaire sont disponibles d<`e>s le d<'e>but.\0"
    "Reconversion et une vocation secondaire se d<'e>bloquent <`a> l<1>abbaye des Vocations.\0";
#endif
#ifdef BUILD162
/* The pages for alchemy and Carry Over: the title, each row with its choices, then what every choice does. The last text is
 * for difficulties where the rows of Carry Over do nothing. English is the last thing in its part, so another language can
 * be longer, see alchemy_page.py. */
#ifdef BUILD170
enum {ALCHEMY_ROW=1,BOOKSHELVES_ROW=9,ALCHEMY_TIP=12,BOOKSHELVES_TIP=18,CARRY=20,CARRY_ROW=21,CARRY_TIP=33,CARRY_NONE=41};
#else
enum {ALCHEMY_ROW=1,ALCHEMY_TIP=9,CARRY=15,CARRY_ROW=16,CARRY_TIP=28,CARRY_NONE=36};
#endif
#define KEPT "Permanent\0" "Equipped\0"
#define KEPT_FR "Permanent\0" "<'E>quip<'e>\0"
PART(".block_text") static const char block_en[]=
    "Alchemy\0" "Ingredients\0" "1x\0" "2x\0" "4x\0" "8x\0" "All Recipes\0" "Off\0" "On\0"
#ifdef BUILD170
    "Recipe Markers\0" "On\0" "Off\0"
#endif
    "Twinkly spots give one item, as usual.\0" "Twinkly spots give two items.\0"
    "Twinkly spots give four items.\0" "Twinkly spots give eight items.\0"
    "You can only use recipes you know.\0" "You can use every recipe, even if you don<1>t know it.\0"
#ifdef BUILD170
    "Bookshelves with a new recipe have a marker.\0" "Bookshelves don<1>t have markers.\0"
#endif
    "Carry Over\0" "Abilities\0" KEPT "Stats\0" KEPT "Passives\0" KEPT "Spells\0" KEPT
    "Abilities from skill points stay when someone changes vocation.\0" "Abilities from skill points only count with their vocation.\0"
    "Stats from skill points stay when someone changes vocation.\0" "Only stats from skill points of the current vocations count.\0"
    "Passives stay with 100 points in the vocation<1>s own skill.\0" "Only passives of the current vocations work.\0"
    "Spells stay when someone changes vocation.\0" "Only spells of the current vocations can be used.\0"
    "Only for Rebal.+ and Reimag.\0";
BLOCK_WORDS static const char block_fr[]=
    "Alchimie\0" "Ingr<'e>dients\0" "1x\0" "2x\0" "4x\0" "8x\0" "Ttes recettes\0" "Non\0" "Oui\0"
#ifdef BUILD170
    "Marqueurs\0" "Oui\0" "Non\0"
#endif
    "Les endroits lumineux donnent un objet, comme d<1>habitude.\0" "Les endroits lumineux donnent deux objets.\0"
    "Les endroits lumineux donnent quatre objets.\0" "Les endroits lumineux donnent huit objets.\0"
    "Vous pouvez faire les recettes que vous connaissez.\0" "Vous pouvez faire chaque recette, m<^e>me inconnue.\0"
#ifdef BUILD170
    "Les biblioth<`e>ques avec une nouvelle recette ont un marqueur.\0" "Les biblioth<`e>ques n<1>ont pas de marqueurs.\0"
#endif
    "Acquis\0" "Aptitudes\0" KEPT_FR "Stats\0" KEPT_FR "Passifs\0" KEPT_FR "Sorts\0" KEPT_FR
    "Les aptitudes des pts de comp<'e>tence restent toujours.\0"
    "Les aptitudes des pts de comp<'e>tence ne comptent qu<1>avec leur vocation.\0"
    "Les stats des points restent apr<`e>s un changement de vocation.\0" "Seules les stats des vocations actuelles comptent.\0"
    "Les passifs restent avec 100 points dans leur vocation.\0" "Seuls les passifs des vocations actuelles comptent.\0"
    "Les sorts restent apr<`e>s un changement de vocation.\0" "Seuls les sorts des vocations actuelles comptent.\0"
    "Seulement en <'E>quil.+ et Reimag.\0";
#endif
#define TEXT(name) (french()?name##_fr:name##_en)

MENU static u32 french(void){return FN(0x0200fb10,u32)(FN(0x0200f398,void)())==2;}
MENU static const char *string(const char *s,u32 index){
    while(index--)while(*s++);
    return s;
}
/* A row's place in the lists: names has its name too, tips only its choices. */
MENU static u32 place(u32 row,u32 heading){
    u32 at=heading?2+TITLES:0;
    for(u32 i=0;i<row;i++)at+=rules[i].choices+heading;
    return at;
}

/* Misc.: the same list as before in a new order, with this page (9) under Transmog (8). In
 * multiplayer 8 is the game's own entry and the list stays as it is. */
extern void game_misc_list(void*,s16*,s16*);
#ifdef BUILD155    /* The page is full */
MORE USED void misc_list(void *camp,s16 *out,s16 *count){
#else
MENU USED void misc_list(void *camp,s16 *out,s16 *count){
#endif
    static const u8 order[10]={0,1,2,3,6,8,9,4,5,7};
    s16 list[10],n;
    game_misc_list(camp,list,&n);
    u32 shown=0,rows=0;
    for(s16 i=0;i<n;i++)shown|=1<<list[i];
    if(multiplayer()){
        for(;rows<(u32)n;rows++)out[rows]=list[rows];
#ifdef BUILD163
        out[rows++]=9;
#endif
    }else{
        shown|=1<<9;
        for(u32 i=0;i<10;i++)if(shown>>order[i]&1)out[rows++]=order[i];
    }
    *count=rows;
}
extern const char *transmog_string(void*,u32);
MENU USED const char *misc_string(void *messages,u32 id){
    if(id==4010)return TEXT(names);
    if(id==4029)return TEXT(menu_tip);
    return transmog_string(messages,id);
}
/* Eight rows fit the original window, two more need three tiles. */
MORE USED u32 misc_height(u32 rows){
    static const u8 more[3]={0,2,3};
    return rows<8?19-2*(8-rows):19+more[rows>10?2:rows-8];
}

/* The page is a window over Misc. and writes its descriptions into the box that Misc. has. There is
 * no room for another box. */
#define SOUND(n) FN(0x0205eab0,u32,u32,u32)(0x02108760,n,0)
/* Which row is at a place of the page. The third one for alchemy is newer than the rows behind it. */
#ifdef BUILD170
FULL static u32 row_at(u32 i){return mods.page==4&&i==2?BOOKSHELVES:first[mods.page]+i;}
#else
#define row_at(i) (first[mods.page]+(i))
#endif
#ifdef BUILD162
MENU static u32 rows_on_page(void){return shown_on[mods.page];}
#else
MENU static u32 rows_on_page(void){return first[mods.page+1]-first[mods.page];}
#endif
MENU static void cursor(u8 *manager,u32 rows,u32 at){
    FN(0x0205cf08,void*)(manager);
    FN(0x0205cf14,void*)(manager);
    for(u32 i=0;i<2;i++){
        u8 *c=manager+(i?0x54:4);
        FN(0x0205ba78,void*,u32,u32,u32)(c,1,rows,0);
        FN(0x0205badc,void*,u32)(c,rows);
        W(c,4)=1;
    }
    FN(0x0205bcec,void*,u32)(manager+4,at);
    FN(0x0205bb14,void*,u32)(manager+0x54,at);
}
/* The middle of every choice's column, and the first line of the rows. */
#ifdef BUILD150
BLOCK_WORDS static const u8 columns[4][5]={{124,182},{106,160,215},{106,142,179,215},{106,133,160,188,215}};
#define COLUMNS(count) columns[(count)-2]
#else
static const u8 columns[3][5]={{124,182},{106,160,215},{106,133,160,188,215}};
#define COLUMNS(count) columns[(count)==5?2:(count)-2]
#endif
enum {LEFT=8,TOP=88,WIDE=30,HIGH=12,FOOT=79};
MENU static u32 line(void){return rows_on_page()==5?12:13;}
MENU static u32 rows_top(void){static const u8 y[4]={36,30,23,19};return y[rows_on_page()-2];}

#ifdef BUILD162
/* The rows of Carry Over do nothing in Original and Rebal. */
#ifdef BUILD170
FULL static u32 idle(u32 row){return row-ABILITIES<4&&mode()<PLUS;}
#else
FULL static u32 idle(u32 row){return row>=ABILITIES&&mode()<PLUS;}
#endif
/* While friends are connected, for the host as soon as their world is open: a visitor could be on the way */
#ifdef BUILD163
FULL static u32 locked(u32 row){return SHARED>>row&1&&multiplayer();}
#else
#define locked(row) 0
#endif
/* From the list of a page behind the first four: the title, a row's name or what its choice does */
FULL static const char *own(u32 row,u32 what){
    u32 i=row-ALL_VOCATIONS,at;
    if(vocations_row(row))return string(TEXT(pages),!what?0:what==1?VOCATIONS_ROW+3*i:VOCATIONS_TIP+2*i+chosen(row));
    if(row<ABILITIES)i=row-INGREDIENTS,at=!what?0:what==1?ALCHEMY_ROW+5*i:ALCHEMY_TIP+4*i+chosen(row);
#ifdef BUILD170
    else if(row==BOOKSHELVES)at=what==1?BOOKSHELVES_ROW:BOOKSHELVES_TIP+chosen(row);
#endif
    else i=row-ABILITIES,at=!what?CARRY:what==1?CARRY_ROW+3*i:idle(row)?CARRY_NONE:CARRY_TIP+2*i+chosen(row);
    return string(TEXT(block),at);
}
#elif defined(BUILD161)
/* From the Vocations page's list: the title, a row's name or what its choice does */
EXTRA __attribute__((noinline)) static const char *own(u32 row,u32 what){
    u32 i=row-ALL_VOCATIONS;
    return string(TEXT(pages),!what?0:what==1?VOCATIONS_ROW+3*i:VOCATIONS_TIP+2*i+chosen(row));
}
#endif
MENU static void write_page(char *o,u32 at){
    const char *text=TEXT(names);
    u32 rows=rows_on_page(),y=rows_top();
#ifdef BUILD162
    u32 start=first[mods.page],edge=start==ALL_VOCATIONS?84:79;    /* Its names are longer */
    const char *title=mods.page<TITLES?string(text,2+mods.page):own(start,0);
#else
    const char *title=string(text,2+mods.page);
#ifdef BUILD161
    u32 edge=79;
    if(mods.page>=TITLES)title=own(ALL_VOCATIONS,0),edge=84;    /* Its names are longer */
#endif
#endif
    o=FORMAT(o,"<CURSOR=%d><PLTT=15><XY=12,4><N=0>%s</N>",at,string(text,0));
    o=FORMAT(o,"<XY=%d,4>%s<PLTT=13><XY=122,4><tri-L><XY=193,4><tri-R><PLTT=15><LINE=16><LINE=%d>",
             160-WIDTH(title)/2,title,FOOT);
#ifdef BUILD161
    o=FORMAT(o,"<SDRC=15,%d,16,1,%d>",edge,FOOT-16);
#else
    o=FORMAT(o,"<SDRC=15,79,16,1,%d>",FOOT-16);
#endif
    for(u32 i=0;i<rows;i++,y+=line()){
        u32 row=row_at(i),count=rules[row].choices,now=chosen(row);
#ifdef BUILD161
        const char *s=row<ALL_VOCATIONS?string(text,place(row,1)):own(row,1);
#else
        const char *s=string(text,place(row,1));
#endif
#ifdef BUILD162
        u32 ink=idle(row)||locked(row)?3:15;
        o=FORMAT(o,"<PLTT=%d><XY=12,%d><N=%d>%s</N>",ink,y,i+1,s);
#else
        o=FORMAT(o,"<XY=12,%d><N=%d>%s</N>",y,i+1,s);
#endif
        for(u32 k=0;k<count;k++){
            while(*s++);
            int x=COLUMNS(count)[k]-WIDTH(s)/2;
#ifdef BUILD162
            if(k==now)o=FORMAT(o,"<XY=%d,%d><tri-R><PLTT=%d>",x-6,y,ink==3?3:5);
            o=FORMAT(o,"<XY=%d,%d>%s<PLTT=%d>",x,y,s,ink);
#else
            if(k==now)o=FORMAT(o,"<XY=%d,%d><tri-R><PLTT=5>",x-6,y);
            o=FORMAT(o,"<XY=%d,%d>%s<PLTT=15>",x,y,s);
#endif
        }
    }
#ifdef BUILD162
    FORMAT(o,"<PLTT=15><XY=12,%d><N=%d>%s</N>",FOOT+4,rows+1,string(text,1));
#else
    FORMAT(o,"<XY=12,%d><N=%d>%s</N>",FOOT+4,rows+1,string(text,1));
#endif
}
MENU static void write_tip(char *o,u32 at){
    u32 rows=rows_on_page(),row=at-1<rows?row_at(at-1):0;
#ifdef BUILD163    /* difficulty156.c has the names of the difficulties, and what a locked row says */
    if(at-1<rows&&locked(row)){
        FN(W(0x2700000,28),char*,const char*,u32)(o,0,row==DIFFICULTY?mode():DIFFICULTIES);
        return;
    }
#endif
#ifdef BUILD161
    if(row>=ALL_VOCATIONS){
        FORMAT(o,"%s",own(row,2));
        return;
    }
#endif
#ifdef BUILD155
    if(at-1<rows&&row>=(french()?SCROLLING:WORLD_MAP)){    /* These have their own lists */
        FORMAT(o,"%s",string(TEXT(tips_more),place(row,0)-place(french()?SCROLLING:WORLD_MAP,0)+chosen(row)));
        return;
    }
#elif defined(BUILD151)
    if(row==SCROLLING&&french()){FORMAT(o,"%s",string(tips_more_fr,chosen(row)));return;}
#endif
#ifdef BUILD162    /* A difficulty has its full name first, and another text for a smaller party, see difficulty156.c */
    const char *tip=at-1<rows?string(TEXT(tips),place(row,0)+chosen(row)):TEXT(menu_tip);
    if(row==DIFFICULTY)FN(W(0x2700000,28),char*,const char*,u32)(o,tip,mode());
    else FORMAT(o,"%s",tip);
#else
    FORMAT(o,"%s",at-1<rows?string(TEXT(tips),place(row,0)+chosen(row)):TEXT(menu_tip));
#endif
}
MENU static void draw(u8 *camp,u8 *manager,u32 at){
    char *text=(char*)W(camp,0x1bd0);
    write_page(text,at);
    FN(0x0205d5e0,void*,u32,char*,u32,u32)(manager,PAGE,text,0,0);
    write_tip(text,at);
    FN(0x0205d5e0,void*,u32,char*,u32,u32)(manager,TIP,text,0,0);
}
MENU static void open(u8 *camp,u8 *manager){
    char *text=(char*)W(camp,0x1bd0);
    FN(0x0205de34,void*,u32,u32)(manager,0,2);
    B(manager,0xb1)=PAGE;
    H(manager,0xa4)=LEFT/8,H(manager,0xa6)=TOP/8;       /* Place and size in tiles */
    H(manager,0xa0)=WIDE,H(manager,0xa2)=HIGH;
    H(manager,0xa8)=12,H(manager,0xaa)=7;               /* Where the text starts, and its lines */
    H(manager,0xac)=10,H(manager,0xae)=13;
    B(manager,0xb5)=1,B(manager,0xb7)=10;
    write_page(text,1);
    /* All windows share 0x8000 bytes of tiles and the French ones are too wide for one more. So this
     * one starts early if it has to, in the part of Misc. that it covers. Closing draws Misc. again. */
    u8 *misc=(u8*)FN(0x0205d82c,void*,u32)(manager,MISC);
    u32 size=W(misc,0xa4),space=0x8000-WIDE*HIGH*32-W(misc,0xa0);
    if(size>space)W(misc,0xa4)=space;
    FN(0x0205d314,void*,char*,u32,u32,u32,u32,u32,u32)(manager,text,0,0,0,0,0,0);
    W(misc,0xa4)=size;
    FN(0x0205dec4,void*,u32,u32)(manager,TIP,0);        /* Not grey like the rest of Misc. */
    cursor(manager,rows_on_page()+2,1);
    draw(camp,manager,1);
}
/* What the stylus is on: a row and maybe one of its choices, or an arrow in the title. */
FULL static u32 touched(u32 *row,u32 *choice,int *turn){
    if(!B(0x02114e54,0x55))return 0;
    int x,y;
    FN(0x02012a94,u32,int*,int*)(0x02114e54,&x,&y);
    x-=LEFT,y-=TOP;
    if(y>=0&&y<16){
        *turn=x>=114&&x<136?-1:x>=184&&x<206?1:0;
        return *turn!=0;
    }
    y-=rows_top()-2;
    if(x<0||y<0)return 0;
    u32 rows=rows_on_page(),end=line();
    for(*row=0;*row<rows&&(u32)y>=end;end+=line())++*row;
    if(*row==rows)return 0;
    *choice=chosen(row_at(*row));
    if(x<82)return 1;
    u32 count=rules[row_at(*row)].choices;
    const u8 *middle=COLUMNS(count);
    for(*choice=0;*choice<count-1&&x>(middle[*choice]+middle[*choice+1])/2;)++*choice;
    return 1;
}
#ifdef BUILD151    /* The page is full */
MORE USED void page_open(u8 *camp){
#else
MENU USED void page_open(u8 *camp){
#endif
    SOUND(CONFIRM);
    B(camp,0xf80)=W(camp,0x1bb8);
    W(camp,0x247c)&=~4;
    W(camp,0x1bb8)=PAGE;
    W(camp,0x1bc0)=0;
}
#ifdef BUILD162
FULL static void keep(u32 row,u32 value){
    if(row==DIFFICULTY)value=value<PLUS?value+4:2*(value-PLUS);
    else if(vocations_row(row))value=value==usual()?0:2-value;
    else value^=rules[row].normal;
    mods.choice[row]=value;
}
/* After another difficulty: its tables, and everyone's stats and spells again, see difficulty156.c */
#define stats() FN(W(0x2700000,8),void)()
#endif
MENU USED void page_update(u8 *camp){
    u8 *manager=camp+0xec8;
    u32 moved=W(camp,0x1bc8);
    W(camp,0x1bc8)=0;
    if(!W(camp,0x1bc0)){
        mods.page=0;
        open(camp,manager);
        W(camp,0x1bc0)=1;
        return;
    }
    W(camp,0x247c)|=4;
    u32 at=FN(0x0205d7a4,void*)(manager),rows=rows_on_page(),row=at-1,choice=0;
    int turn=0,step=0;
    if(touched(&row,&choice,&turn)){
        if(!turn){
            at=row+1;
            step=(int)(choice-chosen(row_at(row)));
            cursor(manager,rows+2,at);
            moved=1;
        }
    }else{
        step=PRESSED(0x20)?-1:PRESSED(0x10)?1:0;
        turn=PRESSED(0x200)?-1:PRESSED(0x100)?1:0;
        if(!at)turn=PRESSED(0x401)?1:turn?turn:step;
    }
    if(turn){
        mods.page=turn>0?(mods.page==PAGES-1?0:mods.page+1):mods.page?mods.page-1:PAGES-1;
        rows=rows_on_page();
        if(at)at=1;
        cursor(manager,rows+2,at);
        SOUND(CONFIRM);
        moved=1;
    }else if(step&&row<rows){
        u32 r=row_at(row),value=chosen(r)+step;
#ifdef BUILD162
        if(value<rules[r].choices&&!idle(r)&&!locked(r)){
            keep(r,value);
#else
        if(value<rules[r].choices){
            mods.choice[r]=value^rules[r].normal;
#endif
            SOUND(CONFIRM);
            moved=1;
        }
    }
    u32 done=at==rows+1&&(PRESSED(0x401)||FN(0x0205da48,void*,u32)(manager,PAGE));
    if(done)SOUND(CONFIRM);
    if(done||FN(0x02161b48,void*,u32)(camp,1)){
        W(camp,0x247c)&=~4;
#ifdef BUILD162
        if(!done)FN(W(0x2700000,32),void)();
        stats();
#endif
        FN(0x02156e90,void*)(camp);
        FN(0x02182c18,void*,u32,u32)(camp,TIP,0);
        return;
    }
    if(moved)draw(camp,manager,at);
}

#ifdef BUILD162
#define PARTY_HAS(data,item) FN(0x02086afc,u32,u32)(data,item)
/* What someone picks up at a twinkly spot, on the world map and in the two spots of data/bin/izmitm.bin. The game gives
 * one and writes the message for one. This gives the rest, as far as the bag has room, and writes how many it was. */
BLOCK USED u32 pick_up(void *give,u32 kind,u32 item,char *out,u32 last){
    BLOCK_WORDS static const u8 times[4]={1,2,4,8};
    BLOCK_WORDS static const char several[]="<val_1> <PLR",several_german[]="<val_1> <INDEF_ART_PLR";
    BLOCK_WORDS static const char several_italian[]="<INDEF_ART_PLR",number_italian[]=" Ben <val_1>!";
    u32 count=times[mod(INGREDIENTS)],game=FN(0x0200f398,void)(),data=FN(0x02010838,u32)(game),had=PARTY_HAS(data,item);
    u32 shown=FN(0x0207d548,void*,u32,u32,char*,u32)(give,kind,item,out,last);
    if(!shown||count==1)return shown;
    FN(0x0207d310,void*,u32,u32,u32)(give,item,count-1,0);
    count=PARTY_HAS(data,item)-had;
    if((int)count<2)return shown;
    /* The same steps as in 0x0207d548, with the number */
    u32 message=FN(0x020421b0,void)(),actor[3],name[3];
    char names[2][0x80],text[0x80],*o=text;
    FN(0x02046390,u32)(message);
    FN(0x020e4c04,void*,u32)(actor,FN(0x020100c0,u32)(game));
    W(message,0)=(u32)actor;
    FN(0x0200f374,void*,u32)(names,sizeof names);
    FN(0x020e46d4,void*)(name);
    name[0]=(u32)names[0],name[1]=(u32)names[1];
    FN(0x020dcf8c,u32,void*)(item,name);
    W(message,0x18)=(u32)name;
    FN(0x020465d0,u32,u32,u32)(message,0,count);
    /* "an item" becomes "4 items", <INDEF_ART_SGL_..> to <val_1> <PLR_..>. The German name needs its case, and the Italian
     * one its article, with the number behind the sentence. That's how the Krak Pot says it too. */
    u32 italian=FN(0x0200fb10,u32)(game)==4;
    for(const char *s=(char*)FN(0x020e51dc,u32)(84);(*o=*s);)
        if(*s=='<'&&s[1]=='I'){
            s+=14;
            o=FORMAT(o,italian?several_italian:*s&&s[1]=='A'?several_german:several);
        }else o++,s++;
    if(italian)FORMAT(o,number_italian);
    FN(0x02046618,u32,u32,char*,char*,u32,u32,u32)(message,12,text,out,0xe3,0,1);
    return shown;
}
/* The Krak Pot copies the known recipes from the save when it opens. With All Recipes the others go into that copy too,
 * as known but not made, and never into the save. The game puts a recipe there itself once it's made. */
BLOCK USED void recipes(void *pot,const u8 *book,s16 *known,u32 room){
    if(mod(ALL_RECIPES))for(u32 i=0;i<(u16)H(book,10);i++){
        s16 id=H(W(book,4)+32*i,0);
        for(s16 *at=known;at<known+2*room;at+=2)if(*at==id||*at<=0){
            *at=id;
            at[1]|=2;
            break;
        }
    }
    FN(0x02153744,void*,const void*,void*,u32)(pot,book,known,room);
}
/* Which of the four rows of Carry Over are on Equipped, one bit each, and bit 4 if they count at all */
USED BLOCK u32 equipped(void){
    u32 bits=0;
    if(mode()<PLUS)return 0;
    for(u32 row=SPELLS;row>=ABILITIES;row--)bits=bits*2+mod(row);
    return bits|16;
}
USED PART(".block_start") static const u32 block[]={(u32)pick_up,(u32)recipes,(u32)equipped,
#ifdef BUILD163
    SHARED,(u32)&mods.visit
#endif
};
#endif

#ifdef BUILD161
/* The vocations. Both only change what this player can do, so they count in multiplayer too. */
USED EXTRA u32 all_vocations(void){return !chosen(ALL_VOCATIONS);}

/* The Hero has Jack's Knack (254) for free. With Story only once Jack changes vocations at Alltrades Abbey, in chapter 7
 * of the Abbey's own part of the story, or if somebody has a second vocation already. Otherwise it has to be learned. */
EXTRA static u32 second(u32 vocation){return vocation-0xd1<12;}
USED EXTRA u32 knack(const u8 *hero,u32 skill){
    if(!chosen(SECOND_VOCATION)||B(FN(0x0205ec44,void)(),0x1c)>=7)return 1;
    u32 game=FN(0x0200f398,void)();
    u64 party=((u64(*)(void))0x023d53e8)();    /* Who's in it, and how many */
    for(u32 i=0;i<party>>32;i++){
        const u8 *who=(const u8*)FN(0x0200fe00,u32,u32)(game,B((u32)party,i));
        if(who&&!W(who,0x1c4)&&second(B(W(who,0x150),0x193)))return 1;    /* Not a visitor in multiplayer */
    }
    const u8 *waiting=(const u8*)FN(0x02010838,u32)(game);    /* At Patty's */
    for(u32 i=B(waiting,0x2c8c);i--;)if(second((u16)H(waiting+0x23c*i,0xfd6)-0x7900))return 1;
    return FN(0x0209acbc,const u8*,u32)(hero,skill);
}
USED PART(".extra_start") static const u32 extra[]={(u32)all_vocations,(u32)knack,(u32)&mods.phase};
#endif

extern u8 __bss_start[],__bss_end[];
USED __attribute__((section(".start"))) static const u32 header[]={
    0x37343142,(u32)save,(u32)load,(u32)clear,(u32)step,(u32)battle_exp,(u32)battle_gold,(u32)drop_roll,(u32)percent_roll,
    (u32)drop_count,(u32)difficulty,(u32)walk,(u32)letters,(u32)sight,(u32)touch,
    (u32)misc_list,(u32)misc_string,(u32)misc_height,(u32)page_open,(u32)page_update,
#ifdef BUILD162
    (u32)rebalanced,(u32)reimagined,
#endif
    (u32)__bss_start,(u32)__bss_end};
