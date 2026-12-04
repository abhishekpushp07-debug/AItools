import json,random,re
random.seed(29);ca=[]
class Bad(Exception):pass
def hx(t):
    s=t.strip()
    if not re.fullmatch(r'#[0-9a-fA-F]{6}',s):raise Bad()
    return s.lower()
def pat(v):
    c1=hx(v['c1']);c2=hx(v['c2']);s=v['size'].strip()
    if not re.fullmatch(r'[0-9]{1,3}',s) or not 4<=int(s)<=200:raise Bad()
    n=int(s);h=n//2;k=v['kind']
    if k=='stripes':c=['background-color: %s;'%c1,'background-image: repeating-linear-gradient(45deg, %s 0, %s %dpx, transparent %dpx, transparent %dpx);'%(c2,c2,h,h,n)]
    elif k=='checker':
        g='linear-gradient(45deg, %s 25%%, transparent 25%%, transparent 75%%, %s 75%%)'%(c2,c2)
        c=['background-color: %s;'%c1,'background-image: %s, %s;'%(g,g),'background-size: %dpx %dpx;'%(n,n),'background-position: 0 0, %dpx %dpx;'%(h,h)]
    elif k=='dots':
        r=max(1,n//5);c=['background-color: %s;'%c1,'background-image: radial-gradient(%s %dpx, transparent %dpx);'%(c2,r,r),'background-size: %dpx %dpx;'%(n,n)]
    elif k=='grid':c=['background-color: %s;'%c1,'background-image: linear-gradient(%s 1px, transparent 1px), linear-gradient(90deg, %s 1px, transparent 1px);'%(c2,c2),'background-size: %dpx %dpx;'%(n,n)]
    else:raise Bad()
    return {'css':'\n'.join(c),'lines':len(c)}
def blob(v):
    p=[]
    for k in 'abcdefgh':
        s=v[k].strip()
        if not re.fullmatch(r'[0-9]{2}',s) or not 20<=int(s)<=80:raise Bad()
        p.append(int(s))
    w=v['w'].strip();h=v['ht'].strip()
    if not re.fullmatch(r'[0-9]{2,4}',w) or not re.fullmatch(r'[0-9]{2,4}',h):raise Bad()
    col=hx(v['color'])
    return {'css':'width: %dpx;\nheight: %dpx;\nborder-radius: %s / %s;\nbackground: %s;'%(int(w),int(h),' '.join('%d%%'%x for x in p[:4]),' '.join('%d%%'%x for x in p[4:]),col)}
POS=['0% 0%','100% 0%','100% 100%','0% 100%','50% 50%','25% 75%']
def mesh(v):
    cs=[x.strip() for x in v['colors'].split('\n') if x.strip()!='']
    if not 2<=len(cs)<=6:raise Bad()
    c=[hx(x) for x in cs]
    L=['  radial-gradient(at %s, %s 0, transparent 50%%)'%(POS[i],x) for i,x in enumerate(c)]
    return {'css':'background-color: %s;\nbackground-image:\n%s;'%(c[0],',\n'.join(L)),'layers':len(c)}
F={'pat':pat,'blob':blob,'mesh':mesh}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
def col():return random.choice(['#ffffff','#DDDDDD','#336699','#000000',' #abcdef ','#12345','red','#gggggg','#FF00ff'])
def vcol():return random.choice(['#ffffff','#DDDDDD','#336699','#000000',' #abcdef ','#FF00ff'])
for _ in range(250):
    bad=random.random()<.2
    add('pat',{'kind':random.choice(['stripes','checker','dots','grid','x']),'c1':col() if bad else vcol(),'c2':vcol(),'size':random.choice(['4','5','40','41','200','201','3','x','','12','99'])})
    r=lambda:str(random.choice([20,30,50,80,60,19,81,5,'x',''])) if bad else str(random.randint(20,80))
    add('blob',{**{k:r() for k in 'abcdefgh'},'w':random.choice(['240','10','9999','9','10000','x']),'ht':random.choice(['240','100','99']),'color':vcol()})
    add('mesh',{'colors':'\n'.join(vcol() for _ in range(random.randint(0,7)))+random.choice(['','\n','\n\n'])})
json.dump({'ca':ca},open('/tmp/pw/dev29-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
