import json,random,re
from datetime import datetime,timedelta
from urllib.parse import quote
random.seed(44);ca=[]
def add(k,v,e):ca.append([k,v,e])
# unix
WD=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
def unix(t):
    n=int(t);ms=n if abs(n)>=10**11 else n*1000
    d=datetime(1970,1,1)+timedelta(milliseconds=ms)
    return {'unit':'milliseconds' if abs(n)>=10**11 else 'seconds','iso':'%04d-%02d-%02dT%02d:%02d:%02d.%03dZ'%(d.year,d.month,d.day,d.hour,d.minute,d.second,d.microsecond//1000),'seconds':ms//1000,'ms':ms,'weekday':WD[d.weekday()]}
vals=[0,1,-1,1700000000,99999999999,100000000000,253402300799,-62135596800,253402300799999,-62135596800000,951782400,4102444800,-86400000]+[random.randint(-3*10**9,5*10**9) for _ in range(60)]+[random.randint(-6*10**13,2*10**14) for _ in range(40)]
for n in vals:
    t=str(n);add('unix',{'ts':t},unix(t))
add('unix',{'ts':' 86400 '},unix('86400'))
for bad in ['','abc','1.5','253402300800000','-62135596800001','-62167219200000','12345678901234567']:add('unix',{'ts':bad},'ERR')
# base
D='0123456789abcdefghijklmnopqrstuvwxyz'
def tob(x,b):
    if x==0:return '0'
    s=''
    while x:x,r=divmod(x,b);s=D[r]+s
    return s
def base(v,b):
    s=v.strip().lower();neg=s.startswith('-');s=s[1:] if neg else s
    x=int(s,b);sg='-' if neg and x else ''
    return {'bin':sg+tob(x,2),'oct':sg+tob(x,8),'dec':sg+tob(x,10),'hex':(sg+tob(x,16)).upper(),'b36':sg+tob(x,36)}
for _ in range(120):
    b=random.choice([2,8,10,16,36]);x=random.choice([0,1,random.randint(0,255),random.randint(0,10**6),random.randint(0,10**30),random.randint(0,36**40)])
    s=tob(x,b)
    if random.random()<.3:s='-'+s
    if random.random()<.3:s=s.upper()
    add('base',{'val':s,'base':str(b)},'ERR' if len(s.lstrip('-'))>200 else base(s,b))
for s,b in [('  ff ',16),('-0',10),('zz',36)]:add('base',{'val':s,'base':str(b)},base(s,b))
for s,b in [('2','2'),('g','16'),('','10'),('1 2','10'),('1'*201,'2'),('0x10','16'),('1_0','10'),('-','10')]:add('base',{'val':s,'base':b},'ERR')
# words
O='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
T='_ _ twenty thirty forty fifty sixty seventy eighty ninety'.split()
def w999(n):
    if n<20:return O[n]
    if n<100:return T[n//10]+('-'+O[n%10] if n%10 else '')
    return O[n//100]+' hundred'+(' '+w999(n%100) if n%100 else '')
def wn(n):
    if n==0:return 'zero'
    sc=[(10**12,'trillion'),(10**9,'billion'),(10**6,'million'),(10**3,'thousand')]
    for q,nm in sc:
        if n>=q:
            r=wn(n//q)+' '+nm
            return r+(' '+wn(n%q) if n%q else '')
    return w999(n)
def wd(s):
    m=re.fullmatch(r'(-?)(\d+)(?:\.(\d+))?',s.strip());ip=int(m.group(2));fr=m.group(3)
    r=wn(ip);neg=m.group(1)=='-' and (ip!=0 or (fr is not None and int(fr)>0))
    if fr is not None:r+=' and %s/100'%fr.ljust(2,'0')
    return {'words':('minus ' if neg else '')+r}
tests=['0','1','10','11','19','20','21','99','100','101','110','999','1000','1001','1010','1100','10000','100000','1000000','1234.50','1234.5','0.05','0.00','-0.00','-0','-12.34','-7','000123','123456789012345','999999999999999','1000000000000','1000000001','12.3','7.07']
tests+=[str(random.randint(0,10**random.randint(1,15))) for _ in range(80)]+['%d.%02d'%(random.randint(0,10**6),random.randint(0,99)) for _ in range(20)]
for s in tests:add('words',{'n':s},wd(s))
add('words',{'n':' 42 '},wd('42'))
for s in ['','abc','1.234','1234567890123456','.5','5.','1,000','--1']:add('words',{'n':s},'ERR')
# semver
def bump(ver,k,pre='rc'):
    m=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:-(.+))?',ver.strip().lstrip('v') if ver.strip().startswith('v') else ver.strip())
    a,b,c=int(m[1]),int(m[2]),int(m[3]);p=m[4]
    if k=='major':o='%d.0.0'%a if p and b==0 and c==0 else '%d.0.0'%(a+1)
    elif k=='minor':o='%d.%d.0'%(a,b) if p and c==0 else '%d.%d.0'%(a,b+1)
    elif k=='patch':o='%d.%d.%d'%(a,b,c) if p else '%d.%d.%d'%(a,b,c+1)
    else:
        if not p:o='%d.%d.%d-%s.0'%(a,b,c+1,pre.strip() or 'rc')
        else:
            q=p.split('.')
            if q[-1].isdigit():q[-1]=str(int(q[-1])+1)
            else:q.append('0')
            o='%d.%d.%d-%s'%(a,b,c,'.'.join(q))
    return {'next':o}
vs=['0.0.0','1.4.2','2.0.0','2.0.0-rc.1','2.1.0-beta','2.1.3-beta.2','1.0.0-alpha','1.0.0-0','1.2.0-rc.9','3.0.0-x.7.z.92','10.20.30','v1.2.3','1.0.1-rc.1','0.1.0-rc.1','999999999999999.0.0']
for v in vs:
    for k in ['major','minor','patch','prerelease']:
        try:add('semver',{'ver':v,'bump':k,'pre':'rc'},bump(v,k))
        except Exception:pass
for k in ['prerelease']:
    add('semver',{'ver':'1.2.3','bump':k,'pre':'beta'},bump('1.2.3',k,'beta'));add('semver',{'ver':'1.2.3','bump':k,'pre':''},bump('1.2.3',k,''));add('semver',{'ver':'1.2.3','bump':k,'pre':'a b'},'ERR')
for v in ['1.2','01.2.3','1.2.3.4','a.b.c','','1.2.3-','1.2.3-01','1.2.3-a..b','1000000000000000.0.0']:add('semver',{'ver':v,'bump':'patch','pre':'rc'},'ERR')
add('semver',{'ver':'1.2.3','bump':'zzz','pre':'rc'},'ERR')
# branch
def slug(s):return re.sub(r'^-+|-+$','',re.sub(r'[^a-z0-9]+','-',s.lower()))
def branch(ty,tk,ti):
    s=slug(tk.strip()+' '+ti.strip());s=s[:50].rstrip('-');return {'branch':ty+'/'+s}
TY=['feature','fix','hotfix','chore','docs','refactor','test']
titles=['Fix the login redirect bug','  Add   dark MODE!! ','Update README.md','a'*80,'word '*30,'Café crème','---','Naïve résumé parser','v2.0 release (final)']
for _ in range(60):
    ty=random.choice(TY);tk=random.choice(['','ABC-123','proj_9','  ',"NO/TICKET"]);ti=random.choice(titles)
    if not slug(tk+' '+ti):add('branch',{'type':ty,'ticket':tk,'title':ti},'ERR')
    else:add('branch',{'type':ty,'ticket':tk,'title':ti},branch(ty,tk,ti))
add('branch',{'type':'feature','ticket':'','title':''},'ERR');add('branch',{'type':'nope','ticket':'','title':'x'},'ERR')
# commit
def commit(ty,sc,d,br,body,note):
    sc=sc.strip();d=d.strip();h=ty+('(%s)'%sc if sc else '')+('!' if br=='yes' else '')+': '+d;m=h
    if body.strip():m+='\n\n'+body.strip()
    if br=='yes' and note.strip():m+='\n\nBREAKING CHANGE: '+note.strip()
    return {'header':h,'length':len(h),'message':m}
CT=['feat','fix','docs','style','refactor','perf','test','build','ci','chore','revert']
for _ in range(80):
    ty=random.choice(CT);sc=random.choice(['','api','ui/core','a.b_c-d',' x ']);d=random.choice(['add thing','  fix crash ','x'*70,'remove old API']);br=random.choice(['no','yes']);body=random.choice(['','Some body text',' padded ']);note=random.choice(['','drops v1 support'])
    add('commit',{'type':ty,'scope':sc,'desc':d,'brk':br,'body':body,'note':note},commit(ty,sc,d,br,body,note))
for sc in ['API','a b','x(y)']:add('commit',{'type':'feat','scope':sc,'desc':'x','brk':'no','body':'','note':''},'ERR')
add('commit',{'type':'feat','scope':'','desc':'  ','brk':'no','body':'','note':''},'ERR');add('commit',{'type':'zzz','scope':'','desc':'x','brk':'no','body':'','note':''},'ERR')
# utm
def enc(s):return quote(s,safe="-_.!~*'()")
def utm(u,s,m,c,t,ct):
    u=u.strip();i=u.find('#');base=u if i<0 else u[:i];h='' if i<0 else u[i:]
    q=[]
    for k,x in [('utm_source',s),('utm_medium',m),('utm_campaign',c),('utm_term',t),('utm_content',ct)]:
        x=x.strip()
        if x:q.append(k+'='+enc(x))
    sep=('' if base[-1] in '?&' else '&') if '?' in base else '?'
    return {'url':base+sep+'&'.join(q)+h}
urls=['https://example.com/pricing','http://a.b/c?x=1','https://a.b/?','https://a.b/c?x=1&','https://a.b/c#frag','https://a.b/c?x=1#frag','https://a.b/path/ü?q=é',' https://a.b ']
vv=['newsletter','spring sale','a&b=c','100%','café','it\'s (ok)!','x y/z?','日本']
for _ in range(80):
    u=random.choice(urls);s,m,c=[random.choice(vv) for _ in range(3)];t=random.choice(['']+vv);ct=random.choice(['']+vv)
    add('utm',{'url':u,'source':s,'medium':m,'campaign':c,'term':t,'content':ct},utm(u,s,m,c,t,ct))
for u in ['','example.com','ftp://a.b','https://a b','https://a.b/#x#y z']:add('utm',{'url':u,'source':'a','medium':'b','campaign':'c','term':'','content':''},'ERR')
add('utm',{'url':'https://a.b','source':'','medium':'b','campaign':'c','term':'','content':''},'ERR');add('utm',{'url':'https://a.b','source':'a','medium':' ','campaign':'c','term':'','content':''},'ERR');add('utm',{'url':'https://a.b','source':'a','medium':'b','campaign':'','term':'','content':''},'ERR')
# clean
TR=re.compile(r'(utm_.*|fbclid|gclid|dclid|msclkid|mc_cid|mc_eid|igshid|yclid|_hsenc|_hsmi|ref_src|twclid)')
def clean(u):
    u=u.strip();i=u.find('#');base=u if i<0 else u[:i];h='' if i<0 else u[i:];j=base.find('?')
    if j<0:return {'url':u,'removed':0}
    keep=[];rm=0
    for p in base[j+1:].split('&'):
        if p=='':continue
        k=p.split('=')[0].lower()
        if TR.fullmatch(k):rm+=1
        else:keep.append(p)
    return {'url':base[:j]+('?'+'&'.join(keep) if keep else '')+h,'removed':rm}
keys=['utm_source=x','UTM_Medium=y','fbclid=abc','gclid=1','id=5','page=2','q=a%20b','msclkid=z','mc_cid=1','igshid=q','ref_src=tw','flag','_hsenc=1','utm_=1','utmx=1','ref=home','twclid=9','yclid=2','dclid=3','mc_eid=4','_hsmi=5']
for _ in range(100):
    base=random.choice(['https://example.com/a','http://x.y/z/','https://x.y']);ks=random.sample(keys,random.randint(0,6));h=random.choice(['','#top','#a?b=c'])
    u=base+('?'+'&'.join(ks) if ks else random.choice(['','?']))+h
    if random.random()<.2:u+='&&'
    add('clean',{'url':u},clean(u))
for u in ['','abc','ftp://x.y/?utm_a=1','https://a b/?x=1']:add('clean',{'url':u},'ERR')
json.dump({'tx':[],'ca':ca},open('/tmp/pw/util4-cases.json','w'),ensure_ascii=False);print(len(ca))
