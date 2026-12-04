import json,random,math
from math import gcd,floor
from fractions import Fraction as F
random.seed(123);ca=[]
def add(k,v,e):ca.append([k,{a:str(b) for a,b in v.items()},e])
def E(k,v):add(k,v,'ERR')
def pos(lo,hi,d=2):return round(random.uniform(lo,hi),d)
I=lambda a,b:random.randint(a,b)
def hmsf(t):
    n=t<0;a=abs(t);h=a//3600;m=a%3600//60;s=a%60;return ('-' if n else '')+'%d:%02d:%02d'%(h,m,s)
def rnd(x):return floor(x+0.5)
for _ in range(60):
    a,b=I(1,5000),I(1,5000);g=gcd(a,b);add('ratio',{'a':a,'b':b},{'ratio':'%d:%d'%(a//g,b//g),'dec':a/b})
    a,b,c=pos(-50,50),pos(-50,50),pos(-50,50)
    if a!=0:add('proportion',{'a':a,'b':b,'c':c,'mode':'direct'},{'x':b*c/a})
    if c!=0:add('proportion',{'a':a,'b':b,'c':c,'mode':'inverse'},{'x':a*b/c})
    x=[I(0,30),I(0,90),I(0,90),I(0,30),I(0,90),I(0,90)];t1=3600*x[0]+60*x[1]+x[2];t2=3600*x[3]+60*x[4]+x[5]
    for op in('add','sub'):
        t=t1+t2 if op=='add' else t1-t2;add('time',dict(zip(['h1','m1','s1','h2','m2','s2'],x),op=op),{'total':t,'hms':hmsf(t),'hours':t/3600})
    s,e=I(0,1439),I(0,1439);m=(e-s)%1440
    add('duration',{'start':'%02d:%02d'%(s//60,s%60),'end':'%d:%02d'%(e//60,e%60)},{'minutes':m,'hm':'%dh %dm'%(m//60,m%60),'hours':m/60})
    w,h=I(1,8000),I(1,8000);sc=random.choice([50,100,150,33.3,12.5,200,0.5]);g=gcd(w,h)
    add('resolution',{'w':w,'h':h,'scale':sc},{'w2':rnd(w*sc/100),'h2':rnd(h*sc/100),'mp':w*h/1e6,'ratio':'%d:%d'%(w//g,h//g)})
    P,r,y=pos(1,50000),random.choice([0,6,12,7.5,pos(0,30)]),random.choice([1,5,10,0.5,2.25,30]);m=rnd(y*12);i=r/1200
    fv=P*m if i==0 else P*((1+i)**m-1)/i*(1+i);add('sip',{'p':P,'rate':r,'years':y},{'invested':P*m,'fv':fv,'gain':fv-P*m})
    a,r,y=pos(-1000,100000),random.choice([0,6,-5,3.5,pos(-50,50)]),random.choice([0,1,10,2.5,30]);f=(1+r/100)**y
    add('inflation',{'amount':a,'rate':r,'years':y},{'future':a*f,'power':a/f})
    g,c,d,r=pos(1,500000),pos(0,100000),pos(0,20000),random.choice([0,6,12])
    b=c;mo=0;i=r/1200
    while b<g and mo<1200:b=b*(1+i)+d;mo+=1
    add('savings',{'goal':g,'current':c,'dep':d,'rate':r},'ERR' if b<g else {'months':mo,'final':b})
    p1,q1,p2,q2=pos(1,500),pos(1,2000),pos(1,500),pos(1,2000);u1,u2=p1/q1,p2/q2;l,rr=p1*q2,p2*q1
    add('unitprice',{'p1':p1,'q1':q1,'p2':p2,'q2':q2},{'u1':u1,'u2':u2,'cheaper':'A' if l<rr else 'B' if rr<l else 'same','saving':abs(u1-u2)/max(u1,u2)*100})
    n=I(1,6);xs=[pos(0,100) for _ in range(n)];ws=[pos(0,10) for _ in range(n)];sw=0;sp=0
    for a,b in zip(xs,ws):sw+=b;sp+=a*b
    add('weighted',{'values':random.choice([', ','\n',' ']).join(map(str,xs)),'weights':', '.join(map(str,ws))},'ERR' if not sw>0 else {'avg':sp/sw,'wsum':sw})
    b,e=random.choice([2,10,-3,0.5,pos(-20,20)]),random.choice([0,1,2,-1,10,0.5,3.5,pos(-5,5)])
    try:
        r=math.pow(b,e);ok=math.isfinite(r)
    except Exception:ok=False
    add('exponent',{'base':b,'exp':e},{'result':r} if ok else 'ERR')
    x,bs=pos(0.001,10000,3),random.choice([2,10,math.e if False else 3,0.5,pos(1.1,20)])
    add('logarithm',{'x':x,'base':bs},{'log':math.log(x)/math.log(bs),'ln':math.log(x),'log10':math.log10(x),'log2':math.log2(x)})
    a,n=I(-10**9,10**9),random.choice([I(1,10**5),I(-10**5,-1),7,-7,3])
    add('modulo',{'a':a,'n':n},{'trunc':int(math.fmod(a,n)),'mod':a%n,'quot':a//n})
    a,b,c=I(-9,9) or 1,I(-20,20),I(-20,20);d=b*b-4*a*c
    if d>0:s=math.sqrt(d);add('quadratic',{'a':a,'b':b,'c':c},{'disc':d,'type':'two real','x1':(-b-s)/(2*a),'x2':(-b+s)/(2*a),'re':None,'im':None})
    elif d==0:add('quadratic',{'a':a,'b':b,'c':c},{'disc':d,'type':'one real','x1':-b/(2*a),'x2':-b/(2*a),'re':None,'im':None})
    else:add('quadratic',{'a':a,'b':b,'c':c},{'disc':d,'type':'complex','x1':None,'x2':None,'re':-b/(2*a),'im':math.sqrt(-d)/(2*abs(a))})
    n1,d1,n2,d2=I(-60,60),I(-30,30) or 1,I(-60,60),I(-30,30) or 1
    for op in('add','sub','mul','div'):
        A,B=F(n1,d1),F(n2,d2)
        if op=='div' and n2==0:add('fraction',{'n1':n1,'d1':d1,'n2':n2,'d2':d2,'op':op},'ERR');continue
        R={'add':A+B,'sub':A-B,'mul':A*B,'div':(A/B if n2 else 0)}[op]
        fr=str(R.numerator) if R.denominator==1 else '%d/%d'%(R.numerator,R.denominator)
        mx=fr
        if R.denominator!=1 and abs(R.numerator)>=R.denominator:
            w=abs(R.numerator)//R.denominator;rm=abs(R.numerator)%R.denominator;mx=('-' if R.numerator<0 else '')+str(w)+(' %d/%d'%(rm,R.denominator) if rm else '')
        add('fraction',{'n1':n1,'d1':d1,'n2':n2,'d2':d2,'op':op},{'frac':fr,'mixed':mx,'dec':R.numerator/R.denominator})
    t,p,n=pos(0,10000),random.choice([0,5,10,12.5,18]),I(1,12);tip=t*p/100;add('splitbill',{'total':t,'tip':p,'people':n},{'tip':tip,'grand':t+tip,'per':(t+tip)/n})
    P,r,y=pos(1000,5000000),random.choice([0,6,8.5,12,pos(0,25)]),random.choice([1,5,20,30,2.5]);n=rnd(y*12);i=r/1200
    e=P/n if i==0 else P*i*(1+i)**n/((1+i)**n-1);add('mortgage',{'p':P,'rate':r,'years':y},{'emi':e,'total':e*n,'interest':e*n-P})
    d,h,m,s=pos(0.1,50),I(0,5),I(0,59),I(0,59);t=3600*h+60*m+s
    if t>0:pc=t/d;pr=rnd(pc);add('pace',{'dist':d,'h':h,'m':m,'s':s},{'pace':'%d:%02d'%(pr//60,pr%60),'secs':pc,'speed':d/(t/3600)})
    sx=random.choice('mf');age,wt,ht=I(1,90),pos(20,150),pos(100,220);ac=random.choice(['1.2','1.375','1.55','1.725','1.9']);bmr=10*wt+6.25*ht-5*age+(5 if sx=='m' else -161)
    add('calorie',{'sex':sx,'age':age,'weight':wt,'height':ht,'act':ac},{'bmr':bmr,'tdee':bmr*float(ac)})
    d,e,p=random.choice([0,pos(1,2000)]),pos(1,40),pos(0,200);l=d/e;c=l*p;add('fuel',{'dist':d,'eff':e,'price':p},{'liters':l,'cost':c,'perkm':c/d if d>0 else None})
    w,h,d,r=pos(0,5000),pos(0,24),I(0,31),pos(0,20);k=w*h/1000*d;add('electricity',{'watts':w,'hours':h,'days':d,'rate':r},{'kwh':k,'cost':k*r})
    a,h,wk,d=pos(0,5000000),pos(1,60),random.choice([52,48,50.5]),random.choice([5,6,4.5]);w=a/wk;add('salary',{'annual':a,'hpw':h,'wpy':wk,'dpw':d},{'monthly':a/12,'weekly':w,'daily':w/d,'hourly':w/h})
    i,r=pos(1,1000000),pos(0,2000000);y=random.choice(['',I(1,10),2.5])
    add('roi',{'inv':i,'ret':r,'years':y},{'gain':r-i,'roi':(r-i)/i*100,'annual':None if y=='' else ((r/i)**(1/float(y))-1)*100})
    i,e,h,w=pos(0,3000000),pos(0,500000),pos(1,60),random.choice([46,52,40.5])
    add('freelance',{'income':i,'exp':e,'hpw':h,'weeks':w},{'hourly':(i+e)/(h*w),'hours':h*w,'daily8':(i+e)/(h*w)*8})
for k,v in [('ratio',{'a':'0','b':'5'}),('ratio',{'a':'1.5','b':'5'}),('proportion',{'a':'0','b':'1','c':'1','mode':'direct'}),('proportion',{'a':'1','b':'1','c':'0','mode':'inverse'}),('time',{'h1':'-1','m1':'0','s1':'0','op':'add','h2':'0','m2':'0','s2':'0'}),('time',{'h1':'1.5','m1':'0','s1':'0','op':'add','h2':'0','m2':'0','s2':'0'}),('duration',{'start':'25:00','end':'01:00'}),('duration',{'start':'9','end':'10:00'}),('resolution',{'w':'0','h':'5','scale':'100'}),('sip',{'p':'0','rate':'5','years':'5'}),('sip',{'p':'100','rate':'5','years':'0.01'}),('inflation',{'amount':'1','rate':'-100','years':'1'}),('savings',{'goal':'1000000','current':'0','dep':'0','rate':'0'}),('unitprice',{'p1':'0','q1':'1','p2':'1','q2':'1'}),('weighted',{'values':'1,2','weights':'1'}),('weighted',{'values':'1,2','weights':'0,0'}),('exponent',{'base':'-8','exp':'0.5'}),('logarithm',{'x':'0','base':'10'}),('logarithm',{'x':'5','base':'1'}),('modulo',{'a':'5','n':'0'}),('modulo',{'a':'5.5','n':'2'}),('quadratic',{'a':'0','b':'1','c':'1'}),('fraction',{'n1':'1','d1':'0','op':'add','n2':'1','d2':'2'}),('splitbill',{'total':'10','tip':'5','people':'0'}),('mortgage',{'p':'0','rate':'5','years':'5'}),('pace',{'dist':'5','h':'0','m':'0','s':'0'}),('calorie',{'sex':'m','age':'0','weight':'70','height':'170','act':'1.2'}),('fuel',{'dist':'10','eff':'0','price':'1'}),('electricity',{'watts':'100','hours':'25','days':'1','rate':'1'}),('salary',{'annual':'100','hpw':'40','wpy':'60','dpw':'5'}),('roi',{'inv':'0','ret':'5','years':''}),('freelance',{'income':'1','exp':'1','hpw':'0','weeks':'10'})]:
    ca.append([k,v,'ERR'])
add('quadratic',{'a':1,'b':2,'c':1},{'disc':0,'type':'one real','x1':-1,'x2':-1,'re':None,'im':None})
add('fraction',{'n1':6,'d1':4,'n2':0,'d2':1,'op':'add'},{'frac':'3/2','mixed':'1 1/2','dec':1.5})
add('fraction',{'n1':-7,'d1':2,'n2':0,'d2':1,'op':'add'},{'frac':'-7/2','mixed':'-3 1/2','dec':-3.5})
add('time',{'h1':0,'m1':0,'s1':30,'op':'sub','h2':0,'m2':1,'s2':0},{'total':-30,'hms':'-0:00:30','hours':-30/3600})
json.dump({'tx':[],'ca':ca},open('/tmp/pw/util2-cases.json','w'));print(len(ca))
