/* Six consoles: a host and up to five friends. See consoles.py for the places in the game.
 *
 * The fourth and fifth friend have the numbers 233 and 234, the same as the characters 5 and 6. Where the game has a row or a
 * bit for each player, theirs are 4 and 5. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(volatile u8*)((u32)(p)+(i)))
#define H(p,i) (*(volatile u16*)((u32)(p)+(i)))
#define W(p,i) (*(volatile u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define USED __attribute__((used))
enum {MORE=233,CONSOLES=6};
static u32 game(void){return FN(0x200f398,void)();}
static u32 field(void){return FN(0x218b5b0,void)();}
static u32 object(u32 id){return FN(0x200fd80,u32,u32)(game(),id);}
static u32 row(u32 id){return id<4?id:id-MORE+4;}
static u32 number(u32 row){return row<4?row:row+MORE-4;}

/* The connection (link). Consoles have a place in the wireless group, 0 is the host. Behind +0x1038 is the player's number for
 * each of these places, 0 for nobody. The others' frames are in the order of the places. */
enum {OWN=0x7c0,FRAMES=0xbc0,FRAME=0x74,GOT=0xfc4,NUMBERS=0x1038,LAST=0x1048,JOINED=0x1011,ASKED=0x100f,LEFT=0x100e};
static u32 my_place(void){return FN(0x202df68,void)();}
static u32 place_of(u32 link,u32 player){return FN(0x202bccc,u32,u32)(link,player);}
static u32 frame_of(u32 link,u32 player){return FN(0x202c188,u32,u32)(link,player);}
static u32 connected(u32 link,u32 player){return FN(0x202c1d0,u32,u32)(link,player);}
static u32 is_host(u32 link){return FN(0x202c518,u32)(link);}
static u32 online(void){return FN(0x202b7e8,u32)(FN(0x202ae28,void)());}

/* A frame has a header (16 bytes) and room for five messages of 20: the type, a counter that nobody reads, two unused bytes and
 * 16 of content. What goes through the air is the header and SENT messages without those three bytes. Six of them fit into one
 * packet. The header has bits that were always 0 or are only needed once, they hold more: which of 5 and 6 are there, and from
 * the host, the rows of the players at the places 1 to 5 (three bits each). */
enum {HEADER=16,MESSAGE=20,SENT=4,AIR=HEADER+17*SENT};
static u8 air[AIR] __attribute__((aligned(4)));
static u32 extra[CONSOLES],mine;                /* For each place, and for the frame that's sent next */
static u32 there(u32 bits){return bits&3;}      /* 5 and 6 */
static u32 row_at(u32 bits,u32 place){return bits>>(3*place-1)&7;}
USED u32 send(u32 link){
    u32 own=link+OWN,bits=there(mine);
    if(is_host(link))for(u32 i=1;i<CONSOLES;i++)bits|=row(B(link,NUMBERS+i))<<(3*i-1);
    for(u32 i=0;i<HEADER;i++)air[i]=B(own,i);
    H(air,2)=(H(own,2)&~0x7e0)|(bits&63)<<5;
    H(air,4)=(H(own,4)&63)|(bits>>6&0x3ff)<<6;
    H(air,6)=(H(own,6)&0xfff)|(bits>>16)<<12;
    u8 *to=air+HEADER;
    for(u32 from=own+HEADER,n=0;n<SENT;n++,from+=MESSAGE){
        *to++=B(from,0);
        for(u32 i=4;i<MESSAGE;i++)*to++=B(from,i);
    }
    return FN(0x202dce4,const u8*)(air);
}
USED void receive(u32 link){
    for(u32 place=0;place<CONSOLES;place++){
        u32 to=link+FRAMES+place*FRAME;
        const u8 *from=(const u8*)FN(0x202dcc4,u32)(place);
        W(link,GOT+4*place)=!!from;
        if(!from){H(to,0)&=~0x18;continue;}
        for(u32 i=0;i<HEADER;i++)B(to,i)=from[i];
        extra[place]=(H(from,2)>>5&63)|(u32)(H(from,4)>>6)<<6|(H(from,6)>>12&1)<<16;
        H(to,2)&=~0x7e0;H(to,4)&=63;H(to,6)&=0xfff;
        from+=HEADER;
        for(u32 n=0;n<5;n++){
            u32 message=to+HEADER+n*MESSAGE;
            B(message,0)=n<SENT?*from++:255;
            if(n<SENT)for(u32 i=4;i<MESSAGE;i++)B(message,i)=*from++;
        }
    }
}
/* Who has given their commands in a battle: +0x54f4 for four players, the other two are here */
static u32 ready[2];                            /* The message has six bits for the player: 41 and 42 */
USED void done(u32 fight,u32 player,u32 is){
    if(player<4)W(fight,0x54f4+4*player)=is;
    else if((player&=63)-41<2)ready[player-41]=is;
}
/* Which of 5 and 6 are on this console, for the next frame. The game has just done that for 0 to 3. */
USED void present(void){
    u32 scene=W(field(),0x3734);
    mine=0;
    for(u32 i=0;i<2;i++)if(object(MORE+i))mine|=1<<i;
    if(!FN(0x21b8468,u32)(W(field(),0x3718)))ready[0]=ready[1]=0;
    if(FN(0x21bd3a4,u32)(scene))mine&=~(B(scene,0x174)>>4);
}
/* How many there are in a world, for everyone who looks for one. The game has counted 0 to 3. */
USED u32 people(u32 n){return n+!!object(MORE)+!!object(MORE+1);}
/* Does that frame say that the character is still on its console? */
USED u32 knows(u32 frame,u32 id){
    u32 bits=mine;
    if(id<4)return H(frame,2)>>1&15&1<<id;
    for(u32 place=0,at=FN(0x202ae28,void)()+FRAMES;place<CONSOLES;place++,at+=FRAME)if(at==frame)bits=extra[place];
    return there(bits)&1<<(id-MORE);
}
USED u32 nobody_knows(u32 link,u32 id){
    for(u32 place=0;place<CONSOLES;place++){
        u32 player=B(link,NUMBERS+place),frame;
        if((place&&!player)||!connected(link,player))continue;
        frame=place==my_place()?link+OWN:frame_of(link,player);
        if(frame&&knows(frame,id))return 0;
    }
    return 1;
}
/* Somebody comes into this player's view. The first four have a bit in the character. */
USED void near(u32 body,u32 id,u32 is){
    static u8 more;
    volatile u8 *bits=id<4?&B(body,0xc2):&more;
    u32 bit=1u<<(row(id)&3);
    if(is&&!(*bits&bit))H(body,0xb2)=0;
    *bits=is?*bits|bit:*bits&~bit;
}
/* What every player said last. The scene has four rows, the other two are here. */
static u32 lines[2][12];
USED u32 said(u32 id){return id<4?field()+0x435c+id*0x30:(u32)lines[id-MORE];}
/* Characters that step aside while a door opens, and come back: a bit for each, the place and the direction. The other two rows are
 * here as well. */
static u32 aside[2][4];
static u32 *kept(u32 scene,u32 id,u32 **angle){
    if(id<4){*angle=(u32*)(scene+0x1b8+4*id);return (u32*)(scene+0x188+12*id);}
    *angle=&aside[id-MORE][3];
    return aside[id-MORE];
}
USED void step_aside(u32 scene,u32 id){
    u32 bit=1u<<row(id),body=FN(0x200fe00,u32,u32)(game(),id),*angle,*to=kept(scene,id,&angle);
    B(scene,0x174)|=bit;B(scene,0x175)&=~bit;
    if(!body)return;
    FN(0x2013b64,u32*,u32)(to,body+0x44);
    *angle=W(body,0x54);
}
USED void step_back(u32 scene,u32 id){
    u32 bit=1u<<row(id),was=B(scene,0x174)&bit,body,*angle,*from=kept(scene,id,&angle);
    B(scene,0x174)&=~bit;B(scene,0x175)|=bit;
    if(!was||!(body=FN(0x200fe00,u32,u32)(game(),id)))return;
    FN(0x2013b64,u32,u32*)(body+0x44,from);
    W(body,0x50)=0;W(body,0x54)=*angle;W(body,0x58)=0;
}
/* Which way 5 and 6 looked, before and after everybody is made again */
USED void looks(u32 again){
    static u16 was[2];
    for(u32 i=0;i<2;i++){
        u32 body=FN(0x200fe00,u32,u32)(game(),MORE+i);
        if(!body)continue;
        if(!again)was[i]=H(body,0xae);
        else if(FN(0x2039898,u32)(body)!=MORE+i&&H(body,0)&0x1000)FN(0x2033884,u32,int)(body,(short)was[i]);
    }
}
/* Who has seen that a monster on the map is gone (four bits), and who is done with it (four more). The byte behind them was free. */
USED void seen(u32 monster,u32 id,u32 done){
    u32 r=row(id);
    if(r<4)B(monster,0x17e)|=(done?17:1)<<r;
    else B(monster,0x17f)|=(done?17:1)<<(r-4);
}
USED u32 all_seen(u32 monster){
    u32 link=FN(0x202ae28,void)();
    for(u32 r=0;r<6;r++)if(!connected(link,number(r))||FN(0x200ff68,u32,u32)(game(),number(r)))seen(monster,number(r),1);
    return (B(monster,0x17e)&15)==15&&(B(monster,0x17f)&3)==3;
}
USED u32 all_done(u32 monster){return B(monster,0x17e)==255&&(B(monster,0x17f)&51)==51;}
/* Every picture. This is the game's own function for up to six. */
static void numbers(u32 link){                          /* The host gives new consoles the first free number */
    u32 places=FN(0x202bc9c,u32)(link);
    if(!B(link,JOINED))return;
    for(u32 place=1;place<CONSOLES;place++){
        if(!(places>>place&1)||B(link,NUMBERS+place))continue;
        for(u32 r=1;r<6;r++){
            u32 id=number(r),used=knows(link+OWN,id);
            for(u32 i=1;i<CONSOLES;i++)if(B(link,NUMBERS+i)==id)used=1;
            if(!used){B(link,NUMBERS+place)=id;break;}
        }
    }
}
static void come_and_go(u32 link){                      /* The host again: who's new and who has left */
    B(link,LEFT)=0;
    for(u32 r=1;r<6;r++){
        u32 id=number(r),in=FN(0x202bd44,u32,u32)(link,id);
        if(B(link,ASKED)&1){                            /* The world is being closed */
            if(connected(link,id)&&!in)FN(0x202c22c,u32,u32)(link,id);
            continue;
        }
        if((B(link,ASKED)&1<<(place_of(link,id)&31))&&!knows(link+OWN,id)){
            if(!in)FN(0x202c22c,u32,u32)(link,id);
        }else if(connected(link,id)){
            if(!in)FN(0x202c5cc,u32,u32)(link,id);
        }else if(in){
            FN(0x202c1f8,u32,u32)(link,id);
            FN(0x202c670,u32,u32)(link,id);
            if(W(link,0)){
                u32 text=said(id);
                for(u32 i=0;i<0x30;i+=4)W(text,i)=0;
            }
        }
    }
}
USED void update(u32 link){
    volatile u16 state[CONSOLES],places[CONSOLES];
    for(u32 r=0;r<6;r++){
        state[r]=places[r]=0;
        u32 id=number(r),frame=id==B(link,NUMBERS+my_place())?0:frame_of(link,id);
        if(!frame)continue;
        state[r]=H(frame,0)&7;places[r]=H(frame,4);
        H(frame,0)&=~7;H(frame,4)=0;
    }
    if(FN(0x2046718,u32,u32)(FN(0x20d6c10,void)(),0x1000000)){W(link,0)=-1;return;}
    u32 wireless=FN(0x202d6b8,void)();
    if(wireless==7){
        u32 id=FN(0x202d8f8,void)();
        H(link,4)++;
        FN(0x202db74,u32,u32,u32)(4,H(link,4),id);
    }else if(wireless==9)W(link,0)=-1;
    switch(W(link,0)){
        case 2:FN(0x202bc10,u32,u32)(link,1);break;
        case 3:FN(0x202c488,u32)(link);break;
        case 5:FN(0x202bc10,u32,u32)(link,1);           /* and */
        case 6:FN(0x202bf50,u32)(link);FN(0x202c05c,u32)(link);
    }
    if(W(link,0xfc0)){                                  /* Nothing new */
        for(u32 r=0;r<6;r++){
            u32 id=number(r),frame=id==B(link,NUMBERS+my_place())?0:frame_of(link,id);
            if(!frame)continue;
            H(frame,0)=(H(frame,0)&~7)|state[r];H(frame,4)=places[r];
        }
    }else if(is_host(link)){
        numbers(link);
        come_and_go(link);
    }else for(u32 place=1;place<CONSOLES;place++){
        u32 r=row_at(extra[0],place),id=r?number(r):0;
        B(link,NUMBERS+place)=id;
        if(id)B(link,LAST+place)=id;
    }
    if(B(link,NUMBERS+my_place())&&FN(0x202d6c8,void)()==0x14)FN(0x202c5cc,u32,u32)(link,0);
}

/* The battles that are going on, up to six because everyone can have their own. Like the game's four, but with room for six players:
 * the battle, its music, whose it is (byte 4, 255 for nobody's yet), how long it's been waiting (half word 6), and from byte 8 on what
 * each player does: 1 fights, 0 doesn't, 255 hasn't answered yet. */
enum {BATTLES=6,OWNER=4,WAITED=6,DOES=8,UNKNOWN=255,ENDED=0x21c9c64};
static u32 battles[BATTLES][4];
USED u32 list(void){return (u32)battles;}
USED void clear(u32 battle){
    H(battle,0)=0;H(battle,2)=0x75a4;B(battle,OWNER)=UNKNOWN;B(battle,5)=0;
    for(u32 r=0;r<6;r++)B(battle,DOES+r)=UNKNOWN;
}
USED void clear_all(void){for(u32 i=0;i<BATTLES;i++)clear((u32)battles[i]);}
USED u32 find(u32 list_,u32 id){
    (void)list_;
    for(u32 i=0;i<BATTLES;i++)if(H(battles[i],0)==id)return (u32)battles[i];
    return 0;
}
static u32 where(u32 player){
    for(u32 i=0;i<BATTLES;i++)if(B(battles[i],DOES+row(player&255))==1)return (u32)battles[i];
    return 0;
}
USED u32 in_it(u32 list_,u32 id,u32 player){(void)list_;u32 battle=where(player);return battle&&H(battle,0)==id;}
USED u32 all_known(u32 list_,u32 id){
    u32 battle=find(list_,id);
    if(!battle)return 0;
    for(u32 r=0;r<6;r++)if(B(battle,DOES+r)&128)return 0;
    return 1;
}
USED u32 is_known(u32 player,u32 id){           /* Everybody's answers are there, and that player's isn't "unknown" */
    return all_known(0,id&0xffff)&&B(find(0,id&0xffff),DOES+row(player&255))!=UNKNOWN;
}
USED u32 set(u32 list_,u32 id,u32 player,u32 does,u32 owner,u32 music,u32 other){
    u32 battle;
    player&=255;does&=255;owner&=255;
    if(does&&(battle=where(player))&&H(battle,0)!=id)clear(battle);
    if(!(battle=find(list_,id))){
        if(!(battle=find(list_,0)))return 0;
        clear(battle);
        H(battle,0)=id;
        for(u32 r=0;r<6;r++)
            if(!connected(FN(0x202ae28,void)(),number(r))||!FN(0x200fe00,u32,u32)(game(),number(r)))B(battle,DOES+r)=0;
    }else if(!object(player)){
        B(battle,DOES+row(player))=0;
        return all_known(list_,id);
    }
    B(battle,DOES+row(player))=does;
    for(u32 r=0;r<6;r++){                       /* Their companions do the same */
        u32 body=FN(0x200ff68,u32,u32)(game(),number(r));
        if(body&&B(body,0x2d0)==player)B(battle,DOES+r)=does;
    }
    if(does&&B(battle,OWNER)==UNKNOWN&&owner!=UNKNOWN){B(battle,OWNER)=owner;H(battle,2)=music;B(battle,5)=other;}
    return all_known(list_,id);
}
/* Everybody has answered: it begins on this console, if they're in it, and on the others */
enum {BEGIN=0x21b848c,TELL=0x21c60a4};
USED void begin(u32 id){
    u32 message[5],battle=all_known(0,id)?find(0,id):0;
    if(!battle)return;
    u32 fight=W(field(),0x3718),data=FN(0x21b8478,u32)(fight);
    FN(0x21b8470,u32)(fight);
    if(B(battle,DOES))FN(BEGIN,u32,u32,u32,u32,u32,u32,u32,u32)(fight,battle+DOES,B(battle,OWNER),0,H(battle,2),B(battle,5),1,W(data,0xc));
    H(message,0)=id;H(message,2)=H(battle,2);
    for(u32 r=0;r<4;r++)B(message,4+r)=B(battle,DOES+r);
    B(message,8)=B(battle,OWNER);B(message,9)=B(battle,5);
    H(message,10)=B(battle,OWNER)?-1:W(data,0xc);
    H(message,12)=H(battle,DOES+4);
    FN(TELL,u32*)(message);
}
USED void remove(u32 list_,u32 id){u32 battle=find(list_,id);if(battle)clear(battle);}
static u32 nobody_fights(u32 battle){return !(W(battle,DOES)|H(battle,DOES+4));}
static void leaves(u32 battle,u32 r){           /* Not in it any more. The others have only been waiting for that answer, maybe */
    u32 was=B(battle,DOES+r);
    B(battle,DOES+r)=0;
    if(was==UNKNOWN)begin(H(battle,0));
}
USED void left(u32 list_,u32 player){
    (void)list_;player&=255;
    for(u32 i=0;i<BATTLES;i++){
        u32 battle=(u32)battles[i],r=row(player);
        if(!B(battle,DOES+r))continue;
        if(B(battle,OWNER)==UNKNOWN){B(battle,DOES+r)=UNKNOWN;continue;}
        leaves(battle,r);
        if(B(battle,OWNER)==player)B(battle,OWNER)=UNKNOWN;
        if(nobody_fights(battle)){FN(ENDED,u32,u32)(H(battle,0),0);clear(battle);}
    }
}
USED int claim(u32 list_,u32 id,u32 player){    /* Whose battle is it? The first one who asks */
    u32 battle=find(list_,id);
    if(!battle)return -1;
    if(B(battle,OWNER)==UNKNOWN){
        B(battle,OWNER)=player;
        if(is_host(FN(0x202ae28,void)()))FN(0x21c9b90,u32,u32)(id,B(battle,OWNER));
    }
    return B(battle,OWNER);
}
USED void waiting(void){                        /* Every picture */
    u32 link=FN(0x202ae28,void)();
    for(u32 i=0;i<BATTLES;i++){
        u32 battle=(u32)battles[i];
        if(!H(battle,0)||B(battle,OWNER)!=UNKNOWN)H(battle,WAITED)=0;
        else if(H(battle,WAITED)<1000)H(battle,WAITED)+=FN(0x2010218,u32)(game());
        else if(nobody_fights(battle)){FN(ENDED,u32,u32)(H(battle,0),0);clear(battle);}
    }
    if(!is_host(link))return;
    for(u32 r=1;r<6;r++)if(FN(0x202c588,u32,u32)(link,number(r)))for(u32 i=0;i<BATTLES;i++)
        if(H(battles[i],0)&&B(battles[i],DOES+r)==UNKNOWN)leaves((u32)battles[i],r);
}
/* The message about who fights (0x65): the game has four in it, 5 and 6 are behind the rest of it */
static u8 fighting[6];
USED u32 who_fights(u32 message){
    for(u32 r=0;r<4;r++)fighting[r]=B(message,4+r);
    fighting[4]=B(message,12);fighting[5]=B(message,13);
    return (u32)fighting;
}
USED u32 marks(u32 message){                    /* The game marks the characters 0 to 3, this the other two */
    who_fights(message);
    for(u32 i=0;i<2;i++){
        u32 body=fighting[4+i]?FN(0x200ff2c,u32,u32)(game(),MORE+i):0;
        if(body)FN(0x2053f8c,u32,u32,u32)(body,H(message,0),1);
    }
    return (u32)fighting;
}
/* Somebody who comes later hears which battle everyone's in. There's room for five, so they aren't in the row themselves. */
USED void tell_fights(u32 block,u32 who,u32 hear){
    block+=0x2d6;
    for(u32 r=0;r<6;r++){
        u32 id=number(r),body;
        if(id==who)continue;
        body=FN(0x200fe00,u32,u32)(game(),id);
        if(!hear)H(block,0)=body?H(body,0x1b2):0;
        else if(body)FN(0x2053f8c,u32,u32,u32)(body,H(block,0),1);
        block+=2;
    }
}
USED void they_fight(u32 bits){for(u32 r=0;r<6;r++)fighting[r]=bits>>r&1;}      /* For somebody who joins it later */
USED u32 fights(u32 does,u32 player){return (u32)(signed char)B(does,row(player&255));}
/* Two events of the scene have a place for each player there: somebody else's new vocation (40 bytes, for 0 to 3) and the story the
 * host sends to a friend who has just joined (20 bytes, for 1 to 3). 233 and 234 have theirs here, the shorter ones first. */
static u32 events[40];
USED u32 event(u32 scene,u32 id,u32 size){return id<4?scene+(size==40?0x3c04:0x3bb4)+size*id:(u32)events+size*(id-MORE+2);}
/* The cards of the name bar rise when somebody's HP change or they're in a battle without us. The game has a record for each of
 * the first four cards: is it down, up or on its way, why, for how long, and its height. The other two players have theirs here.
 * Alone, 5 and 6 rise with the fourth card, so these aren't used then.
 * This part is where the game's own update() was. */
#define OLD __attribute__((used,section(".old")))
static struct card{u8 is,next,why,unused;u16 time,unused2;u32 since[2],height;} card[2] __attribute__((section(".old.data")))=
    {{1,0,0,0,0,0,{0,0},0x43300000},{1,0,0,0,0,0,{0,0},0x43300000}};
static u32 health[2] __attribute__((section(".old.data")));
OLD void cards(u32 scene){
    u32 all=game();
    FN(0x2026f44,u32)(scene);
    for(u32 i=0;i<2;i++){
        struct card *c=&card[i];
        u32 to=(u32)c,x=FN(0x200fe00,u32,u32)(all,MORE+i),now=0;
        if(!x||!online())FN(0x201f9f8,u32)(to);
        else{
            now=W(W(x,0x130),4);        /* HP and MP */
            if(c->why&2)FN(0x201fbbc,u32)(to);
            else if(H(x,0x1b2)){        /* In a battle */
                FN(0x201fbbc,u32)(to);
                c->why|=1;
            }else if(c->why&1){
                c->why&=~1;
                c->time=2000;
            }else if(health[i]&&now!=health[i])FN(0x201fc50,u32,u32)(to,2000);
            FN(0x201fa3c,u32,u32,u32)(to,FN(0x2010218,u32)(all),MORE+i);
        }
        health[i]=now;
    }
}
OLD u32 card_of(u32 id){return id-MORE<2&&online()&&FN(0x200fe00,u32,u32)(game(),id)?(u32)&card[id-MORE]:0;}
OLD void card_up(u32 scene,u32 id){
    FN(0x2027298,u32,u32)(scene,id);
    for(u32 i=0;i<2;i++)if((int)id<0||id==MORE+i)FN(0x201fbbc,u32)((u32)&card[i]);
}
OLD void card_down(u32 scene,u32 id){
    FN(0x2027314,u32,u32)(scene,id);
    for(u32 i=0;i<2;i++)if((int)id<0||id==MORE+i)FN(0x201fbf0,u32,u32)((u32)&card[i],0);
}
OLD void card_why(u32 scene,u32 is,u32 bit,u32 id){
    FN(0x202739c,u32,u32,u32,u32)(scene,is,bit,id);
    for(u32 i=0;i<2;i++)if((int)id<0||id==MORE+i)card[i].why=is?card[i].why|bit:card[i].why&~bit;
}
OLD void others_fight(u32 does){               /* The other players' names get a mark */
    u32 map=W(field(),0x36d0);
    if(B(does,row(B(FN(0x202ae28,void)(),NUMBERS+my_place())))==1)return;
    for(u32 r=0;r<6;r++)if(B(does,r)==1){
        card_up(map,number(r));
        card_why(map,1,1,number(r));
    }
}
USED __attribute__((section(".start"))) static const u32 header[]={
    (u32)update,(u32)send,(u32)receive,(u32)present,(u32)knows,(u32)nobody_knows,(u32)said,(u32)step_aside,(u32)step_back,
    (u32)seen,(u32)all_seen,(u32)all_done,
    (u32)list,(u32)clear,(u32)clear_all,(u32)find,(u32)in_it,(u32)all_known,(u32)is_known,(u32)set,(u32)begin,(u32)remove,
    (u32)left,(u32)claim,(u32)waiting,(u32)who_fights,(u32)fights,(u32)others_fight,(u32)marks,(u32)they_fight,(u32)fighting,(u32)people,
    (u32)done,(u32)ready,(u32)near,(u32)looks,(u32)tell_fights,(u32)cards,(u32)card_of,(u32)card_up,(u32)card_down,(u32)card_why,
    (u32)card,(u32)event};
