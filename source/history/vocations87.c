/* EU, v87. Only model the preview in the distribution window.
 * Never swap the actor's live vocation or modify earned SP on page changes. */
#include "dual79.c"
#include "voc87.h"
#define N 0x27bb200u
#define ST (*(volatile struct Page*)0x27bb400)
struct Page {u32 svc,p,dirty,fr;char label[120];};
static char *append(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
KEEP u32 prompt87(u32 table,u32 line){
    u32 out=FN(PROMPT86,u32,u32)(table,line);
    if(out!=N+176)return out;
    u32 p=W(N,4),a=active(p),b=sub(p),fr=W(N,16);
    if(!job(a)||fr>1)return out;
    char*d=(char*)out;
    while (*d&&!(d[0]=='<'&&d[1]=='C'&&d[2]=='a'))d++;
    d=append(d,fr?"<Cap><TARGET> - Principale<:> @  ":"<Cap><TARGET> - Primary: @  ");
    d=append(d,names[fr][a]);
    d=append(d,fr?"\n<Cap><TARGET> - Secondaire<:> ":"\n<Cap><TARGET> - Secondary: ");
    if(b)d=append(d,"#  ");
    d=append(d,names[fr][b]);
    if(W(N,8)==2)d=append(d,fr?"\nQuelle vocation veux-tu changer<?>":"\nWhich vocation would you like to change<?>");
    else d=append(d,fr?"\nQue souhaites-tu faire<?>":"\nWhat would you like to do<?>");
    append(d,"<ADD>");
    return out;
}
static u32 cap(u32 s){return min(100,25+2*W(s,0x6b0));}
KEEP void first87(u32 s,u32 p){
    ST.svc=s;ST.p=p;ST.dirty=0;
}
KEEP u32 title87(u32 t,u32 line){
    const char*title=(const char*)FN(0x20e0444,u32,u32)(t,line);
    u32 s=t-0x620,v=B(s,0x6a8);
    if(s!=ST.svc||!job(v)||!title)return (u32)title;
    u32 fr=title[0]=='R';
    ST.fr=fr;
    char*d=(char*)ST.label;
    if(sub(ST.p)&&W(s,0x668)==W(s,0x66c))d=append(d,"L/R   ");
    d=append(d,names[fr][v]);
    d=append(d,fr?"    Max. ":"    Cap ");
    u32 n=cap(s);
    if(n==100)d=append(d,"100");
    else{u32 a=0;while(n>=10){a++;n-=10;}*d++='0'+a;*d++='0'+n;*d=0;}
    return (u32)ST.label;
}
KEEP u32 page87(u32 p){
    return ST.svc&&p==ST.p&&job(B(ST.svc,0x6a8))?B(ST.svc,0x6a8):active(p);
}
static void icon87(u32 s);
KEEP void tick87(u32 s){
    u32 p=ST.p,btn=FN(0x2012454,u32,u32)(0x2114e30,0x300);
    if(btn&&s==ST.svc&&sub(p)&&W(s,0x648)==0){
        if(W(s,0x668)!=W(s,0x66c)){
            FN(0x205eab0,u32,u32,u32)(0x2108760,2,0);
            return;
        }
        u32 v=B(s,0x6a8)==active(p)?sub(p):active(p);
        B(s,0x6a8)=v;W(s,0x6b0)=level(p,v);
        W(s,0x6b8)=B(p,0x186+v);B(s,0x6b4)=!!W(s,0x6b8);
        for(u32 i=0;i<5;i++){
            u32 k=FN(0x20dd12c,u32,u32)(v,i);
            B(s,0x6a9+i)=k;W(s,0x674+4*i)=B(p,0x464+k);
            B(s,0x69c+i)=0;
        }
        ST.dirty=1;
        FN(0x2186bd4,u32)(s);
        u32 buf=W(s,0x658);
        FN(0x2001aac,u32,u32,u32)(buf,0,0x960);
        FN(0x2185e40,u32,u32)(s,buf);
        FN(0x205d5e0,u32,u32,u32,u32,u32)(s+0x38,4,buf,1,0);
        icon87(s);
        FN(0x205eab0,u32,u32,u32)(0x2108760,0x5d,0);
        return;
    }
    FN(0x2186160,u32)(s);
}
KEEP u32 check87(u32 s,u32 n){return n<cap(s);}

KEEP void details87(u32 list,u32 heap,u32 data,u32 len,u16 *ids,u32 count){
    u16 trees[10];
    for(u32 i=0;i<5;i++)trees[i]=ids[i];
    u32 obj=FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),B(list-12,0x67));
    u32 v=sub(obj?FN(0x2053c7c,u32)(obj):0);
    if(v)for(u32 i=0;i<5;i++){
        u32 k=FN(0x20dd12c,u32,u32)(v,i),j=0;
        while(j<count&&trees[j]!=k)j++;
        if(j==count)trees[count++]=k;
    }
    FN(0x208df30,u32,u32,u32,u32,u16*,u32)(list,heap,data,len,trees,count);
}
// Native 9px HUD resources are already resident. No global palette writes.
#define SMALL(v) (0x27ae800u+128u*(v))
static u32 pix(u32 p,u32 x,u32 y,u32 w){
    u32 a=(y>>3)*w*4+(x>>3)*32+(y&7)*4+((x&7)>>1);
    return B(p,a)>>((x&1)*4)&15;
}
static void set(u32 p,u32 x,u32 y,u32 v){
    u32 a=(y>>3)*256+(x>>3)*32+(y&7)*4+((x&7)>>1),sh=(x&1)*4;
    B(p,a)=(B(p,a)&~(15<<sh))|(v<<sh);
}
KEEP void glyph87(u32 e){
    u32 k=B(e,23);
    if(!(B(e,22)&1))return;
    if(W(0x27bb580,0)==e)W(0x27bb580,0)=0;
    if(W(0x27bb580,4)==e)W(0x27bb580,4)=0;
    if((k==0xe7||k==0x60)&&W(0x23d9ffc,0)==3&&W(N,0)&&W(N,8)-1<2&&W(N,4)){
        u32 v=k==0xe7?active(W(N,4)):sub(W(N,4));
        if(job(v)){
            u32 src=W(e,0),dst=0x27bb600+(k==0xe7?0:128);
            // 8x8 direct-colour uses exactly the 128 bytes of one
            // 16x16 4bpp glyph. A transparent edge prevents clamping.
            W(0x27bb580,k==0xe7?0:4)=e;
            for(u32 y=0;y<8;y++)for(u32 x=0;x<8;x++){
                u32 a=pix(SMALL(v),x+(x>=2)+(x>=5),y+(y>=2)+(y>=5),16);
                H(dst,16*y+2*x)=a?H(v==6?0x27aee80:0x27aeea0,2*a)|0x8000:0;
            }
            W(e,0)=dst;FN(0x2041764,u32)(e);W(e,0)=src;
            return;
        }
    }
    FN(0x2041764,u32)(e);
}
// Pick the closest already-loaded OBJ palette for the current engine.
// No writes to the palette used by the cursor, battle numbers or statuses.
KEEP u32 tile87(u32 i){
    u32 v=(i-40)>>2;
    if(!job(v))return FN(0x20421c0,u32)(i);
    u32 palette=B(ST.svc,0x640)?0x5000600:0x5000200;
    u8 ink[16]={0},freq[16]={0},best[16];u32 score=~0u;
    for(u32 j=0;j<128;j++){u32 a=B(SMALL(v),j);freq[a&15]++;freq[a>>4]++;}
    for(u32 bank=0;bank<16;bank++){
        ink[0]=0;
        u32 loss=0;
        for(u32 j=1;j<16;j++)if(freq[j]){
            u32 rgb=H(v==6?0x27aee80:0x27aeea0,2*j),err=~0u;
            for(u32 k=1;k<16;k++){
                u32 c=H(palette,32*bank+k*2);
                int dr=(int)(rgb&31)-(int)(c&31);
                int dg=(int)((rgb>>5)&31)-(int)((c>>5)&31);
                int db=(int)((rgb>>10)&31)-(int)((c>>10)&31);
                u32 e=dr*dr+dg*dg+db*db;
                if(e<err){err=e;ink[j]=k;}
            }
            loss+=err*(j==1?10:freq[j]);
        }
        if(loss<score){
            score=loss;B(0x27bb588,0)=bank;
            for(u32 j=0;j<16;j++)best[j]=ink[j];
        }
    }
    for(u32 j=0;j<128;j++){
        u32 a=B(SMALL(v),j);
        B(0x27bb700,j)=best[a&15]|best[a>>4]<<4;
    }
    return 0x27bb700;
}
static void icon87(u32 s){
    u32 scene=W(s,0x18),b=B(s,0x640),dst=W(s,0x654);
    if(!scene||!dst)return;
    u32 obj=FN(0x2184338,u32,u32)(scene,b?32:42);
    if(!obj||!W(obj,8))return;
    u32 addr=(H(W(obj,8),4)&1023)<<(b?7:5),src=tile87(40+4*B(s,0x6a8));
    FN(0x2001a40,u32,u32,u32)(dst,src,128);
    FN(0x20c8300,u32,u32)(dst,128);
    FN(b?0x20c5a90:0x20c5a38,u32,u32,u32)(dst,addr,128);
    FN(0x20c82e4,u32,u32)(dst,128);
}
KEEP void job87(u32 scene,u32 sprite){
    B(sprite,0x25)=B(0x27bb588,0);
    FN(0x205ac50,u32,u32)(scene,sprite);
}

static u32 live87(u32 id){
    u32 obj=FN(0x200ff2c,u32,u32)(FN(0x200f398,void)(),id);
    return obj?W(obj,0x150):0;
}
KEEP void card87(u32 img,u32 id,u32 base){
    u32 p=live87(id),b=sub(p);
    if(b){
        // Keep the 56px outer frame, name and MP row. Move the two gauges
        // up and reuse the native localised level prefix and glyphs below.
        for(u32 x=2;x<=40;x++){
            for(u32 y=14;y<=19;y++) set(img,x,y,pix(img,x,y+3,64));
            set(img,x,20,1);set(img,x,21,pix(img,x,25,64));set(img,x,22,1);
            for(u32 y=23;y<=28;y++)set(img,x,y,pix(img,x,y+6,64));
            set(img,x,29,1);set(img,x,30,pix(img,x,37,64));
            for(u32 y=31;y<=42;y++)set(img,x,y,1);
            for(u32 y=43;y<52;y++){
                u32 c=pix(img,x,y,64);
                set(img,x,y-11,c);
                if(x>=27||x<11)set(img,x,y,1);
            }
        }
        FN(base+0x1100,u32,u32,u32)(img,level(p,b),45);
    }
    FN(base+0x1500,u32)(img);
}
KEEP void sprite87(u32 scene,u32 sprite,u32 id,u32 slot){
    if(slot==3){
        u32 b=sub(live87(id));
        if(b){
            u32 desc=W(sprite,4),tile=H(desc,4),pal=B(sprite,0x25);
            u32 old=B(sprite,0x22);
            B(sprite,0x22)=14+((old-20)>>2);
            W(sprite,0x18)-=11<<12;
            FN(0x205ac50,u32,u32)(scene,sprite);
            B(sprite,0x22)=old;
            W(sprite,0x18)+=11<<12;
            B(sprite,0x25)=b==6?11:15;
            H(desc,4)=(B(sprite,0x25)<<12)+0x1b8+4*b;
            FN(0x205ac50,u32,u32)(scene,sprite);
            H(desc,4)=tile;B(sprite,0x25)=pal;
            return;
        }
    }
    FN(0x205ac50,u32,u32)(scene,sprite);
}

// Build one two-job tile in the original job sprite slot. The status path
// still owns the slot when a native ailment or death is displayed.
KEEP u32 pair87(u32 obj,u32 src,u32 i){
    u32 p=W(obj,0x150),b=sub(p),a=active(p);
    if(!b||i!=40+a*4)return src+32*(i-40);
    u32 dst=0x27bb800;
    for(u32 j=0;j<128;j+=4)W(dst,j)=0;
    for(u32 half=0;half<2;half++){
        u32 v=half?b:a;
        for(u32 x=0;x<8;x++)for(u32 y=0;y<9;y++){
            u32 c=pix(src+128*v,x+(x>>1),y+(y>>2),16);
            if(half&&x==0)c=0;
            if((a==6||b==6)&&v!=6&&c>=9&&c<=11)c-=3;
            u32 o=half*32+(y+1>=8?64:0)+((y+1)&7)*4+x/2;
            B(dst,o)|=c<<((x&1)*4);
        }
    }
    return dst;
}
KEEP u32 align87(u32 obj,u32 sprite){
    if(!obj)return 2;
    u32 p=W(obj,0x150),b=sub(p);
    if(b)W(sprite,0x14)-=3<<12;
    return active(p)==6||b==6?1:2;
}
