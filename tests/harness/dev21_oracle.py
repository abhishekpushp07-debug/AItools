import json,random,re,math
random.seed(21);ca=[]
class Bad(Exception):pass
def pint(s,lo,hi):
    s=s.strip()
    if not re.fullmatch(r'[0-9]+',s):raise Bad()
    n=int(s)
    if not lo<=n<=hi:raise Bad()
    return n
def fib(v):
    n=pint(v['n'],0,5000);a,b=0,1
    for _ in range(n):a,b=b,a+b
    return {'value':str(a),'digits':len(str(a)),'even':'yes' if a%2==0 else 'no'}
def gray(v):
    s=v['bits'].strip()
    if not re.fullmatch(r'[01]{1,64}',s):raise Bad()
    w=len(s);x=int(s,2)
    if v['mode']=='b2g':r=x^(x>>1)
    elif v['mode']=='g2b':
        r=0;bits=s;acc=0;out=''
        for c in bits:
            acc^=int(c);out+=str(acc)
        r=int(out,2)
    else:raise Bad()
    return {'result':format(r,'0%db'%w),'decimal':str(r)}
def bcd(v):
    t=v['text']
    if v['mode']=='d2b':
        s=t.strip()
        if not re.fullmatch(r'[0-9]{1,30}',s):raise Bad()
        return {'result':' '.join(format(int(c),'04b') for c in s)}
    if v['mode']=='b2d':
        s=re.sub(r'\s','',t)
        if not re.fullmatch(r'[01]+',s) or len(s)%4:raise Bad()
        o=''
        for i in range(0,len(s),4):
            d=int(s[i:i+4],2)
            if d>9:raise Bad()
            o+=str(d)
        return {'result':o}
    raise Bad()
def ncr(v):
    n=pint(v['n'],0,1000);r=pint(v['r'],0,1000)
    if r>n:raise Bad()
    return {'npr':str(math.perm(n,r)),'ncr':str(math.comb(n,r)),'digits':len(str(math.comb(n,r)))}
def pal(v):
    t=v['text']
    if v['mode']=='loose':s=[c for c in t.lower() if c.isalnum()]
    elif v['mode']=='strict':s=list(t)
    else:raise Bad()
    if not s:raise Bad()
    return {'palindrome':'yes' if s==s[::-1] else 'no','checked':''.join(s),'length':len(s)}
F={'fib':fib,'gray':gray,'bcd':bcd,'ncr':ncr,'pal':pal}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
for n in [0,1,2,3,10,50,93,94,100,1000,5000,5001,-1]+[random.randint(0,5000) for _ in range(30)]:add('fib',{'n':str(n)})
for x in ['','a','1.5',' 12 ']:add('fib',{'n':x})
for _ in range(120):
    w=random.choice([1,2,8,16,33,63,64,65]);s=''.join(random.choice('01') for _ in range(w))
    add('gray',{'bits':s,'mode':random.choice(['b2g','g2b'])})
for x in ['','2','1 0','10x']:add('gray',{'bits':x,'mode':'b2g'})
for _ in range(80):add('bcd',{'text':''.join(random.choice('0123456789') for _ in range(random.randint(1,31))),'mode':'d2b'})
for _ in range(80):
    n=random.randint(1,8);s=''.join(format(random.choice([0,1,5,9,9,9,2,7,random.randint(0,15)]),'04b') for _ in range(n))
    if random.random()<.4:s=' '.join(s[i:i+4] for i in range(0,len(s),4))
    add('bcd',{'text':s,'mode':'b2d'})
for x in ['','101','12','a']:add('bcd',{'text':x,'mode':'b2d'});add('bcd',{'text':x,'mode':'d2b'})
for _ in range(150):
    n=random.choice([0,1,5,10,52,100,1000,1001,random.randint(0,1000)]);r=random.choice([0,1,n,n+1,random.randint(0,max(n,1)),random.randint(0,1000)])
    add('ncr',{'n':str(n),'r':str(r)})
add('ncr',{'n':'','r':'1'});add('ncr',{'n':'5','r':'x'})
TX=['A man, a plan, a canal: Panama','racecar','Race car','Was it a car or a cat I saw?','hello','','  ','!!!','Madam','éé','été','Ésope reste ici et se repose','日本日','abc cba','Aa','1221','12 21','ab','a','🙂a🙂','Noon, ÉTÉ.']
for t in TX:
    for m in ['loose','strict']:add('pal',{'text':t,'mode':m})
json.dump({'ca':ca},open('/tmp/pw/dev21-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
