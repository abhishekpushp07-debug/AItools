import json,random,re
random.seed(22);ca=[]
class Bad(Exception):pass
def lines(t):return [x.strip() for x in t.split('\n') if x.strip()!='']
def robots(v):
    ua=v['agent'].strip()
    if not re.fullmatch(r'[A-Za-z0-9*_.-]+',ua):raise Bad()
    al=lines(v['allow']);di=lines(v['disallow'])
    for p in al+di:
        if not re.fullmatch(r'[/*]\S*',p):raise Bad()
    sm=v['sitemap'].strip()
    if sm and not re.fullmatch(r'https?://\S+',sm):raise Bad()
    cd=v['delay'].strip()
    if cd and (not re.fullmatch(r'[0-9]+',cd) or int(cd)>86400):raise Bad()
    o=['User-agent: '+ua]+['Allow: '+p for p in al]+['Disallow: '+p for p in di]
    if not al and not di:o.append('Disallow:')
    if cd:o.append('Crawl-delay: %d'%int(cd))
    t='\n'.join(o)
    if sm:t+='\n\nSitemap: '+sm
    return {'text':t,'rules':len(al)+len(di)}
W={'dir':['row','row-reverse','column','column-reverse'],'wrap':['nowrap','wrap','wrap-reverse'],'just':['flex-start','flex-end','center','space-between','space-around','space-evenly'],'al':['stretch','flex-start','flex-end','center','baseline']}
def flex(v):
    g=v['gap'].strip()
    if not re.fullmatch(r'[0-9]{1,3}',g):raise Bad()
    for k in W:
        if v[k] not in W[k]:raise Bad()
    c=['display: flex;','flex-direction: %s;'%v['dir'],'flex-wrap: %s;'%v['wrap'],'justify-content: %s;'%v['just'],'align-items: %s;'%v['al'],'gap: %dpx;'%int(g)]
    return {'css':'\n'.join(c),'lines':6}
def tri(v):
    h=v['half'].strip();t=v['height'].strip()
    if not re.fullmatch(r'[0-9]{1,4}',h) or not re.fullmatch(r'[0-9]{1,4}',t):raise Bad()
    col=v['color'].strip()
    if not re.fullmatch(r'#[0-9a-fA-F]{6}',col):raise Bad()
    H='%dpx'%int(h);T='%dpx'%int(t);d=v['dir']
    side={'up':('left','right','bottom'),'down':('left','right','top'),'left':('top','bottom','right'),'right':('top','bottom','left')}
    if d not in side:raise Bad()
    a,b,c=side[d]
    return {'css':'width: 0;\nheight: 0;\nborder-%s: %s solid transparent;\nborder-%s: %s solid transparent;\nborder-%s: %s solid %s;'%(a,H,b,H,c,T,col)}
def ht(v):
    L=lines(v['pairs'])
    if not L or v['code'] not in('301','302'):raise Bad()
    o=[]
    for l in L:
        p=l.split()
        if len(p)!=2 or not re.fullmatch(r'/\S*',p[0]) or not re.fullmatch(r'(/|https?://)\S*',p[1]):raise Bad()
        o.append('Redirect %s %s %s'%(v['code'],p[0],p[1]))
    return {'text':'\n'.join(o),'count':len(o)}
F={'robots':robots,'flex':flex,'tri':tri,'ht':ht}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
P=['/admin/','/tmp','*.pdf','/a b','admin','/x?y=1','/','']
for _ in range(150):
    add('robots',{'agent':random.choice(['*','Googlebot','bad bot','','Bing_bot-1.0']),'allow':'\n'.join(random.choice(P) for _ in range(random.randint(0,3))),'disallow':random.choice(['','\n','  /x  \n\n/y/','\n'.join(random.choice(P) for _ in range(random.randint(0,3)))]),'delay':random.choice(['','10','0','86400','86401','-1','1.5','007']),'sitemap':random.choice(['','https://e.com/s.xml','ftp://x','http://a b','  https://x.y/z  '])})
for _ in range(200):
    v={k:random.choice(W[k]+(['bogus'] if random.random()<.05 else [])) for k in W};v['gap']=random.choice(['0','8','999','1000','x','','12 ',' 5'])
    add('flex',v)
for _ in range(150):
    add('tri',{'dir':random.choice(['up','down','left','right','sideways']),'half':random.choice(['0','50','9999','10000','5.5','','007']),'height':random.choice(['80','1','0','abc','9999']),'color':random.choice(['#336699','#ABCDEF','#abc','336699','#12345g',' #000000 '])})
PA=['/old /new','/a https://x.com/b','a /b','/a b','/a','/a /b /c','/x   /y','/p\t/q','/p http://q','/p ftp://q','','   ']
for _ in range(150):
    add('ht',{'pairs':'\n'.join(random.choice(PA) for _ in range(random.randint(0,4))),'code':random.choice(['301','302','303'])})
GP=['/admin/','/tmp','*.pdf','/','/x?y=1','/a/b/c.html']
for _ in range(120):
    add('robots',{'agent':random.choice(['*','Googlebot','Bing_bot-1.0']),'allow':'\n'.join(random.choice(GP) for _ in range(random.randint(0,3))),'disallow':'\n'.join(random.choice(GP) for _ in range(random.randint(0,3))),'delay':random.choice(['','10','0','86400','007']),'sitemap':random.choice(['','https://e.com/s.xml','  http://x.y/z  '])})
for _ in range(100):
    add('tri',{'dir':random.choice(['up','down','left','right']),'half':str(random.choice([0,1,50,9999,7])),'height':str(random.choice([80,1,0,9999])),'color':random.choice(['#336699','#ABCDEF',' #000000 '])})
GA=['/old /new','/a https://x.com/b','/x   /y','/p\t/q','/p http://q','/a /']
for _ in range(100):
    add('ht',{'pairs':'\n'.join(random.choice(GA) for _ in range(random.randint(1,4))),'code':random.choice(['301','302'])})
json.dump({'ca':ca},open('/tmp/pw/dev22-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
