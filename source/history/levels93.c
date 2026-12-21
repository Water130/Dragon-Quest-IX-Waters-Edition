/* Display-only snapshots from the live primary actor. The original routines
 * remain the only writers of XP, levels, skills, spells and HP/MP. */
#include "dual79.c"
#include "up93.h"
typedef struct {
    u32 p,main,second,lo,hi,oldSub,newSub,oldSP,bonusSP,phase;
    u16 before[9],mid[9],after[9];
} Change;
#define CH93 ((Change*)0x27c7000)
static void actual(u32 p,u16 *v){
    for(u32 j=0;j<3;j++){
        u32 k=W(p,j*4);
        for(u32 i=0;i<3;i++,k>>=10)*v++=k&1023;
    }
    v[-2]=H(p,0x6c);
    v[-1]=H(p,0x6e);
}
KEEP void receive93(u32 p,u32 xp){
    u32 id=H(p,0x568);
    if(!pc(id)||!job(active(p))){
        FN(0x27b01b0,u32,u32)(p,xp);
        return;
    }
    Change *c=CH93+slot(id);
    u32 a=active(p),b=sub(p);
    c->p=p;c->main=a;c->second=b;c->lo=level(p,a);c->hi=c->lo;
    c->phase=0;c->oldSP=H(p,0x564);
    c->oldSub=b?level(p,b):0;
    actual(p,c->before);
    FN(0x27b01b0,u32,u32)(p,xp);
    c->newSub=b?level(p,b):0;
    c->bonusSP=H(p,0x564)-c->oldSP;
}
KEEP u32 secondary93(u32 i){
    if(i>=6)return 0;
    Change *c=CH93+i;
    return c->p && c->oldSub && c->newSub>c->oldSub && c->newSub<=99 && c->second==sub(c->p);
}
KEEP void done93(u32 i,u32 primary,u32 record){
    if(i>=6)return;
    Change *c=CH93+i;
    if(!c->p||!job(c->main)||active(c->p)!=c->main)return;
    c->hi=level(c->p,c->main);
    c->phase=primary?1:2;
    actual(c->p,c->after);
    for(u32 j=0;j<9;j++){
        u32 next=c->after[j],mid=next;
        if(!primary)mid=c->before[j];
        else if(secondary93(i)){
            const Growth *q=GROW[c->second-1];
            u32 diff=q[c->newSub-1].bonus[j]-q[c->oldSub-1].bonus[j];
            mid=next>=diff?next-diff:0;
            if(next>=999){
                u32 gain=(W(record,8+(j/3)*4)>>(10*(j%3)))&1023;
                mid=min(999,c->before[j]+gain);
            }
        }
        c->mid[j]=mid;
    }
    // This delta only drives the announcement after the cards. The SP
    // award was already completed by award() and the original primary loop.
    u32 gain=H(c->p,0x564)-c->oldSP;
    H(record,4)=(primary?H(record,4)&127:0)|(min(gain,511)<<7);
}
KEEP void values93(u32 id,u16 *pairs){
    if(!pc(id))return;
    Change *c=CH93+slot(id);
    if(!c->phase||c->phase>2)return;
    for(u32 j=0;j<9;j++){
        pairs[2*j]=c->phase==2?c->mid[j]:c->before[j];
        pairs[2*j+1]=c->phase==2?c->after[j]:c->mid[j];
    }
}
KEEP u32 again93(u32 i){
    if(i>=6||CH93[i].phase!=1||!secondary93(i))return 0;
    CH93[i].phase=2;
    return 1;
}
static char *cat(char*d,const char*s){while(*s)*d++=*s++;*d=0;return d;}
static char *num(char*d,u32 v){
    u32 n=0;while(v>=10){v-=10;n++;}
    if(n)*d++=48+n;
    *d++=48+v;*d=0;return d;
}
KEEP u32 text93(u32 i,char*d){
    if(i>=6)return 0;
    Change *c=CH93+i;
    if(!c->phase||c->phase>2)return 0;
    u32 fr=FN(0x200fb10,u32)(FN(0x200f398,void)())==2;
    u32 second=c->phase==2;
    u32 jobid=second?c->second:c->main;
    d=cat(d,fr?"La vocation de <Cap><TARGET> (":"<Cap><TARGET><1>s ");
    d=cat(d,names[fr][jobid]);
    d=cat(d,fr?")\npasse du niveau ":" vocation\nrises from level ");
    d=num(d,second?c->oldSub:c->lo);
    d=cat(d,fr?" au niveau ":" to level ");
    d=num(d,second?c->newSub:c->hi);
    cat(d,fr?"<!>":"!");
    return 1;
}

#define JSTR ((char*)0x27c7400)
static const char* const brief[2][13]={
    {"-","Warrior","Priest","Mage","M. Art.","Thief","Minstr.","Gladiat.","Arma.","Paladin","Sage","Lumin.","Ranger"},
    {"-","Guerrier","Pr<^e>tre","Mage","Art. mart","Voleur","Troub.","Gladiat.","Armag.","Paladin","Sage","Sommit<'e>","Ranger"}};
static void label(u32 menu,u32 id,const char* value){
    u32 item=FN(0x21f6880,u32,u32)(menu,id);
    if(item){H(item,0x38)=999;W(item,0x20)=(u32)value;}
}
KEEP void row93(u32 menu,u32 row,u32 entry,u32 b){
    u32 fr=FN(0x200fb10,u32)(FN(0x200f398,void)())==2;
    u32 a=B(entry,48),lv=H(entry,50);
    u32 tree=FN(0x21849c8,u32)(menu);
    char *t=JSTR+row*32;
    if(!job(a)||lv>99)return;
    label(tree,0x71+3*row,brief[fr][a]);
    num(cat(t,fr?"Niv. ":"Lv. "),lv);
    label(tree,0x72+3*row,t);
    u32 v=b>>16;
    if(!job(v)||!(b&255))v=0;
    label(tree,0x47+row,brief[fr][v]);
    t+=16;
    if(v)num(cat(t,fr?"Niv. ":"Lv. "),b&255);else cat(t,"-");
    label(tree,0x88+row,t);
    W(0x27c7510,0)=row+1;
    B(0x27c7500,2*row)=a;B(0x27c7501,2*row)=v;
}

KEEP void journalDraw93(u32 scene,u32 sprite){
    FN(0x205ac50,u32,u32)(scene,sprite);
    if(W(0x23d9ffc,0)!=4||!sprite||B(sprite,0x22)!=3||W(sprite,0x14)!=(4<<12))return;
    u32 count=W(0x27c7510,0);
    if(!count||count>6||W(0x216be18,0)!=0xe1a00009)return;
    if((W(0x4000000,0)&0x310010)!=0x10010)return;
    // The title preview uses main OBJ 1D/32, unlike field and battle.
    // Refill only when the title has loaded a new set of tiles.
    volatile u32 *tex=(volatile u32*)0x6402000,*pal=(volatile u32*)0x50003c0;
    for(u32 i=0;i<16;i++)
        if(pal[i]!=W(0x27b5600,4*i))pal[i]=W(0x27b5600,4*i);
    if(tex[2]!=W(0x27b3980,8)||tex[11]!=W(0x27b3980,44)||tex[360]!=W(0x27b3980,1440)){
        for(u32 i=0;i<384;i++)tex[i]=W(0x27b3980,4*i);
    }
    u32 local[10],attr[2];
    for(u32 i=0;i<10;i++)local[i]=W(sprite,4*i);
    local[1]=local[2]=(u32)attr;
    attr[0]=0x40000000;
    for(u32 j=0;j<count*2;j++){
        u32 v=B(0x27c7500,j);
        if(!job(v))continue;
        local[5]=(j&1?170:90)<<12;
        local[6]=(91+12*(6-count+(j>>1)))<<12;
        B(local,0x22)=32+j;
        B(local,0x25)=v==6?14:15;
        attr[1]=(B(local,0x25)<<12)+256+4*(v-1);
        FN(0x205ac50,u32,u32)(scene,(u32)local);
    }
}
KEEP u32 equip93(u32 p,u32 k){
    u32 a=active(p),b=sub(p);
    if(!job(a)||k>=15)return 0;
    u32 mask=H(0x20dd1e6,a*2);
    if(b)mask|=H(0x20dd1e6,b*2);
    return (mask>>k)&1;
}
KEEP u32 armor93(u32 p,u32 item){
    u32 a=active(p),b=sub(p);
    if(!job(a))return 2;
    u32 flags=1u<<(a-1);
    if(b)flags|=1u<<(b-1);
    return (W(item,4)&flags)?0:2;
}

// A carried manual can enable its panel immediately in either vocation.
// Keep the original result for the protagonist, learned skills and all
// other manuals. Never save a temporary item benefit into the skill flags.
KEEP u32 manual93(u32 p,u32 k){
    static const u16 panel[12]={54,87,109,153,164,175,208,241,230,285,263,274};
    static const u8 vocation[12]={1,2,3,4,5,6,7,9,8,12,10,11};
    u32 a=active(p),b=sub(p);
    if(!b||!pc(H(p,0x568)))return 0;
    for(u32 j=0;j<8;j++){
        u32 idx=(u32)H(p,0x454+j*2)-0x5707;
        if(idx<12 && panel[idx]==k && (vocation[idx]==b||vocation[idx]==a))return 1;
    }
    return 0;
}
KEEP void spells93(u32 p){
    u32 a=active(p),b=sub(p);
    if(!b||!pc(H(p,0x568)))return;
    if(level(p,a)-1<99)learn(p,a,level(p,a));
    if(level(p,b)-1<99)learn(p,b,level(p,b));
}
