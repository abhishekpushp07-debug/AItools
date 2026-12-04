import json,random,re
random.seed(30);ca=[]
class Bad(Exception):pass
J=lambda s:json.dumps(s,ensure_ascii=False)
def parse(v):
    url=v['url'].strip()
    if not re.fullmatch(r'https?://\S+',url):raise Bad()
    m=v['method']
    if m not in ('GET','POST','PUT','PATCH','DELETE'):raise Bad()
    hs=[];seen=set()
    for raw in v['headers'].split('\n'):
        l=raw.strip()
        if l=='':continue
        if ':' not in l:raise Bad()
        n,x=l.split(':',1);n=n.strip();x=x.strip()
        if not re.fullmatch(r'[A-Za-z0-9-]+',n) or x=='':raise Bad()
        if n.lower() in seen:raise Bad()
        seen.add(n.lower());hs.append((n,x))
    b=v['body']
    if m=='GET' and b.strip()!='':raise Bad()
    return url,m,hs,(None if b.strip()=='' else b)
def curl(v):
    u,m,hs,b=parse(v);q=lambda s:"'"+s.replace("'","'\\''")+"'"
    L=['curl'+('' if m=='GET' else ' -X '+m)+' '+q(u)]+['  -H '+q(n+': '+x) for n,x in hs]
    if b is not None:L.append('  -d '+q(b))
    return {'code':' \\\n'.join(L),'lines':len(L)}
def fetchg(v):
    u,m,hs,b=parse(v)
    L=['fetch(%s, {'%J(u),'  method: %s%s'%(J(m),',' if hs or b is not None else '')]
    if hs:
        L.append('  headers: {')
        for i,(n,x) in enumerate(hs):L.append('    %s: %s%s'%(J(n),J(x),',' if i<len(hs)-1 else ''))
        L.append('  }'+(',' if b is not None else ''))
    if b is not None:L.append('  body: '+J(b))
    L.append('});');return {'code':'\n'.join(L),'lines':len(L)}
def axg(v):
    u,m,hs,b=parse(v);p=['  method: '+J(m.lower()),'  url: '+J(u)]
    if hs:p.append('  headers: {\n'+',\n'.join('    %s: %s'%(J(n),J(x)) for n,x in hs)+'\n  }')
    if b is not None:p.append('  data: '+J(b))
    c='axios({\n'+',\n'.join(p)+'\n});';return {'code':c,'lines':c.count('\n')+1}
F={'curl':curl,'fetchg':fetchg,'axg':axg}
URLS=['https://api.example.com/items','http://localhost:3000/a?b=1&c=2',"https://x.io/it's",'ftp://x.io','https://a b.com','https://é.example/ü']
HS=['Content-Type: application/json','Authorization: Bearer abc.def\nAccept: */*','','  X-Id :  42  \n\n','Bad header','X-A: 1\nx-a: 2','Name:','Q: "quoted" it\'s',': v']
BD=['','{"a":1}',"it's \"x\" \\ \n tab\t é 😀",'   ','x']
for _ in range(300):
    v={'method':random.choice(['GET','POST','PUT','PATCH','DELETE','POST','POST','TRACE']),'url':random.choice(URLS[:3]*3+URLS),'headers':random.choice(HS[:4]*3+HS),'body':random.choice(BD)}
    for k,f in F.items():
        try:e=f(v)
        except Bad:e='ERR'
        ca.append([k,v,e])
json.dump({'ca':ca},open('/tmp/pw/dev30-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
