import json,random,re,zlib
random.seed(19);ca=[]
class Bad(Exception):pass
IB={"GB":22,"DE":22,"FR":27,"ES":24,"IT":27,"NL":18,"BE":16,"CH":21,"AT":20,"IE":22,"PT":25}
def luhn_ok(s):
    d=[int(c) for c in s][::-1];t=0
    for i,x in enumerate(d):
        if i%2:x=x*2-9 if x>4 else x*2
        t+=x
    return t%10==0
def luhn(v):
    s=re.sub(r'[ -]','',v['value'])
    if not re.fullmatch(r'[0-9]{2,30}',s):raise Bad()
    exp=[c for c in '0123456789' if luhn_ok(s[:-1]+c)][0]
    return {'valid':'yes' if luhn_ok(s) else 'no','expected':exp,'digits':len(s)}
def c13(b):return str((10-sum(int(x)*(3 if i%2 else 1) for i,x in enumerate(b))%10)%10)
def isbn(v):
    s=re.sub(r'[ -]','',v['value']).upper()
    if re.fullmatch(r'[0-9]{9}[0-9X]',s):
        val=sum((10-i)*(10 if c=='X' else int(c)) for i,c in enumerate(s));ok=val%11==0
        return {'valid':'yes' if ok else 'no','type':'ISBN-10','isbn10':s if ok else 'n/a','isbn13':('978'+s[:9]+c13('978'+s[:9])) if ok else 'n/a'}
    if re.fullmatch(r'[0-9]{13}',s):
        ok=sum(int(c)*(3 if i%2 else 1) for i,c in enumerate(s))%10==0;i10='n/a'
        if ok and s.startswith('978'):
            b=s[3:12];k=[c for c in '0123456789X' if sum((10-i)*(10 if x=='X' else int(x)) for i,x in enumerate(b+c))%11==0][0];i10=b+k
        return {'valid':'yes' if ok else 'no','type':'ISBN-13','isbn10':i10,'isbn13':s if ok else 'n/a'}
    raise Bad()
def iban(v):
    s=v['value'].replace(' ','').upper()
    if not re.fullmatch(r'[A-Z]{2}[0-9]{2}[A-Z0-9]{11,30}',s):raise Bad()
    r=s[4:]+s[:4];n=int(''.join(str(int(c,36)) for c in r))
    exp=IB.get(s[:2]);ok=n%97==1 and (exp is None or exp==len(s))
    return {'valid':'yes' if ok else 'no','country':s[:2],'length':len(s),'expected':'n/a' if exp is None else exp,'formatted':' '.join(s[i:i+4] for i in range(0,len(s),4))}
def crc(v):
    b=v['text'].encode('utf-8')
    return {'crc32':'%08x'%zlib.crc32(b),'adler32':'%08x'%zlib.adler32(b),'bytes':len(b)}
F={'luhn':luhn,'isbn':isbn,'iban':iban,'crc':crc}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
def digs(n):return ''.join(random.choice('0123456789') for _ in range(n))
def mk_luhn(n):
    p=digs(n-1);return p+[c for c in '0123456789' if luhn_ok(p+c)][0]
for _ in range(150):
    n=random.choice([2,5,13,16,19,30,31,1]);s=mk_luhn(n) if n>1 else digs(1)
    if random.random()<.4:s=s[:-1]+str((int(s[-1])+random.randint(1,9))%10)
    if random.random()<.3:s=' '.join(s[i:i+4] for i in range(0,len(s),4))
    if random.random()<.1:s=random.choice(['','a1','12-34-56','  ','12.34'])
    add('luhn',{'value':s})
for _ in range(200):
    r=random.random()
    if r<.3:
        b=digs(9);k=[c for c in '0123456789X' if sum((10-i)*(10 if x=='X' else int(x)) for i,x in enumerate(b+c))%11==0];s=b+(k[0] if k else '0')
    elif r<.6:
        b=random.choice(['978','979'])+digs(9);s=b+c13(b)
    else:s=random.choice([digs(10),digs(13),digs(9)+'X',digs(9)+'x',digs(12),digs(14),'','abc'])
    if random.random()<.2:s=s[:-1]+random.choice('0123456789X')
    if random.random()<.3:s='-'.join([s[:3],s[3:4],s[4:9],s[9:]])
    add('isbn',{'value':s})
add('isbn',{'value':'0-306-40615-2'});add('isbn',{'value':'0-8044-2957-X'});add('isbn',{'value':'978-0-306-40615-7'})
def mkiban(cc,n):
    b=''.join(random.choice('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(n-4))
    r=b+cc+'00';num=int(''.join(str(int(c,36)) for c in r));ck=98-num%97
    return cc+'%02d'%ck+b
for _ in range(200):
    cc=random.choice(list(IB)+['SE','NO','XX']);n=IB.get(cc,random.randint(15,34))
    if random.random()<.15:n+=random.choice([-1,1])
    n=max(15,min(n,34));s=mkiban(cc,n)
    if random.random()<.25:s=s[:-1]+random.choice('0123456789')
    if random.random()<.3:s=' '.join(s[i:i+4] for i in range(0,len(s),4))
    if random.random()<.2:s=s.lower()
    if random.random()<.08:s=random.choice(['','GB','1234','GB82 WEST','GB82-WEST-1234-5698-7654-32'])
    add('iban',{'value':s})
add('iban',{'value':'GB82 WEST 1234 5698 7654 32'});add('iban',{'value':'DE89 3704 0044 0532 0130 00'})
T=['','a','hello world','The quick brown fox jumps over the lazy dog','é','日本語','a'*1000,'line\nbreak','😀 emoji','  ','123456789']
for _ in range(60):T.append(''.join(random.choice('abcxyzé日 0123\n😀') for _ in range(random.randint(0,300))))
for t in T:add('crc',{'text':t})
json.dump({'ca':ca},open('/tmp/pw/dev19-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
