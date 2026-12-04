import json,random,re,ipaddress
from urllib.parse import urlsplit
random.seed(55);ca=[]
def add(k,v,e):ca.append([k,v,e])
# ipv6
def r6():
    g=[random.choice([0,0,0,1,0xffff,random.randint(0,0xffff)]) for _ in range(8)]
    return g
def fmt(g,style):
    if style=='full':return ':'.join('%x'%x for x in g)
    if style=='pad':return ':'.join('%04x'%x for x in g)
    return str(ipaddress.IPv6Address(':'.join('%x'%x for x in g)))
def kind6(a):
    N=ipaddress.ip_network
    if a==ipaddress.IPv6Address('::'):return 'unspecified'
    if a==ipaddress.IPv6Address('::1'):return 'loopback'
    for n,k in [('ff00::/8','multicast'),('fe80::/10','link-local'),('fc00::/7','unique local'),('2001:db8::/32','documentation'),('::ffff:0:0/96','IPv4-mapped'),('2000::/3','global unicast')]:
        if a in N(n):return k
    return 'reserved'
def ipv6(s,p):
    a=ipaddress.IPv6Address(s);n=ipaddress.IPv6Network('%s/%d'%(a,p),strict=False)
    return {'expanded':a.exploded,'compressed':a.compressed,'network':'%s/%d'%(n.network_address.compressed,p),'first':n.network_address.compressed,'last':n.broadcast_address.compressed,'count':str(n.num_addresses),'kind':kind6(a)}
pre=['2001:db8::','fe80::','fc00::','fd12::','ff02::','::ffff:','2a00::','2000::','4000::','::','0:0:0:0:0:0:0:','100::']
for _ in range(200):
    g=r6()
    if random.random()<.7:
        p=random.choice(pre);base=ipaddress.IPv6Address(p+'0') if not p.endswith('::') else ipaddress.IPv6Address(p)
        x=int(base)|random.choice([0,1,random.getrandbits(random.choice([16,32,64]))])
        a=ipaddress.IPv6Address(x)
    else:a=ipaddress.IPv6Address(':'.join('%x'%v for v in g))
    s=random.choice([a.compressed,a.exploded,a.compressed.upper(),':'.join('%x'%int(h,16) for h in a.exploded.split(':'))]);p=random.choice([None,0,1,7,8,10,32,48,63,64,65,100,127,128])
    inp=s+('/%d'%p if p is not None else '')
    add('ipv6',{'addr':inp},ipv6(s,64 if p is None else p))
for s in ['::','::1','1::','::ffff:0:0','2001:db8::1','1:0:0:2:0:0:0:3','1:0:0:0:2:0:0:3','0:0:1:0:0:1:0:0','1:2:3:4:5:6:7::','::2:3:4:5:6:7:8']:
    for p in [None,64]:add('ipv6',{'addr':s+('' if p is None else '/%d'%p)},ipv6(s,64 if p is None else p))
for s in ['','abc','1::2::3','1:2:3:4:5:6:7','1:2:3:4:5:6:7:8:9',':1','1:','12345::','::g','1.2.3.4','::ffff:1.2.3.4','fe80::1%eth0','2001:db8::1/129','2001:db8::1/','2001:db8::1/-1','/64',':::','1:2:3:4:5:6:7:8::','::1:2:3:4:5:6:7:8']:add('ipv6',{'addr':s},'ERR')
# unicode
def uni(t):
    cps=[ord(c) for c in t];u8=t.encode('utf-8');u16=t.encode('utf-16-le')
    return {'chars':len(cps),'points':' '.join('U+%04X'%c for c in cps),'utf8len':len(u8),'utf8':' '.join('%02X'%b for b in u8),'utf16len':len(u16)//2,'utf16':' '.join('%04X'%(u16[i]|u16[i+1]<<8) for i in range(0,len(u16),2))}
samples=['A','Hi','é','e\u0301','日本語','😀','a😀b','\U0001F468\u200d\U0001F469\u200d\U0001F467','\u2028x','\u00a0','\U00010000\U0010FFFF','\uffff','\ud7ff','\ue000','Ω≈ç√∫','ﷺ','a\tb','a\nb']
for t in samples:add('unicode',{'text':t},uni(t))
for _ in range(100):
    t=''.join(chr(random.choice([random.randint(1,0x7f),random.randint(0x80,0x7ff),random.randint(0x800,0xd7ff),random.randint(0xe000,0xfffd),random.randint(0x10000,0x10ffff)])) for _ in range(random.randint(1,12)))
    if '\r' in t:t=t.replace('\r','x')
    add('unicode',{'text':t},uni(t))
add('unicode',{'text':''},'ERR');add('unicode',{'text':'a'*2001},'ERR');add('unicode',{'text':'a'*2000},uni('a'*2000))
# whitespace
WSM={' ':'\u00b7','\t':'\u2192','\n':'\u00b6\n','\u00a0':'\u00b0','\u200b':'[ZWSP]','\u3000':'[IDEOGRAPHIC SPACE]'}
def ws(t):
    return {'view':''.join(WSM.get(c,c) for c in t),'spaces':t.count(' '),'tabs':t.count('\t'),'lines':t.count('\n'),'nbsp':t.count('\u00a0'),'other':t.count('\u200b')+t.count('\u3000')}
for _ in range(80):
    t=''.join(random.choice(['a','b',' ',' ','\t','\n','\u00a0','\u200b','\u3000','é','😀','.']) for _ in range(random.randint(1,25)));add('ws',{'text':t},ws(t))
add('ws',{'text':''},'ERR')
# sqlmin
TOK=re.compile(r"""('(?:[^']|'')*'|"(?:[^"]|"")*")|(--[^\n]*|/\*.*?\*/)|(\s+)""",re.S)
def sqlmin(t):
    # unterminated detection
    out=[];pos=0;pieces=[]
    i=0
    # tokenise strictly
    while i<len(t):
        c=t[i]
        if c in '\'"':
            m=re.compile(r"'(?:[^']|'')*'" if c=="'" else r'"(?:[^"]|"")*"').match(t,i)
            if not m:return None
            pieces.append(('s',m.group()));i=m.end();continue
        m=re.compile(r'--[^\n]*').match(t,i)
        if m:pieces.append(('w',' '));i=m.end();continue
        if t.startswith('/*',i):
            j=t.find('*/',i+2)
            if j<0:return None
            pieces.append(('w',' '));i=j+2;continue
        m=re.compile(r'\s+').match(t,i)
        if m:pieces.append(('w',' '));i=m.end();continue
        j=i
        while j<len(t) and t[j] not in '\'"\n\t\r \f\v' and not t.startswith('--',j) and not t.startswith('/*',j) and not t[j].isspace():j+=1
        pieces.append(('t',t[i:j]));i=j
    s=''.join(p[1] for p in pieces)
    # collapse spaces outside strings: rebuild with markers
    res='';pend=False
    for k,x in pieces:
        if k=='w':pend=True;continue
        if pend and res and res[-1] not in ',();' and x[0] not in ',();':res+=' '
        pend=False;res+=x
    return res
def sm(t):
    r=sqlmin(t)
    if not t.strip():return 'ERR'
    if r is None:return 'ERR'
    return {'sql':r,'saved':len(t)-len(r),'length':len(r)}
fr=['SELECT','a',',','b','FROM','t','WHERE','x','=',"'a  b'",';','(',')','--c1\n','/* c2 */','\n','  ','"Col  1"',"'it''s'",'1','AND','y','>=','2']
for _ in range(200):
    t=''.join(random.choice(fr)+random.choice(['',' ','  ','\n','\t']) for _ in range(random.randint(1,14)));add('sqlmin',{'sql':t},sm(t))
for t in ["select 'abc","select \"abc",'select /* x','select 1 -- c','a/*c*/b','a--c\nb','  x  ','( a , b )',"'a' , 'b'","x = 'a' ;  y",'a /* ; */ ; b',"'/* not comment */' x","'-- no'"]:add('sqlmin',{'sql':t},sm(t))
add('sqlmin',{'sql':'  \n '},'ERR')
# github
def gh(u):
    u=u.strip();m=re.match(r'https?://(?:www\.)?github\.com/(.+)$',u,re.I)
    if not m:return 'ERR'
    r=re.split(r'[?#]',m.group(1))[0].rstrip('/');s=r.split('/')
    if len(s)<2:return 'ERR'
    owner=s[0];repo=re.sub(r'\.git$','',s[1])
    ok=re.compile(r'[A-Za-z0-9_.-]+$')
    if not ok.match(owner) or not ok.match(repo):return 'ERR'
    rest=s[2:];kind='repository';ref=path=raw=''
    if rest:
        k=rest[0]
        if k in('tree','blob') and len(rest)>=2:
            kind=k;ref=rest[1];path='/'.join(rest[2:])
            if k=='blob' and path:raw='https://raw.githubusercontent.com/%s/%s/%s/%s'%(owner,repo,ref,path)
        elif k in('issues','pull') and len(rest)>1 and rest[1].isdigit() and rest[1].isascii():
            kind='issue' if k=='issues' else 'pull request';ref=rest[1];path='/'.join(rest[2:])
        elif k=='commit' and len(rest)>1 and re.fullmatch(r'[0-9a-fA-F]{7,40}',rest[1]):
            kind='commit';ref=rest[1];path='/'.join(rest[2:])
        elif k=='releases' and len(rest)>2 and rest[1]=='tag' and rest[2]:
            kind='release';ref=rest[2];path='/'.join(rest[3:])
        else:kind='other';path='/'.join(rest)
    return {'owner':owner,'repo':repo,'kind':kind,'ref':ref,'path':path,'clone':'https://github.com/%s/%s.git'%(owner,repo),'raw':raw}
us=['https://github.com/octocat/hello-world','https://github.com/octocat/hello-world/','http://www.github.com/a/b.git','https://github.com/a/b/tree/main','https://github.com/a/b/tree/main/src/lib','https://github.com/a/b/blob/v1.2/src/app.js','https://github.com/a/b/blob/main','https://github.com/a/b/issues/42','https://github.com/a/b/pull/7/files','https://github.com/a/b/issues','https://github.com/a/b/issues/abc','https://github.com/a/b/commit/abc1234','https://github.com/a/b/commit/zzz','https://github.com/a/b/releases/tag/v1.0.0','https://github.com/a/b/releases','https://github.com/a/b/wiki/Home','https://GitHub.com/A/B?tab=readme#top','https://github.com/a/b/blob/main/x.md?plain=1#L10','https://github.com/a','https://github.com/','https://gitlab.com/a/b','https://github.com/a b/c','https://github.com/a/b/blob/main/a%20b.txt',' https://github.com/a/b ','https://github.com/a/b.git/tree/x','https://github.com/orgs/foo/people']
for u in us:add('gh',{'url':u},gh(u))
json.dump({'tx':[],'ca':ca},open('/tmp/pw/util5-cases.json','w'),ensure_ascii=False);print(len(ca))
