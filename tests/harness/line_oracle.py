import json,random,re
random.seed(91)
def sp(t):return re.split(r'\r?\n',t)
def num(l):
    m=re.match(r'\s*[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?',l,re.A)
    return float(m.group(0)) if m else None
def f(kind,t,o):
    L=sp(t)
    if kind=='dedupe':
        s=set();r=[]
        for l in L:
            k=l.lower() if o.get('ic') else l
            if k not in s:s.add(k);r.append(l)
        return '\n'.join(r)
    if kind=='sort':
        m=o.get('mode','az')
        if m=='az':return '\n'.join(sorted(L))
        if m=='za':return '\n'.join(sorted(L,key=_Rev))
        if m=='aic':return '\n'.join(sorted(L,key=str.lower))
        if m=='len':return '\n'.join(sorted(L,key=len))
        if m=='num':
            return '\n'.join(sorted(L,key=lambda l:(num(l) is None,num(l) or 0)))
    if kind=='reverse':return '\n'.join(L[::-1])
    if kind=='empty':return '\n'.join(l for l in L if not re.fullmatch(r'[ \t]*',l))
    if kind=='number':return '\n'.join('%d. %s'%(i+1,l) for i,l in enumerate(L))
    if kind=='trim':return '\n'.join(re.sub(r'^[ \t]+|[ \t]+$','',l) for l in L)
    if kind=='spaces':return '\n'.join(re.sub(r'^ | $','',re.sub(r'[ \t]+',' ',l)) for l in L)
    R={'urls':(r'https?://[^\s<>"\')\]]+',lambda m:re.sub(r'[.,;:!?]+$','',m),re.I),
       'emails':(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}',lambda m:m,0),
       'hashtags':(r'(?<![A-Za-z0-9_#])#[A-Za-z0-9_]+',lambda m:m,0),
       'mentions':(r'(?<![A-Za-z0-9_@.])@[A-Za-z0-9_]{1,30}',lambda m:m,0),
       'numbers':(r'-?\d+(?:\.\d+)?',lambda m:m,0)}[kind]
    r=[R[1](m) for m in re.findall(R[0],t,R[2]|re.A)]
    if o.get('u'):r=list(dict.fromkeys(r))
    return '\n'.join(r)
def rev_stable(L):
    # sort descending, ties keep original order
    idx=sorted(range(len(L)),key=lambda i:(L[i],-i),reverse=True)
    # reverse=True flips tie order of -i key back: want ties ascending index
    return [L[i] for i in sorted(range(len(L)),key=lambda i:(_neg(L[i]),i))]
def _neg(s):return tuple(-ord(c) for c in s)+(1,) if False else _Rev(s)
class _Rev:
    def __init__(s,v):s.v=v
    def __lt__(s,o):return s.v>o.v
    def __eq__(s,o):return s.v==o.v
POOL=['apple','Apple','banana','  pad ','','\t','x','10','2','-3.5','1e2','.5','abc 12','a  b','Zed','zed','  ','é','日本']
URLP=['https://example.com/a','http://t.org/x?y=1','see ','. ','), ','(',' and ','https://a.b/c.','ftp://no.pe','www.nope.com']
EM=['a.b@c.com','X_y+z@sub.dom.org','bad@','@bad.com','user@host','u@h.io,',' ','text ','.']
HT=['#tag','#Tag_1','##dbl','a#nope','#','@me','x@y.com','@u_1',' ','.','@@dd','#9']
NUM=['12','-3','4.50','.5','1,000','x7','3.','a-1',' ','\n','00']
def rnd(p,n):return ''.join(random.choice(p) for _ in range(n))
cases=[]
kinds={'dedupe':[{},{'ic':True}],'sort':[{'mode':m} for m in ['az','za','aic','len','num']],'reverse':[{}],'empty':[{}],'number':[{}],'trim':[{}],'spaces':[{}],
 'urls':[{},{'u':True}],'emails':[{},{'u':True}],'hashtags':[{},{'u':True}],'mentions':[{},{'u':True}],'numbers':[{},{'u':True}]}
pools={'urls':URLP,'emails':EM,'hashtags':HT,'mentions':HT,'numbers':NUM}
for k,os_ in kinds.items():
    for i in range(60):
        if k in pools:t=rnd(pools[k]+['\n',' '],random.randint(0,18))
        else:t='\n'.join(random.choice(POOL) for _ in range(random.randint(0,9)))
        if i%7==0:t=t.replace('\n','\r\n')
        for o in os_:cases.append([k,t,o,f(k,t,o)])
json.dump(cases,open('/tmp/pw/line-cases.json','w'))
print(len(cases))
