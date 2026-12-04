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
def httpie(v):
    u,m,hs,b=parse(v);q=lambda s:"'"+s.replace("'","'\\''")+"'"
    L=['http '+m+' '+q(u)]+['  '+q(n+':'+x) for n,x in hs]
    if b is not None:L.append('  --raw '+q(b))
    return {'code':' \\\n'.join(L),'lines':len(L)}
F={'httpie':httpie}
URLS=['https://api.example.com/items','http://localhost:3000/a?b=1&c=2',"https://x.io/it's",'ftp://x.io','https://a b.com','https://é.example/ü']
HS=['Content-Type: application/json','Authorization: Bearer abc.def\nAccept: */*','','  X-Id :  42  \n\n','Bad header','X-A: 1\nx-a: 2','Name:','Q: "quoted" it\'s',': v']
BD=['','{"a":1}',"it's \"x\" \\ \n tab\t é 😀",'   ','x']
for _ in range(400):
    v={'method':random.choice(['GET','POST','PUT','PATCH','DELETE','POST','POST','TRACE']),'url':random.choice(URLS[:3]*3+URLS),'headers':random.choice(HS[:4]*3+HS),'body':random.choice(BD)}
    for k,f in F.items():
        try:e=f(v)
        except Bad:e='ERR'
        ca.append([k,v,e])
json.dump({'ca':ca},open('/tmp/pw/dev31-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
