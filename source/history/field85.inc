/* Shared field/Abbey dialogue. Keep the localized native speaker for each
   context, including the French "Voix de la vocation". */
static const char *body85(const char *text){
    if(text&&text[0]=='/'&&text[1]=='/'){
        for(const char *p=text+2;*p;p++){
            if(p[0]=='/'&&p[1]=='/')return p+2;
        }
    }
    return text;
}
static char *speaker85(char *d,u32 table,u32 field){
    const char *name=(const char*)FN(0x20e0444,u32,u32)(table,field?27:9);
    const char *end=body85(name);
    while(name!=end&&d<(char*)Q.text+sizeof Q.text-2)*d++=*name++;
    *d=0;
    return d;
}
KEEP u32 voice85(u32 table,u32 line){
    u32 field=W(table-0xe4,0x1fc)&1;
    if(!field)return text84(table,line);
    if(line==30||line==32)return text84(table,9);
    if(line>=68&&line<=71){
        const char *s=(const char*)FN(0x20e0444,u32,u32)(table,line);
        if(!s)return 0;
        append(speaker85((char*)Q.text,table,1),body85(s));
        return (u32)Q.text;
    }
    return text84(table,line);
}
KEEP u32 label85(u32 svc,u32 line,u32 primary){
    if((W(svc,0x1fc)&1)&&(line==30||line==32))line=9;
    return secondary_label(svc,line,primary);
}
