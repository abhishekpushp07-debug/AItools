import json,random,re,csv,io
random.seed(5);tx=[];ca=[]
KEYS=['a','b','name','user name','1x','items','list','x-y','id','Z','data','_u','$s','ünï']
STR=['','x','hello world',"O'Neil",'say "hi"','日本','a,b','line\nbreak','é','back\\slash']
def val(d):
    r=random.random()
    if d<=0 or r<.5:
        return random.choice([random.randint(-50,500),random.randint(0,3),round(random.uniform(-9,9),2) if random.random()<.5 else 7,random.choice(STR),True,False,None])
    if r<.78:return {random.choice(KEYS):val(d-1) for _ in range(random.randint(0,4))}
    return [val(d-1) for _ in range(random.randint(0,4))]
def dump(v,**k):return json.dumps(v,ensure_ascii=False,**k)
def cj(v):return json.dumps(v,ensure_ascii=False,separators=(',',':'))
def fix(v):
    # avoid floats that are integral (1.0) since JSON.parse merges them with ints
    if isinstance(v,float) and v==int(v):return int(v)
    if isinstance(v,dict):return {k:fix(x) for k,x in v.items()}
    if isinstance(v,list):return [fix(x) for x in v]
    return v
def gv(d):return fix(val(d))
# jsonpath
def jp(doc,p):
    if p[0]!='$':raise ValueError
    cur=[doc];i=1
    while i<len(p):
        r=p[i:]
        m=re.match(r'\.\*',r)
        if m:cur=[y for v in cur for y in (v if isinstance(v,list) else list(v.values()) if isinstance(v,dict) else [])];i+=2;continue
        m=re.match(r'\.([A-Za-z0-9_]+)',r)
        if m:k=m.group(1);cur=[v[k] for v in cur if isinstance(v,dict) and k in v];i+=len(m.group(0));continue
        m=re.match(r'\[\*\]',r)
        if m:cur=[y for v in cur for y in (v if isinstance(v,list) else list(v.values()) if isinstance(v,dict) else [])];i+=3;continue
        m=re.match(r'\[(\d+)\]',r)
        if m:n=int(m.group(1));cur=[v[n] for v in cur if isinstance(v,list) and n<len(v)];i+=len(m.group(0));continue
        m=re.match(r'''\[(?:'([^']*)'|"([^"]*)")\]''',r)
        if m:k=m.group(1) if m.group(1) is not None else m.group(2);cur=[v[k] for v in cur if isinstance(v,dict) and k in v];i+=len(m.group(0));continue
        raise ValueError
    return dump(cur,indent=2)
PATHS=['$','$.a','$.b','$.name','$.items[0]','$.items[*]','$.list[*].a','$.*','$[*]','$[0]','$[1]','$["a"]',"$['name']",'$.data.a','$.data[*].id','$[*].a','$[*].name','$.id','$.items.*.a','$.x-y']
for _ in range(250):
    v=gv(3);p=random.choice(PATHS)
    try:e=jp(v,p)
    except ValueError:e=None
    tx.append(['jpath',dump(v),{'path':p},e])
for p in ['','a.b','$..a','$.','$[','$[-1]','$.a b','$[1.5]']:
    v={'a':{'b':1},'c':[1,2]}
    try:e=jp(v,p or '$') if p else jp(v,'$')
    except ValueError:e=None
    tx.append(['jpath',dump(v),{'path':p},e])
tx.append(['jpath','{bad',{'path':'$'},None]);tx.append(['jpath','',{'path':'$'},None])
# typescript
def pas(s):
    p=re.findall(r'[A-Za-z0-9]+',s)
    if not p:return 'Item'
    r=''.join(x[0].upper()+x[1:] for x in p);return '_'+r if r[0].isdigit() else r
ID=re.compile(r'^[A-Za-z_$][A-Za-z0-9_$]*$')
def qk(k):return k if ID.match(k) else json.dumps(k,ensure_ascii=False)
def topu(s):
    d=0
    for i,c in enumerate(s):
        if c=='(':d+=1
        elif c==')':d-=1
        elif d==0 and s.startswith(' | ',i):return True
    return False
def ts(v,rootname):
    root=pas(rootname or 'Root');used=set();L=[]
    def uniq(n):
        if n not in used:used.add(n);return n
        k=2
        while n+str(k) in used:k+=1
        used.add(n+str(k));return n+str(k)
    def iface(name,objs):
        nm=uniq(name);idx=len(L);L.append(None);keys=[]
        for o in objs:
            for k in o:
                if k not in keys:keys.append(k)
        lines=[]
        for k in keys:
            vals=[o[k] for o in objs if k in o];opt=any(k not in o for o in objs)
            lines.append('  '+qk(k)+('?' if opt else '')+': '+tyof(vals,pas(k))+';')
        L[idx]=('interface %s {\n%s\n}'%(nm,'\n'.join(lines))) if lines else 'interface %s {}'%nm
        return nm
    def tyof(vals,name):
        pr=[]
        for x in vals:
            k='null' if x is None else 'string' if isinstance(x,str) else 'boolean' if isinstance(x,bool) else 'number' if isinstance(x,(int,float)) else None
            if k and k not in pr:pr.append(k)
        objs=[x for x in vals if isinstance(x,dict)];arrs=[x for x in vals if isinstance(x,list)];parts=pr[:]
        if objs:parts.append(iface(name,objs))
        if arrs:
            el=[y for a in arrs for y in a];inner=tyof(el,name) if el else 'any'
            if topu(inner):inner='('+inner+')'
            parts.append(inner+'[]')
        return ' | '.join(parts)
    if isinstance(v,dict):iface(root,[v]);return '\n\n'.join(L)
    t=tyof([v],root+'Item' if isinstance(v,list) else root);L.append('type %s = %s;'%(root,t));return '\n\n'.join(L)
for _ in range(250):
    v=gv(4)
    nm=random.choice(['','Root','Data','my type','9lives','x'])
    tx.append(['ts',dump(v),{'name':nm},ts(v,nm)])
tx.append(['ts','{bad',{'name':''},None])
# sql
def qi(s):return '"'+s.replace('"','""')+'"'
def sq(s):return "'"+s.replace("'","''")+"'"
def sql(v,table):
    if isinstance(v,dict):v=[v]
    if not isinstance(v,list) or not v or not all(isinstance(r,dict) for r in v):return None
    tb=qi(table.strip() or 'my_table');cols=[]
    for r in v:
        for k in r:
            if k not in cols:cols.append(k)
    if not cols:return None
    def ty(c):
        x=[r[c] for r in v if c in r and r[c] is not None]
        if not x:return 'TEXT'
        if all(isinstance(z,bool) for z in x):return 'BOOLEAN'
        if all(isinstance(z,(int,float)) and not isinstance(z,bool) for z in x):return 'INTEGER' if all(isinstance(z,int) for z in x) else 'REAL'
        return 'TEXT'
    def lit(z):
        if z is None:return 'NULL'
        if isinstance(z,bool):return 'TRUE' if z else 'FALSE'
        if isinstance(z,(int,float)):return repr(z)
        if isinstance(z,str):return sq(z)
        return sq(cj(z))
    out=['CREATE TABLE %s (\n%s\n);'%(tb,',\n'.join('  %s %s'%(qi(c),ty(c)) for c in cols)),'']
    for r in v:out.append('INSERT INTO %s (%s) VALUES (%s);'%(tb,', '.join(map(qi,cols)),', '.join(lit(r.get(c)) for c in cols)))
    return '\n'.join(out)
for _ in range(250):
    r=random.random()
    if r<.8:v=[{k:val2 for k,val2 in ((random.choice(KEYS[:8]),gv(1)) for _ in range(random.randint(0,4)))} for _ in range(random.randint(0,5))]
    else:v=gv(2)
    tb=random.choice(['','people','my "t"',' x '])
    tx.append(['tosql',dump(v),{'table':tb},sql(v,tb)])
# csv
CELLS=['a','b c',' pad ','','x,y','say "hi"','multi\nline','1','日本','  ','é','a ']
def wr(r):
    s=io.StringIO();csv.writer(s,lineterminator='\n').writerow(r);return s.getvalue()[:-1]
def csvc(t,tr,bl,dp):
    rows=list(csv.reader(io.StringIO(t,newline='')))
    if tr:rows=[[c.strip(' \t') for c in r] for r in rows]
    if bl:rows=[r for r in rows if any(c!='' for c in r)]
    if dp:
        seen=set();o=[]
        for r in rows:
            k=tuple(r)
            if k in seen:continue
            seen.add(k);o.append(r)
        rows=o
    return '\n'.join(wr(r) for r in rows)
for _ in range(120):
    n=random.randint(0,3);rows=[]
    for _ in range(random.randint(0,8)):
        rows.append([] if random.random()<.12 else [random.choice(CELLS) for _ in range(n+2)])
    if random.random()<.4 and rows:rows.append(list(random.choice(rows)) if rows[0] else [])
    qa=random.random()<.3
    s=io.StringIO();w=csv.writer(s,lineterminator='\n',quoting=csv.QUOTE_ALL if qa else csv.QUOTE_MINIMAL)
    for r in rows:w.writerow(r)
    t=s.getvalue()
    if random.random()<.5:t=t.rstrip('\n')
    if any(len(r)==0 for r in rows) and qa:continue
    for tr in (0,1):
        for bl in (0,1):
            for dp in (0,1):
                try:e=csvc(t,tr,bl,dp)
                except Exception:continue
                tx.append(['csvclean',t,{'trim':bool(tr),'blank':bool(bl),'dupes':bool(dp)},e])
tx.append(['csvclean','a,"b',{},None])
# diff
def diff(a,b):
    L=[];c=[0,0,0]
    P=lambda p,k:p+('.'+k if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',k) else '['+json.dumps(k,ensure_ascii=False)+']')
    def w(x,y,p):
        if isinstance(x,dict) and isinstance(y,dict):
            for k in x:
                if k not in y:L.append('- '+P(p,k)+': '+cj(x[k]));c[1]+=1
                else:w(x[k],y[k],P(p,k))
            for k in y:
                if k not in x:L.append('+ '+P(p,k)+': '+cj(y[k]));c[0]+=1
            return
        if isinstance(x,list) and isinstance(y,list):
            for i in range(max(len(x),len(y))):
                if i<len(x) and i<len(y):w(x[i],y[i],p+'[%d]'%i)
                elif i>=len(y):L.append('- %s[%d]: %s'%(p,i,cj(x[i])));c[1]+=1
                else:L.append('+ %s[%d]: %s'%(p,i,cj(y[i])));c[0]+=1
            return
        if cj(x)!=cj(y):L.append('~ %s: %s -> %s'%(p,cj(x),cj(y)));c[2]+=1
    w(a,b,'$');return {'added':c[0],'removed':c[1],'changed':c[2],'diff':'\n'.join(L) if L else 'No differences'}
def mut(v):
    if isinstance(v,dict):
        d=dict(v)
        for k in list(d):
            r=random.random()
            if r<.15:del d[k]
            elif r<.4:d[k]=mut(d[k])
        if random.random()<.3:d[random.choice(KEYS)]=gv(1)
        return d
    if isinstance(v,list):
        l=[mut(x) if random.random()<.4 else x for x in v]
        if random.random()<.3:l.append(gv(1))
        if l and random.random()<.2:l.pop()
        return l
    return gv(1) if random.random()<.4 else v
for _ in range(250):
    a=gv(3);b=mut(a) if random.random()<.8 else gv(3)
    ca.append(['jdiff',{'a':dump(a),'b':dump(b)},diff(a,b)])
ca.append(['jdiff',{'a':'{"a":1}','b':'{"a":1}'},{'added':0,'removed':0,'changed':0,'diff':'No differences'}])
ca.append(['jdiff',{'a':'{"a":true}','b':'{"a":1}'},{'added':0,'removed':0,'changed':1,'diff':'~ $.a: true -> 1'}])
ca.append(['jdiff',{'a':'{bad','b':'{}'},'ERR']);ca.append(['jdiff',{'a':'{}','b':''},'ERR'])
json.dump({'tx':tx,'ca':ca},open('/tmp/pw/data3-cases.json','w'),ensure_ascii=False);print(len(tx),len(ca))
