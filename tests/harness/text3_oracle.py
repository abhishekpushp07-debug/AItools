import json,random,re
from collections import OrderedDict
random.seed(33);tx=[]
def add(k,t,o,e):tx.append([k,t,o,e])
FR=['<p>','</p>','<b>','</b>','<br/>','<a href="x.html">','</a>','<script>var a=1;</script>','<style>p{x:y}</style>','<!-- c -->','&amp;','&lt;','&gt;','&quot;','&#39;','&nbsp;','&#65;','&#128512;','&bogus;','hello','World','  ','\n','x < y','a>b','<3 you','<div class="a">','</div >']
def strip(t,c):
    t=re.sub(r'<(script|style)\b[^>]*>[\s\S]*?</\1\s*>','',t,flags=re.I)
    t=re.sub(r'<!--[\s\S]*?-->','',t)
    t=re.sub(r'</?[a-zA-Z][^>]*>','',t)
    E={'nbsp':' ','lt':'<','gt':'>','quot':'"','amp':'&','#39':"'"}
    def f(m):
        e=m.group(1)
        if e in E:return E[e]
        n=int(e[1:]);return chr(n) if 1<=n<=0x10FFFF else m.group(0)
    t=re.sub(r'&(nbsp|lt|gt|quot|amp|#39|#\d{1,7});',f,t)
    if c:t=re.sub(r'\s+',' ',t).strip()
    return t
for _ in range(80):
    t=''.join(random.choice(FR) for _ in range(random.randint(0,12)))
    for c in (False,True):add('strip',t,{'collapse':c},strip(t,c))
OPEN=set(' \t\n\r\f\v([{<\u2014\u2013-"\'\u201c\u2018')
AQ=['"',"'",'a','b','é','1',' ','(','-','.',',','\n','\u2014','x']
def smart(t):
    r='';
    for i,c in enumerate(t):
        p=t[i-1] if i else ''
        op=i==0 or p in OPEN
        if c=='"':r+='\u201c' if op else '\u201d'
        elif c=="'":r+='\u2019' if p.isalnum() else ('\u2018' if op else '\u2019')
        else:r+=c
    return r
for _ in range(100):
    t=''.join(random.choice(AQ) for _ in range(random.randint(0,20)))
    add('smart',t,{'mode':'smart'},smart(t))
    add('smart',t,{'mode':'straight'},re.sub('[\u2018\u2019\u201a]',"'",re.sub('[\u201c\u201d\u201e]','"',t)))
    s=smart(t);add('smart',s,{'mode':'straight'},t)
W=['the','Cat','cat','and','dog','DOG',"don't",'é','日本','x1','a','to','be','or','not']
def words(t):return re.findall(r"[^\W_]+(?:['’][^\W_]+)*",t)
def rank(m):
    r=[(k,c,i) for i,(k,c) in enumerate(m.items()) if c>1];r.sort(key=lambda x:(-x[1],x[2]));return r
def dup(t):
    m=OrderedDict()
    for w in words(t):m[w.lower()]=m.get(w.lower(),0)+1
    r=rank(m);return '\n'.join('%s: %d'%(k,c) for k,c,_ in r) if r else 'No duplicate words found.'
def phr(t,n):
    w=[x.lower() for x in words(t)];m=OrderedDict()
    for i in range(len(w)-n+1):
        k=' '.join(w[i:i+n]);m[k]=m.get(k,0)+1
    r=rank(m);return '\n'.join('%s: %d'%(k,c) for k,c,_ in r) if r else 'No repeated phrases found.'
for _ in range(80):
    t=''.join(random.choice(W)+random.choice([' ',' ',', ','. ','\n']) for _ in range(random.randint(0,30)))
    add('dupes',t,{},dup(t))
    for n in (2,3,4):add('phrases',t,{'n':str(n)},phr(t,n))
def phones(t,u):
    r=[m for m in re.findall(r'\+?\d[\d ().-]{6,}\d',t) if 8<=sum(ch.isdigit() for ch in m)<=15]
    if u:r=list(OrderedDict.fromkeys(r))
    return '\n'.join(r) if r else 'No phone numbers found.'
PF=['+1 (555) 123-4567','555-987-6543','12345','1234567','+44 20 7946 0958','12 34 56 78 90 12 34 56','9876543210','call','at','or','\n',' ','x','2026-12-04','1.5','(555)']
for _ in range(100):
    t=''.join(random.choice(PF)+random.choice([' ','\n',', ','']) for _ in range(random.randint(0,8)))
    for u in (False,True):add('phones',t,{'unique':u},phones(t,u))
def clean(t,c,tr,b):
    L=t.split('\n')
    if c:L=[re.sub(r'[ \t]+',' ',x) for x in L]
    if tr:L=[re.sub(r'^[ \t]+|[ \t]+$','',x) for x in L]
    if b:L=[x for x in L if not re.fullmatch(r'[ \t]*',x)]
    return '\n'.join(L)
CF=['a','bb','  ','\t',' ','\n','\n\n','c d']
for _ in range(80):
    t=''.join(random.choice(CF) for _ in range(random.randint(0,15)))
    for c in (0,1):
        for tr in (0,1):
            for b in (0,1):add('clean',t,{'collapse':bool(c),'trim':bool(tr),'blank':bool(b)},clean(t,c,tr,b))
RF=['The','the','cat','Cat','a.b','a+b','(x)','$1','1','22','o','ooo',' ','.','\n','[z]']
def fr(t,f,r,mc,rg):
    if f=='':return t
    src=f if rg else re.escape(f)
    try:p=re.compile(src,0 if mc else re.I)
    except re.error:return None
    return p.sub(lambda m:r,t)
for _ in range(100):
    t=''.join(random.choice(RF) for _ in range(random.randint(0,15)))
    for f,rg in [('the',0),('A.B',0),('a+b',0),('(x)',0),('$1',0),('o+',1),(r'\d+',1),('[aeiou]',1),('^T',1),('(',1),('[z]',0),('',0),('cat',0)]:
        for mc in (False,True):
            for rep in ('X','','$&','[y]'):
                if random.random()<.12:add('fr',t,{'find':f,'replace':rep,'matchcase':mc,'regex':bool(rg)},fr(t,f,rep,mc,rg))
EMF=['me@example.com','a.b+c@mail.co.uk','x@y','@z.com','call','555-123-4567','+1 (555) 123-4567','12345','98765432','id 42','.',' ','\n','user_1@a-b.org.']
def red(t,e,p,n):
    if e:t=re.sub(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+','[REDACTED]',t)
    if p:t=re.sub(r'\+?\d[\d ().-]{6,}\d',lambda m:'[REDACTED]' if 8<=sum(c.isdigit() for c in m.group(0))<=15 else m.group(0),t)
    if n:t=re.sub(r'\d+','[REDACTED]',t)
    return t
for _ in range(60):
    t=''.join(random.choice(EMF)+random.choice([' ','\n',', ']) for _ in range(random.randint(0,8)))
    for e in (0,1):
        for p in (0,1):
            for n in (0,1):add('redact',t,{'emails':bool(e),'phones':bool(p),'numbers':bool(n)},red(t,e,p,n))
add('smart','"Hello," she said.',{'mode':'smart'},'\u201cHello,\u201d she said.')
add('smart',"It's 'ok'",{'mode':'smart'},'It\u2019s \u2018ok\u2019')
json.dump({'tx':tx,'ca':[]},open('/tmp/pw/text3-cases.json','w'),ensure_ascii=False);print(len(tx))
