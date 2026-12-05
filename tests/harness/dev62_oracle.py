import json,itertools
P=json.load(open('/tmp/pw/dev62-pairs.json'))  # data only; filters/CSS below are independent
styles=["","serif+sans","sans+sans","sans+serif","display+sans","mono+sans"];moods=["","elegant","classic","modern","bold","technical","playful"]
qs=["","playfair","  INTER ","roboto","xyz","open sans","+","fira","a"*41,"Lora"]
cases=[]
G={'serif':'serif','sans':'sans-serif','display':'cursive','mono':'monospace'}
for s,m,q in itertools.product(styles,moods,qs):
    if len(q.strip())>40:cases.append({'v':{'style':s,'mood':m,'q':q},'err':'Search is too long'});continue
    ids=[i for i,p in enumerate(P) if (not s or p[1]+'+'+p[3]==s) and (not m or p[4]==m) and (not q.strip() or q.strip().lower() in (p[0]+' '+p[2]).lower())]
    cases.append({'v':{'style':s,'mood':m,'q':q},'ids':ids})
cases+= [{'v':{'style':'bad','mood':'','q':''},'err':'Unknown style'},{'v':{'style':'','mood':'sad','q':''},'err':'Unknown mood'}]
css=[]
for i,p in enumerate(P):
    f=lambda n:n.replace(' ','+')
    url=f'https://fonts.googleapis.com/css2?family={f(p[0])}:wght@700&family={f(p[2])}:wght@400;700&display=swap'
    rules=f"h1, h2, h3 {{ font-family: '{p[0]}', {G[p[1]]}; font-weight: 700; }}\nbody {{ font-family: '{p[2]}', {G[p[3]]}; font-weight: 400; }}"
    css.append({'i':i,'url':url,'rules':rules,'title':p[0]+' + '+p[2]})
json.dump({'cases':cases,'css':css,'n':len(P)},open('/tmp/pw/dev62-cases.json','w'))
print(len(cases),len(css))
