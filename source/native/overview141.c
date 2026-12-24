/* Whole Party, overlay 2 (PR #13 by @simplysanatori, Layout 3).
 * Writes the text of one column: name, HP and MP, both vocations with their
 * levels and revocations (separated by a character-coloured bar), attack,
 * defence and agility. The game binds str_1 and val_1..val_8 before this. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define B(p,i) (*(u8*)((u32)(p)+(i)))
#define H(p,i) (*(u16*)((u32)(p)+(i)))
#define W(p,i) (*(u32*)((u32)(p)+(i)))
#define FN(n,...) ((u32(*)(__VA_ARGS__))(n))
#define FORMAT(o,...) ((o)+((int(*)(char*,const char*,...))0x02003ce8)(o,__VA_ARGS__))
#define WIDTH(s) ((int)FN(0x020420f8,const char*,u32)(s,0))
#define COLOR(o,c) ((o)+FN(0x02041e80,char*,u32)(o,c))

void overview(char *out,u32 id,int tiles);
extern u8 __bss_start[],__bss_end[];
__attribute__((used,section(".start"))) static const u32 header[]={
    0x39333150,(u32)overview,(u32)__bss_start,(u32)__bss_end};

/* A bar is where a name may break. "Gladia-|tor" is Gladiator in one line. */
static const char names[2][13][16]={
    {"Guardian","Warrior","Priest","Mage","Martial|Artist","Thief","Minstrel",
     "Gladia-|tor","Armam-|entalist","Paladin","Sage","Lumi-|nary","Ranger"},
    {"Gardien","Guerrier","Pr<^e>tre","Mage","Artiste|martial","Voleur","Trouba-|dour",
     "Gladia-|teur","Arma-|gicien","Paladin","Sage","Sommit<'e>","Ranger"}};

static char *center(char *o,const char *text,int width,int y){
    return FORMAT(o,"<XY=%d,%d>%s",(width-WIDTH(text)+1)/2,y,text);
}

/* One vocation takes 33 rows: the name in the middle of the first 20, the level
 * always on the last line. */
static char *vocation(char *o,const char *name,u32 level,u32 revocations,int width,int y,int french){
    char whole[20],*first=whole,*second=0;
    const char *s=name;
    char *w=whole;
    for(;*s;s++){
        if(*s!='|'){*w++=*s;continue;}
        if(s[-1]=='-')w--;
        else *w++=' ';
    }
    *w=0;
    if(WIDTH(whole)>width-(width==48?8:6)){
        for(s=name,w=whole;*s;s++){
            if(*s=='|'){*w++=0;second=w;}
            else *w++=*s;
        }
        *w=0;
    }
    o=center(o,first,width,second?y:y+5);
    if(second)o=center(o,second,width,y+10);
    /* Digits are five pixels apart, like the other numbers on the page. */
    const char *text=!french?"Lv.":width==40&&revocations?"N.":"Niv.";
    int label=WIDTH(text)+3,digits=level>9?2:1;
    int x=(width-label-5*digits-(revocations?10:0))/2;
    o=FORMAT(o,"<XY=%d,%d>%s",x,y+20,text);
    x+=label+1;
    for(u32 n=digits==2?level/10:level;;n=level%10){
        o=FORMAT(o,"<XY=%d,%d>%d",x+(n==1),y+20,n);
        x+=5;
        if(--digits<=0)break;
    }
    if(revocations){
        o=FORMAT(o,"<XY=%d,%d>",x+1,y+20);
        o=COLOR(o,revocations==10?13:5);
        o=FORMAT(o,"<tc%d>",revocations);
        o=COLOR(o,15);
    }
    return o;
}

__attribute__((used)) void overview(char *o,u32 id,int tiles){
    u32 game=FN(0x0200f398,void)();
    u32 ally=FN(0x0200ff2c,u32,u32)(game,id),p=FN(0x02053c7c,u32)(ally);
    int french=FN(0x0200fb10,u32)(game)==2,width=8*tiles;
    int edge=tiles==5?3:tiles==6?4:8,number=width-26-edge;
    u32 main=W(p,0x950),other=(u32)B(p,0x193)-0xd0;
    /* The same two checks as the original page: no vocation yet, or a guest. */
    int heaven=FN(0x021bdbcc,u32)(FN(0x0218b5b0,void)())!=0;
    int shown=heaven||!W(ally,0x1c4);
    if(heaven||main-1>=12||other-1>=12||other==main)other=0;

    /* The member's colour sits beside the name, or above and below it when six
     * columns leave no room. */
    if(tiles==5)o=FORMAT(o,"<SDRC=14,2,2,36,14><SDRC=1,2,5,36,9>");
    else o=FORMAT(o,"<SDRC=14,2,2,%d,14><SDRC=1,6,2,%d,14>",width-4,width-12);
    o=FORMAT(o,"<LINE=16><LINE=69><LINE=137>");
    for(int y=31;y<=56;y+=25)o=FORMAT(o,"<LINEX=15,%d,%d,%d>",number+8,number+24,y);
    if(other)o=FORMAT(o,"<SDRC=14,2,102,%d,3>",width-4);
    int x=(width-WIDTH((const char*)W(ally,0x134)))/2;
    o=FORMAT(o,"<XY=%d,%d><str_1>",x<2?2:x,tiles==5?3:4);
    o=FORMAT(o,french?"<XY=%d,27>PV<XY=%d,52>PM":"<XY=%d,27>HP<XY=%d,52>MP",edge,edge);
    static const u8 rows[7][2]={{1,20},{2,32},{3,45},{4,57},{6,140},{7,151},{8,162}};
    for(int i=0;i<7;i++)o=FORMAT(o,"<XY=%d,%d><val_%d>",number,rows[i][1],rows[i][0]);
    o=FORMAT(o,french?"<XY=%d,139>Att.<XY=%d,150>D<'e>f.<XY=%d,161>Agi.":
                      "<XY=%d,139>Atk.<XY=%d,150>Def.<XY=%d,161>Agi.",edge,edge,edge);
    if(shown){
        u32 v=heaven?0:main;
        o=vocation(o,names[french][v<13?v:0],H(p,0x16c+2*main),B(p,0x186+main),width,other?70:87,french);
        if(other)vocation(o,names[french][other],H(p,0x16c+2*other),B(p,0x186+other),width,104,french);
    }
}
