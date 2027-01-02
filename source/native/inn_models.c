/* Build 176: the guests in the inn's rooms are 3D models like the party, and the party's members can't be seen there. See
 * ../inn_models.py. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef int s32;
#define B(p,o) (*(volatile u8 *)((p)+(o)))
#define H(p,o) (*(volatile u16 *)((p)+(o)))
#define W(p,o) (*(volatile u32 *)((p)+(o)))
#define CALL(a,...) ((u32(*)())(a))(__VA_ARGS__)
#define USED __attribute__((used))
#define GAME CALL(0x0200f398)
#define HEAP CALL(0x023dfd7c)   /* The extra memory */
#define ID 5                    /* What the game calls the guest it's just making */
#define PARTS 11                /* Models of one person, face, hair, weapon and so on. Their numbers start at 12*ID+19. */
#define ROOM 6                  /* The game puts no more guests in a room */
#define TURN 0x333              /* As fast as an ordinary person, in each picture */
#define CIRCLE 0x6488
#define BLOCK 0x7ec             /* What the game keeps about one person's models */
#define MODELS 0x11800          /* Their memory, what 0x020542c4 takes */
#define PIXELS 0x4000           /* Textures and colours, as much as a member of the party has */
#define COLOURS 0x600

USED void enter(void);
USED u32 block(void);
USED void place(u32 block,u32 texture);
USED u32 keep(u32 entry);
USED void draw(u32 field,u32 person);
USED void update(u32 person);
USED u32 unseen(u32 member);
USED void leave(u32 field);
USED u32 unmarked(u32 member);
extern u32 region;              /* The map's part of the texture memory. Its people's pictures go there too. */
__attribute__((section(".start"),used)) static const void *const api[]={enter,block,place,keep,draw,update,unseen,leave,unmarked};

static u32 alone;               /* The hero is in a guests' room and the companions can't be seen */
static u32 here,made,memory;    /* Guests in this room, how many have their memory, and where that is */
static struct guest{u32 model,parts[PARTS];} guests[ROOM];
static u32 heaps[ROOM][5],textures[ROOM][28];

static u32 company(void){return CALL(0x0202b7e8,CALL(0x0202ae28));}     /* Connected with other players, as a host or a visitor */

/* The guests' pools have to leave the game's list of pools before their memory goes back, or the game hangs on a later map */
static void forget(void){
    for(u32 i=0;i<ROOM;i++){CALL(0x02032740,heaps[i]);guests[i].model=0;}
    if(memory)CALL(0x02012db4,HEAP,memory);
    alone=here=made=memory=0;
}
/* A new map, before its people are made. Guests live on the inn's floors 2 to 6. Floor 1 has the counter, 7 and 8 are other
 * rooms, and the special guests have maps of their own. Nothing changes there, or while somebody is playing along. An empty
 * room has no people to make, but the companions stay out of it too. */
void enter(void){
    u32 save=CALL(0x02012ff4),inn=save+0x840,map=H(save,0),floor,list[ROOM];
    forget();
    if(!CALL(0x020981f4,inn,map)||CALL(0x02098250,inn,map))return;
    if((floor=CALL(0x02098294,inn,map))<2||floor>6)return;
    if(company())return;
    here=CALL(0x020984ec,inn,floor,list);
    if(here&&!(memory=CALL(0x02012d98,HEAP,here*(BLOCK+MODELS))))here=0;
    else alone=1;
}
/* The memory for a guest's models, or 0 to use the game's. It has enough for one guest. */
u32 block(void){
    if(made>=here)return 0;
    u32 b=memory+made*(BLOCK+MODELS),*heap=heaps[made],*texture=textures[made];
    CALL(0x0207dfa0,region);CALL(0x0207de58,texture,PIXELS,COLOURS);CALL(0x0207dfbc,region);
    if(texture[21]!=PIXELS||texture[27]!=COLOURS)return 0;
    CALL(0x02032740,heap);CALL(0x02032500,heap,b+BLOCK,MODELS);
    CALL(0x02054290,b);CALL(0x020542c4,b,heap,texture);
    return b;
}
/* Just before the models are loaded, their textures get their places. The game takes its own guest's for everyone who isn't in the party. */
void place(u32 block,u32 texture){CALL(0x020543fc,block,made<here&&block==memory+made*(BLOCK+MODELS)?(u32)textures[made]:texture);}

static void swap(struct guest *g){
    u32 *t=(u32 *)(GAME+8),i,k=g->model;
    g->model=t[ID];t[ID]=k;
    for(i=0;i<PARTS;i++){k=g->parts[i];g->parts[i]=t[12*ID+19+i];t[12*ID+19+i]=k;}
}
/* A guest's models are ready. Before, the game took three pictures of them and threw them away. */
u32 keep(u32 entry){
    u32 m=W(GAME+8,4*ID);
    if(made>=here||W(m,0x154)!=memory+made*(BLOCK+MODELS))return 0;
    swap(&guests[made++]);
    B(entry,2)=0;
    return 1;
}
static struct guest *find(u32 person){
    for(struct guest *g=guests;g<guests+ROOM;g++)if(g->model&&g->model==W(person,0x1c))return g;
    return 0;
}
void draw(u32 field,u32 person){
    struct guest *g=find(person);
    if(!g)return;
    swap(g);CALL(0x0218eafc,field,ID);swap(g);
}
void update(u32 person){
    struct guest *g=find(person);
    if(!g)return;
    u32 m=g->model;s32 now=W(m,0x54),way=(s32)W(m,0x2d4)-now;
    swap(g);CALL(0x02034d30,m);swap(g);
    if(!way){H(m,0x2d0)&=~2u;return;}
    if(way>CIRCLE/2)way-=CIRCLE;
    if(way<-CIRCLE/2)way+=CIRCLE;
    if(way>TURN)way=TURN;else if(way<-TURN)way=-TURN;else way=(s32)W(m,0x2d4)-now;
    H(m,0x2d0)|=2;
    CALL(0x0203db44,m,W(m,0x50),CALL(0x02030f40,now+way),W(m,0x58));
}
/* The game doesn't show the members while they stand in the hero after a door, until they walk. Here it stays like that, but
 * not for players who join while the hero is in the room. */
u32 unseen(u32 member){
    if(!alone||!(H(member,0)&0x1000)||company())return 0;
    B(member,0x1ce)|=4;
    return 1;
}
/* Their marks on the top map. Whoever leads is never hidden and keeps the mark. */
u32 unmarked(u32 member){return alone&&(B(member,0x1ce)&4);}
/* The field is taken down */
void leave(u32 field){CALL(0x02190238,field);forget();}
