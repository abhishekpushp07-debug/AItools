import json,random
random.seed(38);D=json.load(open('/tmp/pw/dev38-data.json'));ca=[]
def hdr(n):
    q=n.strip().lower()
    if q=='':return 'ERR'
    for h in D['H']:
        if h[0].lower()==q:return {'name':h[0],'kind':h[1],'meaning':h[2],'example':h[3]}
    return 'ERR'
def git(t):
    for g in D['G']:
        if g[0]==t:return {'what':g[1],'command':g[2]}
    return 'ERR'
for h in D['H']:
    for n in (h[0],h[0].upper(),' '+h[0].lower()+' '):ca.append(['hdr',{'name':n},hdr(n)])
for n in ['','  ','X-Nope','content type','Content-Type:']:ca.append(['hdr',{'name':n},hdr(n)])
for g in D['G']:ca.append(['git',{'task':g[0]},git(g[0])])
for t in ['','nope','NEW-BRANCH']:ca.append(['git',{'task':t},git(t)])
json.dump({'ca':ca},open('/tmp/pw/dev38-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
