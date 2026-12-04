import json,random,ipaddress,calendar,datetime as dt,re
from urllib.parse import quote,unquote_plus
random.seed(12)
cases=[]
def add(k,v,e):cases.append([k,v,e])
SAFE="-_.!~*'()"
def sym(o):
    r=''
    for i in range(3):
        d=(o>>(6-3*i))&7;sb=(o>>9)&(4>>i)
        r+=('r' if d&4 else '-')+('w' if d&2 else '-')
        x=d&1
        if i<2:r+=('s' if x else 'S') if sb else ('x' if x else '-')
        else:r+=('t' if x else 'T') if sb else ('x' if x else '-')
    return r
def tr(x):
    s='%.4f'%x
    s=s.rstrip('0').rstrip('.') if '.' in s else s
    return '0' if s=='-0' else s
D=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
def rd(lo=dt.date(1950,1,1),hi=dt.date(2060,12,31)):
    return lo+dt.timedelta(random.randint(0,(hi-lo).days))
def addm(d,n):
    m=d.month-1+n;y=d.year+m//12;m=m%12+1
    return dt.date(y,m,min(d.day,calendar.monthrange(y,m)[1]))
def ymd(a,b):
    m=(b.year-a.year)*12+b.month-a.month
    if addm(a,m)>b:m-=1
    return m//12,m%12,(b-addm(a,m)).days
for _ in range(70):
    o=random.randint(0,0o7777);s=sym(o)
    oc='%04o'%o if o>0o777 else '%03o'%o
    add('chmod',{'value':oc},{'octal':oc,'symbolic':s,'command':'chmod %s file'%oc})
    add('chmod',{'value':s},{'octal':oc,'symbolic':s,'command':'chmod %s file'%oc})
    add('chmod',{'value':random.choice('-dl')+s},{'octal':oc,'symbolic':s,'command':'chmod %s file'%oc})
    x=round(random.uniform(0,500),3);b=random.choice([10,12,16,18,20.5])
    add('pxrem',{'value':str(x),'base':str(b),'dir':'p2r'},{'result':x/b});add('pxrem',{'value':str(x),'base':str(b),'dir':'r2p'},{'result':x*b})
    ma,mi,pa=random.randint(0,20),random.randint(0,20),random.randint(0,20)
    pre=random.choice(['','alpha','beta.1','rc.2.x','0.3.7','x-y'])
    bld=random.choice(['','b5','build.7.abc','001'])
    v='%d.%d.%d'%(ma,mi,pa)+('-'+pre if pre else '')+('+'+bld if bld else '')
    add('semver',{'v':v},{'major':str(ma),'minor':str(mi),'patch':str(pa),'pre':pre,'build':bld})
    add('semver',{'v':'v'+v},{'major':str(ma),'minor':str(mi),'patch':str(pa),'pre':pre,'build':bld})
    t=''.join(random.choice('ab.*+?^${}()|[]\\/-x 1é') for _ in range(random.randint(0,14)))
    add('reesc',{'s':t},{'result':''.join('\\'+c if c in '.*+?^${}()|[]\\/-' else c for c in t)})
    L=[random.choice(['1','-2','3.5','abc',"O'Brien",'x y','007','1e3','',' 4 ','a,b']) for _ in range(random.randint(1,7))]
    cl=[x.strip() for x in L if x.strip()]
    if cl:add('sqlin',{'list':'\n'.join(L)},{'result':'IN ('+', '.join(x if re.fullmatch(r'-?\d+(\.\d+)?',x) else "'"+x.replace("'","''")+"'" for x in cl)+')','count':len(cl)})
    P=[(''.join(random.choice('ab é&?#+ /1') for _ in range(random.randint(1,4))),''.join(random.choice('xy é&=?#+ /2😀') for _ in range(random.randint(0,4)))) for _ in range(random.randint(1,4))]
    qs='&'.join(quote(k,safe=SAFE)+'='+quote(v,safe=SAFE) for k,v in P)
    add('qsparse',{'qs':'https://h.com/p?'+qs+'#frag'},{'result':'\n'.join(k+' = '+v for k,v in P),'count':len(P)})
    add('qsparse',{'qs':'?'+qs},{'result':'\n'.join(k+' = '+v for k,v in P),'count':len(P)})
    add('qsbuild',{'pairs':'\n'.join(k+'='+v for k,v in P if '\n' not in k+v)},{'result':'&'.join(quote(k,safe=SAFE)+'='+quote(v,safe=SAFE) for k,v in P),'count':len(P)} )
    ps=[random.choice(['id=5','utm_source=x','UTM_Medium=y','fbclid=z','gclid=1','color=red','q=a+b','flag','msclkid=2','igshid=3','ref=utm_x','a=1']) for _ in range(random.randint(0,6))]
    base='https://s.com/p'; hs=random.choice(['','#top'])
    u=base+('?'+'&'.join(ps) if ps else '')+hs
    TR={'fbclid','gclid','msclkid','mc_eid','igshid','yclid','dclid'}
    keep=[p for p in ps if not(p.split('=')[0].lower().startswith('utm_') or p.split('=')[0].lower() in TR)]
    add('utm',{'url':u},{'result':base+('?'+'&'.join(keep) if keep else '')+hs if ps else u,'removed':len(ps)-len(keep)})
    n=random.choice([random.randint(0,2**32-1),random.randint(0,255),random.randint(0,2**24)]);ip=ipaddress.IPv4Address(n)
    ex={'ip':str(ip),'int':n,'hex':'0x%08x'%n,'binary':'.'.join(format(b,'08b') for b in ip.packed)}
    add('ipconv',{'ip':str(ip)},ex);add('ipconv',{'ip':str(n)},ex)
    p=random.choice([random.randint(0,32),random.randint(8,30),31,32,0,24]);n2=random.randint(0,2**32-1)
    net=ipaddress.ip_network('%s/%d'%(ipaddress.IPv4Address(n2),p),strict=False)
    if p==32:f=l=net.network_address;h=1
    elif p==31:f,l=net.network_address,net.broadcast_address;h=2
    else:f,l,h=net.network_address+1,net.broadcast_address-1,2**(32-p)-2
    add('subnet',{'cidr':'%s/%d'%(ipaddress.IPv4Address(n2),p)},{'network':str(net.network_address),'broadcast':str(net.broadcast_address),'mask':str(net.netmask),'wildcard':str(net.hostmask),'first':str(f),'last':str(l),'hosts':h})
    a=random.randint(0,2**32-1);b=min(2**32-1,a+random.choice([0,1,5,100,1000,70000,random.randint(0,2**31)]))
    r=list(ipaddress.summarize_address_range(ipaddress.IPv4Address(a),ipaddress.IPv4Address(b)))
    add('range2cidr',{'start':str(ipaddress.IPv4Address(a)),'end':str(ipaddress.IPv4Address(b))},{'result':'\n'.join(map(str,r)),'count':len(r)})
    mn=random.randint(8,20);mx=mn+random.randint(0,40);v1=random.randint(200,500);v2=v1+random.randint(100,1500);rt=random.choice([16,10,18])
    sl=(mx-mn)/(v2-v1);ic=mn-sl*v1
    add('clamp',{'minpx':str(mn),'maxpx':str(mx),'minvw':str(v1),'maxvw':str(v2),'root':str(rt)},{'result':'clamp(%srem, %srem + %svw, %srem)'%(tr(mn/rt),tr(ic/rt),tr(sl*100),tr(mx/rt))})
    d0=rd();n=random.randint(-5000,5000);r=d0+dt.timedelta(n)
    add('adddays',{'date':d0.isoformat(),'days':str(n)},{'result':r.isoformat(),'weekday':D[r.weekday()]})
    d1,d2=rd(),rd();lo,hi=sorted([d1,d2]);y,m,dd=ymd(lo,hi);ad=abs((d2-d1).days)
    add('datediff',{'a':d1.isoformat(),'b':d2.isoformat()},{'days':(d2-d1).days,'weeks':ad//7,'remdays':ad%7,'years':y,'months':m,'ddays':dd})
    dw=rd();ic_=dw.isocalendar()
    add('weeknum',{'date':dw.isoformat()},{'week':ic_[1],'isoyear':ic_[0],'doy':dw.timetuple().tm_yday,'weekday':['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][(dw.weekday()+1)%7]})
    y,m,dd=ymd(lo,hi)
    add('age',{'dob':lo.isoformat(),'asof':hi.isoformat()},{'years':y,'months':m,'days':dd,'total':(hi-lo).days})
    wd=sum(1 for i in range((hi-lo).days+1) if (lo+dt.timedelta(i)).weekday()<5);tot=(hi-lo).days+1
    add('workdays',{'a':d2.isoformat(),'b':d1.isoformat()},{'workdays':wd,'weekend':tot-wd,'total':tot})
for d in ['2024-02-29','2000-02-29','1900-03-01','2100-12-31','1999-12-31','2020-12-31','2021-01-03','2026-01-01']:
    dd=dt.date.fromisoformat(d);ic_=dd.isocalendar()
    add('weeknum',{'date':d},{'week':ic_[1],'isoyear':ic_[0],'doy':dd.timetuple().tm_yday,'weekday':['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][(dd.weekday()+1)%7]})
add('datediff',{'a':'2024-01-31','b':'2024-03-01'},{'days':30,'weeks':4,'remdays':2,'years':0,'months':1,'ddays':1})
for k,v in [('chmod',{'value':'888'}),('chmod',{'value':'rwxrwxrwz'}),('chmod',{'value':'75'}),('pxrem',{'value':'1','base':'0','dir':'p2r'}),('semver',{'v':'1.2'}),('semver',{'v':'01.2.3'}),('sqlin',{'list':'  \n'}),('qsparse',{'qs':'?'}),('qsbuild',{'pairs':''}),('utm',{'url':''}),('ipconv',{'ip':'256.1.1.1'}),('ipconv',{'ip':'01.2.3.4'}),('ipconv',{'ip':'4294967296'}),('subnet',{'cidr':'1.2.3.4/33'}),('subnet',{'cidr':'x/8'}),('range2cidr',{'start':'10.0.0.9','end':'10.0.0.1'}),('clamp',{'minpx':'16','maxpx':'12','minvw':'320','maxvw':'1280','root':'16'}),('clamp',{'minpx':'16','maxpx':'24','minvw':'500','maxvw':'500','root':'16'}),('adddays',{'date':'2026-02-30','days':'1'}),('adddays',{'date':'2026-01-01','days':'1.5'}),('datediff',{'a':'1899-01-01','b':'2000-01-01'}),('weeknum',{'date':'26-12-04'}),('age',{'dob':'2030-01-01','asof':'2026-01-01'}),('workdays',{'a':'x','b':'2026-01-01'})]:
    add(k,v,'ERR')
json.dump(cases,open('/tmp/pw/dev-cases.json','w'))
print(len(cases))
