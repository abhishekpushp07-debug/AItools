import json,random,math
from datetime import datetime,timedelta,timezone
from zoneinfo import ZoneInfo
random.seed(11);ca=[]
ZONES=['UTC','America/New_York','America/Chicago','America/Los_Angeles','America/Sao_Paulo','Europe/London','Europe/Paris','Europe/Moscow','Africa/Cairo','Asia/Dubai','Asia/Kolkata','Asia/Kathmandu','Asia/Shanghai','Asia/Tokyo','Australia/Sydney','Pacific/Auckland']
OFFS=['+00:00','+05:30','-08:00','+09:00','-03:30','+12:45','-05:00','+01:00']
# --- scientific
class Bad(Exception):pass
def num():
    return random.choice([str(random.randint(0,20)),'%.2f'%random.uniform(0,10),'%.3f'%random.uniform(0,2)])
def gen(d,deg):
    if d==0 or random.random()<.2:
        r=random.random()
        if r<.8:s=num();return s,float(s)
        return ('pi',math.pi) if r<.9 else ('e',math.e)
    k=random.random()
    if k<.55:
        a,x=gen(d-1,deg);b,y=gen(d-1,deg);o=random.choice('+-*/^')
        return '(%s%s%s)'%(a,o,b),(o,x,y)
    if k<.65:
        a,x=gen(d-1,deg);return '(-%s)'%a,('neg',x)
    f=random.choice(['sin','cos','tan','asin','acos','atan','sqrt','cbrt','ln','log','exp','abs','floor','ceil'])
    a,x=gen(d-1,deg);return '%s(%s)'%(f,a),(f,x)
def ev(t,deg):
    if isinstance(t,float):return t
    if len(t)==2:
        f,x=t;x=ev(x,deg);R=math.pi/180 if deg else 1
        if f=='neg':return -x
        if f=='sin':return math.sin(x*R)
        if f=='cos':return math.cos(x*R)
        if f=='tan':return math.tan(x*R)
        if f=='asin':return math.asin(x)/R
        if f=='acos':return math.acos(x)/R
        if f=='atan':return math.atan(x)/R
        if f=='sqrt':return math.sqrt(x)
        if f=='cbrt':
            r=math.copysign(abs(x)**(1/3),x);rr=round(r);return float(rr) if rr**3==x else r
        if f=='ln':return math.log(x)
        if f=='log':return math.log10(x)
        if f=='exp':return math.exp(x)
        if f=='abs':return abs(x)
        if f=='floor':return float(math.floor(x))
        if f=='ceil':return float(math.ceil(x))
    o,a,b=t;x=ev(a,deg);y=ev(b,deg)
    if o=='+':return x+y
    if o=='-':return x-y
    if o=='*':return x*y
    if o=='/':return x/y
    r=x**y
    if isinstance(r,complex):raise Bad
    return r
for _ in range(400):
    deg=random.random()<.5;s,t=gen(random.randint(1,4),deg)
    try:
        v=ev(t,deg)
        if not math.isfinite(v):raise Bad
        e={'result':v}
    except (Bad,ValueError,ZeroDivisionError,OverflowError):e='ERR'
    # ignore cases near tan poles / huge cancellation: skip very large magnitudes
    if e!='ERR' and abs(e['result'])>1e12:continue
    ca.append(['sci',{'expr':s,'mode':'deg' if deg else 'rad'},e])
for s,v in [('-2^2',-4),('2^3^2',512),('2+3*4',14),('10/4-1',1.5),('2^-1',.5),('-(2+3)*2',-10),(' 1 + 2 ',3),('sqrt(16)+cbrt(27)',7),('pi',math.pi),('2*pi*e',2*math.pi*math.e),('1.5e',None),('.5+.5',1)]:
    if v is not None:ca.append(['sci',{'expr':s,'mode':'rad'},{'result':v}])
ca.append(['sci',{'expr':'sin(30)','mode':'deg'},{'result':0.5}]);ca.append(['sci',{'expr':'asin(1)','mode':'deg'},{'result':90}]);ca.append(['sci',{'expr':'cos(pi)','mode':'rad'},{'result':-1}])
for s in ['','2+','(1','foo(1)','1 2','2**3','1/0','sqrt(-1)','ln(0)','sin','2)','1+*2','abs 3','#','10^1000','(-8)^0.5']:ca.append(['sci',{'expr':s,'mode':'rad'},'ERR'])
# --- tz
def fmtoff(o):
    m=int(o.total_seconds()//60);a=abs(m);return 'UTC%s%02d:%02d'%('-' if m<0 else '+',a//60,a%60)
n=0
while n<250:
    d=datetime(random.randint(1970,2100),random.randint(1,12),random.randint(1,28),random.randint(0,23),random.choice([0,15,30,45,random.randint(0,59)]))
    f,t=random.choice(ZONES),random.choice(ZONES)
    a=d.replace(tzinfo=ZoneInfo(f));b=d.replace(tzinfo=ZoneInfo(f),fold=1)
    if a.utcoffset()!=b.utcoffset():continue
    rt=a.astimezone(timezone.utc).astimezone(ZoneInfo(f)).replace(tzinfo=None)
    if rt!=d:continue
    u=a.astimezone(timezone.utc);r=a.astimezone(ZoneInfo(t))
    ca.append(['tz',{'dt':d.strftime('%Y-%m-%d %H:%M'),'from':f,'to':t},{'result':r.strftime('%Y-%m-%d %H:%M'),'from':fmtoff(a.utcoffset()),'to':fmtoff(r.utcoffset()),'utc':u.strftime('%Y-%m-%d %H:%M')}]);n+=1
for dt in ['','2026-02-30 10:00','2026-13-01 10:00','2026-03-15','2026-03-15 25:00','1969-12-31 10:00','2101-01-01 00:00','abc']:ca.append(['tz',{'dt':dt,'from':'UTC','to':'Asia/Tokyo'},'ERR'])
# --- iso
n=0
while n<200:
    d=datetime(random.randint(1970,2100),random.randint(1,12),random.randint(1,28),random.randint(0,23),random.randint(0,59),random.randint(0,59));off=random.choice(OFFS)
    sg=-1 if off[0]=='-' else 1;om=sg*(int(off[1:3])*60+int(off[4:6]));u=d-timedelta(minutes=om)
    ic=d.isocalendar();sep=random.choice([' ','T'])
    ca.append(['iso',{'dt':d.strftime('%Y-%m-%d'+sep+'%H:%M:%S'),'off':off},{'iso':d.strftime('%Y-%m-%dT%H:%M:%S')+off,'utc':u.strftime('%Y-%m-%dT%H:%M:%S')+'Z','unix':int(u.replace(tzinfo=timezone.utc).timestamp()),'week':'%d-W%02d-%d'%(ic[0],ic[1],ic[2])}]);n+=1
for y in (2020,2021,2024,2026,2027,2028,2032):
    for m,dd in ((1,1),(1,3),(12,28),(12,31)):
        d=datetime(y,m,dd,12);ic=d.isocalendar();ca.append(['iso',{'dt':d.strftime('%Y-%m-%d %H:%M:%S'),'off':'+00:00'},{'week':'%d-W%02d-%d'%(ic[0],ic[1],ic[2])}])
for dt in ['','2026-02-30 10:00:00','x']:ca.append(['iso',{'dt':dt,'off':'+00:00'},'ERR'])
# --- rel
U=[('year',31536000),('month',2592000),('week',604800),('day',86400),('hour',3600),('minute',60),('second',1)]
for _ in range(250):
    a=datetime(2000,1,1)+timedelta(seconds=random.randint(0,10**9));s=random.choice([0,random.randint(-10**8,10**8),random.randint(-100000,100000),random.randint(-100,100),random.randint(-3000,3000)])
    b=a-timedelta(seconds=s)
    if b.year>2100 or b.year<1970:continue
    if s==0:h='just now'
    else:
        x=abs(s)
        for nme,q in U:
            k=x//q
            if k>=1:t='%d %s%s'%(k,nme,'' if k==1 else 's');h=t+' ago' if s<0 else 'in '+t;break
    ca.append(['rel',{'when':a.strftime('%Y-%m-%d %H:%M:%S'),'now':b.strftime('%Y-%m-%d %H:%M:%S')},{'seconds':s,'human':h}])
ca.append(['rel',{'when':'x','now':'2026-01-01 00:00:00'},'ERR'])
json.dump({'tx':[],'ca':ca},open('/tmp/pw/util3-cases.json','w'),ensure_ascii=False);print(len(ca))
