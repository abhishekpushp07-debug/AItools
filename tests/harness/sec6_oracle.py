import json,random,hashlib,hmac,base64,struct,datetime
random.seed(66);ca=[]
def add(k,v,e):ca.append([k,v,e])
def U(b):return base64.urlsafe_b64encode(b).rstrip(b'=').decode()
def D(s):
    import re
    if not re.fullmatch(r'[A-Za-z0-9_-]*',s) or len(s)%4==1:return None
    return base64.urlsafe_b64decode(s+'='*(-len(s)%4))
texts=['','a','abc','hello world','The quick brown fox jumps over the lazy dog','\u00e9\u00e8 \u4e2d\u6587 \U0001F600','x'*55,'x'*56,'x'*63,'x'*64,'x'*65,'y'*111,'y'*112,'y'*119,'y'*120,'y'*127,'y'*128,'y'*129,'line1\nline2\r\n\ttab','z'*1000]
keys=['','k','secret','s'*64,'s'*65,'s'*128,'s'*129,'\u00fckey']
for t in texts:
    for k in random.sample(keys,3)+['']:
        b=t.encode();o={'bytes':len(b),'md5':hashlib.md5(b).hexdigest(),'sha1':hashlib.sha1(b).hexdigest(),'sha256':hashlib.sha256(b).hexdigest(),'sha384':hashlib.sha384(b).hexdigest(),'sha512':hashlib.sha512(b).hexdigest(),'hmac256':None,'hmac512':None}
        if k:o['hmac256']=hmac.new(k.encode(),b,'sha256').hexdigest();o['hmac512']=hmac.new(k.encode(),b,'sha512').hexdigest()
        add('hash',{'text':t,'key':k},o)
add('hash',{'text':'a'*100001,'key':''},'ERR')
# jwt gen
pls=['{"sub":"1234567890","name":"Ada"}','  {"a":1}  ','{}','{"u":"\u00e9\u4e2d"}','{"n":[1,2,{"x":null}]}']
for p in pls:
    for alg in['HS256','HS384','HS512']:
        for sec in['your-256-bit-secret','s'*200,'\u00fc']:
            h='{"alg":"%s","typ":"JWT"}'%alg;pt=p.strip();si=U(h.encode())+'.'+U(pt.encode());sig=U(hmac.new(sec.encode(),si.encode(),'sha'+alg[2:]).digest())
            add('jwtgen',{'alg':alg,'payload':p,'secret':sec},{'token':si+'.'+sig,'header':h,'payload':pt,'signature':sig})
for p,a,s in[('[1]','HS256','k'),('"x"','HS256','k'),('{bad','HS256','k'),('','HS256','k'),('null','HS256','k'),('{}','HS256',''),('{}','RS256','k'),('{}','none','k')]:add('jwtgen',{'alg':a,'payload':p,'secret':s},'ERR')
# jwt inspect
def mk(h,p,sec,alg=None,tamper=False):
    hs=h if isinstance(h,str) else json.dumps(h,separators=(',',':'));ps=p if isinstance(p,str) else json.dumps(p,separators=(',',':'))
    si=U(hs.encode())+'.'+U(ps.encode())
    al=alg or (json.loads(hs).get('alg') if hs.startswith('{') else None)
    sig=U(hmac.new(sec.encode(),si.encode(),'sha'+al[2:]).digest()) if al and al.startswith('HS') else 'c2ln'
    if tamper:sig=sig[:-2]+('AA' if sig[-2:]!='AA' else 'BB')
    return si+'.'+sig,hs,ps
def insp(tok,sec,now):
    parts=tok.strip().split('.')
    if len(parts)!=3:return 'ERR'
    hb,pb=D(parts[0]),D(parts[1])
    if hb is None or pb is None:return 'ERR'
    try:ht=hb.decode();pt=pb.decode()
    except UnicodeDecodeError:return 'ERR'
    def ob(s):
        try:j=json.loads(s)
        except Exception:return None
        return j if isinstance(j,dict) else None
    H,P=ob(ht),ob(pt)
    if H is None or P is None or not isinstance(H.get('alg'),str):return 'ERR'
    now=now.strip()
    if now=='':return 'SKIP'
    import re
    if not re.fullmatch(r'\d{1,12}',now) or int(now)>253402300799:return 'ERR'
    n=int(now)
    def ok(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and float(x).is_integer() and 0<=x<=253402300799
    for k in('exp','nbf'):
        if k in P and not ok(P[k]):return 'ERR'
    sig='not checked'
    if H['alg'] in('HS256','HS384','HS512') and sec!='':
        sig='valid' if U(hmac.new(sec.encode(),(parts[0]+'.'+parts[1]).encode(),'sha'+H['alg'][2:]).digest())==parts[2] else 'invalid'
    st='no expiry'
    if 'exp' in P and P['exp']<=n:st='expired'
    elif 'nbf' in P and P['nbf']>n:st='not yet valid'
    elif 'exp' in P:st='active'
    ex=datetime.datetime.fromtimestamp(int(P['exp']),datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') if 'exp' in P else None
    return {'alg':H['alg'],'header':ht,'payload':pt,'signature':sig,'status':st,'exp':ex}
def ai(tok,sec,now):
    e=insp(tok,sec,now);add('jwtinsp',{'token':tok,'secret':sec,'now':now},e)
for alg in['HS256','HS384','HS512']:
    for pl in[{'sub':'1','exp':2000000000},{'exp':1000},{'nbf':5000,'exp':9000},{'nbf':5000},{'a':1},{'exp':0},{'exp':253402300799},{'exp':1.5},{'exp':'x'},{'nbf':-1},{'exp':True}]:
        for now,tam,sec in[('1500000000',False,'sec'),('0',False,'sec'),('6000',False,'sec'),('2000000000',False,''),('3000',True,'sec'),('3000',False,'wrong')]:
            t,_,_=mk({'alg':alg,'typ':'JWT'},pl,'sec',alg,tam);ai(t,sec,now)
t,_,_=mk({'alg':'RS256'},{'exp':99},'x','RS256');ai(t,'x','50');t,_,_=mk({'alg':'none'},{'a':1},'x','none');ai(t,'x','50')
t,_,_=mk({'alg':'HS256'},{'name':'\u00e9\u4e2d','exp':99},'k','HS256');ai(t,'k','98')
for bad in['','a.b','a.b.c.d','!!.e30.x','e30.e30.x','eyJ4IjoxfQ.e30.x','W10.e30.x','e30','eyJhbGciOjF9.e30.x','/w.e30.x','eyJhbGciOiJIUzI1NiJ9.e30.x.']:ai(bad,'k','5')
ai(' '+mk({'alg':'HS256'},{'a':1},'k','HS256')[0]+' ','k','5')
t=mk({'alg':'HS256'},{'a':1},'k','HS256')[0];ai(t,'k','abc');ai(t,'k','-1');ai(t,'k','1'*13)
# totp
def b32(s):
    import re
    s=re.sub(r'\s+','',s);s=re.sub(r'=+$','',s).upper()
    if not s or not re.fullmatch(r'[A-Z2-7]+',s):return None
    A='ABCDEFGHIJKLMNOPQRSTUVWXYZ234567';bits=0;v=0;o=[]
    for c in s:
        v=(v<<5)|A.index(c);bits+=5
        if bits>=8:bits-=8;o.append((v>>bits)&255);v&=(1<<bits)-1
    return bytes(o)
def totp(sec,algo,dg,per,tm):
    k=b32(sec)
    if k is None:return 'ERR'
    import re
    if algo not in('SHA1','SHA256','SHA512'):return 'ERR'
    for x,lo,hi in((dg,6,8),(per,1,300)):
        if not re.fullmatch(r'\d{1,12}',x.strip()) or not lo<=int(x)<=hi:return 'ERR'
    tm=tm.strip()
    if not re.fullmatch(r'\d{1,12}',tm):return 'ERR'
    t=int(tm);d=int(dg);p=int(per);c=t//p
    h=hmac.new(k,struct.pack('>Q',c),algo.lower()).digest();o=h[-1]&15;b=struct.unpack('>I',h[o:o+4])[0]&0x7fffffff
    return {'code':str(b%10**d).zfill(d),'remaining':p-t%p,'counter':c}
def at(*a):
    e=totp(*a);add('totp',dict(zip(['secret','algo','digits','period','time'],a)),e)
# RFC 6238 vectors
S1=base64.b32encode(b'12345678901234567890').decode();S256=base64.b32encode(b'12345678901234567890123456789012').decode();S512=base64.b32encode(b'1234567890123456789012345678901234567890123456789012345678901234').decode()
for tt in['59','1111111109','1111111111','1234567890','2000000000','20000000000']:
    at(S1,'SHA1','8','30',tt);at(S256,'SHA256','8','30',tt);at(S512,'SHA512','8','30',tt)
for _ in range(60):
    sec=''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ234567') for _ in range(random.choice([1,2,8,16,26,32,52])))
    at(random.choice([sec,sec.lower(),' '.join(sec[i:i+4] for i in range(0,len(sec),4)),sec+'====']),random.choice(['SHA1','SHA256','SHA512']),random.choice(['6','7','8']),random.choice(['30','60','1','300','7']),str(random.randint(0,4000000000)))
for a in[('','SHA1','6','30','5'),('JBSW1','SHA1','6','30','5'),(S1,'MD5','6','30','5'),(S1,'SHA1','5','30','5'),(S1,'SHA1','9','30','5'),(S1,'SHA1','6','0','5'),(S1,'SHA1','6','301','5'),(S1,'SHA1','6','30','-5'),(S1,'SHA1','6','30','1.5')]:
    e=totp(*a);add('totp',dict(zip(['secret','algo','digits','period','time'],a)),'ERR' if a[4]=='' else e)
ca=[c for c in ca if c[2]!='SKIP']
json.dump({'tx':[],'ca':ca},open('/tmp/pw/sec6-cases.json','w'),ensure_ascii=False);print(len(ca),sum(c[2]=='ERR' for c in ca))
