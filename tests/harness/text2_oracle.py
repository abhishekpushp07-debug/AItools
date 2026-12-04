import json,random,re,unicodedata
from collections import Counter
random.seed(2026);tx=[];ca=[]
AL='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,!?-é日\n\t'
def rs(n=None):return ''.join(random.choice(AL) for _ in range(random.randint(0,25) if n is None else n))
def lk(*names):
    for n in names:
        try:return unicodedata.lookup(n)
        except KeyError:pass
    raise KeyError(names)
CAP=lambda c:'CAPITAL '+c;SM=lambda c:'SMALL '+c
def fan(c,fam):
    # fam: (math name, plain name or None, has digits)
    mn,pn,dg=fam
    if c.isascii() and c.isalpha():
        k=('CAPITAL ' if c.isupper() else 'SMALL ')+c.upper()
        names=['MATHEMATICAL %s %s'%(mn,k)]
        if pn:names.append('%s %s'%(pn,k))
        if mn=='ITALIC' and c=='h':names.append('PLANCK CONSTANT')
        return lk(*names)
    if c.isascii() and c.isdigit() and dg:
        return lk('MATHEMATICAL %s DIGIT %s'%(mn,['ZERO','ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE'][int(c)]))
    return c
FAM={'bold':('BOLD',None,1),'italic':('ITALIC',None,0),'bolditalic':('BOLD ITALIC',None,0),'script':('SCRIPT','SCRIPT',0),'boldscript':('BOLD SCRIPT',None,0),'fraktur':('FRAKTUR','BLACK-LETTER',0),'boldfraktur':('BOLD FRAKTUR',None,0),'doublestruck':('DOUBLE-STRUCK','DOUBLE-STRUCK',1),'sans':('SANS-SERIF',None,1),'sansbold':('SANS-SERIF BOLD',None,1),'sansitalic':('SANS-SERIF ITALIC',None,0),'sansbolditalic':('SANS-SERIF BOLD ITALIC',None,0),'mono':('MONOSPACE',None,1)}
# check: for SCRIPT exceptions the plain name is 'SCRIPT CAPITAL B' but non-exceptions must prefer MATHEMATICAL first (done by order)
def sty(t,st):return ''.join(fan(c,FAM[st]) for c in t)
NUM=['ZERO','ONE','TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE']
def bub(t):
    o=''
    for c in t:
        if c.isascii() and c.isalpha():o+=lk('CIRCLED LATIN %s LETTER %s'%('CAPITAL' if c.isupper() else 'SMALL',c.upper()))
        elif c.isascii() and c.isdigit():o+=lk('CIRCLED DIGIT '+NUM[int(c)]) if c!='0' else lk('CIRCLED DIGIT ZERO')
        else:o+=c
    return o
def smc(t):
    o=''
    for c in t:
        if 'a'<=c<='z' and c!='x':o+=lk('LATIN LETTER SMALL CAPITAL '+c.upper())
        else:o+=c
    return o
UDP=dict(zip('abcdefghijklmnopqrstuvwxyz',[0x250,0x71,0x254,0x70,0x1DD,0x25F,0x183,0x265,0x1D09,0x27E,0x29E,0x6C,0x26F,0x75,0x6F,0x64,0x62,0x279,0x73,0x287,0x6E,0x28C,0x28D,0x78,0x28E,0x7A]))
UDP.update(dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ',[0x2200,0x15FA,0x186,0x15E1,0x18E,0x2132,0x2141,0x48,0x49,0x17F,0x22CA,0x2142,0x57,0x4E,0x4F,0x500,0x38C,0x1D1A,0x53,0x22A5,0x2229,0x39B,0x4D,0x58,0x2144,0x5A])))
UDP.update(dict(zip('0123456789',[0x30,0x196,0x1105,0x190,0x3123,0x3DB,0x39,0x3125,0x38,0x36])))
UDP.update({'.':0x2D9,',':0x27,"'":0x2C,'?':0xBF,'!':0xA1,'(':0x29,')':0x28,'[':0x5D,']':0x5B,'{':0x7D,'}':0x7B,'<':0x3E,'>':0x3C,'_':0x203E,';':0x61B,'&':0x214B})
def ud(t):return ''.join(chr(UDP[c]) if c in UDP else c for c in t)[::-1]
MK={'strike':'\u0336','short':'\u0335','underline':'\u0332','dunder':'\u0333','over':'\u0305','slash':'\u0338'}
def plain(t):
    o=''
    for c in t:
        cp=ord(c)
        if cp in (0x305,0x332,0x333,0x335,0x336,0x338):continue
        if 0x1D400<=cp<=0x1D7FF or 0x2460<=cp<=0x24FF or 0x2100<=cp<=0x214F or 0xFF01<=cp<=0xFF5E:o+=unicodedata.normalize('NFKC',c)
        else:
            try:
                n=unicodedata.name(c)
                m=re.fullmatch(r'LATIN LETTER SMALL CAPITAL ([A-Z])',n)
                o+=m.group(1).lower() if m else c
            except ValueError:o+=c
    return o
for _ in range(40):
    t=rs()
    for st in FAM:tx.append(['fancy',t,{'style':st},sty(t,st)])
    tx.append(['bold',t,{},sty(t,'bold')]);tx.append(['italic',t,{},sty(t,'italic')]);tx.append(['cursive',t,{},sty(t,'boldscript')])
    tx.append(['bubble',t,{},bub(t)]);tx.append(['smallcaps',t,{},smc(t)]);tx.append(['upside',t,{},ud(t)])
    for k,m in MK.items():tx.append(['strike',t,{'style':k},''.join(c if c in '\n\r' else c+m for c in t)])
    # plain roundtrips
    for st in FAM:
        f=sty(t,st);tx.append(['plain',f,{},plain(f)])
        if st in('bold','italic','script','fraktur','doublestruck','mono','sansbold'):tx.append(['plain',f,{},t])
    b=bub(t);tx.append(['plain',b,{},t]);tx.append(['plain',smc(t),{},re.sub(r'x','x',t.replace('é','é'))if False else plain(smc(t))])
    tx.append(['plain',''.join(c+'\u0336' for c in t),{},t])
tx.append(['plain','Ｈｅｌｌｏ ℂ ℍ ⓪①②',{},'Hello C H 012']);tx.append(['smallcaps','Hello x',{},'Hᴇʟʟᴏ x'])
# counters
W=['the','Quick',"don't","it’s",'brown','fox','é','日本','x1','42','end','a','supercalifragilistic','Hello','HELLO']
def txt():
    parts=[]
    for _ in range(random.randint(0,20)):
        parts.append(random.choice(W)+random.choice(['',',','.','!','?','...','…',';','-']))
        parts.append(random.choice([' ',' ','  ','\n','\n\n','\n \n','\t']))
    return ''.join(parts)
def wr(t):return re.findall(r"[^\W_]+(?:['’][^\W_]+)*",t)
def sn(t):return [x for x in re.split(r'[.!?…]+(?:\s+|\Z)',t) if x.strip()!='']
def pa(t):return [x for x in re.split(r'\n[ \t\r]*\n',t) if x.strip()!='']
def addc(k,t,e):ca.append([k,{'text':t},e])
for _ in range(120):
    t=txt();w=wr(t);a=list(t)
    addc('words',t,{'words':len(w),'unique':len(set(x.lower() for x in w)),'chars':len(a),'nospace':sum(1 for c in a if not c.isspace())})
    addc('chars',t,{'chars':len(a),'nospace':sum(1 for c in a if not c.isspace()),'letters':sum(1 for c in a if unicodedata.category(c).startswith('L')),'digits':sum(1 for c in a if unicodedata.category(c)=='Nd'),'spaces':sum(1 for c in a if c.isspace()),'punct':sum(1 for c in a if unicodedata.category(c).startswith('P')),'bytes':len(t.encode())})
    s=sn(t);addc('sentences',t,{'sentences':len(s),'words':len(w),'avg':len(w)/len(s) if s else None})
    addc('paragraphs',t,{'paragraphs':len(pa(t)),'words':len(w)})
    if t=='':addc('lines',t,{'lines':0,'blank':0,'nonblank':0,'longest':0})
    else:
        L=t.split('\n');nb=sum(1 for x in L if x.strip()!='');addc('lines',t,{'lines':len(L),'nonblank':nb,'blank':len(L)-nb,'longest':max(len(x.rstrip('\r') if x.endswith('\r') else x) for x in L)})
    n=len(w);rs_=int(n/238*60+0.5);ss=int(n/150*60+0.5);fm=lambda s:'%d sec'%s if s<60 else '%d min %d sec'%(s//60,s%60)
    addc('reading',t,{'words':n,'read':fm(rs_),'readsec':rs_,'speak':fm(ss),'speaksec':ss})
    if w:
        c=Counter(x.lower() for x in w);top=max(c,key=lambda k:c[k]);lw=w[0]
        for x in w:
            if len(x)>len(lw):lw=x
        addc('analyzer',t,{'words':n,'unique':len(c),'diversity':len(c)/n,'avgword':sum(len(x) for x in w)/n,'longest':lw,'top':top,'topcount':c[top],'sentences':len(s),'avgsent':n/len(s) if s else None})
    else:addc('analyzer',t,'ERR')
for k in ('words','chars','sentences','paragraphs','reading'):addc(k,'',{**{'words':{'words':0,'unique':0,'chars':0,'nospace':0},'chars':{'chars':0,'nospace':0,'letters':0,'digits':0,'spaces':0,'punct':0,'bytes':0},'sentences':{'sentences':0,'words':0,'avg':None},'paragraphs':{'paragraphs':0,'words':0},'reading':{'words':0,'read':'0 sec','readsec':0,'speak':'0 sec','speaksec':0}}[k]})
addc('chars','😀 a😀',{'chars':4,'nospace':3,'letters':1,'digits':0,'spaces':1,'punct':0,'bytes':10})
json.dump({'tx':tx,'ca':ca},open('/tmp/pw/text2-cases.json','w'),ensure_ascii=False);print(len(tx),len(ca))
