import json,random,re,math
from datetime import datetime,timezone,timedelta
from zoneinfo import ZoneInfo
random.seed(55);ca=[]
def add(k,v,e):ca.append([k,v,e])
def parse_at(s):
    m=re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?',s.strip())
    if not m:return None
    y,mo,d,h,mi=map(int,m.groups()[:5]);se=int(m.group(6) or 0)
    if y<1970 or y>2200:return None
    try:return datetime(y,mo,d,h,mi,se,tzinfo=timezone.utc)
    except ValueError:return None
def countdown(tg,now):
    t=parse_at(tg)
    if t is None:return 'ERR'
    n=parse_at(now)
    if n is None:return 'ERR'
    diff=int((t-n).total_seconds());a=abs(diff)
    return {'status':'reached' if diff==0 else 'passed' if diff<0 else 'counting down','days':a//86400,'hours':a%86400//3600,'minutes':a%3600//60,'seconds':a%60,'total':a}
ts=['2027-01-01 00:00','2026-12-04 09:30','2026-12-04 09:30:15','2026-12-04T09:31','2100-02-28 23:59','1970-01-01 00:00','2200-12-31 23:59:59','2026-02-29 00:00','2026-13-01 00:00','2026-12-04','abc','2026-12-04 24:00','1969-12-31 23:59','2201-01-01 00:00','2024-02-29 12:00',' 2026-12-04 09:30 ']
for a in ts:
    for b in random.sample(ts,6)+['2026-12-04 09:30']:
        if b=='':continue
        add('countdown',{'target':a,'now':b},countdown(a,b))
def world(at,zones):
    t=parse_at(at)
    if t is None:return 'ERR'
    zs=[z.strip() for z in zones.split('\n') if z.strip()!='']
    if not zs or len(zs)>12:return 'ERR'
    out=[]
    for z in zs:
        try:zi=ZoneInfo(z)
        except Exception:return 'ERR'
        l=t.astimezone(zi);off=int(l.utcoffset().total_seconds()//60);a=abs(off)
        out.append('%s  %04d-%02d-%02d %02d:%02d:%02d UTC%s%02d:%02d'%(z,l.year,l.month,l.day,l.hour,l.minute,l.second,'-' if off<0 else '+',a//60,a%60))
    return {'list':'\n'.join(out),'count':len(zs)}
ZN=['America/New_York','Europe/London','Asia/Kolkata','Asia/Tokyo','Australia/Sydney','UTC','America/Los_Angeles','Europe/Paris','Asia/Kathmandu','America/St_Johns','Pacific/Auckland','Africa/Cairo','America/Sao_Paulo','Asia/Dubai','Pacific/Chatham','Asia/Shanghai','Europe/Moscow','America/Chicago','Asia/Singapore','America/Phoenix']
ats=['2026-12-04 09:30','2026-07-01 12:00','2026-03-08 07:30','2026-03-29 01:30','2026-10-25 01:30','2026-11-01 06:30','2024-02-29 23:59:59','2000-01-01 00:00','2100-06-30 12:00','1999-12-31 23:59','2026-04-05 14:00','2026-09-27 15:00','2026-02-30 00:00','bad','2026-12-04']
for a in ats:
    for _ in range(4):
        zs=random.sample(ZN,random.choice([1,2,5,12]));add('world',{'at':a,'zones':'\n'.join(zs)},world(a,'\n'.join(zs)))
add('world',{'at':'2026-12-04 09:30','zones':'Mars/Base'},'ERR')
add('world',{'at':'2026-12-04 09:30','zones':''},'ERR')
add('world',{'at':'2026-12-04 09:30','zones':'\n'.join(ZN[:13])},'ERR')
add('world',{'at':'2026-12-04 09:30','zones':'  Asia/Tokyo  \n\n UTC '},world('2026-12-04 09:30','  Asia/Tokyo  \n\n UTC '))
# ---- stateful
def p2(n):return '%02d'%n
def sw(ms):
    cs=ms//10;return '%02d:%02d:%02d.%02d'%(cs//360000,cs//6000%60,cs//100%60,cs%100)
def hms(s):return '%02d:%02d:%02d'%(s//3600,s//60%60,s%60)
def mmss(s):return '%02d:%02d'%(s//60,s%60)
def ceil(a,b):return -(-a//b)
ADV=[0,10,50,130,990,1000,1234,5000,60000,100,20,3599,30000]
scripts=[]
def run_sw(steps):
    acc=0;st=None;run=False;laps=[];last=0;T=0;out=[]
    for a,ms in steps:
        if a=='start':
            if run:acc+=T-st;run=False;st=None
            else:st=T;run=True
        elif a=='lap':
            if run:
                e=acc+T-st;laps.append((e-last,e));last=e
        elif a=='reset':acc=0;st=None;run=False;laps=[];last=0
        T+=ms;e=acc+(T-st if run else 0)
        out.append({'disp':sw(e),'start':'Stop' if run else 'Start','laps':[ 'Lap %d  %s  %s'%(i+1,sw(l[0]),sw(l[1])) for i,l in enumerate(laps)]})
    return out
for _ in range(14):
    steps=[('start',random.choice(ADV))]
    for _ in range(random.randint(6,12)):steps.append((random.choice(['start','lap','lap','lap','reset','start']),random.choice(ADV)))
    scripts.append({'kind':'stopwatch','set':{},'steps':steps,'exp':run_sw(steps)})
scripts.append({'kind':'stopwatch','set':{},'steps':[('start',360000000),('start',10),('lap',0)],'exp':run_sw([('start',360000000),('start',10),('lap',0)])})
def run_timer(setv,steps):
    h,m,s=setv;T=0;acc=0;st=None;run=False;done=False;total=0;msg='';out=[];vals=[h,m,s];locked=False
    def rt():
        if not(0<=vals[0]<=99 and 0<=vals[1]<=59 and 0<=vals[2]<=59):return None
        return ((vals[0]*60+vals[1])*60+vals[2])*1000
    for a,ms in steps:
        if a=='start':
            msg=''
            if run:acc+=T-st;run=False;st=None
            else:
                ok=True
                if done:acc=0;done=False
                if not(total>0) or acc==0:
                    t=rt()
                    if t is None:msg='Hours 0-99, minutes and seconds 0-59';ok=False
                    elif t<=0:msg='Set a time above zero';ok=False
                    else:total=t
                if ok:locked=True;st=T;run=True
        elif a=='reset':acc=0;st=None;run=False;done=False;total=0;msg='';locked=False
        T+=ms
        e=acc+(T-st if run else 0)
        if run and total-e<=0:acc=total;run=False;st=None;done=True;msg="Time's up"
        t=total if total>0 else (rt() or 0)
        rem=max(0,t-(acc+(T-st) if run else acc))
        out.append({'disp':hms(ceil(rem,1000)),'start':'Pause' if run else 'Start','st':msg})
    return out
for hh,mm,ss in[(0,0,5),(0,1,0),(0,0,0),(1,0,0),(0,59,59),(99,59,59),(100,0,1),(0,60,0),(0,0,3),(0,0,2)]:
    for _ in range(2):
        steps=[('start',random.choice([0,20,990,1000,1500,3000]))]
        for _ in range(random.randint(4,8)):steps.append((random.choice(['start','start','reset','start']),random.choice([0,50,1000,1234,2500,4000,60000])))
        scripts.append({'kind':'timer','set':{'h':hh,'m':mm,'s':ss},'steps':steps,'exp':run_timer((hh,mm,ss),steps)})
def run_pomo(c,steps):
    w,s,l,r=[c[0]*60000,c[1]*60000,c[2]*60000,c[3]]
    def dur(i):return w if i%2==0 else (l if ((i+1)//2)%r==0 else s)
    def stt(e):
        i=0
        while True:
            d=dur(i)
            if e<d:return i,d-e
            e-=d;i+=1
    T=0;acc=0;st=None;run=False;cfg=False;out=[];msg=''
    ok=(1<=c[0]<=120 and 1<=c[1]<=60 and 1<=c[2]<=120 and 2<=c[3]<=12)
    for a,ms in steps:
        if a=='start':
            msg=''
            if run:acc+=T-st;run=False;st=None
            else:
                good=True
                if not cfg:
                    if not ok:msg='Work 1-120, short 1-60, long 1-120 minutes; rounds 2-12';good=False
                    else:cfg=True
                if good:st=T;run=True
        elif a=='reset':acc=0;st=None;run=False;cfg=False;msg=''
        T+=ms;e=acc+(T-st if run else 0)
        if not cfg:
            out.append({'disp':mmss(ceil(w,1000)) if ok else '--:--','phase':'Ready' if ok else 'Check the settings','done':'0','start':'Start','st':msg})
        else:
            i,rem=stt(e);wk=i%2==0
            out.append({'disp':mmss(ceil(rem,1000)),'phase':('Work %d of %d'%((i//2)%r+1,r)) if wk else ('Long break' if ((i+1)//2)%r==0 else 'Short break'),'done':str((i+1)//2),'start':'Pause' if run else 'Start','st':msg})
    return out
for c in[(1,1,2,2),(1,1,1,3),(2,1,3,2),(25,5,15,4),(1,1,1,2),(121,5,15,4),(25,5,15,1),(25,61,15,4),(0,5,5,4)]:
    for _ in range(3):
        steps=[('start',random.choice([0,1000,59999,60000]))]
        for _ in range(random.randint(5,9)):steps.append((random.choice(['start','start','reset','start']),random.choice([0,50,999,1000,30000,60000,61000,120000,185000])))
        scripts.append({'kind':'pomodoro','set':dict(zip(['work','short','long','rounds'],c)),'steps':steps,'exp':run_pomo(c,steps)})
json.dump({'tx':[],'ca':ca,'scripts':scripts},open('/tmp/pw/timers-cases.json','w'),ensure_ascii=False)
from collections import Counter
print(len(ca),Counter((c[0],c[2]=='ERR') for c in ca),len(scripts))
