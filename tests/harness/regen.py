import json,sys
T=json.load(open('/tmp/pw/tools.json'));I=json.load(open('/tmp/pw/i18n.json'))
out={}
for l in ['hi','es','fr','de','pt','ar']:
    d={}
    nm=lambda t:I['names'][l].get(t['name'],t['name'])
    for q in sorted({nm(t) for t in T}):
        w=q.lower().split()
        d[q]=[t['id'] for t in T if all(x in (t['name']+' '+nm(t)+' '+t['desc']+' '+t['cat']).lower() for x in w)]
    out[l]=d
json.dump({'cases':out,'tools':T},open('/tmp/pw/i3-cases.json','w'),ensure_ascii=False)
D=json.load(open('/tmp/pw/ixr.json'));exp={}
for q in D['qs']:
    w=q.lower().split();r=[]
    for i,t in enumerate(T):
        if not all(x in (t['name']+' '+t['desc']+' '+t['cat']).lower() for x in w):continue
        n=t['name'].lower();f=w[0] if w else ''
        r.append((0 if n.startswith(f) else 1 if f in n else 2,i,t['id']))
    r.sort();exp[q]=[x[2] for x in r][:8]
D['exp']=exp;D['n']=len(T);json.dump(D,open('/tmp/pw/ixr.json','w'));print(len(T))
