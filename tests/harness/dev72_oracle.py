import json,random,re
random.seed(72)
FORB="accept-charset accept-encoding access-control-request-headers access-control-request-method connection content-length cookie cookie2 date dnt expect host keep-alive origin referer te trailer transfer-encoding upgrade via".split()
METHODS="GET POST PUT PATCH DELETE HEAD OPTIONS".split()
NAME=re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")
CTRL=re.compile('[\x00-\x08\x0a-\x1f\x7f]')
def parse(t):
    out=[]
    for i,l in enumerate(re.split(r'\r?\n',t)):
        if not l.strip():continue
        k=l.find(':')
        if k<1:return {"error":f"Line {i+1} is not a header (use Name: value)"}
        n=l[:k].strip();v=l[k+1:].strip()
        if not NAME.match(n):return {"error":f"Line {i+1} has an invalid header name"}
        if CTRL.search(v):return {"error":f"Line {i+1} has an invalid header value"}
        ln=n.lower()
        if ln in FORB or ln.startswith('proxy-') or ln.startswith('sec-'):return {"error":f"The header {n} cannot be set by a browser"}
        out.append([n,v])
    return {"headers":out}
def validate(m,u,h,b):
    if not re.match(r'^https?://\S+$',u,re.I):return {"error":"URL must start with http:// or https://"}
    from urllib.parse import urlparse
    if not urlparse(u).netloc or urlparse(u).netloc.startswith(':'):return {"error":"That URL is not valid"}
    if m not in METHODS:return {"error":"Unknown method"}
    r=parse(h)
    if "error" in r:return r
    if m in("GET","HEAD") and b!="":return {"error":"GET and HEAD requests cannot have a body"}
    return r
U=["https://api.example.com/items","http://localhost:3000/a?b=c","ftp://x.com","example.com","http://","https://exa mple.com","HTTPS://UPPER.example/x","http://127.0.0.1:8099/echo"]
HT=["","X-Test: 1","X-A: b\nX-C: d:e","bad line","Cookie: a=b","X-A: 1\nHost: x","Proxy-Authorization: z","Sec-Fetch-Mode: cors","Bad Name: v","X-V: a\x01b","\n\nX-Z:  spaced  \n","Authorization: Bearer abc\r\nContent-Type: application/json",":novalue","X-A:","Origin: http://a","X-Ok: 1\nUser-Agent: x"]
BD=["","{}","hello","  "]
D={"validate":[]}
for _ in range(200):
    m=random.choice(METHODS*3+["FETCH","get"]);u=random.choice(U[:2]*3+U);h=random.choice(HT);b=random.choice(BD)
    D["validate"].append({"a":[m,u,h,b],"out":validate(m,u,h,b)})
json.dump(D,open('/tmp/pw/dev72-cases.json','w'))
print(sum('error' in c['out'] for c in D['validate']),len(D['validate']))
