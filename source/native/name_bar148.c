/* The name bar of a party of five or six: small on the map, large with the menu open and when a
 * card rises. The older code draws every card 43 pixels wide in a 64x64 picture. This makes the
 * finished card out of it: with five they fill the screen, 51 or 52 pixels each, and the HP and MP
 * bars look like the original ones. A party without character 5 and 6 has the original bar and never gets here. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define PART(name) __attribute__((used,noinline,section(name)))

#define PARTY 0x023DBF00            /* Six ids in the order of the bar, then how many */
#define COUNT B(PARTY,6)
#define TALL W(0x027B5780,0)        /* Somebody has two vocations, all cards have one more line */
#define FOOT 0x027B5800             /* The bottom of a tall card, four tiles */
#define GAME FN(0x0200F398,void)()
#define DRAW FN(0x0205AC50,u32,u32)

/* With five, the sixth card's picture memory is free. It holds the last eight pixels of each card,
 * 0x100 bytes each, and the bottom of the tall ones. Sprites 40 to 59 are free as well. */
#define SPARE 0x3100
#define BOTTOM (SPARE+0x500)

/* The colours of a card. Nothing used the light blue's place. */
enum {EMPTY=1,SIDE=2,BLUE=4,LIGHT_ORANGE=6,ORANGE=7,LIGHT_GREY=9,LIGHT_BLUE=10,GREY=12};

PART(".card") static int french(void){ return B(GAME,5)==2; }

PART(".card") static void send(u32 from,u32 to,u32 size){
    FN(0x020C8300,u32,u32)(from,size);
    FN(0x020C5A90,u32,u32,u32)(from,to,size);
}

PART(".card") static void fill(u8 *card,int from,int to,int colour){ while(from<to)card[from++]=colour; }

/* Takes the place of the step that sent the old picture. base: which copy of the bar. */
PART(".card") void card148(u32 picture,u32 base,int big){
    u32 row=W(base,big?0x2700:0x1400),to=W(base,(big?0x2720:0x1420)+4*row),half=big?0x400:0x100;
    u32 all=base+(big?0x3000:0x1D00),spare=all+(half+half/2)*5,out=all+(half+half/2)*row;
    int wide=COUNT==5?8+(row==2):0,width=43+wide,left=wide?6:3,right=width-1-left;
    u32 who=FN(0x0200FF2C,u32,u32)(GAME,B(PARTY,row)),now=W(who,0x130),most=W(who,0x134);
    int level=big&&!(B(now,0)&7),label=level&&!french();        /* Otherwise a word like Dead */
    for(int y=0;y<(big?64:16);y++){
        u8 old[48],card[56];
        /* The level goes one line down, to the middle of the icon. In a tall card it is there. */
        int last=y>42,line=y-(last&&level&&!TALL&&y<50);
        for(int x=0;x<48;x++)old[x]=B(picture+(line>>3)*256+(x>>3)*32,(line&7)*4+((x&7)>>1))>>4*(x&1)&15;
        if(last?label:y>15&&!wide)for(int x=last?28:15;x>(last?16:2);x--)old[x]=old[x-1];
        fill(card,0,56,0);
        for(int x=0;x<43;x++)card[x<21?x:x+wide]=old[x];
        if(wide){
            int plain=y<3||y==15||(y>51&&!TALL);
            if(plain)fill(card,4,width-4,old[21]);
            else {
                fill(card,2,width-2,y<15?SIDE:EMPTY);
                fill(card,6,width-6,EMPTY);
                /* Names, words and labels move with the middle, numbers with the right side. */
                for(int x=2;x<41;x++)
                    if(old[x]!=SIDE&&old[x]!=EMPTY)card[x+(x>14&&y>15&&(level||!last)?wide-3:4)]=old[x];
            }
        }
        /* The original bars: a light line, two full ones and a grey one. */
        int mp=y>=36,bar=mp?y-36:y-24;
        if(big&&bar>=0&&bar<4){
            int part=H(now,4+2*mp),of=H(most,0x30+2*mp),end=left+1+(part>0);
            for(part=part*(right-left-1)-of;of&&part>=of&&end<right;part-=of)end++;
            fill(card,2,width-2,EMPTY);
            fill(card,left,right+1,bar?GREY:LIGHT_GREY);
            if(bar<3){
                if(bar)fill(card,left+1,right,EMPTY);
                fill(card,left+1,end,mp?bar?ORANGE:LIGHT_ORANGE:bar?BLUE:LIGHT_BLUE);
            }
        }
        for(int x=0;x<(wide?56:48);x+=8){
            u32 eight=0;
            for(int i=7;i>=0;i--)eight=eight<<4|card[x+i];
            W(x<32?out+(y>>3)*128+x*4:x<48?out+half+(y>>3)*64+(x-32)*4:spare+row*(half/4)+(y>>3)*32,(y&7)*4)=eight;
        }
    }
    send(out,to,half);
    send(out+half,to+0x400,half/2);
    if(!wide)return;
    send(spare+row*(half/4),SPARE+0x100*row,half/4);
    if(!big||!TALL||row)return;
    /* Two pieces of 32 pixels that overlap in the middle. */
    spare+=0x500;
    for(int i=0;i<64;i++)W(spare,4*i)=W(FOOT,(i<8?0:i<56?32:96)+(i&7)*4);
    send(spare,BOTTOM,0x100);
}

/* One more sprite next to one of the older ones. */
PART(".rest") static void more(u32 scene,u32 sprite,int x,int y,u32 shape,u32 tile,u32 number){
    u32 copy[10],form[2];
    for(int i=0;i<10;i++)copy[i]=W(sprite,4*i);
    form[0]=shape;form[1]=(H(copy[1],4)&0xF000)|tile;
    copy[1]=copy[2]=(u32)form;
    copy[5]+=x<<12;copy[6]+=y<<12;
    B(copy,0x22)=number;
    DRAW(scene,(u32)copy);
}

/* From 0, 42, 85, 128 and 170 to 0, 51, 102, 154 and 205. */
static void move(u32 sprite,u32 row){ W(sprite,0x14)+=(row*9-(row>>1)+(row>>2))<<12; }

PART(".rest") void sprite148(u32 scene,u32 sprite,u32 id,int slot){
    u32 row=(B(sprite,0x22)-20)>>2;
    if(slot==3&&!TALL)W(sprite,0x18)+=1<<12;
    if(COUNT==5){
        move(sprite,row);
        if(slot==3)W(sprite,0x14)+=(2+french())<<12;
        else {
            DRAW(scene,sprite);
            if(slot)more(scene,sprite,16,0,0x40008000,SPARE/32+8*row+4*(slot-1),39+2*row+slot);
            else if(TALL&&W(sprite,0x18)<128<<12){
                more(scene,sprite,0,64,0x40004000,BOTTOM/32,50+2*row);
                more(scene,sprite,19+(row==2),64,0x40004000,BOTTOM/32+4,51+2*row);
            }
            return;
        }
    }
    FN(0x027B2B30,u32,u32,u32,u32)(scene,sprite,id,slot);
}

PART(".rest") void small_sprite148(u32 scene,u32 sprite){
    u32 number=B(sprite,0x22)-21,row=number>>1;
    if(COUNT==5)move(sprite,row);
    DRAW(scene,sprite);
    if(COUNT==5&&number&1)more(scene,sprite,16,0,0x8000,SPARE/32+8*row,40+row);
}

/* Before a bar is drawn: the light blue, and all cards again when the number of cards changed. */
PART(".rest") static void fresh(u32 cache,u32 size,u32 last){
    for(u32 at=0x05000614;at<0x050007C0;at+=0x20)
        if(at<0x05000680||at==0x05000754||at==0x050007B4)H(at,0)=0x7B13;
    if(W(last,0)==COUNT)return;
    W(last,0)=COUNT;
    while(size)W(cache,size-=4)=~0u;
}
PART(".rest") void begin148(u32 base){
    FN(0x027B2800,u32)(base);
    fresh(base+0x2500,0x180,base+0x27C4);
}
PART(".rest") void small_begin148(u32 base){ fresh(base+0x1340,0xC0,base+0x1484); }
