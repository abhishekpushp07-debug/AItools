import json,random,re,math,datetime as dt
random.seed(77);ca=[]
def add(k,v,e):ca.append([k,v,e])
NAMES="NUL SOH STX ETX EOT ENQ ACK BEL BS HT LF VT FF CR SO SI DLE DC1 DC2 DC3 DC4 NAK SYN ETB CAN EM SUB ESC FS GS RS US".split()
def wint(s,lo,hi):
    s=s.strip()
    if not re.fullmatch(r'\d{1,9}',s):return None
    n=int(s);return n if lo<=n<=hi else None
def ascii_(a,b):
    A,B=wint(a,0,127),wint(b,0,127)
    if A is None or B is None or A>B:return 'ERR'
    L=[]
    for c in range(A,B+1):
        ch=NAMES[c] if c<32 else 'SP' if c==32 else 'DEL' if c==127 else chr(c)
        L.append('%3d  %02X  %s  %s  %s'%(c,c,format(c,'o').rjust(3,'0'),format(c,'b').rjust(8,'0'),ch))
    return {'table':'\n'.join(L),'count':B-A+1}
for a,b in[('32','126'),('0','127'),('65','65'),('0','0'),('127','127'),('0','31'),('10','5'),('128','130'),('-1','5'),('a','5'),('',''),(' 7 ',' 9 '),('1.5','3')]+[(str(x),str(x+random.randint(0,30))) for x in random.sample(range(0,97),10)]:
    add('ascii',{'from':a,'to':b},ascii_(a,b))
def golden(mode,val):
    s=val.strip()
    if not re.fullmatch(r'\d+(\.\d+)?',s):return 'ERR'
    x=float(s)
    if not x>0 or x>1e12:return 'ERR'
    f=(1+math.sqrt(5))/2
    if mode=='whole':return {'longer':x/f,'shorter':x/(f*f),'whole':x}
    if mode=='long':return {'longer':x,'shorter':x/f,'whole':x*f}
    if mode=='short':return {'longer':x*f,'shorter':x,'whole':x*f*f}
    return 'ERR'
for m in[]:
    for v in['100','1','0.5','1e3','0','-5','abc','','999999999999','1000000000001','3.14159','  42 ','7.']:add('golden',{'mode':m,'value':v},golden(m,v))
def slug(t):
    t=''.join(chr(ord(c)+32) if 'A'<=c<='Z' else c for c in t)
    return re.sub(r'[^a-z0-9 _-]','',t).replace(' ','-')
def toc(md,mn,mx):
    if not md.strip():return 'ERR'
    lo,hi=wint(mn,1,6),wint(mx,1,6)
    if lo is None or hi is None or lo>hi:return 'ERR'
    fence=False;seen={};out=[]
    for ln in md.replace('\r\n','\n').split('\n'):
        if ln.startswith('```') or ln.startswith('~~~'):fence=not fence;continue
        if fence:continue
        m=re.match(r'^(#{1,6})[ \t]+(.*)$',ln)
        if not m:continue
        x=re.sub(r'[ \t]+$','',m.group(2));x=re.sub(r'[ \t]+#+$','',x)
        if re.fullmatch(r'#+',x):x=''
        x=x.strip(' \t')
        if x=='':continue
        lv=len(m.group(1));sl=slug(x);n=seen.get(sl,0);seen[sl]=n+1
        if n>0:sl+='-%d'%n
        if lo<=lv<=hi:out.append('  '*(lv-lo)+'- [%s](#%s)'%(x,sl))
    if not out:return 'ERR'
    return {'toc':'\n'.join(out),'count':len(out)}
docs=['# Title\n## Setup\n## Usage\n### Options\n','# A\n# A\n# A\n## B & C!\n#### Deep\n','```\n# not heading\n```\n# Real\n~~~\n## no\n~~~\n## Yes ##\n','#nospace\n# \n#\n# x #\n# y ##  \n# ### \n# #z\n','Plain text only','','   \n','## Only two\n## Only two\n# Hello World_ok-dash\n#### Cafe \u00e9','# T\r\n## U\r\n','####### seven\n###### six\n##### five','# Foo Bar\n# foo bar\n# FOO BAR','\t# tab\n # space\n#\ttabbed\n']
for d in docs:
    for mn,mx in[('1','3'),('1','6'),('2','4'),('3','3'),('4','2'),('0','3'),('1','7'),('a','3')]:add('toc',{'md':d,'min':mn,'max':mx},toc(d,mn,mx))
def links(md):
    if not md.strip():return 'ERR'
    L=[];I=[];U=[]
    for m in re.finditer(r'(!?)\[([^\]\n]*)\]\(([^)\s]+)(?:\s+"[^"\n]*")?\)',md):
        (I if m.group(1) else L).append(m.group(2)+' | '+m.group(3))
        if m.group(3) not in U:U.append(m.group(3))
    return {'links':'\n'.join(L),'images':'\n'.join(I),'nlinks':len(L),'nimages':len(I),'urls':'\n'.join(U),'nurls':len(U)}
mds=['See [docs](https://example.com/docs "Docs") and ![logo](img/logo.png).','[a](x) [b](x) ![c](x) [d](y z)','[](u) [e]() [f](u "t) [g](u "t")','![alt text](a.png "T") [link [nested]](n) [x](y(z))','no links here','','  ','[one](https://a.b/c?d=1&e=2#f)\n[two](https://a.b/c?d=1&e=2#f)\n![three](./p.png)','[bad\nnewline](u) [ok](v)','\u00e9 [\u4e2d\u6587](https://\u4e2d.example/\u00fc)','[a](b)[c](d)![e](f)[g]( h )']
for m in mds:add('links',{'md':m},links(m))
def cf(s,lo,hi,dow):
    out=set()
    for it in s.split(','):
        m=re.fullmatch(r'(\*|\d+(?:-\d+)?)(?:/(\d+))?',it)
        if not m:return None
        step=1 if m.group(2) is None else int(m.group(2))
        if step<1:return None
        if m.group(1)=='*':a,b=lo,hi
        elif '-' in m.group(1):a,b=map(int,m.group(1).split('-'))
        else:
            a=int(m.group(1));b=a if m.group(2) is None else hi
        if a<lo or b>hi or a>b:return None
        for x in range(a,b+1,step):out.add(0 if dow and x==7 else x)
    return out
DN=['Sun','Mon','Tue','Wed','Thu','Fri','Sat']
def cron(expr,start,count):
    f=expr.strip().split()
    if len(f)!=5:return 'ERR'
    mi,ho,dm,mo,dw=cf(f[0],0,59,False),cf(f[1],0,23,False),cf(f[2],1,31,False),cf(f[3],1,12,False),cf(f[4],0,7,True)
    if None in(mi,ho,dm,mo,dw):return 'ERR'
    n=wint(count,1,20)
    if n is None:return 'ERR'
    m=re.fullmatch(r'(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})',start.strip())
    if not m:return 'ERR'
    y,mn,d,h,mm=map(int,m.groups())
    if y<1970 or y>2200:return 'ERR'
    try:s=dt.datetime(y,mn,d,h,mm)
    except ValueError:return 'ERR'
    sd,sw=f[2][0]=='*',f[4][0]=='*';res=[];day=s.date()
    for k in range(366*8):
        if len(res)>=n:break
        dow=(day.weekday()+1)%7
        if day.month in mo:
            a,b=day.day in dm,dow in dw
            if (a and b) if (sd or sw) else (a or b):
                for H in sorted(ho):
                    for M in sorted(mi):
                        t=dt.datetime(day.year,day.month,day.day,H,M)
                        if t>s and len(res)<n:res.append('%s %04d-%02d-%02d %02d:%02d'%(DN[dow],day.year,day.month,day.day,H,M))
        day+=dt.timedelta(days=1)
    if not res:return 'ERR'
    return {'next':'\n'.join(res),'found':len(res)}
exprs=['*/15 9-17 * * 1-5','* * * * *','0 0 * * *','0 0 29 2 *','30 9 1,15 * *','0 12 * * 0','0 12 * * 7','0 0 1 1 *','0 0 13 * 5','0 0 13 * *','5,10,15 */6 * * *','10-50/20 1 * 6-8 *','*/7 * * * *','0 0 31 * *','0 0 30 2 *','0/20 * * * *','59 23 31 12 *','0 0 * * 1,3,5','* * 1-7 * 1','0 8 */2 * *','*/0 * * * *','60 * * * *','* 24 * * *','* * 0 * *','* * * 13 *','* * * * 8','5-1 * * * *','a b c d e','* * * *','* * * * * *','','1-2-3 * * * *','*/ * * * *','1,,2 * * * *','  0   9  *  *  1  ']
starts=['2026-12-04 09:30','2024-02-28 23:59','2026-12-31 23:59','1970-01-01 00:00','2100-02-28 12:00','2026-02-30 10:00','2026-13-01 10:00','2026-12-04T09:30','2026-12-04 24:00','1969-12-31 23:59','2201-01-01 00:00','2026-12-04','abc','2027-03-01 00:00','2023-12-31 00:00']
for e in exprs:
    for s in random.sample(starts[:5]+starts[13:],3)+random.sample(starts,1):
        for c in random.choice([['5'],['1'],['20'],['21','0','x']]):add('cron',{'expr':e,'start':s,'count':c},cron(e,s,c))
for e in exprs[:6]:
    for s in starts[:2]:add('cron',{'expr':e,'start':s,'count':'20'},cron(e,s,'20'))
json.dump({'tx':[],'ca':ca},open('/tmp/pw/dev7-cases.json','w'),ensure_ascii=False)
from collections import Counter
print(len(ca),Counter((c[0],c[2]=='ERR') for c in ca))
