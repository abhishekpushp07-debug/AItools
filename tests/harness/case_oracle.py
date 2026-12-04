import json,random,unicodedata
random.seed(77)
def cls(c):
    g=unicodedata.category(c)
    if g=='Lu':return 'U'
    if g=='Nd':return 'D'
    if g[0] in 'LM':return 'L'
    return 'S'
def words(line):
    out=[];cur='';prev=''
    for i,c in enumerate(line):
        k=cls(c)
        if k=='S':
            if cur:out.append(cur);cur=''
            prev='S';continue
        if cur:
            n=cls(line[i+1]) if i+1<len(line) else 'S'
            if k=='U' and prev=='L':out.append(cur);cur=''
            elif k=='U' and prev=='U' and n=='L':out.append(cur);cur=''
        cur+=c;prev=k
    if cur:out.append(cur)
    return out
cap=lambda w:w[0].upper()+w[1:].lower()
def ident(line,m):
    w=words(line)
    return {'camel':lambda:''.join(x.lower() if i==0 else cap(x) for i,x in enumerate(w)),
     'pascal':lambda:''.join(cap(x) for x in w),'snake':lambda:'_'.join(x.lower() for x in w),
     'kebab':lambda:'-'.join(x.lower() for x in w),'constant':lambda:'_'.join(x.upper() for x in w),
     'dot':lambda:'.'.join(x.lower() for x in w),'path':lambda:'/'.join(x.lower() for x in w)}[m]()
def title(s):
    s=s.lower();o=[];prev=None
    for c in s:
        if unicodedata.category(c)[0]=='L' and (prev is None or not (unicodedata.category(prev)[0] in 'LN' or prev in "'\u2019")):o.append(c.upper())
        else:o.append(c)
        prev=c
    return ''.join(o)
def sentence(s):
    s=s.lower();o=[];up=True
    for c in s:
        isl=unicodedata.category(c)[0]=='L'
        if up and isl:o.append(c.upper());up=False
        else:
            o.append(c)
            if c in '.!?':up=True
            elif isl or unicodedata.category(c)[0]=='N':up=False
    return ''.join(o)
def conv(t,m):
    if m=='lower':return t.lower()
    if m=='upper':return t.upper()
    if m=='title':return '\n'.join(title(l) for l in t.split('\n'))
    if m=='sentence':return sentence(t)
    return '\n'.join(ident(l,m) for l in t.split('\n'))
MODES=['camel','pascal','snake','kebab','constant','dot','path','lower','upper','title','sentence']
alpha=list('abcxyzABCXYZ0129 ')+list(' _-.,!?\'/\n')+list('éèÀÅüñçßÉÇ')+['ǅ'[0:0]]+['日本','😀','²','…','\t','\u00a0','’','का','٣']
frag=['XMLHttpRequest','HTTPServer2','parseURL','hello_world','HELLO-WORLD','myVar2Go','iPhone','ABc','getHTTPResponseCode','v2.0','Hello World. this is it! ok? yes','don\'t STOP','l’été','Ünïcödé Straße','a','A','']
cases=[]
for m in MODES:
    for f in frag:cases.append([f,m,conv(f,m)])
    for _ in range(120):
        t=''.join(random.choice(alpha) if random.random()<.6 else random.choice(frag) for _ in range(random.randint(0,14)))
        cases.append([t,m,conv(t,m)])
json.dump(cases,open('case-cases.json','w'),ensure_ascii=False);print(len(cases))
