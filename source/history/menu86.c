/* EU overlay 3. Use the existing two-choice window for navigation.
 * Save the window and both label descriptors before borrowing them. */
#include "dual79.c"
#include "menu86.h"
enum { ROOT_MENU=1, KIND_MENU, MAIN_JOB, SECONDARY, RESET };
typedef struct {
    u32 svc,p,mode,opened,fr,win,a,b;
    u8 saved[3][48];
    char prompt[260];
} Navigation;
#define NAV (*(volatile Navigation*)0x27bb200)
#define START(s,k) FN(START85,u32,u32)(s,k)
#define VOICE(t,i) FN(VOICE85,u32,u32)(t,i)
static const char *titles[2][4]={
    {"Change vocation","Reset a vocation","Primary vocation","Secondary vocation"},
    {"Changer de vocation","R<'e>initialiser une vocation","Vocation principale","Vocation secondaire"}
};
static void copy(volatile u8 *dst,volatile const u8 *src,u32 len){
    for(u32 i=0;i<len;i++)dst[i]=src[i];
}
static void revert(void){
    if(!NAV.opened)return;
    copy((u8*)NAV.win,NAV.saved[0],20);
    copy((u8*)NAV.a,NAV.saved[1],48);
    copy((u8*)NAV.b,NAV.saved[2],48);
    NAV.opened=0;
}
static void show(u32 svc,u32 mode){
    NAV.mode=mode;
    B(svc,0x1f9)=0;
    H(svc,0x1ec)=79;
}
static void back(u32 svc){
    NAV.mode=0;NAV.svc=0;
    B(svc,0x1f9)=2;
    if(B(svc,0x1f6)>1){
        H(svc,0x1ec)=6;B(svc,0x1f8)=2;
    }else{
        H(svc,0x1ec)=7;B(svc,0x1f8)=7;
    }
}
KEEP u32 prompt86(u32 table,u32 line){
    u32 svc=table-0xe4,field=W(svc,0x1fc)&1;
    if(line==(field?30:9)){
        NAV.svc=svc; NAV.p=client(svc); NAV.mode=ROOT_MENU; NAV.opened=0;
        u32 title=FN(0x20e0444,u32,u32)(table,9);
        NAV.fr=title&&B(title,2)=='P';
    }else if(line==(field?32:11)&&NAV.svc==svc){
        NAV.mode=NAV.mode==RESET?ROOT_MENU:KIND_MENU;
    }else if(line!=79){
        return VOICE(table,line);
    }
    // A cancelled confirmation may still have the old class preview open.
    u32 view=W(svc,4);
    if(view&&B(view,0x5a)==1){
        B(view,0x59)=255;
        FN(0x2153874,u32)(view);
    }
    W(svc,0x1fc)&=~2u;
    const char *name=(const char*)FN(0x20e0444,u32,u32)(table,field?27:9);
    char *d=(char*)NAV.prompt;
    if(name&&name[0]=='/'&&name[1]=='/'){
        *d++=*name++;*d++=*name++;
        while(*name&&d<(char*)NAV.prompt+65){
            if(name[0]=='/'&&name[1]=='/'){*d++='/';*d++='/';*d++=' ';break;}
            *d++=*name++;
        }
    }
    const char *s=NAV.fr?"<Cap><TARGET> - Secondaire<:> <str_4>.\n":"<Cap><TARGET> - Secondary: <str_4>.\n";
    while(*s)*d++=*s++;
    if(NAV.mode==KIND_MENU)
        s=NAV.fr?"Quelle vocation veux-tu changer<?>":"Which vocation would you like to change<?>";
    else s=NAV.fr?"Que souhaites-tu faire<?>":"What would you like to do<?>";
    while(*s)*d++=*s++;
    s="<ADD>";while(*s)*d++=*s++;*d=0;
    return (u32)NAV.prompt;
}
KEEP u32 label86(u32 svc,u32 line,u32 primary){
    return FN(LABEL85,u32,u32,u32)(svc,line==79?9:line,primary);
}
static int open86(u32 svc){
    u32 menu=W(svc,0x18);
    u32 win=FN(0x207f0bc,u32,u32)(menu+12,1);
    u32 a=FN(0x207f6bc,u32,u32)(menu+4,6);
    u32 b=FN(0x207f6bc,u32,u32)(menu+4,7);
    if(!win||!a||!b)return 0;
    NAV.win=win;NAV.a=a;NAV.b=b;
    copy(NAV.saved[0],(u8*)win,20);
    copy(NAV.saved[1],(u8*)a,48);
    copy(NAV.saved[2],(u8*)b,48);
    u32 j=NAV.mode==ROOT_MENU?0:2;
    W(a,0)=(u32)titles[NAV.fr][j];W(b,0)=(u32)titles[NAV.fr][j+1];
    B(a,18)=B(b,18)=4;
    H(a,6)=H(b,6)=18;
    H(win,10)=14;H(win,12)=7;H(win,14)=17;
    // Keep the native pointer sprite, bypass the fixed-size Yes/No pop-up.
    u32 yesno=W(svc,0x1c);W(svc,0x1c)=0;
    NAV.opened=1;
    FN(0x2155580,u32,u32)(svc,0);
    W(svc,0x1c)=yesno;
    return 1;
}
KEEP u32 dispatch86(u32 svc){
    if(B(svc,0x1f9)!=0||NAV.svc!=svc)return 0;
    if(NAV.mode==RESET){show(svc,ROOT_MENU);return 1;}
    if(NAV.mode!=ROOT_MENU&&NAV.mode!=KIND_MENU)return 0;
    u32 view=W(svc,4);
    if(view&&B(view,0x5a)==2)return 1;
    if(!NAV.opened){
        if(!open86(svc))back(svc);
        return 1;
    }
    u32 result=FN(0x2155618,u32)(svc);
    if(!result)return 1;
    revert();
    if(result==~0u){
        if(NAV.mode==KIND_MENU)show(svc,ROOT_MENU);
        else back(svc);
    }else if(NAV.mode==ROOT_MENU){
        if(result==1)show(svc,KIND_MENU);
        else{
            NAV.mode=RESET;
            u32 line=START(svc,512);
            H(svc,0x1ec)=line;
            if(line==73)B(svc,0x1f9)=2;
            else W(svc,0x1fc)|=2;
        }
    }else{
        NAV.mode=result==1?MAIN_JOB:SECONDARY;
        // Vanilla only enters the preview once per service. State 3 is
        // terminal after unloading it. Rearm its idle state on re-entry.
        if(view&&B(view,0x5a)==3){
            B(view,0x58)=B(view,0x5b)=B(view,0x5c)=B(view,0x5d)=0;
            B(view,0x5a)=0;
        }
        u32 d=FN(0x20421b0,void)();
        FN(0x2043214,u32)(d);
        FN(0x2043134,u32)(d);
    }
    return 1;
}
KEEP void cancel86(u32 svc){
    W(svc,8)=0;
    FN(0x207fe54,u32)(W(svc,0x18));
    B(W(svc,4),0x59)=255;
    FN(0x2153874,u32)(W(svc,4));
    show(svc,KIND_MENU);
}
KEEP u32 request86(u32 svc,u32 held){
    (void)held;
    if(NAV.svc!=svc||NAV.p!=client(svc))return 78;
    if(NAV.mode==SECONDARY){
        u32 v=FN(0x2156034,u32)(svc);
        if(v!=active(NAV.p)){
            u32 r=START(svc,256);
            return r==68||r==69?r:78;
        }
    }
    if(NAV.mode!=MAIN_JOB&&NAV.mode!=SECONDARY)return 78;
    return START(svc,0);
}
