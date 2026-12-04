import json,random,ipaddress,math,itertools
from urllib.parse import urlsplit
random.seed(7);tx=[];ca=[]
# hex viewer
def hv(t,w,up):
    b=t.encode();f=(lambda n:('%x'%n).upper()) if up else (lambda n:'%x'%n);L=[]
    for i in range(0,len(b),w):
        ch=b[i:i+w];hx=' '.join(f(x).rjust(2,'0') for x in ch)
        L.append(f(i).rjust(8,'0')+'  '+hx.ljust(w*3-1)+'  |'+''.join(chr(x) if 32<=x<=126 else '.' for x in ch)+'|')
    return '\n'.join(L)
AL='abcXYZ019 ,.!\n\t\u00e9\u65e5~'
for _ in range(60):
    t=''.join(random.choice(AL) for _ in range(random.randint(0,80)))
    for w in (8,16,32):
        for up in (False,True):tx.append(['hexview',t,{'width':str(w),'upper':up},hv(t,w,up)])
# url
H=['example.com','Example.COM','sub.Test.org','a-b.io','localhost','192.168.1.1']
SAFE='abcXYZ019-_.~'
def rs(n):return ''.join(random.choice(SAFE) for _ in range(random.randint(0,n)))
for _ in range(150):
    sc=random.choice(['http','https']);h=random.choice(H);port=random.choice(['','','80','443','8080','3000'])
    user=random.choice(['','','bob']);pw=random.choice(['','s3c']) if user else ''
    path=''.join('/'+rs(6) for _ in range(random.randint(0,3)));q=random.choice(['','x=1','a=b&c=d']);fr=random.choice(['','top','s1'])
    u=sc+'://'+(user+(':'+pw if pw else '')+'@' if user else '')+h+(':'+port if port else '')+path+('?'+q if q else '')+('#'+fr if fr else '')
    dp={'http':'80','https':'443'}[sc];p='' if port==dp else port
    host=h.lower()+(':'+p if p else '')
    # path normalization: dot segments
    segs=[];
    for s in path.split('/')[1:]:
        if s=='.':continue
        if s=='..':
            if segs:segs.pop()
            continue
        segs.append(s)
    pth='/'+'/'.join(segs) if path else '/'
    if any(s in('.','..') for s in path.split('/')[1:]):continue
    ca.append(['url',{'url':u},{'protocol':sc+':','username':user,'password':pw,'host':host,'hostname':h.lower(),'port':p,'origin':sc+'://'+host,'pathname':pth,'search':'?'+q if q else '','hash':'#'+fr if fr else ''}])
for u in ['','not a url','://x','http://','http://a b.com']:ca.append(['url',{'url':u},'ERR'])
# contrast
def hx():
    n=random.choice([3,6]);return ''.join(random.choice('0123456789abcdefABCDEF') for _ in range(n))
def rgb(s):
    if len(s)==3:s=''.join(c*2 for c in s)
    return [int(s[i:i+2],16) for i in (0,2,4)]
def lum(c):
    def f(v):
        v/=255;return v/12.92 if v<=0.03928 else ((v+.055)/1.055)**2.4
    return .2126*f(c[0])+.7152*f(c[1])+.0722*f(c[2])
for _ in range(150):
    a,b=hx(),hx();x,y=lum(rgb(a)),lum(rgb(b));r=(max(x,y)+.05)/(min(x,y)+.05);P=lambda t:'Pass' if r>=t else 'Fail'
    pre=random.choice(['#',''])
    ca.append(['contrast',{'fg':pre+a,'bg':'#'+b},{'ratio':r,'aa':P(4.5),'aalarge':P(3),'aaa':P(7),'aaalarge':P(4.5)}])
ca.append(['contrast',{'fg':'#000','bg':'#fff'},{'ratio':21.0,'aa':'Pass','aalarge':'Pass','aaa':'Pass','aaalarge':'Pass'}])
for a,b in [('#12','#fff'),('zzzzzz','#fff'),('','')]:ca.append(['contrast',{'fg':a,'bg':b},'ERR'])
# golden
phi=(1+math.sqrt(5))/2
for _ in range(120):
    x=random.choice([random.uniform(.001,1000),random.randint(1,10**6),random.uniform(1e-5,1e5)]);part=random.choice(['long','short','whole'])
    l=x if part=='long' else x*phi if part=='short' else x/phi;s=l/phi
    ca.append(['golden',{'value':repr(x),'part':part},{'long':l,'short':s,'whole':l+s}])
for v in ['0','-3','abc','','1e999']:ca.append(['golden',{'value':v,'part':'long'},'ERR'])
# cidr
for _ in range(150):
    p=random.randint(0,30);ip='.'.join(str(random.randint(0,255)) for _ in range(4));n=random.randint(p,min(32,p+random.choice([0,1,2,4,6,12,20])))
    net=ipaddress.ip_network(ip+'/'+str(p),strict=False);subs=list(itertools.islice(net.subnets(new_prefix=n),16));cnt=2**(n-p)
    last=ipaddress.ip_network((int(net.network_address)+(cnt-1)*2**(32-n),n))
    ca.append(['cidr',{'cidr':ip+'/'+str(p),'newprefix':str(n)},{'network':str(net),'count':cnt,'size':2**(32-n),'first':str(subs[0]),'last':str(last),'list':', '.join(map(str,subs))+(', ...' if cnt>16 else '')}])
for c,n in [('300.1.1.1/8','9'),('1.2.3/8','9'),('1.2.3.4/33','9'),('abc','1'),('1.2.3.4','8'),('10.0.0.0/16','8'),('10.0.0.0/16','33'),('10.0.0.0/16','x'),('10.0.0.0/16','17.5')]:ca.append(['cidr',{'cidr':c,'newprefix':n},'ERR'])
json.dump({'tx':tx,'ca':ca},open('/tmp/pw/dev3-cases.json','w'),ensure_ascii=False);print(len(tx),len(ca))
