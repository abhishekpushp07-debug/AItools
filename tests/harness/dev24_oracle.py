import json,random,base64,binascii
random.seed(24);ca=[]
class Bad(Exception):pass
def dec(b):
    try:return b.decode('utf-8')
    except UnicodeDecodeError:raise Bad()
def b85(v):
    t=v['text'];m=v['mode']
    if not t:raise Bad()
    try:
        if m=='e85':return {'result':base64.b85encode(t.encode()).decode()}
        if m=='ea':return {'result':base64.a85encode(t.encode()).decode()}
        if m=='d85':
            if len(t.strip())%5==1:raise Bad()
        if m=='da':
            if len(''.join(t.split()).replace('z',''))%5==1:raise Bad()
        if m=='d85':return {'result':dec(base64.b85decode(t.strip().encode()))}
        if m=='da':return {'result':dec(base64.a85decode(t.strip().encode()))}
    except (ValueError,UnicodeEncodeError):raise Bad()
    raise Bad()
A58='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
def b58(v):
    t=v['text']
    if not t:raise Bad()
    if v['mode']=='e':
        b=t.encode();n=int.from_bytes(b,'big');z=len(b)-len(b.lstrip(b'\0'));s=''
        while n:n,r=divmod(n,58);s=A58[r]+s
        return {'result':'1'*z+s}
    s=t.strip();z=len(s)-len(s.lstrip('1'));n=0
    for c in s:
        if c not in A58:raise Bad()
        n=n*58+A58.index(c)
    h=n.to_bytes((n.bit_length()+7)//8,'big') if n else b''
    return {'result':dec(b'\0'*z+h)}
def puny(v):
    t=v['text'].strip()
    if not t:raise Bad()
    L=t.split('.')
    try:
        if v['mode']=='e':return {'result':'.'.join(l if all(ord(c)<128 for c in l) else 'xn--'+l.encode('punycode').decode() for l in L)}
        return {'result':'.'.join(l[4:].encode().decode('punycode') if l.lower().startswith('xn--') and len(l)>4 else l for l in L)}
    except UnicodeError:raise Bad()
def uue(v):
    t=v['text']
    if not t:raise Bad()
    b=t.encode();ls=[binascii.b2a_uu(b[i:i+45],backtick=True).decode().rstrip('\n') for i in range(0,len(b),45)]
    return {'result':'begin 644 data.txt\n'+'\n'.join(ls)+'\n`\nend','bytes':len(b)}
F={'b85':b85,'b58':b58,'puny':puny,'uue':uue}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
POOL=['a','Z','0',' ','é','ü','日','本','☕','😀','&','~','\n','\t','z','!','u','\u0000'.replace('\u0000','x')]
def rs(n):return ''.join(random.choice(POOL) for _ in range(n))
for _ in range(150):
    t=rs(random.randint(1,40))
    for m in ['e85','ea']:add('b85',{'text':t,'mode':m})
    add('b85',{'text':base64.b85encode(t.encode()).decode(),'mode':'d85'});add('b85',{'text':base64.a85encode(t.encode()).decode(),'mode':'da'})
    add('b58',{'text':t,'mode':'e'});add('b58',{'text':_b if (_b:=None) else __import__('builtins').str(t) and '' or 'x','mode':'d'}) if False else None
    add('uue',{'text':t})
    n=int.from_bytes(t.encode(),'big');s=''
    z=len(t.encode())-len(t.encode().lstrip(b'\0'))
    while n:n,r=divmod(n,58);s=A58[r]+s
    add('b58',{'text':s or '1','mode':'d'})
for x in ['abc\0','\0\0\0\0','a\0\0\0\0\0\0\0\0b','\0','  ']:
    add('b85',{'text':x.replace('\0','\u0000'),'mode':'ea'});add('b85',{'text':x,'mode':'e85'})
for x in ['!','~~~~~','uuuuu','abcd','a','"#$%&','zzzz','!!!!!!','z!!!!','!!!!z','!! !! !']:
    add('b85',{'text':x,'mode':'da'});add('b85',{'text':x,'mode':'d85'})
add('b85',{'text':'','mode':'e85'});add('b85',{'text':'x','mode':'zz'})
add('b58',{'text':'0OIl','mode':'d'});add('b58',{'text':'','mode':'e'})
DM=['bücher.example','münchen.de','日本語.jp','example.com','中文.com','español.es','a.b','ü','😀.com','Ünï.cöde.org','xn--bcher-kva.example','XN--MNCHEN-3YA.DE','xn--wgv71a.jp','xn--','xn--a','plain','mañana.com','ΕΛΛΑΣ.gr','bücher..x','.ü','☕.fm']
for d in DM:
    add('puny',{'text':d,'mode':'e'});add('puny',{'text':d,'mode':'d'})
for _ in range(100):
    w=''.join(random.choice('abcxyz0-é日本ü😀ñ') for _ in range(random.randint(1,12)))
    if w.startswith('-') or w.endswith('-'):continue
    add('puny',{'text':w,'mode':'e'})
    try:add('puny',{'text':'xn--'+w.encode('punycode').decode(),'mode':'d'})
    except Exception:pass
add('puny',{'text':'','mode':'e'});add('puny',{'text':'xn--!!','mode':'d'})
for t in ['a'*45,'a'*46,'a'*90,'é'*50,'x','\n']:add('uue',{'text':t})
json.dump({'ca':ca},open('/tmp/pw/dev24-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
