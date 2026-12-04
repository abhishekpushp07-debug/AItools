import json,random,math
from fractions import Fraction as F
from decimal import Decimal as D,getcontext
getcontext().prec=50
random.seed(8)
U={'length':{'mm':'0.001','cm':'0.01','m':'1','km':'1000','in':'0.0254','ft':'0.3048','yd':'0.9144','mi':'1609.344','nmi':'1852'},
'weight':{'mg':'0.000001','g':'0.001','kg':'1','t':'1000','oz':'0.028349523125','lb':'0.45359237','st':'6.35029318'},
'speed':{'ms':'1','kmh':'1000/3600','mph':'0.44704','kn':'1852/3600','fts':'0.3048'},
'area':{'mm2':'0.000001','cm2':'0.0001','m2':'1','km2':'1000000','ha':'10000','in2':'0.00064516','ft2':'0.09290304','yd2':'0.83612736','ac':'4046.8564224','mi2':'2589988.110336'},
'volume':{'ml':'0.001','l':'1','m3':'1000','tsp':'0.00492892159375','tbsp':'0.01478676478125','floz':'0.0295735295625','cup':'0.2365882365','pt':'0.473176473','qt':'0.946352946','gal':'3.785411784'},
'bytes':{'bit':'1/8','B':'1','KB':'1000','MB':'1000000','GB':'1000000000','TB':'1000000000000','KiB':'1024','MiB':str(1024**2),'GiB':str(1024**3),'TiB':str(1024**4)}}
def fr(s):
    return F(s) if '/' in s else F(D(s))
def tempk(u,x):
    return {'C':x+F(27315,100),'F':(x-32)*F(5,9)+F(27315,100),'K':x,'R':x*F(5,9)}[u]
def fromk(u,k):
    return {'C':k-F(27315,100),'F':(k-F(27315,100))*F(9,5)+32,'K':k,'R':k*F(9,5)}[u]
ON='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
TN='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def words(n):
    if n<0:return 'minus '+words(-n)
    if n<20:return ON[n]
    if n<100:return TN[n//10]+('-'+ON[n%10] if n%10 else '')
    if n<1000:return ON[n//100]+' hundred'+(' '+words(n%100) if n%100 else '')
    for sz,nm in [(10**12,'trillion'),(10**9,'billion'),(10**6,'million'),(10**3,'thousand')]:
        if n>=sz:return words(n//sz)+' '+nm+(' '+words(n%sz) if n%sz else '')
cases=[]
def add(k,v,e):cases.append([k,v,e])
def rnum():
    return random.choice([lambda:str(random.randint(-1000,1000)),lambda:'%.3f'%random.uniform(-5000,5000),lambda:str(random.randint(0,10**6)),lambda:'%.6f'%random.uniform(0,1),lambda:'0'])()
for k,t in U.items():
    for _ in range(60):
        a,b=random.choice(list(t)),random.choice(list(t));x=rnum()
        add(k,{'value':x,'from':a,'to':b},{'result':float(F(D(x))*fr(t[a])/fr(t[b]))})
for _ in range(80):
    a,b=random.choice('CFKR'),random.choice('CFKR');x=rnum()
    add('temperature',{'value':x,'from':a,'to':b},{'result':float(fromk(b,tempk(a,F(D(x)))))})
for _ in range(60):
    x,y=rnum(),rnum()
    add('percent',{'x':x,'y':y},{'of':float(F(D(x))*F(D(y))/100),'is':None if D(y)==0 else float(F(D(x))/F(D(y))*100)})
    a,b=rnum(),rnum()
    add('pchange',{'a':a,'b':b},{'change':None if D(a)==0 else float((F(D(b))-F(D(a)))/abs(F(D(a)))*100),'diff':float(F(D(b))-F(D(a)))})
    p,q=random.randint(-10**random.randint(1,25),10**random.randint(1,25)),random.randint(-10**random.randint(1,25),10**random.randint(1,25))
    g=math.gcd(p,q);add('gcdlcm',{'a':str(p),'b':str(q)},{'gcd':str(g),'lcm':str(abs(p*q)//g) if g else '0'})
    n=random.randint(0,300);s=str(math.factorial(n));add('factorial',{'n':str(n)},{'result':s,'digits':len(s)})
    n=random.choice([random.randint(0,200),random.randint(2,10**6),random.randint(10**9,10**12)])
    f=[];m=n;p=2
    while n>1 and p*p<=m:
        while m%p==0:f.append(p);m//=p
        p+=1 if p==2 else 2
    if m>1:f.append(m)
    if n<2:r={'prime':'No','factors':'none'}
    else:r={'prime':'Yes' if len(f)==1 else 'No','factors':' x '.join(map(str,f))}
    add('prime',{'n':str(n)},r)
    L=[round(random.uniform(-100,100),random.randint(0,3)) for _ in range(random.randint(1,12))]
    sep=random.choice([', ',' ','\n',';'])
    s=sum(L);ss=sorted(L);h=len(ss)//2
    add('average',{'list':sep.join(map(repr,L))},{'count':len(L),'sum':s,'mean':s/len(L),'median':ss[h] if len(ss)%2 else (ss[h-1]+ss[h])/2,'min':ss[0],'max':ss[-1]})
    pr,d=rnum(),rnum();sv=F(D(pr))*F(D(d))/100
    add('discount',{'price':pr,'pct':d},{'saved':float(sv),'final':float(F(D(pr))-sv)})
    b_,t_,pp=rnum(),rnum(),random.randint(1,12)
    tp=F(D(b_))*F(D(t_))/100;add('tip',{'bill':b_,'tip':t_,'people':str(pp)},{'tip':float(tp),'total':float(F(D(b_))+tp),'per':float((F(D(b_))+tp)/pp)})
    P=random.randint(1000,10**7);R=round(random.uniform(0,20),2);T=round(random.uniform(0,30),1)
    add('simple',{'p':str(P),'r':str(R),'t':str(T)},{'interest':float(F(P)*F(D(str(R)))*F(D(str(T)))/100),'total':float(F(P)+F(P)*F(D(str(R)))*F(D(str(T)))/100)})
    n_=random.choice([1,2,4,12,365]);tt=random.randint(1,30)
    rr=D(str(R));tot=D(P)*(1+rr/100/n_)**(n_*tt)
    add('compound',{'p':str(P),'r':str(R),'t':str(tt),'n':str(n_)},{'total':float(tot),'interest':float(tot-P)})
    mo=random.randint(1,360);i_=D(str(R))/1200
    emi=D(P)/mo if i_==0 else D(P)*i_*(1+i_)**mo/((1+i_)**mo-1)
    add('loan',{'p':str(P),'r':str(R),'m':str(mo)},{'emi':float(emi),'total':float(emi*mo),'interest':float(emi*mo-P)})
    s0=random.randint(1,10**6);e0=random.randint(1,10**6);y0=round(random.uniform(0.5,30),1)
    add('cagr',{'s':str(s0),'e':str(e0),'y':str(y0)},{'cagr':float(((D(e0)/D(s0))**(1/D(str(y0)))-1)*100)})
    r0=round(random.uniform(0.1,50),2)
    add('rule72',{'r':str(r0)},{'simple':float(72/D(str(r0))),'exact':float(D(2).ln()/(1+D(str(r0))/100).ln())})
    kg=round(random.uniform(30,150),1);cm=round(random.uniform(120,210),1)
    b=D(str(kg))/((D(str(cm))/100)**2);bf=float(b)
    add('bmi',{'kg':str(kg),'cm':str(cm)},{'bmi':bf,'category':'Underweight' if b<D('18.5') else 'Normal' if b<25 else 'Overweight' if b<30 else 'Obese'})
    N=random.randint(1,3999)
    def rom(n):
        o=''
        for v,sy in [(1000,'M'),(900,'CM'),(500,'D'),(400,'CD'),(100,'C'),(90,'XC'),(50,'L'),(40,'XL'),(10,'X'),(9,'IX'),(5,'V'),(4,'IV'),(1,'I')]:
            while n>=v:o+=sy;n-=v
        return o
    add('roman',{'dir':'enc','n':str(N)},{'result':rom(N)});add('roman',{'dir':'dec','n':rom(N).lower()},{'result':N})
    W=random.choice([random.randint(-10**random.randint(0,15)+1,10**random.randint(0,15)-1) for _ in range(5)])
    add('words',{'n':str(W)},{'result':words(W)})
for k,v in [('percent',{'x':'a','y':'1'}),('gcdlcm',{'a':'1.5','b':'2'}),('factorial',{'n':'1001'}),('factorial',{'n':'-1'}),('prime',{'n':'-3'}),('average',{'list':'1, x'}),('average',{'list':''}),('tip',{'bill':'10','tip':'10','people':'0'}),('loan',{'p':'1','r':'1','m':'0'}),('cagr',{'s':'0','e':'1','y':'1'}),('rule72',{'r':'0'}),('bmi',{'kg':'0','cm':'170'}),('roman',{'dir':'enc','n':'4000'}),('roman',{'dir':'dec','n':'IIII'}),('roman',{'dir':'dec','n':'IC'}),('words',{'n':'1e3'}),('length',{'value':'','from':'m','to':'ft'})]:
    add(k,v,'ERR')
json.dump(cases,open('/tmp/pw/calc-cases.json','w'))
print(len(cases))
