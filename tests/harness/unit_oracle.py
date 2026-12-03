import json,random
from fractions import Fraction as F
# Independent exact definitions (SI/NIST), written separately from the page.
L={'m':F(1),'km':F(1000),'cm':F(1,100),'mm':F(1,1000),'um':F(1,10**6),'nm':F(1,10**9),'in':F(254,10000),'ft':F(3048,10000),'yd':F(9144,10000),'mi':F(1609344,1000),'nmi':F(1852)}
M={'kg':F(1),'g':F(1,1000),'mg':F(1,10**6),'t':F(1000),'lb':F(45359237,10**8),'oz':F(45359237,10**8)/16,'st':F(45359237,10**8)*14,'ct':F(2,10000)}
inch=F(254,10000);ft=12*inch;mi=5280*ft
A={'m2':F(1),'km2':F(10**6),'cm2':F(1,10**4),'ha':F(10**4),'in2':inch**2,'ft2':ft**2,'yd2':(3*ft)**2,'ac':F(43560)*ft**2,'mi2':mi**2}
gal=F(231)*inch**3*1000  # litres
V={'L':F(1),'mL':F(1,1000),'m3':F(1000),'usgal':gal,'usqt':gal/4,'uspt':gal/8,'uscup':gal/16,'usfloz':gal/128,'ukgal':F(454609,100000),'tbsp':gal/256,'tsp':gal/768}
S={'mps':F(1),'kph':F(1000,3600),'mph':mi/3600,'kn':F(1852,3600),'fps':ft}
T={'s':F(1),'ms':F(1,1000),'min':F(60),'h':F(3600),'d':F(86400),'wk':F(604800),'yr':F(365*86400)}
D={'B':F(1),'KB':F(1000),'MB':F(10**6),'GB':F(10**9),'TB':F(10**12),'KiB':F(1024),'MiB':F(1024**2),'GiB':F(1024**3),'TiB':F(1024**4),'bit':F(1,8)}
tabs={'Length':L,'Mass':M,'Area':A,'Volume':V,'Speed':S,'Time':T,'Data':D}
def k(u,x):return {'C':x+F(27315,100),'F':(x-32)*F(5,9)+F(27315,100),'K':x,'R':x*F(5,9)}[u]
def fk(u,x):return {'C':x-F(27315,100),'F':(x-F(27315,100))*F(9,5)+32,'K':x,'R':x*F(9,5)}[u]
random.seed(11);cases=[]
vals=[0,1,-1,0.5,123.456,1e-6,98765.4321,1e9,-273.15,37,100,2.5e-3]
for cat,t in tabs.items():
    for a in t:
        for b in t:
            for _ in range(3):
                x=random.choice(vals+[round(random.uniform(-1000,1000),4)])
                if cat in('Mass','Area','Volume','Speed','Time','Data','Length') and False:pass
                cases.append([cat,a,b,x,float(F(x)*t[a]/t[b])])
for a in 'CFKR':
    for b in 'CFKR':
        for x in vals+[-40,212,32,0.001,-459.67]:
            cases.append(['Temperature',a,b,x,float(fk(b,k(a,F(x))))])
json.dump(cases,open('unit-cases.json','w'));print(len(cases))
