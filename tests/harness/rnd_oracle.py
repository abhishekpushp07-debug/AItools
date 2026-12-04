import json,random,re,math
random.seed(88);ca=[]
M=0xffffffff
def fnv(s):
    h=2166136261
    for b in s.encode('utf-8'):h=((h^b)*16777619)&M
    return h
class R:
    def __init__(s,seed):s.a=fnv(seed.strip())
    def __call__(s):
        s.a=(s.a+0x6D2B79F5)&M;a=s.a
        t=((a^(a>>15))*(1|a))&M
        t=(((t+(((t^(t>>7))*(61|t))&M))&M)^t)
        return ((t^(t>>14))&M)/4294967296
class Bad(Exception):pass
def iv(x,lo,hi):
    s=x.strip()
    if not re.fullmatch(r'-?[0-9]{1,10}',s):raise Bad()
    v=int(s)
    if v<lo or v>hi:raise Bad()
    return v
CS={'alnum':'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789','letters':'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz','digits':'0123456789','hex':'0123456789abcdef','symbols':'!@#$%^&*()-_=+[]{};:,.<>?'}
def num(v):
    lo=iv(v['min'],-10**9,10**9);hi=iv(v['max'],-10**9,10**9);n=iv(v['count'],1,1000);d=iv(v['dec'],0,6)
    if hi<lo:raise Bad()
    sc=10**d;L=lo*sc;span=hi*sc-L+1;r=R(v['seed']);out=[];seen=set()
    if v['unique']=='yes' and n>span:raise Bad()
    while len(out)<n:
        k=L+math.floor(r()*span)
        if v['unique']=='yes':
            if k in seen:continue
            seen.add(k)
        a=abs(k);t=str(a//sc)
        if d:t+='.'+str(a%sc).zfill(d)
        out.append(('-' if k<0 else '')+t)
    return {'result':'\n'.join(out),'count':len(out)}
def st(v):
    ln=iv(v['len'],1,256);n=iv(v['count'],1,100);cs=CS.get(v['set'])
    if not cs:raise Bad()
    r=R(v['seed']);out=[]
    for i in range(n):out.append(''.join(cs[math.floor(r()*len(cs))] for _ in range(ln)))
    return {'result':'\n'.join(out),'count':n}
def pick(v):
    it=[x.strip() for x in v['items'].split('\n') if x.strip()!='']
    if not it or len(it)>1000:raise Bad()
    n=iv(v['count'],1,1000);r=R(v['seed']);out=[]
    if v['unique']=='yes':
        if n>len(it):raise Bad()
        for i in range(n):
            j=i+math.floor(r()*(len(it)-i));it[i],it[j]=it[j],it[i];out.append(it[i])
    else:
        for i in range(n):out.append(it[math.floor(r()*len(it))])
    return {'result':'\n'.join(out),'count':n}
def dice(v):
    m=re.fullmatch(r'([0-9]{1,3})d([0-9]{1,4})([+-][0-9]{1,6})?',v['expr'].strip().lower())
    if not m:raise Bad()
    n=int(m[1]);s=int(m[2]);k=int(m[3]) if m[3] else 0
    if n<1 or n>100 or s<2 or s>1000:raise Bad()
    r=R(v['seed']);rolls=[math.floor(r()*s)+1 for _ in range(n)]
    return {'rolls':', '.join(map(str,rolls)),'sum':sum(rolls)+k,'expr':'%dd%d%s'%(n,s,('+%d'%k if k>0 else str(k) if k<0 else ''))}
def color(v):
    n=iv(v['count'],1,100);r=R(v['seed']);out=[]
    for _ in range(n):
        x=math.floor(r()*16777216)
        out.append('rgb(%d, %d, %d)'%(x>>16,(x>>8)&255,x&255) if v['fmt']=='rgb' else '#%06x'%x)
    return {'result':'\n'.join(out),'count':n}
F={'num':num,'str':st,'pick':pick,'dice':dice,'color':color}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
seeds=['a','42','seed one','\u00e9\u00e8','0','x'*50,' pad ','\U0001F600']
for _ in range(50):
    sd=random.choice(seeds)+random.choice(['','1','2'])
    add('num',{'min':random.choice(['1','0','-5','-1000000000','5']),'max':random.choice(['100','10','5','6','1000000000','-2']),'count':random.choice(['1','5','50','1000','0']),'dec':random.choice(['0','0','2','6','1']),'unique':random.choice(['no','yes']),'seed':sd})
    add('str',{'len':random.choice(['1','16','256','0','257']),'count':random.choice(['1','5','100']),'set':random.choice(list(CS)+['zz']),'seed':sd})
    add('pick',{'items':random.choice(['Ann\nBob\nCy\nDee','a\n\n b \n','one','']) ,'count':random.choice(['1','2','4','5','10']),'unique':random.choice(['yes','no']),'seed':sd})
    add('dice',{'expr':random.choice(['2d6+3','1d20','3D8-2','100d1000','101d6','1d1','0d6','2d6+','d6','10d10+999999','4d6-1000000']),'seed':sd})
    add('color',{'count':random.choice(['1','5','100','101']),'fmt':random.choice(['hex','rgb']),'seed':sd})
for k,v in [('num',{'min':'1','max':'3','count':'3','dec':'0','unique':'yes','seed':'s'}),('num',{'min':'1','max':'3','count':'4','dec':'0','unique':'yes','seed':'s'}),('num',{'min':'-1','max':'1','count':'20','dec':'3','unique':'no','seed':'z'}),('num',{'min':'a','max':'3','count':'3','dec':'0','unique':'no','seed':''})]:add(k,v)
json.dump({'tx':[],'ca':ca},open('/tmp/pw/rnd-cases.json','w'),ensure_ascii=False);print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
