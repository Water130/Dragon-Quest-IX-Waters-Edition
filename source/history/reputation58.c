/* Water Mod 58. ARM946E-S. One host field update, no new save format. */
typedef unsigned char u8;
typedef unsigned short u16;
typedef unsigned int u32;
#define W(p) (*(u32 *)(p))
#define H(p) (*(u16 *)(p))
#define INN ((u8*)0x020fb3f0)
#define TRIG ((u8*)0x02108844)
#define GAME (*(u8**)0x0200f3a0)
#define ROOM (INN+0x840)
#define TOTAL W(INN+0x2374)
#define BEDS W(INN+0x2378)
#define RANK W(INN+0x237c)
#define VIP W(INN+0x2388)
#define NEW_VIP W(INN+0x238c)
#define N 232
#define MIN(a,b) ((a)<(b)?(a):(b))
#define MAX(a,b) ((a)>(b)?(a):(b))
#include "tables.h"

typedef struct {
    u32 ready,rep,visits,rank,stars,wins,quests,species,recipes,titles,clears,bosses,master,revo,lang,shop,chapter;
    u8 levels[13],skills[27];
    char help[200];
} Report;
#define R ((Report*)0x0278f000)
static unsigned bits(unsigned x){
    unsigned n=0;
    while(x){n++;x&=x-1;}
    return n;
}
static unsigned rem(unsigned a,unsigned b){
    unsigned n=b;
    while(n<=a && n<0x40000000)n<<=1;
    while(n>=b){if(a>=n)a-=n;n>>=1;}
    return a;
}
static unsigned hash(unsigned v){
    v^=v>>16;v*=0x7feb352d;v^=v>>15;v*=0x846ca68b;return v^(v>>16);
}
static int inRAM(const void *p){
    return (u32)p>=0x02000000 && (u32)p<0x02700000-0x1000 && !((u32)p&3);
}
static void person(const u8 *p, int live){
    for(unsigned i=1;i<=12;i++){
        unsigned l=live?H(p+0x16c+i*2):p[2+i];
        unsigned v=p[(live?0x186:15)+i];
        if(l>99 || v>10) continue;
        if(l==99 || v) R->master++;
        R->revo+=v;
        R->levels[i]=MAX(R->levels[i],v?99:l);
    }
    for(unsigned i=0;i<27;i++){
        unsigned t=p[(live?0x464:0xf6)+i];
        if(t<=100 && t>R->skills[i])R->skills[i]=t;
    }
}
static int party(u8 *gs){
    const u8 *ids=(const u8*)0x023dbf00;
    unsigned n=ids[6],reserve=gs[0x5690],seen=0;
    if(ids[7]!=1){
        /* Saves before the six-person extension use the four native IDs. */
        ids=gs+0x397c;
        n=gs[0x3980];
        if(n>4)return 0;
    }
    if(!n || n>6 || reserve>13)return 0;
    R->master=R->revo=0;
    for(unsigned i=0;i<13;i++) R->levels[i]=0;
    for(unsigned i=0;i<27;i++) R->skills[i]=0;
    for(unsigned i=0;i<n;i++){
        u32 id=ids[i];
        if(id>3 && id!=233 && id!=234)return 0;
        unsigned bit=1u<<(id<4?id:id-229);
        if(seen&bit)return 0;
        seen|=bit;
        const u8 *actor=id<4?*(u8**)(gs+8+4*id):((u8**)0x23dfa60)[id-233];
        if(!inRAM(actor))return 0;
        const u8 *p=*(u8**)(actor+0x150);
        if(!inRAM(p)||H(p+0x568)!=id)return 0;
        person(p,1);
    }
    for(unsigned i=0;i<reserve;i++)person(gs+0x3984+i*0x23c,0);
    return 1;
}
static void accolades(u8 *s,unsigned wins,unsigned visits){
    const unsigned short target[]={100,250,500,750,1000,50,100,300,500,1000};
    for(unsigned i=0;i<10;i++){
        if((i<5?wins:visits)<target[i])continue;
        unsigned id=(i<5?40:50)+i;
        unsigned mask=1u<<(id&7);
        u8 *byte=s+4+(id>>3);
        if(!(*byte&mask) && (H(s+0x50)&511)<511){*byte|=mask;H(s+0x50)++;}
    }
}
static unsigned special(unsigned fame, int ending){
    unsigned mask=0;
    for(unsigned i=0;i<23;i++){
        const Rule *p=rules+i;
        unsigned val=0;
        switch(p->type){
            case 1:val=R->quests;break;
            case 2:val=R->levels[p->index];break;
            case 3:val=R->recipes;break;
            case 4:val=R->titles;break;
            case 5:val=R->skills[p->index+1];break;
            case 6:val=R->species;break;
            case 7:val=ending;break;
            case 8:val=R->clears;break;
        }
        if(val>=p->need||fame>=p->pity)mask|=2u<<i;
    }
    return mask;
}
/* DS guest strings are not the ASCII used by the menus. */
static void name(u8 *p,const char *s){
    while(*s){
        unsigned x=*s++;
        *p++=x==' '?255:x=='.'?106:x=='!'?94:x>='a'?x-'a'+44:x-'A'+18;
    }
}
static unsigned bcd(unsigned x){return (x>>4)*10+(x&15);}
static u32 key(unsigned id,unsigned ticket){return (hash(id)&0xffffc000u)|ticket;}
static void translate(u32 id,int fr){
    /* A saved greeting is a string in the native record. Only translate a
       matching, unedited Water message, without regenerating the traveller. */
    for(unsigned i=0;i<30;i++){
        u8 *p=ROOM+i*N;
        if(!(W(p+16)>>2) || H(p+24)!=0x58d9 || (W(p+20)&0xffffc000u)!=key(id,0))continue;
        for(unsigned j=0;j<10;j++){
            u8 old[57]={0};
            name(old,fr?messagesEN[j]:messagesFR[j]);
            unsigned k=0;
            while(k<57 && p[116+k]==old[k])k++;
            if(k!=57)continue;
            for(k=0;k<57;k++)p[116+k]=0;
            name(p+116,fr?messagesFR[j]:messagesEN[j]);
            break;
        }
    }
}
static void traveller(u8 *p,unsigned id,unsigned number,unsigned place,unsigned ticket,int fr){
    unsigned h=hash(id+ticket*31337u);
    unsigned roll=rem(h,100);
    unsigned fame=ticket*15;
    unsigned rare=fame>=1500?8:2,elite=fame>=500?12:6;
    unsigned grade=roll<rare?4:roll<rare+elite?3:roll<rare+elite+12?2:roll<rare+elite+37?1:0;
    unsigned v=1+rem(h>>8,12),gender=(h>>26)&1;
    unsigned level=MIN(99,4+fame/16+grade*8+((h>>16)&7));
    unsigned ident=rem(ticket+rem(id,NAME_COUNT),NAME_COUNT);
    const char *who=names[ident];
    for(unsigned i=0;i<N/4;i++)((u32*)p)[i]=0;
    name(p,who);
    /* Date from the SDK's shared RTC snapshot. No clock changes. */
    const volatile u8 *rtc=(const volatile u8*)0x027ffde8;
    unsigned year=bcd(rtc[0]),month=bcd(rtc[1]),day=bcd(rtc[2]);
    if(year>99 || !day || day>31 || !month || month>12){year=26;month=12;day=12;}
    p[11]=year;p[12]=(place<<4)|v;p[13]=level|(month<<7);p[14]=(month>>1)|(day<<3);p[15]=0x40;
    W(p+16)=(number<<2)|2;
    W(p+20)=key(id,ticket);H(p+24)=0x58d9;
    H(p+26)=clothes[grade];H(p+28)=16213;
    H(p+30)=9020+rem(h>>7,10);H(p+32)=9000+rem(h>>4,10);
    H(p+34)=65535;H(p+36)=grade>=3?17391:17404;
    H(p+38)=65535;H(p+40)=gear[v-1][grade];H(p+42)=65535;H(p+44)=65535;
    p[46]=gender|(((h>>13)&7)<<1)|(((h>>21)&7)<<4);
    p[47]=rem(h,10);H(p+48)=14007;
    H(p+50)=4096;H(p+52)=4096;
    W(p+56)=(level*2)|((level+grade*6)<<14);
    W(p+60)=(level*13+grade*100)<<14;
    W(p+64)=((level/2)<<14)|((level/3)<<21);
    W(p+68)=(level+grade*8)|((grade*grade*2)<<10)|((level/2)<<24);
    W(p+72)=(level/2)|(ticket%32u<<9)|((level/3)<<23);
    const unsigned title[]={828,817,818,847,846};
    H(p+76)=title[grade];
    p[79]=(h>>15)&15;
    W(p+108)=2000|((1+rem(h,12))<<12)|((1+rem(h>>5,28))<<16)|0x1e000000|(gender<<21);
    W(p+112)=0x00ff|(rem(h>>8,18)<<9)|(title[grade]<<19);
    unsigned msg=grade+5*((h>>20)&1);
    name(p+116,fr?messagesFR[msg]:messagesEN[msg]);
    if(grade>=2 || (h&15)==0 || fame>=3000){
        unsigned seed=ticket+rem(id,50000);
        for(unsigned j=0;j<3;j++){
            seed=seed*1103515245u+12345u;
            if(j==1)H(p+106)=(seed>>16)&32767;
        }
        unsigned rank=fame>=3000?248:MIN(220,5+fame/10+grade*6+(fame>=750?20:0));
        p[11]|=128;
        p[80]=9;
        name(p+81,who);
        p[101]=1+rem((seed>>16)&32767,rank<=50?47:rank<=80?131:150);
        p[103]=rank;
    }
}
/* Leave real players, royal suites, and the six active actors alone. */
static void arrivals(unsigned target,unsigned migrated,unsigned id,int fr){
    if(BEDS>30 || target==0 || target>16383)return;
    unsigned start=TOTAL;
    if(migrated && !BEDS)start=0;
    if(target<=start)return;
    unsigned counts[16]={0},occupied=0,maxid=0;
    for(unsigned i=0;i<30;i++){
        u8 *p=ROOM+i*N;
        unsigned idx=W(p+16)>>2;
        if(!idx)continue;
        counts[p[12]>>4]++;occupied++;maxid=MAX(maxid,idx);
    }
    if(occupied!=BEDS || maxid>0x3fffff00)return;
    if(target-start>30)start=target-30;
    for(unsigned ticket=start+1;ticket<=target;ticket++){
        unsigned oldest=0xffffffff;
        u8 *slot=0;
        int skip=0;
        for(unsigned j=0;j<30;j++){
            u8 *p=ROOM+j*N;
            unsigned idx=W(p+16)>>2;
            if(!idx){if(!slot)slot=p;continue;}
            if(H(p+24)!=0x58d9 || (W(p+20)&0xffffc000u)!=key(id,0))continue;
            if(W(p+20)==key(id,ticket)){skip=1;break;}
            if(occupied==30 && (p[12]>>4)>=2 && (p[12]>>4)<=6 && idx<oldest){
                slot=p;oldest=idx;
            }
        }
        if(skip)continue;
        if(!slot)break;
        unsigned loc=slot[12]>>4;
        if(occupied<30){
            for(loc=2;loc<=6 && counts[loc]>=6;loc++);
            if(loc>6)break;
            occupied++;counts[loc]++;
        }
        traveller(slot,id,++maxid,loc,ticket,fr);
    }
    BEDS=occupied;
}
static unsigned shop(u8 *gs,unsigned wins,unsigned score){
    unsigned tier=0;
    while(tier<6 && score>=breaks[tier+1])tier++;
    u8 *base=gs+0x5e70;
    u32 old=W(base+240),tag=old&65535;
    unsigned cycle=wins/20,discount=score>=2000 || tag==0xa832;
    unsigned stamp=(discount?0xa832:0xb832)|((cycle%28u+1)<<16)|((cycle/28%24u)<<21);
    if(tag!=0xb832 && tag!=0xa832 && tag!=0xc832){
        for(unsigned i=0;i<6;i++)if(H(base+i*40)!=65535 && (base[i*40+4]&127))return 0;
    }
    if(stamp!=old){
        if(tag==0xb832 && (stamp>>16)==(old>>16) && discount){
            for(unsigned i=0;i<6;i++){
                u32 *x=(u32*)(base+40*i+4);
                *x=((*x>>7)*9/10<<7)|(*x&127);
            }
        }else{
            for(unsigned i=0;i<6;i++){
                unsigned k=i?i-1:0;
                unsigned n=shopCount[tier][k],offset=shopStart[k];
                unsigned pos=rem(k?cycle:cycle*2+i,n);
                const Good *g=&goods[offset+pos];
                unsigned price=discount?g->price*9/10:g->price;
                H(base+i*40)=g->item;
                W(base+i*40+4)=(price<<7)|g->qty;
            }
        }
        W(base+240)=stamp;
    }
    /* Internal quest 165 is #155. Never refill a purchased cake. */
    if(((TRIG[0x2cc+165/2]>>4)&3)==2 && H(base+200)!=22031){
        H(base+200)=22031;W(base+204)=((discount?4320:4800)<<7)|1;
    }
    return tier+1;
}
static char *text(char *p,const char *s){while(*s)*p++=*s++;return p;}
static char *num(char *p,unsigned n){
    if(n>=10)p=num(p,n/10);
    *p++='0'+n%10;
    return p;
}
static void panel(void){
    int fr=R->lang==2;
    unsigned lo=0,hi=0,s=R->rep;
    for(unsigned i=0;i<sizeof(goals)/sizeof(goals[0]);i++){
        if(s<goals[i]){hi=goals[i];break;}
        lo=goals[i];
    }
    char *t=text(R->help,fr?"<PLTT=13>R<'e>putation":"<PLTT=13>Reputation");
    t=num(text(t,"\\n<PLTT=15>"),s);
    if(hi)t=num(text(t," / "),hi);
    else t=text(t," pts");
    t=text(t,"\\n<PLTT=15>[");
    for(unsigned i=1;i<=10;i++) *t++=(!hi || (s-lo)*10>=(hi-lo)*i)?'=':'-';
    t=num(text(t,fr?"]\\n<PLTT=15>Auberge ":"]\\n<PLTT=15>Inn rank "),R->rank);
    t=num(text(t,fr?"/6\\nVisites ":"/6\\nVisits "),R->visits);
    t=num(text(t,fr?"\\nInvit<'e>s ":"\\nVIPs "),R->stars);
    *text(t,"/23")=0;
}
static void help(u8 *menu){
    if(R->ready!=0x38525057 || !inRAM(menu))return;
    u32 *entries=*(u32**)(menu+0x24);
    unsigned count=H(menu+0x20)&4095;
    if(!inRAM(entries)||!count||count>480)return;
    for(unsigned i=0;i<count;i++)if(entries[2*i]==4024){
        entries[2*i+1]=(u32)R->help;
        break;
    }
}
static void field(void){
    u8 *gs=GAME;
    R->ready=0;
    if(!inRAM(gs)||gs+0x8018!=INN)return;
    unsigned ch=W(gs+0x5cb0),part=W(gs+0x5cb4);
    if(ch<3||ch>19)return;
    for(unsigned i=0;i<26;i++)W(TRIG+0x2cc+i*4)|=questBits[i];
    if(!party(gs))return;
    u8 *s=gs+0x7500;
    R->chapter=ch;
    R->wins=W(s+0x48)&0xffffff;R->quests=s[0x4b];
    R->species=H(s+0x54)&511;R->recipes=H(s+0x52)>>7;
    R->clears=(W(s+0x4c)>>14)&16383;
    R->bosses=0;
    for(unsigned i=282;i<=306;i++)R->bosses+=(W(gs+0x75f0+4*i)&1023)!=0;
    unsigned ending=ch==19 && part>=2;
    unsigned points=(ch-1)*10+R->quests*3+R->species+R->recipes+(R->wins/100)*5+
        R->clears*2+10*R->bosses+R->master*15+R->revo*20+50*ending;
    unsigned canvass=(H(s+0x50)>>9)|((s[0x52]&127)<<7);
    unsigned total=MAX(TOTAL,canvass);
    /* Re-evaluate the few accolades unlocked by this very update. */
    for(unsigned j=0;j<=10;j++){
        R->titles=H(s+0x50)&511;
        R->rep=points+2*R->titles;
        total=MAX(total,MIN(R->rep/15,16383));
        accolades(s,R->wins,total);
        if((H(s+0x50)&511)==R->titles)break;
    }
    if(total>16383)return;
    unsigned mask=special(R->rep,ending);
    NEW_VIP|=mask&~VIP;VIP|=mask;
    R->stars=bits(VIP&0xfffffe);
    unsigned id=H(s-2)^((u32)H(s)<<16)^H(s+2);
    if(!R->lang){
        R->lang=((unsigned(*)(void *))0x0200fb10)(gs);
        translate(id,R->lang==2);
    }
    u32 map=H(INN);
    if(map<50101 || map>=50600){
        arrivals(total,H(gs+0x5f60)==0xc832,id,R->lang==2);
        TOTAL=total;
        H(s+0x50)=(H(s+0x50)&511)|(total<<9);
        s[0x52]=(s[0x52]&128)|(total>>7);
        unsigned rank=1+(total>=7)+(total>=13)+(total>=19)+(total>=25)+(total>=30);
        if(RANK<rank)RANK=rank;
    }
    R->rank=RANK;R->visits=TOTAL;
    R->shop=ch>=4?shop(gs,R->wins,R->rep):0;
    panel();
    R->ready=0x38525057;
}
__attribute__((section(".start"),used)) void (*const api[])(void)={field,(void(*)(void))help};
