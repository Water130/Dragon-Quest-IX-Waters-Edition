/* Field and battle full-size vocation icons. Work in the same 64x64 canvas
 * as v92, leaving the two gauges, status messages and names untouched. */
#include "panels92.c"
#include "hud93.h"

static inline void set93(u32 img,u32 x,u32 y,u32 c){
    u32 a=addr92(img,x,y),s=4*(x&1);
    B(a,0)=(B(a,0)&~(15<<s))|(c<<s);
}
KEEP void card93(u32 img,u32 id,u32 base){
    u32 tall=ACTIVE92;
    u32 obj=live92(id),p=obj?W(obj,0x150):0;
    if(!p||!job(active(p))||(W(W(obj,0x130),0)&7)){
        // Status words may occupy the entire line in both languages.
        // Leave those rows on v92's unmodified status path.
        FN(ORIGINAL_CARD92,u32,u32,u32)(img,id,base);
        return;
    }
    u32 b=tall?sub(p):0;
    if(tall){
        for(u32 y=52;y<64;y++)for(u32 x=0;x<43;x++)
            set93(img,x,y,(x<2||x>40)?pix92(img,x,40):1);
    }
    // Capture the right edge before moving the number. The EU locale
    // determines the horizontal start of the digits. Keep their ink,
    // including the colour and any bespoke glyph, at native resolution.
    u32 right=0;
    for(u32 y=43;y<52;y++)for(u32 x=27;x<=40;x++)
        if(pix92(img,x,y)!=1&&x>right)right=x;
    u32 dx=right>=32&&right<=38?38-right:0;
    u32 top=tall?41:40;
    // Moving up means the source is still intact, even in-place.
    for(u32 y=0;y<9;y++){
        for(u32 x=11;x<=40;x++){
            u32 c=x>=15&&x<29?pix92(img,x-3,43+y):1;
            if(b&&x<29)set93(img,x,55+y,c);
            if(x>=29&&x>=27+dx)c=pix92(img,x-dx,43+y);
            set93(img,x,top+y,c);
        }
    }
    for(u32 y=top+9;y<52;y++)for(u32 x=11;x<=40;x++)set93(img,x,y,1);
    if(b)FN(base+0x1100,u32,u32,u32)(img,level(p,b),57);
    FN(base+0x1500,u32)(img);
}

#define ART93(v) (0x27b3900u+128*(v))
// One shared secondary tile per job, in the free tail of the battle OBJ
// bank. Use the same cache and VRAM calls as the primary. No palette writes.
KEEP u32 pair93(u32 obj,u32 src,u32 i){
    u32 p=W(obj,0x150),b=sub(p),a=active(p);
    if(!job(a)||i!=40+a*4)return src+32*(i-40);
    if(b){
        FN(0x20c8300,u32,u32)(ART93(b),128);
        FN(0x20c5a90,u32,u32,u32)(ART93(b),128*(84+b),128);
        FN(0x20c82e4,u32,u32)(ART93(b),128);
    }
    return ART93(a);
}
// Only the ordinary job path comes here. Preserve independent palettes
// for the minstrel's pink note and the other classes' golden highlights.
KEEP u32 align93(u32 obj,u32 sprite,u32 scene){
    u32 p=obj?W(obj,0x150):0,b=sub(p),a=active(p);
    u32 row=B(sprite,0x22)-68;
    if(b&&row<6){
        u32 local[10],attr[2];
        for(u32 j=0;j<10;j++)local[j]=W(sprite,j*4);
        attr[0]=W(local[1],0);attr[1]=W(local[1],4);
        local[1]=local[2]=(u32)attr;
        u32 x=local[5]<(16<<12)?11:15;
        W(sprite,0x14)=x<<12;
        local[5]=(x+14)<<12;
        B(local,0x22)=44+row;
        B(local,0x25)=b==6?1:2;
        H(attr,4)=(B(local,0x25)<<12)+(84+b);
        DRAW92(scene,local);
    }
    return a==6?1:2;
}
