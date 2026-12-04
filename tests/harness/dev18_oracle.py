import json,random,re,datetime
random.seed(18);ca=[]
class Bad(Exception):pass
import struct,math
def jsnum(x):
    if math.isinf(x):return 'Infinity' if x>0 else '-Infinity'
    if x==0:return '0'
    r=repr(x)
    if x==int(x) and abs(x)<1e21:
        from decimal import Decimal
        return format(Decimal(repr(x)),'f').split('.')[0]
    m=re.match(r'^(-?[0-9.]+)e([+-])0*([0-9]+)$',r)
    if m:
        e=int(m.group(3))*(1 if m.group(2)=='+' else -1);mant=m.group(1)
        if -7<e<21:
            from decimal import Decimal
            return format(Decimal(r),'f')
        return '%se%s%d'%(mant.replace('.0','') if mant.endswith('.0') else mant,'+' if e>0 else '-',abs(e))
    return r
def twos(v):
    bits=int(v['bits']);t=v['value'].strip()
    if not re.fullmatch(r'-?[0-9]+',t):raise Bad()
    n=int(t)
    if not(-(1<<(bits-1))<=n<(1<<(bits-1))):raise Bad()
    u=n&((1<<bits)-1)
    return {'binary':format(u,'0%db'%bits),'hex':format(u,'0%dX'%(bits//4)),'unsigned':str(u)}
def ieee(v):
    t=v['value'].strip()
    if not re.fullmatch(r'[+-]?([0-9]+\.?[0-9]*|\.[0-9]+)([eE][+-]?[0-9]+)?',t):raise Bad()
    x=float(t)
    try:b32=struct.pack('>f',x)
    except OverflowError:b32=struct.pack('>f',math.copysign(math.inf,x))
    r32=struct.unpack('>f',b32)[0]
    return {'f32':b32.hex().upper(),'f64':struct.pack('>d',x).hex().upper(),'f32value':jsnum(r32),'f64value':jsnum(x)}
GI={"node":["node_modules/","npm-debug.log*","yarn-error.log*",".npm/","dist/","coverage/"],"python":["__pycache__/","*.py[cod]",".venv/","venv/","*.egg-info/",".pytest_cache/","build/"],"java":["*.class","*.jar","*.war","target/","hs_err_pid*"],"macos":[".DS_Store",".AppleDouble",".LSOverride","._*"],"windows":["Thumbs.db","ehthumbs.db","Desktop.ini","$RECYCLE.BIN/"],"jetbrains":[".idea/","*.iml","out/"],"vscode":[".vscode/*","!.vscode/settings.json","*.code-workspace"],"env":[".env",".env.*","!.env.example"]}
def gi(v):
    ns=[x.strip().lower() for x in v['list'].split(',') if x.strip()!='']
    if not ns:raise Bad()
    out=[]
    for n in ns:
        if n not in GI:raise Bad()
        if n not in out:out.append(n)
    t='\n\n'.join('# %s\n%s'%(n,'\n'.join(GI[n])) for n in out)
    return {'text':t,'sections':len(out),'lines':t.count('\n')+1}
F={'twos':twos,'ieee':ieee,'gi':gi}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
for _ in range(200):
    bits=random.choice([8,16,32,64]);lo=-(1<<(bits-1));hi=(1<<(bits-1))-1
    n=random.choice([lo,hi,lo-1,hi+1,0,-1,1,random.randint(lo,hi),random.randint(lo,hi)>>random.randint(0,bits-1)])
    t=str(n)
    if random.random()<.1:t=random.choice(['','-','1.5','abc',' 7 ','+5','00012','-0'])
    add('twos',{'value':t,'bits':str(bits)})
fl=['0','0.1','-0.1','1','1.5','3.14159','1e10','1e-10','1e38','3.5e38','1e39','1e308','1e309','5e-324','1e-46','1.4e-45','16777217','0.30000000000000004','123456789.123','-2.5e-3','.5','5.','+7','1e21','1e-7','1e-6','123456789012345678901','abc','','1e','0x10','NaN','-0']
for _ in range(200):
    add('ieee',{'value':random.choice(fl) if random.random()<.5 else random.choice(['','-'])+repr(random.uniform(-1,1)*10**random.randint(-30,30))})
names=list(GI)+['bogus','Node',' python ','']
for _ in range(80):
    add('gi',{'list':','.join(random.choice(names) for _ in range(random.randint(0,5)))})
json.dump({'ca':ca},open('/tmp/pw/dev18-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))

