/* DQIX EU. The active job and a distinct secondary each grant five points.
 * The ability's own tree takes priority over a temporarily swapped weapon. */
static u32 affinity_family(u32 p,u32 a){
    u32 id=ident(a);
    if(id>=63&&id<=133){
        static const u8 last[12]={68,74,80,84,91,96,102,108,114,120,127,133};
        for(u32 k=0;k<12;k++)if(id<=last[k])return k+1;
    }
    u32 item=H(p,0x496);
    if(W(a,16)&1)return item-20400<100?4:0; /* offensive spells with a wand */
    if(id!=1&&id!=2)return 0;
    static const u16 first[12]={20000,20500,19000,20400,20300,20600,20800,20100,20200,19100,20700,20900};
    for(u32 k=0;k<12;k++)if(item-first[k]<100)return k+1;
    return 0;
}
static u32 affinity_bonus(u32 p,u32 a){
    static const u16 affinity[13]={
        0,1<<1,1<<10,1<<4,(1<<6)|(1<<7),1<<3,1<<8,1<<9,(1<<1)|(1<<5),
        1<<2,1<<4,1<<11,1<<12
    };
    u32 v=active(p);
    if(!job(v))return 0;
    u32 mask=1u<<affinity_family(p,a);
    return 5u*((!!(affinity[v]&mask))+(!!(affinity[sub(p)]&mask)));
}
