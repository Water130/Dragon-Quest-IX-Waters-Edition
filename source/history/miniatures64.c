/* DQ9. Render 10x10 item art on the menu's own 4 bpp text surface.
   The palette belongs to the window. No OAM allocation or palette writes. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
typedef struct { u32 key; u16 idx, bytes; } Name;
#include "art64.h"

static int match(const u8 *s) {
    u32 h=2166136261u;
    int n=0;
    for (;n<96;n++){
        unsigned ch=s[n];
        if (!ch || ch==10 || ch==13 || ch==92 || (ch=='<' && (s[n+1]=='/' || s[n+1]=='X'))) break;
        if (ch>='A' && ch<='Z') ch+=32;
        h=(h^ch)*16777619u;
    }
    int lo=0, hi=COUNT;
    while(lo<hi){
        int mid=(lo+hi)>>1;
        if (names[mid].key<h)lo=mid+1;
        else hi=mid;
    }
    if (!n || lo==COUNT || names[lo].key!=h || names[lo].bytes!=n) return -1;
    return names[lo].idx;
}
static void paint(u8 *w,int x,int y,int index){
    u8 *d=*(u8**)(w+8);
    int tiles=*(u16*)(w+0xa8), rows=*(u16*)(w+0xaa);
    if ((u32)d<0x02000000 || (u32)d>=0x02800000 || rows>32 || tiles>32 ||
        x<0 || y<0 || x+10>tiles*8 || y+10>rows*8 || index<0 || index>=IMAGES) return;
    const u8 *src=pixels+index*50;
    for (int j=0;j<10;j++){
        u8 *line=d+(((y+j)>>3)*tiles*32)+(((y+j)&7)*4);
        for(int i=0;i<10;i++){
            int c=(src[(i>>1)+5*j]>>((i&1)*4))&15;
            if(!c)continue;
            int p=x+i;
            u8 *a=line+(p>>3)*32+((p&7)>>1);
            int shift=(p&1)*4;
            *a=(*a&~(15<<shift))|(c<<shift);
        }
    }
}
#define OVERLAY (*(volatile unsigned *)0x023d9ffc)
static const u8 *skip(const u8 *s){
    for(int n=0;n<18 && *s;n++) if(*s++=='>')return s;
    return (void*)0;
}
__attribute__((section(".start"),used))
int menu(u8 *w, const u8 *s, int x, int y) {
    unsigned width=*(u16*)(w+0xa8),height=*(u16*)(w+0xaa);
    int summary=width==23 && height==10 && OVERLAY==0;
    if (summary) {
        if(x!=70 || s[1]!='X' || s[2]!='=')return x;
    } else {
        if(s[1]!='N'||s[2]!='=' || x!=12) return x;
        if (!((width==18 && height==16 && OVERLAY==2) ||
              ((width==18 || width==11) && height==9 && OVERLAY==0)))return x;
    }
    s=skip(s);
    if(!s)return x;
    int gap=0;
    if(s[0]=='<' && s[1]=='P' && s[2]=='L')s=skip(s);
    if(!s)return x;
    int equipped=(s[0]=='<' && ((s[1]=='E' && (s[2]==96 || s[2]=='>')) ||
                               (s[1]=='A' && s[2]=='>')));
    if(equipped)s=skip(s);
    if(!s)return x;
    if(s[0]=='<' && s[1]=='W' && s[2]=='=' && s[3]>='0' && s[3]<='9' && s[4]=='>'){
        gap=s[3]-'0';s+=5;
    }
    int id=match(s);
    if(id<0)return x;
    if(summary)x=61;
    /* A bag count aligned at 138 may take two digits. */
    int bag=(height==16 && width==18);
    paint(w,x-bag,y+1,id);
    return x+12-gap-2*bag+2*equipped;
}
__attribute__((section(".shop"),used))
int shop(u8 *w,int x,int y,const u8 *s) {
    if(!s || (OVERLAY!=3 && OVERLAY!=4))return x;
    unsigned width=*(u16*)(w+0xa8),height=*(u16*)(w+0xaa);
    int buy=width==30 && (x==26 || x==13) &&
            ((height==12 && OVERLAY==3) || (height==11 && OVERLAY==4));
    int sell=(width==22 || width==30) && height==20 && x==12 && OVERLAY==3;
    if(!buy && !sell)return x;
    int id=match(s);
    if(id<0)return x;
    if(buy)x=13;
    paint(w,x,y+1,id);
    return x+12;
}
__attribute__((section(".icons"),used))
void skill(u8 *w,int index,int x,int y){
    if((unsigned)index<14)paint(w,x-1,y+1,index);
}
