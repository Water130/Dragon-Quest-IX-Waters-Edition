/* Field cards. Preserve the 56px baseline layout and reserve one more
 * line across the row when any active actor has a second vocation. */
#include "dual79.c"
#define SIDE92 0x023dbf00u
#define ACTIVE92 W(0x27b5780u,0)
#define FOOT92 0x27b5800u
#define DRAW92(scene,s) FN(0x205ac50,u32,u32)(scene,(u32)(s))
static inline u32 live92(u32 id) {
    return FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),id);
}
KEEP void begin92(u32 base) {
    u32 tall=0;
    for(u32 i=0;i<B(SIDE92,6)&&i<6;i++) {
        u32 obj=live92(B(SIDE92,i));
        if(obj && sub(W(obj,0x150))) {tall=1;break;}
    }
    ACTIVE92=tall;
    if(W(base,0x27c0)!=tall) {
        W(base,0x27c0)=tall;
        for(u32 i=0;i<6;i++)W(base+0x2500,64*i)=~0u;
    }
}
KEEP int top92(int y) {
    if(!ACTIVE92||y>=176)return y;
    if(y<=136)return y-16;
    return y-(((176-y)*102+128)>>8);
}
static inline u32 addr92(u32 img,u32 x,u32 y) {
    return img+(y>>3)*256+(x>>3)*32+(y&7)*4+(x&7)/2;
}
static inline u32 pix92(u32 img,u32 x,u32 y) {
    return (B(addr92(img,x,y),0)>>(4*(x&1)))&15;
}
KEEP void card92(u32 img,u32 id,u32 base) {
    if(ACTIVE92){
        u32 obj=live92(id),p=obj?W(obj,0x150):0,b=sub(p);
        if(obj && (W(W(obj,0x130),0)&7))b=0;
        // The extra 8 rows already fit the private 64x64 image. Below
        // y=51 extend the edges, copy the localised prefix and draw digits.
        for(u32 y=52;y<64;y++)for(u32 x=0;x<43;x++){
            u32 c=x<2||x>40?pix92(img,x,40):1;
            if(b&&y>=55&&x>=11&&x<27)c=pix92(img,x,y-12);
            u32 a=addr92(img,x,y),s=4*(x&1);
            B(a,0)=(B(a,0)&~(15<<s))|(c<<s);
        }
        // Glyph row 7 is transparent. The visible digit rows are 58..63.
        if(b)FN(base+0x1100,u32,u32,u32)(img,level(p,b),57);
    }
    FN(base+0x1500,u32)(img);
}
// Draw immediately from a stack descriptor, never edit a native one.
KEEP void sprite92(u32 scene,u32 sprite,u32 id,u32 slot){
    DRAW92(scene,sprite);
    if(!ACTIVE92 || (slot!=0 && slot!=3))return;
    if(slot==0 && W(sprite,0x18)>=(128<<12))return;
    u32 local[10],attr[2];
    for(u32 i=0;i<10;i++)local[i]=W(sprite,4*i);
    attr[0]=W(local[1],0);attr[1]=W(local[1],4);
    local[1]=local[2]=(u32)attr;
    if(slot==3){
        u32 obj=live92(id),b=obj?sub(W(obj,0x150)):0;
        if(!b)return;
        B(local,0x22)=14+((B(sprite,0x22)-20)>>2);
        B(local,0x25)=b==6?11:15;
        H(attr,4)=(B(local,0x25)<<12)+0x1b8+4*b;
        local[6]+=12<<12;
        DRAW92(scene,local);
    }else{
        // Reuse the two identical middle tiles. Three 16x8 sprites with
        // five identical overlapping background pixels cover all 43px.
        u32 row=(B(sprite,0x22)-21)>>2;
        if(row>=6)return;
        local[6]+=64<<12;
        attr[0]=0x4000;
        for(u32 i=0;i<3;i++){
            local[5]=W(sprite,0x14)+((i==2?27:i*16)<<12);
            B(local,0x22)=44+row*3+i;
            H(attr,4)=(B(sprite,0x25)<<12)+0x1ec+i;
            DRAW92(scene,local);
        }
    }
}
KEEP void upload92(u32 src,u32 dst,u32 len){
    FN(0x20c5a90,u32,u32,u32)(src,dst,len);
    // Ends at 0x3e00, the first minimap marker byte.
    FN(0x20c8300,u32,u32)(FOOT92,128);
    FN(0x20c5a90,u32,u32,u32)(FOOT92,0x3d80,128);
}
