import json,random,calendar
from datetime import date,timedelta
random.seed(21)
def dim(y,m):return calendar.monthrange(y,m)[1]
def addm(d,k):
    t=d.year*12+d.month-1+k;y,m=divmod(t,12);m+=1
    return date(y,m,min(d.day,dim(y,m)))
def diff(a,b):
    sign=1
    if b<a:a,b=b,a;sign=-1
    k=0
    while addm(a,k+1)<=b:k+=1   # whole months that fit (independent method: iterate)
    r=(b-addm(a,k)).days;days=(b-a).days
    wd=sum(1 for i in range(days) if (a+timedelta(i)).weekday()<5)
    return dict(sign=sign,days=days,years=k//12,months=k%12,rem=r,weeks=days//7,wdays=days%7,weekdays=wd)
def rd():
    return date(1900,1,1)+timedelta(random.randint(0,365*220))
special=[date(2024,1,31),date(2024,2,29),date(2023,2,28),date(2000,2,29),date(1900,2,28),date(2024,12,31),date(2024,3,31),date(1999,12,31),date(2100,2,28),date(1,1,1)]
pairs=[(a,b) for a in special[:9] for b in special[:9]]+[(rd(),rd()) for _ in range(300)]+[(a,a) for a in special[:4]]
dcases=[[a.isoformat(),b.isoformat(),diff(a,b)] for a,b in pairs]
acases=[]
for a in special[:9]+[rd() for _ in range(80)]:
    for sign in (1,-1):
        for u in 'dwmy':
            for n in (0,1,2,12,13,100,400):
                if u=='d':r=a+timedelta(sign*n)
                elif u=='w':r=a+timedelta(sign*7*n)
                else:
                    try:r=addm(a,sign*n*(12 if u=='y' else 1))
                    except ValueError:continue
                try:acases.append([a.isoformat(),sign,n,u,r.isoformat(),r.strftime('%A')])
                except Exception:pass
json.dump({'d':dcases,'a':acases},open('date-cases.json','w'));print(len(dcases),len(acases))
