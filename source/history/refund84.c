/* DQIX EU. The Abbey owns the native roster, decision box and cancel path.
 * Only a confirmed, unchanged quote can return SP. No new save fields. */
#include "dual79.c"
#include "trees84.h"
typedef struct { u32 svc,p,tree,points,held,job,ready; char text[320]; } Quote;
#define Q (*(volatile Quote*)0x27bbb00)
enum {ASK=73,DONE,EMPTY,GEAR,FULL,STALE};
static u32 next(u32 p,u32 t,int reverse){
    for(int i=0;i<26;i++){
        t=reverse?(t<=1?26:t-1):(t>=26?1:t+1);
        u32 n=B(p,0x464+t);
        if(n&&n<=100)return t;
    }
    return 0;
}
static u32 legal(u32 svc){
    if((W(svc,0x1fc)&1)||!abbey())return 0;
    u32 p=client(svc);
    return p&&job(active(p))?p:0;
}
KEEP u32 start84(u32 svc,u32 held){
    Q.svc=0;
    if(!(held&512)||(W(svc,0x1fc)&1))return request(svc,held);
    PEND.svc=0;
    u32 p=legal(svc);
    if(!p)return STALE;
    u32 t=next(p,0,0);
    if(!t)return EMPTY;
    Q.p=p;Q.tree=t;Q.points=B(p,0x464+t);Q.job=active(p);
    Q.ready=0;Q.held=held;Q.svc=svc;
    return ASK;
}
/* Do not release a mastery that is required by gear still being worn. */
static int needs(u32 p,u32 t){
    static const u16 first[]={20000,20500,19000,20400,20300,20600,20800,20100,20200,19100,20700,20900};
    if(t>13||(natural[active(p)-1]&(1<<t)))return 0;
    if(t==13)return H(p,0x498)!=65535 && H(p,0x498)!=0;
    return (u32)H(p,0x496)-first[t-1]<100;
}
KEEP u32 refund84(u32 p,u32 t,u32 n){
    if(!p||!job(active(p))||t-1>=26||n-1>=100||B(p,0x464+t)!=n)return STALE;
    if(H(p,0x564)+n>2600)return FULL;
    if(needs(p,t))return GEAR;
    // 10 paid panels per tree. Tome skills, spells and migration flags stay intact.
    for(int i=0;i<10;i++){
        u32 id=paid[t-1][i];
        B(p,0x8ec+(id>>3))&=~(1u<<(id&7));
    }
    B(p,0x464+t)=0;
    H(p,0x564)+=n;
    refresh(p,1);
    return DONE;
}
KEEP u32 accept84(u32 svc){
    if(Q.svc!=svc){
        u32 line=confirm(svc);
        if((line==70||line==71) && W(svc,4))W(W(svc,4),0x14)=0;
        return line;
    }
    Q.svc=0;
    u32 p=legal(svc);
    if(!p||p!=Q.p||active(p)!=Q.job||!Q.ready)return STALE;
    u32 result=refund84(p,Q.tree,Q.points);
    // Invalidate the preview key. The regular vocation list will recompute
    // permanent bonuses even when the highlighted vocation hasn't changed.
    if(result==DONE && W(svc,4))W(W(svc,4),0x14)=0;
    return result;
}
KEEP u32 input84(u32 svc){
    if(Q.svc==svc){
        u32 held=~*(volatile u16*)0x4000130;
        u32 pressed=held&~Q.held;
        Q.held=held;
        if(!Q.ready){
            if(!(held&1))Q.ready=1;
            return 0;
        }
        if((pressed&48)&&!(held&3)){
            u32 p=legal(svc);
            if(p&&p==Q.p){
                u32 t=next(p,Q.tree,pressed&32);
                if(t&&t!=Q.tree){
                    Q.tree=t;Q.points=B(p,0x464+t);
                    // The native service consumes this line before processing further input.
                    H(svc,0x1ec)=ASK;
                    Q.ready=0;
                }
            }
            return 0;
        }
    }
    u32 result=FN(0x2155618,u32)(svc);
    if(result==~0u)Q.svc=0;
    return result;
}
static char *append(char *d,const char *s){
    while(*s && d<(char*)Q.text+sizeof Q.text-1)*d++=*s++;
    *d=0;
    return d;
}
KEEP u32 text84(u32 table,u32 line){
    u32 svc=table-0xe4;
    if((line!=9&&line!=11&&(line<ASK||line>STALE))||(W(svc,0x1fc)&1))
        return FN(0x20e0444,u32,u32)(table,line);
    u32 speaker=FN(0x20e0444,u32,u32)(table,9);
    u32 fr=speaker&&B(speaker,2)=='P';
    const char *s=labels[fr][line<=11?0:line-ASK+1];
    char *d=(char*)Q.text;
    d=append(d,fr?"//P<`e>re Blaise// ":"//Jack of Alltrades// ");
    while(*s&&d<(char*)Q.text+sizeof Q.text-1){
        if(*s=='@')d=append(d,trees[fr][Q.tree-1]);
        else if(*s=='#'){
            u32 n=Q.points;
            if(n>=100){d=append(d,"100");}
            else {
                u32 tens=0;
                while(n>=10){n-=10;tens++;}
                char digits[3]={'0'+tens,'0'+n,0};
                d=append(d,digits+(!tens));
            }
        }else *d++=*s;
        ++s;
    }
    append(d,line==ASK?"<ADD>":"<PAD_WAIT><ADD>");
    return (u32)Q.text;
}
