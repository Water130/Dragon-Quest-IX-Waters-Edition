/* With two weapons, the Attack the menus show also counts what the off hand adds. See off_hand.py for the places.
 *
 * Someone's own number stays without it, because the battle, the tactics and the messages to other consoles use that one. The
 * off hand hits with its own weapon's Attack and that kind's skills instead of the main one's, never with more than the main
 * hand, and for half of it, or for all of it with Dually Deadly. So that's also how much more the menus show. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
static inline u32 far(const void *p){__asm__("":"+l"(p));return (u32)p;}

/* Someone's data: their Attack and the two items, as in two_weapons156.c. An item has its kind, its number, and where its
 * values are. */
enum {ATTACK=0x70,WEAPON=0x294,SHIELD=0x2b4,VALUES=0,KIND=8,ID=0x18,DEADLY=163,MOST=999};
extern u8 both[],compared[];    /* Of two_weapons156.c: if the two match and both hit, and which place an item is for */

/* What someone's Attack has from a weapon: its own, and what they learned for that kind, like "+10 when equipped with a knife" */
static u32 from(u32 p,u32 item){return (W(W(item,VALUES),8)&1023)+FN(0x2085ce0,u32,u32)(p,W(item,KIND)>>4&31);}
/* The Attack the off hand hits with */
static u32 own(u32 p,u32 attack,u32 first,u32 second){
    u32 n=attack-from(p,first)+from(p,second);
    return n>attack?attack:n;
}
/* The same for two_weapons156.c, when it hits */
USED u32 hits(u32 p,u32 attack){return own(p,attack,p+WEAPON,p+SHIELD);}
/* What they'd show with these two items. `attack` is without the second one. */
static u32 shown(u32 p,u32 attack,u32 first,u32 second){
    u16 *main=&H(p,WEAPON+ID),*other=&H(p,SHIELD+ID),ids[2]={*main,*other};
    *main=H(first,ID),*other=H(second,ID);
    u32 match=FN(far(both),u32)(p);
    *main=ids[0],*other=ids[1];
    if(!match)return attack;
    u32 n=own(p,attack,first,second);
    attack+=FN(0x2083b10,u32,u32)(p,DEADLY)?n:n/2;
    return attack>MOST?MOST:attack;
}

/* Attributes, Tactics, Whole Party and the skill points */
USED u32 now(u32 p){return shown(p,H(p,ATTACK),p+WEAPON,p+SHIELD);}
/* What changes with another item, for the Equip screen, shops and the items' window: the item, and the Attack now and then */
enum {ITEM=0,NOW=0x38,THEN=0x3a};
USED void change(u32 p,u32 s){
    u32 item=W(s,ITEM),first=p+WEAPON,second=p+SHIELD;
    H(s,NOW)=shown(p,H(s,NOW),first,second);
    if(item){
        u32 place=FN(far(compared),u32)(W(item,KIND)&15);
        if(!place)first=item;
        else if(place==1)second=item;
    }
    H(s,THEN)=shown(p,H(s,THEN),first,second);
}
__attribute__((used,section(".start"))) static const u32 api[]={(u32)now,(u32)change,(u32)hits};
