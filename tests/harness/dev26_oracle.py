import json,random,re,math
random.seed(26);ca=[]
class Bad(Exception):pass
def pn(t):
    s=t.strip()
    if not re.fullmatch(r'[0-9]+(\.[0-9]+)?',s):raise Bad()
    x=float(s)
    if not x>0:raise Bad()
    return x
def ppi(v):
    w=pn(v['w']);h=pn(v['h']);d=pn(v['d'])
    if w>100000 or h>100000:raise Bad()
    p=math.hypot(w,h)/d;return {'ppi':p,'dot':25.4/p}
C=['black','brown','red','orange','yellow','green','blue','violet','grey','white']
TOL={'brown':1,'red':2,'green':.5,'blue':.25,'violet':.1,'grey':.05,'gold':5,'silver':10}
def res(v):
    if v['a'] not in C or v['b'] not in C or v['t'] not in TOL or v['m'] not in C+['gold','silver']:raise Bad()
    base=C.index(v['a'])*10+C.index(v['b'])
    e={'gold':-1,'silver':-2}.get(v['m'],None)
    mult=10**C.index(v['m']) if e is None else 10.0**e
    o=base*mult;t=TOL[v['t']]
    return {'ohms':o,'tolerance':t,'low':o*(1-t/100),'high':o*(1+t/100)}
def br(v):
    a=v['mb'].strip();b=v['sec'].strip()
    if not re.fullmatch(r'[0-9]{1,12}',a) or not re.fullmatch(r'[0-9]{1,9}',b) or int(b)==0:raise Bad()
    return {'kbps':int(a)*8000//int(b)}
K=235.214583333333333
import fractions
Kx=float(fractions.Fraction('100')*fractions.Fraction('3.785411784')/fractions.Fraction('1.609344'))
def mpg(v):
    x=pn(v['x'])
    if v['mode'] not in('m2l','l2m'):raise Bad()
    return {'result':Kx/x}
F={'ppi':ppi,'res':res,'br':br,'mpg':mpg}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
for _ in range(150):
    add('ppi',{'w':random.choice(['1920','2560','800','100000','100001','0','x','1.5','3840']),'h':random.choice(['1080','1440','600','4','0','']),'d':random.choice(['27','5.5','13.3','0','0.5','24'])})
    add('res',{'a':random.choice(C+['pink']),'b':random.choice(C),'m':random.choice(C+['gold','silver','x']),'t':random.choice(list(TOL)+['black'])})
    add('br',{'mb':random.choice(['700','1','0','4700','999999999999','x','']),'sec':random.choice(['5400','1','0','3600','999999999','1000000000','abc'])})
    add('mpg',{'x':random.choice(['30','25.5','1','0','0.1','100','-5','x','47.3']),'mode':random.choice(['m2l','l2m','z'])})
json.dump({'ca':ca},open('/tmp/pw/dev26-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
