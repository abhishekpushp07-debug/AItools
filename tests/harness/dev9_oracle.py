import json,random,re,csv,io
random.seed(99);ca=[]
def add(k,v,e):ca.append([k,v,e])
rows=list(csv.reader(io.StringIO(open('/tmp/iana_http.txt').read().split('Value,Description,Reference',1)[1].lstrip(' \n'))))
iana={}
for r in rows:
    if not r or not re.fullmatch(r'\d{3}',r[0].strip()):continue
    d=r[1].strip()
    if d.startswith('(') or 'TEMPORARY' in d or 'OBSOLETED' in d or d=='Unassigned':continue
    iana[int(r[0])]=d
# Page list = codes we decided to include (written independently of the page file)
INCLUDE=list(range(100,104))+list(range(200,209))+[226]+[300,301,302,303,304,305,307,308]+list(range(400,418))+[421,422,423,424,425,426,428,429,431,451]+list(range(500,509))+[511]
CL={1:'Informational',2:'Success',3:'Redirection',4:'Client error',5:'Server error'}
names={c:iana[c] for c in INCLUDE}
def look(q):
    q=q.strip()
    if not q:return 'ERR'
    if re.fullmatch(r'[0-9]{3}',q):
        c=int(q);return {'code':c,'name':names[c],'cls':CL[c//100]} if c in names else 'ERR'
    if len(q)<2:return 'ERR'
    s=q.lower()
    for c in INCLUDE:
        if s in names[c].lower():return {'code':c,'name':names[c],'cls':CL[c//100]}
    return 'ERR'
for c in range(0,1000):add('http',{'q':str(c).zfill(3)},look(str(c).zfill(3)))
for q in['gateway','timeout','not found','NOT','ok','unauth','teapot','too','Locked','  404  ','4040','40','abc zzz','','x','payment','legal','early','continue','proxy','Request','content','uri','upgrade','loop','storage','network','e','Ok',' 200','2 0 0','0404','-404','١٢٣']:add('http',{'q':q},look(q))
json.dump({'tx':[],'ca':ca},open('/tmp/pw/dev9-cases.json','w'),ensure_ascii=False)
print(len(ca),sum(c[2]=='ERR' for c in ca),len(INCLUDE))
