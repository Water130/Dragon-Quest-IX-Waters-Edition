/* Vocation progress, drawn into the same result window as the green gauge.
 * Never touch palette RAM. Index 7 is the window's own light blue. */
typedef struct {u32 start,current,goal,table,level,increment,width,hold;} Gauge;
typedef struct {u32 who,job,base,end;} Reward;
#define LOG79 ((volatile Reward*)0x27cc100)
#define BLUE ((Gauge*)0x27cc200)
#define GREEN ((Gauge*)0x23d4730)
#define BAR_TABLE 0x23d3900
#define BAR_OWNER 0x23d4710
static inline u32 slot(u32 id){return id<4?id:id-229;}
static void earned(u32 p,u32 v,u32 before,u32 after){
    u32 id=H(p,0x568);
    if(!pc(id))return;
    volatile Reward *r=LOG79+slot(id);
    r->who=p; r->job=v; r->base=before; r->end=after;
}
KEEP void init_gauges(u32 widget){
    for(u32 i=0;i<6;i++){
        Gauge *g=BLUE+i;
        g->table=g->hold=g->width=0;
        if(i>=W(BAR_OWNER,8)||!GREEN[i].table)continue;
        u32 id=B(widget,0x144+i),p=live(id);
        if(!p)continue;
        u32 v=sub(p);
        if(!v)continue;
        u32 lv=level(p,v);
        if(lv-1>=99)continue;
        u32 end=W(p,0x138+4*v),before=end;
        volatile Reward *r=LOG79+slot(id);
        if(r->who==p&&r->job==v&&r->end==end&&r->base<=end&&W(widget,0x12c+4*i))
            before=r->base;
        while(lv>1&&before<GROW[v-1][lv-1].xp)--lv;
        g->level=lv;g->goal=end;g->start=g->current=before;
        g->table=BAR_TABLE+300*(v-1);
        g->increment=(end-before+27)/28;
        if(!g->increment)g->increment=1;
        FN(0x23d3680,Gauge*,u32)(g,0);
    }
}
KEEP u32 progress(Gauge *primary,u32 animate){
    u32 i=((u32)primary-(u32)GREEN)/sizeof(Gauge);
    u32 done=FN(0x23d35a0,Gauge*,u32)(primary,animate);
    if(i>=6||!BLUE[i].table)return done;
    // Both gauges start together and share the original sound clock.
    u32 behind=FN(0x23d35a0,Gauge*,u32)(BLUE+i,animate);
    return done&&behind;
}
static void box(u32 list,u32 colour,u32 x,u32 y,u32 w,u32 h){
    if(w)FN(0x2041bbc,u32,u32,u32,u32,u32,u32)(list,colour,x,y,w,h);
}
static void outline(u32 list,u32 x,u32 y,u32 c,u32 w){
    box(list,3,x,y,74,5);
    box(list,1,x+1,y+1,72,3);
    box(list,c,x+1,y+1,min(w,72),3);
}
KEEP void row79(u32 list,u32 i){
    if(i>=6)return;
    u32 y=22+20*i;
    if(BLUE[i].table){
        // Two separate 5px frames, 2px gap. Centre on the text at y=241.5.
        y-=2;
        outline(list,84,y+7,7,BLUE[i].width);
    }
    outline(list,84,y,5,GREEN[i].width);
}
// The 72 pixels at x=85 span ten tiles (3 + 8*8 + 5). Pack the
// eight nibbles once per tile and preserve the adjoining text and border.
// Solo bars can cross a vertical tile boundary, so address lines separately.
static inline u32 row_ptr(u32 dst,u32 pitch,u32 y){
    return dst+32*(10+pitch*(y>>3))+4*(y&7);
}
static void fill(u32 dst,u32 pitch,u32 y,u32 ink,u32 pixels){
    u32 a=row_ptr(dst,pitch,y),b=row_ptr(dst,pitch,y+1),c=row_ptr(dst,pitch,y+2);
    u32 end=min(pixels,72)+5;
    for(u32 j=0;j<80;j+=8,a+=32,b+=32,c+=32){
        u32 fillmask=j>=end?0:(end-j>=8?0xffffffff:(1u<<(4*(end-j)))-1);
        u32 value=0x11111111u|(ink&fillmask);
        if(!j||j==72){
            u32 mask=j?0x000fffff:0xfff00000;
            value&=mask;
            W(a,0)=(W(a,0)&~mask)|value;
            W(b,0)=(W(b,0)&~mask)|value;
            W(c,0)=(W(c,0)&~mask)|value;
        }else W(a,0)=W(b,0)=W(c,0)=value;
    }
}
KEEP void paint79(u32 win,u32 count){
    u32 dest=W(win,8),pitch=H(win,0xa8);
    if(!dest||pitch<20||pitch>64||count>6)return;
    for(u32 i=0;i<count;i++){
        u32 y=23+i*20;
        if(BLUE[i].table){
            y-=2;
            fill(dest,pitch,y+7,0x77777777,BLUE[i].width);
        }
        fill(dest,pitch,y,0x55555555,GREEN[i].width);
    }
}
