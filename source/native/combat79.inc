/* Real combatant IDs, never draw order. Only natural party vocations count. */
static const u8 party[6]={0,1,2,3,233,234};
static inline u32 live(u32 id){
    u32 a=pc(id)?actor(id):0;
    return a&&!W(a,0x1c4)?W(a,0x150):0;
}
static inline u32 state(u32 a){return a?W(a,0x138):0;}
static inline int has(u32 p,u32 v){return p&&(active(p)==v||sub(p)==v);}
static inline int enemy(u32 id){return id-192<8;}
static inline u32 kind(u32 a){return (W(a,24)>>5)&127;}
static inline u32 reach(u32 a){return W(a,20)>>28;}
static inline u32 ident(u32 a){return W(a,4)&4095;}
static inline int single(u32 a){return reach(a)==2||reach(a)==5;}
static inline int physical(u32 a){
    return kind(a)==1&&(W(a,16)&8)&&ident(a)!=148&&ident(a)!=479;
}
static inline int metal(u32 id){
    u32 a=enemy(id)?actor(id):0;
    return a&&W(a,0x144)&&(H(W(a,0x144),10)&4096);
}
static int weapon(u32 p,u32 a){
    if(!p)return 0;
    u32 i=ident(a);
    if(i-75<6)return 1;
    if(i-121<13)return 2;
    if(i!=1&&i!=2)return 0;
    u32 w=H(p,0x496);
    if(w-19050<100)return 1;
    return w-20700<100||w-20900<100?2:0;
}
KEEP u32 thief(u32 p){return has(p,5)?5:active(p);}
KEEP u32 weights(u32 frame,u32 count,u32 total){
    if(!count||count>8||total>0x3ffffff)return total;
    int factor[8],any=0;
    for(u32 j=0;j<count;j++){
        u32 p=live(H(frame,8+j*2));
        factor[j]=4*has(p,1)-3*has(p,5);
        any|=factor[j];
    }
    if(!any)return total;
    total*=20;
    for(u32 j=0;j<count;j++){
        u32 w=W(frame,24+4*j);
        W(frame,24+4*j)=w*(20+factor[j]);
        total+=w*factor[j];
    }
    return total;
}
// Hundredths of a percent. Reduce only the resistible portion beyond 600.
KEEP u32 allure(u32 c,u32 efficacy){
    if(!efficacy)return 0;
    c=min(c,999);
    u32 base=1000+(c>100?(min(c,600)-100)*3:0);
    u32 rate=efficacy*1000;
    if(c>600&&efficacy<100)rate+=(100-efficacy)*(c-600);
    return min(10000,(base*rate+50000)/100000);
}
KEEP u32 charm(u32 id,u32 target){
    u32 p=live(id);
    if(!has(p,11))return ~0u;
    u32 a=actor(id),s=state(a),t=state(target);
    if(!s||!t||!W(a,0x134))return 0;
    int c=(int)(W(s,16)&1023)-(int)(W(W(a,0x134),0x3c)&1023)+(W(p,12)&1023);
    return allure(c<0?0:c,B(t,0x53));
}
KEEP u32 sage_rate(u32 battle,u32 id,u32 elem){
    u32 rate=FN(0x2156b38,u32,u32,u32)(battle,id,elem);
    return (elem==13||elem==14)&&has(live(id),10)?FN(0x200c7d4,u32,u32)(rate,0x3f000000):rate;
}
KEEP u32 defence(u32 def,u32 src,u32 target,u32 action){
    if(!src||!target||!physical(action)||!single(action))return def;
    u32 id=H(src,4),other=H(target,4);
    if(!pc(id)||!enemy(other)||metal(other)||!has(live(id),7))return def;
    return def*9/10;
}
typedef struct {u32 echo,evaded,counter,ranged,used,round;} Combat;
#define C79 (*(volatile Combat*)0x27cc040)
KEEP u32 evade(u32 battle,u32 id){
    u32 rate=FN(0x2156270,u32,u32)(battle,id);
    if(C79.ranged&&enemy(id))return 0;
    return has(live(id),4)?FN(0x200b9bc,u32,u32)(rate,0x40a00000):rate;
}
// Roll the native evasion check once, in the redirection phase. A hit is
// cached as well as a miss. On success use Counter Wait's result event.
KEEP u32 counter(u32 old,u32 ctx,u32 f,u32 a){
    C79.evaded=C79.counter=0;
    if(old||!single(a)||!physical(a)||(W(a,16)&0xa0)!=0xa0)return old;
    u32 from=H(f,0xd2),to=H(f,0xd0),r=W(ctx,12),b=W(ctx,16);
    if(!enemy(from)||!pc(to)||!r||!b||B(r,0x17)>=3||!has(live(to),4))return old;
    u32 bit=1u<<(to<4?to:to-229);
    if(W(b,0x8e20)!=C79.round){C79.round=W(b,0x8e20);C79.used=0;}
    if(C79.used&bit)return old;
    C79.evaded=1;
    if(!FN(0x2156f98,u32,u32,u32)(b,to,a))return old;
    C79.used|=bit; C79.counter=1;
    FN(0x215ff50,u32,u32,u32)(r,from,3);
    H(f,0xd2)=to; H(f,0xd0)=from; B(ctx,0x76)=0;
    return 1;
}
KEEP u32 dodge(u32 battle,u32 to,u32 a,u32 src){
    if(C79.evaded)return 0;
    u32 p=live(src);
    C79.ranged=enemy(to)&&has(p,12)&&weapon(p,a)==2;
    u32 rolled=FN(0x2156f98,u32,u32,u32)(battle,to,a);
    C79.ranged=0;
    return rolled;
}

// The secondary heal uses only the native HP setter. No second cast or
// second PM debit, no revival or recursion. Fullheal has no numeric power.
KEEP u32 share(u32 ctx,u32 src,u32 target,u32 a,u32 power,u32 actual){
    if(!a||kind(a)!=2||reach(a)!=2||!(W(a,16)&1)||!pc(target)||!has(live(src),2))return 0;
    u32 heal=(ident(a)==33?actual:power)/2;
    if(!heal||heal>32767)return 0;
    u32 best=~0u,least=1,den=1;
    for(int i=0;i<6;i++){
        u32 id=party[i];
        if(id==target||!live(id))continue;
        u32 s=state(actor(id));
        if(!s||!H(s,0)||H(s,0)>=H(s,4))continue;
        if(H(s,0)*den<least*H(s,4)){
            least=H(s,0);den=H(s,4);best=id;
        }
    }
    u16 written=0;
    if(pc(best))FN(0x215a16c,u32,u32,u32,u16*)(W(ctx,16),best,heal,&written);
    return written;
}
KEEP void encore(u32 source,u32 target,u32 a){
    if(!pc(target)||(short)H(a,48)<=0||!has(live(source),6))return;
    u32 i;
    switch(kind(a)){
        case 3:i=0;break; case 4:i=1;break; case 5:i=2;break;
        case 50:i=3;break;case 42:i=4;break;case 38:i=5;break;
        case 22:i=6;break;case 23:i=7;break;default:return;
    }
    u32 s=state(actor(target));
    if(!s||!H(s,0))return;
    u32 lv=(W(s,0x58)>>(i*3))&7;
    u32 normal=i>=1&&i<=3?6:5;
    if((lv==1||lv==2)&&B(s,0x6e + i)==normal)B(s,0x6e + i)=normal+1;
}
static int sanctuary(void){
    for(int j=0;j<6;j++){
        u32 id=party[j];
        if(!has(live(id),9))continue;
        u32 s=state(actor(id));
        if(s&&H(s,0))return 1;
    }
    return 0;
}
KEEP void impact(u32 ctx,u32 f,u32 a,u32 count){
    if(!a||kind(a)!=1||!W(f,0x48))return;
    u32 n=W(f,0x54);
    if(!n||n>0x7fff)return;
    u32 src=H(f,0xd2),to=H(f,0xd0),r=W(ctx,12);
    if(!r||(B(r,0x1c)&6))return;
    u32 flags=W(a,16);
    if(enemy(src)&&pc(to)){
        if(physical(a)&&has(live(to),1))n=percent(n,90,32767);
        if((flags&5)&&(reach(a)==3||reach(a)==4)&&sanctuary())n=percent(n,92,32767);
    }else if(pc(src)&&enemy(to)){
        u32 p=live(src),s=state(actor(src));
        if(!p||!s||metal(to))return;
        if(C79.counter)n=(n+1)/2;
        else{
            u32 type=weapon(p,a);
            if((type==1&&has(p,5))||(type==2&&has(p,12)))n=percent(n,105,32767);
            if((flags&1)&&has(p,3)&&!(W(s,0x18)&256)){
                if(!C79.echo)C79.echo=1+(FN(0x207430c,u32,u32)(W(ctx,16),100)<15);
                if(C79.echo==2)n+=n/2;
            }
            if(physical(a)&&has(p,8)&&count&&count<128){
                u32 magic=((W(s,16)>>10)&1023)/5;
                u32 part=FN(0x200cf44,u32,u32)(magic,count);
                u32 index=W(ctx,0x18);
                n+=part+(index<magic-part*count);
            }
        }
    }
    W(f,0x54)=min(n?n:1,32767);
}
