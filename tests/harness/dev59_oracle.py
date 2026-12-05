import json,random
import xml.etree.ElementTree as ET
def local(t):return t.split('}')[-1]
def inspect(s):
    if not s.strip():return {'error':'Paste SVG markup'}
    try:root=ET.fromstring(s)
    except ET.ParseError:return {'error':'Not valid XML'}
    if local(root.tag)!='svg':return {'error':'Root element is not svg'}
    counts={};cols=set();script=False;total=0
    for el in root.iter():
        total+=1;t=local(el.tag);counts[t]=counts.get(t,0)+1
        if t=='script':script=True
        for a in('fill','stroke'):
            x=el.get(a)
            if x is not None:
                y=x.strip().lower()
                if y and y!='none':cols.add(y)
    tags=', '.join(f'{k}:{counts[k]}' for k in sorted(counts,key=lambda k:(-counts[k],k)))
    g=lambda n:(root.get(n).strip() if root.get(n) is not None else '-')
    return {'root':'svg','width':g('width'),'height':g('height'),'viewbox':g('viewBox'),'elements':str(total),'tags':tags,'colors':', '.join(sorted(cols)) if cols else '-','script':'Yes' if script else 'No'}
NS='xmlns="http://www.w3.org/2000/svg"'
R=random.Random(59)
shapes=['rect','circle','path','g','line','ellipse','polygon','text']
cols=['red','#FF0000','#00ff00','blue','none','  Lime ','currentColor','rgb(1,2,3)']
cases=[]
fixed=[
 f'<svg {NS} width="100" height="50" viewBox="0 0 100 50"><rect fill="red"/><circle stroke="#00F" fill="none"/></svg>',
 f'<svg {NS}/>',
 f'<svg {NS} viewBox=" 0 0 10 10 "><g><g><path fill="#abc"/></g></g></svg>',
 f'<svg {NS} xmlns:xlink="http://www.w3.org/1999/xlink" width="12px"><script>var a=1;</script><use xlink:href="#x"/></svg>',
 '<svg><rect/></svg>',
 f'<?xml version="1.0"?><svg {NS} width="5"><title>t</title><rect fill="BLUE"/><rect fill="blue"/></svg>',
 f'<svg {NS}><rect fill=""/><rect stroke="  "/></svg>',
 f'<svg {NS}><!-- c --><rect fill="red"></rect></svg>',
]
for s in fixed:cases.append(s)
for i in range(14):
    n=R.randint(1,12);body=''
    for _ in range(n):
        t=R.choice(shapes);a=''
        if R.random()<.6:a+=f' fill="{R.choice(cols)}"'
        if R.random()<.4:a+=f' stroke="{R.choice(cols)}"'
        body+=f'<{t}{a}/>'
    attrs=''
    if R.random()<.7:attrs+=f' width="{R.randint(1,500)}"'
    if R.random()<.7:attrs+=f' height="{R.randint(1,500)}"'
    if R.random()<.5:attrs+=' viewBox="0 0 %d %d"'%(R.randint(1,200),R.randint(1,200))
    cases.append(f'<svg {NS}{attrs}>{body}</svg>')
errs=['','   \n ','<svg','not xml at all','<html><body/></html>','<svg><rect></svg>',f'<svg {NS}><rect></svg>','<?xml version="1.0"?>',
      '<div/>','<svg xmlns="http://www.w3.org/2000/svg"><rect></rect>']
for s in errs:cases.append(s)
out=[{'src':s,'exp':inspect(s)} for s in cases]
ne=sum(1 for c in out if 'error' in c['exp']);print(len(out),'cases',ne,'errors')
json.dump({'cases':out},open('dev59-cases.json','w'))
