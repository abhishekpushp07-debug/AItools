import json,random,csv,io,re,math
random.seed(66);ca=[]
DL={'comma':',','semicolon':';','tab':'\t','pipe':'|'}
class Bad(Exception):pass
def parse(t,d):
    try:
        rows=[r for r in csv.reader(io.StringIO(t,newline=''),delimiter=d,strict=True) if r!=[]]
    except csv.Error:raise Bad()
    return rows
def q(f,d):return '"'+f.replace('"','""')+'"' if (d in f or '"' in f or '\n' in f or '\r' in f) else f
def ser(rows,d):return '\n'.join(d.join(q(x,d) for x in r) for r in rows)
def load(v):
    t=v['csv']
    if not t.strip():raise Bad()
    rows=parse(t,DL[v['delim']])
    if not rows:raise Bad()
    return rows,DL[v['delim']]
def col(h,x):
    s=x.strip()
    if re.fullmatch(r'[0-9]+',s):
        k=int(s)
        if k<1 or k>len(h):raise Bad()
        return k-1
    if s not in h:raise Bad()
    return h.index(s)
def pad(rows,w):return [r+['']*(w-len(r)) if len(r)<w else r for r in rows]
NUM=re.compile(r'-?[0-9]+(\.[0-9]+)?\Z')
def valid(v):
    rows,d=load(v);w=len(rows[0]);bad=0
    for i in range(1,len(rows)):
        if len(rows[i])!=w:bad=i+1;break
    return {'rows':len(rows)-1,'columns':w,'consistent':'no' if bad else 'yes','badrow':bad}
def sortf(v):
    rows,d=load(v);h=rows[0];c=col(h,v['col']);body=rows[1:];fl=v['filter'].lower()
    key=lambda r:r[c] if c<len(r) else ''
    if fl:body=[r for r in body if fl in key(r).lower()]
    o=v['order']
    if o in('asc','desc'):
        rev=o=='desc'
        if v['mode']=='number':
            A=[r for r in body if NUM.match(key(r).strip())];B=[r for r in body if not NUM.match(key(r).strip())]
            A=sorted(A,key=lambda r:float(key(r)),reverse=rev);body=A+B
        else:body=sorted(body,key=key,reverse=rev)
    return {'csv':ser([h]+body,d),'rows':len(body)}
def split(v):
    rows,d=load(v);h=rows[0];c=col(h,v['col']);sep=v['sep']
    if not sep:raise Bad()
    P=pad(rows,len(h));parts=[r[c].split(sep) for r in P[1:]];N=max([1]+[len(p) for p in parts])
    names=['%s %d'%(h[c],k) for k in range(1,N+1)]
    out=[P[0][:c]+names+P[0][c+1:]]
    for r,p in zip(P[1:],parts):out.append(r[:c]+p+['']*(N-len(p))+r[c+1:])
    return {'csv':ser(out,d),'parts':N}
def merge(v):
    rows,d=load(v);h=rows[0];P=pad(rows,len(h));ix=[col(h,x) for x in v['cols'].split(',')]
    if len(ix)<2:raise Bad()
    nm=v['name'] or 'Merged';drop=set(ix) if v['keep']=='no' else set()
    out=[]
    for i,r in enumerate(P):
        base=[x for k,x in enumerate(r) if k not in drop]
        out.append(base+[nm if i==0 else v['join'].join(r[k] for k in ix)])
    return {'csv':ser(out,d),'columns':len(out[0])}
def missing(v):
    rows,d=load(v);h=rows[0]
    if len(rows)<2:raise Bad()
    P=pad(rows,len(h))[1:];cnt=[sum(1 for r in P if r[k].strip()=='') for k in range(len(h))]
    return {'report':'\n'.join('%s: %d empty (%d%%)'%(x,cnt[k],100*cnt[k]//len(P)) for k,x in enumerate(h)),'empty':sum(cnt),'rows':len(P)}
F={'valid':valid,'sortf':sortf,'split':split,'merge':merge,'missing':missing}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
words=['Ann','Bob','cy','Dee','éclair','zed','Ann Lee','Bob Ray Cox','a,b','say "hi"','line\nbreak','','  ','10','2','-3.5','1.25','007','abc','x-y-z','Paris','new york']
def rcsv(d,ncol=None,nrow=None):
    ncol=ncol or random.randint(1,5);nrow=nrow if nrow is not None else random.randint(0,7)
    hdr=[random.choice(['name','city','age','first','last','n1','x y','Col'])+('' if i==0 else str(i)) for i in range(ncol)]
    rows=[hdr]+[[random.choice(words) for _ in range(ncol if random.random()>.1 else random.randint(1,ncol+1))] for _ in range(nrow)]
    return rows
def ser_in(rows,d,eol='\n'):
    return eol.join(d.join(q(x,d) for x in r) for r in rows)+random.choice(['','\n'])
for _ in range(60):
    nm=random.choice(list(DL));d=DL[nm];rows=rcsv(d);t=ser_in(rows,d,random.choice(['\n','\r\n']))
    if random.random()<.2:t=t.replace('\n','\n\n',1)
    add('valid',{'csv':t,'delim':nm})
    h=rows[0];cn=random.choice([h[0],'1',str(len(h)),'zzz','0',str(len(h)+1)])
    add('sortf',{'csv':t,'delim':nm,'col':cn,'filter':random.choice(['','a','AN','1','zz']),'order':random.choice(['none','asc','desc']),'mode':random.choice(['text','number'])})
    add('split',{'csv':t,'delim':nm,'col':cn,'sep':random.choice([' ','-',',','ab','x'])})
    add('merge',{'csv':t,'delim':nm,'cols':random.choice([h[0]+','+h[-1],'1,2','1,1','2',' 1 , 2 ,'+str(len(h)),'1,9']),'join':random.choice([' ','','-','; ']),'name':random.choice(['','Full','a b']),'keep':random.choice(['yes','no'])})
    add('missing',{'csv':t,'delim':nm})
base='name,age\nAnn,10\nBob,2\nCy,x\nDee,-3.5\nEd,\nFay,10\n'
for o in['asc','desc']:
    for m in['text','number']:add('sortf',{'csv':base,'delim':'comma','col':'age','filter':'','order':o,'mode':m})
for t in ['','  \n','a,b\n"x','a,b\n"x"y,2','a,b\n1,2,3','"a\nb",c\n1,2','a\r\nb','a;b\n1;2','"a""b",c\n"",d']:
    for k,v in [('valid',{}),('sortf',{'col':'1','filter':'','order':'asc','mode':'text'}),('missing',{}),('split',{'col':'1','sep':','}),('merge',{'cols':'1,1','join':'','name':'','keep':'no'})]:
        for dn in ['comma']:add(k,dict(v,csv=t,delim=dn))
add('valid',{'csv':'a,b\n1,2','delim':'pipe'});add('valid',{'csv':'a|b\n1|2\n3','delim':'pipe'})
json.dump({'tx':[],'ca':ca},open('/tmp/pw/util6-cases.json','w'),ensure_ascii=False);print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
