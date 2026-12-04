import json,random,re,string
random.seed(23);ca=[]
class Bad(Exception):pass
def sh(t,f):
    o='';n=0
    for ch in t:
        if ch.isascii() and ch.isalpha():
            b=ord('A') if ch.isupper() else ord('a');o+=chr(b+(ord(ch)-b+f(n))%26);n+=1
        else:o+=ch
    return o,n
def caesar(v):
    s=v['shift'].strip()
    if not re.fullmatch(r'-?[0-9]{1,3}',s) or v['mode'] not in('enc','dec'):raise Bad()
    k=int(s)*(-1 if v['mode']=='dec' else 1);o,n=sh(v['text'],lambda i:k);return {'result':o,'letters':n}
def vig(v):
    key=v['key'].strip().lower()
    if not re.fullmatch(r'[a-z]+',key) or v['mode'] not in('enc','dec'):raise Bad()
    sg=1 if v['mode']=='enc' else -1
    o,n=sh(v['text'],lambda i:sg*(ord(key[i%len(key)])-97));return {'result':o,'letters':n}
def atbash(v):
    o=''.join(chr(ord('a')+25-(ord(c)-97)) if c.isascii() and c.islower() else chr(ord('A')+25-(ord(c)-65)) if c.isascii() and c.isupper() else c for c in v['text'])
    return {'result':o,'letters':sum(1 for c in v['text'] if c.isascii() and c.isalpha())}
NA="Alfa Bravo Charlie Delta Echo Foxtrot Golf Hotel India Juliett Kilo Lima Mike November Oscar Papa Quebec Romeo Sierra Tango Uniform Victor Whiskey Xray Yankee Zulu".split()
ND="Zero One Two Tree Fower Fife Six Seven Eight Niner".split()
def nato(v):
    w=[]
    for c in v['text'].lower():
        if 'a'<=c<='z':w.append(NA[ord(c)-97])
        elif '0'<=c<='9':w.append(ND[int(c)])
        elif c==' ':w.append('(space)')
    if not w:raise Bad()
    return {'result':' '.join(w),'words':len(w)}
def anag(v):
    cl=lambda t:re.sub(r'[^a-z0-9]','',t.lower());a=cl(v['a']);b=cl(v['b'])
    if not a or not b:raise Bad()
    from collections import Counter
    return {'anagram':'yes' if Counter(a)==Counter(b) else 'no','lena':len(a),'lenb':len(b)}
def nl(v):
    s=v['start'].strip()
    if not re.fullmatch(r'[0-9]{1,6}',s) or v['pad'] not in('zero','none'):raise Bad()
    st=int(s);L=v['text'].split('\n');w=len(str(st+len(L)-1)) if v['pad']=='zero' else 0
    return {'result':'\n'.join(str(st+i).zfill(w)+v['sep']+l for i,l in enumerate(L)),'lines':len(L)}
F={'caesar':caesar,'vig':vig,'atbash':atbash,'nato':nato,'anag':anag,'nl':nl}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
TX=['Hello, World!','Attack at dawn','','xyz XYZ','abc','The quick brown fox, 123.','é à ü','日本 text','a\nb','Zz Aa','  spaced  ','Call 911','abcdefghijklmnopqrstuvwxyz','ΑΒΓ']
for _ in range(100):
    add('caesar',{'text':random.choice(TX),'shift':random.choice(['3','0','13','26','-1','25','-25','100','-999','1000','x','','1.5']),'mode':random.choice(['enc','dec'])})
    add('vig',{'text':random.choice(TX),'key':random.choice(['lemon','a','Key','z','abc def','','k3y','LEMON']),'mode':random.choice(['enc','dec'])})
    add('atbash',{'text':random.choice(TX)})
    add('nato',{'text':random.choice(TX+['!!!','   ','0123456789'])})
for a,b in [('Dormitory','Dirty room'),('listen','Silent'),('abc','abd'),('','a'),('a!','!a'),('aab','abb'),('Astronomer','Moon starer'),('123','321'),('é','e'),('A','a')]:add('anag',{'a':a,'b':b})
for _ in range(60):
    w=''.join(random.choice('abc XYZ.!12') for _ in range(random.randint(0,12)));add('anag',{'a':w,'b':''.join(random.sample(w,len(w)))});add('anag',{'a':w,'b':''.join(random.choice('abc XYZ.!12') for _ in range(random.randint(0,12)))})
for _ in range(100):
    t='\n'.join(random.choice(['a','','line two','  x','é']) for _ in range(random.randint(1,12)))
    add('nl',{'text':t,'start':random.choice(['1','0','9','95','999999','1000000','x','','-1']),'sep':random.choice([': ','.',' ','','\t- ']),'pad':random.choice(['none','zero'])})
json.dump({'ca':ca},open('/tmp/pw/dev23-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
