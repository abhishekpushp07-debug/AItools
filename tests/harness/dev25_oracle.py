import json,random,re,math,statistics
random.seed(25);ca=[]
class Bad(Exception):pass
def jn(x):
    if isinstance(x,float) and x==int(x):return int(x)
    return x
def ent(v):
    t=v['text']
    if not t:raise Bad()
    p=0
    if re.search('[a-z]',t):p+=26
    if re.search('[A-Z]',t):p+=26
    if re.search('[0-9]',t):p+=10
    if any(not re.fullmatch('[A-Za-z0-9]',c) for c in t):p+=33
    bits=round(len(t)*math.log2(p),2)
    lab='very weak' if bits<28 else 'weak' if bits<36 else 'fair' if bits<60 else 'strong' if bits<128 else 'very strong'
    return {'length':len(t),'pool':p,'bits':bits,'rating':lab}
UB={'KB':10**3,'MB':10**6,'GB':10**9,'TB':10**12};US={'Kbps':10**3,'Mbps':10**6,'Gbps':10**9}
def dl(v):
    a=v['size'].strip();b=v['speed'].strip()
    if not re.fullmatch(r'[0-9]{1,12}',a) or not re.fullmatch(r'[0-9]{1,12}',b):raise Bad()
    if v['su'] not in UB or v['pu'] not in US or int(b)==0:raise Bad()
    s=(int(a)*UB[v['su']]*8)//(int(b)*US[v['pu']])
    if s>9007199254740991:raise Bad()
    d,r=divmod(s,86400);h,r=divmod(r,3600);m,sec=divmod(r,60)
    parts=[]
    if d:parts.append('%dd'%d)
    if d or h:parts.append('%dh'%h)
    if d or h or m:parts.append('%dm'%m)
    parts.append('%ds'%sec)
    return {'seconds':s,'text':' '.join(parts)}
def nums(t):
    k=[x for x in re.split(r'[\s,;]+',t) if x!='']
    if not k or len(k)>10000:raise Bad()
    out=[]
    for x in k:
        if not re.fullmatch(r'-?[0-9]+(\.[0-9]+)?',x):raise Bad()
        out.append(float(x))
    return out
def med(v):
    a=sorted(nums(v['list']));n=len(a)
    m=statistics.median(a)
    from collections import Counter
    c=Counter(a);mx=max(c.values())
    mode='none' if mx==1 else ', '.join(str(jn(k)) for k in sorted(k for k,q in c.items() if q==mx))
    return {'count':n,'median':jn(m),'mode':mode,'min':jn(a[0]),'max':jn(a[-1]),'range':jn(a[-1]-a[0])}
def sd(v):
    a=nums(v['list']);n=len(a)
    if v['kind'] not in('sample','population'):raise Bad()
    if v['kind']=='sample':
        if n<2:raise Bad()
        va=statistics.variance(a)
    else:va=statistics.pvariance(a)
    return {'count':n,'mean':statistics.fmean(a),'variance':va,'stdev':math.sqrt(va)}
F={'ent':ent,'dl':dl,'med':med,'sd':sd}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
CH='abcXYZ019 !@#é日😀-_'
for _ in range(150):
    add('ent',{'text':''.join(random.choice(random.choice([CH,'abc','ABC','123','!!!',CH])) for _ in range(random.randint(0,40)))})
for t in ['password','Passw0rd!','correct horse battery staple','a','é','x'*64,'aA1!'*8]:add('ent',{'text':t})
for _ in range(200):
    add('dl',{'size':random.choice(['1','4','700','1000000','999999999999','0','1000000000000','x','','1.5']),'su':random.choice(['KB','MB','GB','TB','PB']),'speed':random.choice(['1','8','100','56','1000','0','999999999999','y']),'pu':random.choice(['Kbps','Mbps','Gbps','Tbps'])})
def rl():
    n=random.randint(0,12);sep=random.choice([', ',' ','\n',';',',']);return sep.join(random.choice(['1','2','3','7','-4','2.5','10','0','100','3.5','-0.5','12345']) for _ in range(n))
for _ in range(150):
    l=rl();add('med',{'list':l});add('sd',{'list':l,'kind':random.choice(['population','sample'])})
for l in ['a,b','1,,2','1 2 x','1e3','2, 4, 4, 4, 5, 5, 7, 9','5','5 5','1,2,3,4','7']:
    add('med',{'list':l});add('sd',{'list':l,'kind':'sample'});add('sd',{'list':l,'kind':'population'})
add('sd',{'list':'1 2','kind':'bogus'})
json.dump({'ca':ca},open('/tmp/pw/dev25-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
