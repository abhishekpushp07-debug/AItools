import json,random,re,math
from math import gcd
random.seed(77)
tx=[];ca=[]
W=['summer','Vibes','good','Day','travel','diaries','é','日本','x1','123','a_b','iPhone','ÿes']
PUNCT=['',' ','-','!','.','#','@',"'",'  ']
def tag(item,style):
    ws=[w for w in re.split(r'[^\w]+',item) if w]
    if not ws:return None
    return '#'+(''.join(ws).lower() if style=='lower' else ''.join(w[0].upper()+w[1:] for w in ws))
for _ in range(120):
    items=[]
    for _ in range(random.randint(0,5)):
        n=random.randint(0,3);s=''
        for k in range(n):s+=random.choice(PUNCT)+random.choice(W)
        items.append(s+random.choice(PUNCT))
    t=''.join(i+random.choice([',','\n',',\n',',,']) for i in items).rstrip('\n')
    style=random.choice(['camel','lower']);sep=random.choice(['space','newline']);uq=random.random()<.5
    out=[];seen=set()
    for it in re.split(r'[,\n]+',t):
        g=tag(it,style)
        if g is None:continue
        if uq and g.lower() in seen:continue
        seen.add(g.lower());out.append(g)
    o={'style':style,'sep':sep}
    if uq:o['unique']=True
    tx.append(['hashtag',t,o,('\n' if sep=='newline' else ' ').join(out) if out else None])
LB=['a','  b ','','c d','\t','é']
for _ in range(120):
    t=random.choice(['\n','\r\n','\r']).join(random.choice(LB) for _ in range(random.randint(0,9)))
    n=t.replace('\r\n','\n').replace('\r','\n');L=n.split('\n');ne=[x.strip() for x in L if x.strip()]
    # JS trim vs py strip: both strip whitespace incl \t
    tx.append(['linebreak',t,{'mode':'join'},' '.join(ne)]);tx.append(['linebreak',t,{'mode':'double'},'\n\n'.join(ne)])
    tx.append(['linebreak',t,{'mode':'collapse'},re.sub(r'\n{3,}','\n\n',n)]);tx.append(['linebreak',t,{'mode':'trim'},'\n'.join(ne)])
def thread(t,lim):
    ws=t.split()
    if not ws:return None
    al=' '.join(ws)
    if len(al)<=lim:return al
    def chunk(room):
        res=[];cur=''
        for w in ws:
            while len(w)>room:
                if cur:res.append(cur);cur=''
                res.append(w[:room]);w=w[room:]
            if not w:continue
            if not cur:cur=w
            elif len(cur)+1+len(w)<=room:cur+=' '+w
            else:res.append(cur);cur=w
        if cur:res.append(cur)
        return res
    n=2
    while True:
        c=chunk(lim-(2*len(str(n))+2))
        if len(c)<=n:return '\n\n'.join('%s %d/%d'%(x,i+1,len(c)) for i,x in enumerate(c))
        n+=1
WD=['hello','world','a','thread','splitting','supercalifragilistic','é日本','😀x','I','am','testing','12345']
for _ in range(150):
    t=' '.join(random.choice(WD)*random.choice([1,1,1,3,12]) for _ in range(random.randint(0,120)))
    if random.random()<.2:t=t.replace(' ','\n',3)
    lim=random.choice([20,25,40,80,140,280])
    r=thread(t,lim);tx.append(['thread',t,{'limit':str(lim)},r])
    if r:
        for p in r.split('\n\n'):assert len(p)<=lim or len(r)<=lim,(p,lim)
tx.append(['thread','x',{'limit':'5'},None]);tx.append(['thread','   ',{},None])
def r4(x):
    from decimal import Decimal,ROUND_HALF_UP
    s=str(Decimal(x).quantize(Decimal('0.0001'),rounding=ROUND_HALF_UP)).rstrip('0').rstrip('.')
    return '0' if s in('-0','') else s
A=lambda lo,hi:round(random.uniform(lo,hi),2)
for _ in range(120):
    w,h=random.randint(1,4000),random.randint(1,4000);g=gcd(w,h);nw=random.choice(['',str(random.randint(1,3000)),'640.5'])
    ca.append(['aspect',{'w':str(w),'h':str(h),'nw':nw},{'ratio':'%d:%d'%(w//g,h//g),'dec':w/h,'nh':None if nw=='' else float(nw)*h/w}])
    b=A(1,100);r=random.choice([1.125,1.2,1.25,1.333,1.5,1.618,round(random.uniform(1.01,3),3)])
    ca.append(['typescale',{'base':str(b),'ratio':str(r)},{k:b*r**e for k,e in [('m2',-2),('m1',-1),('s0',0),('p1',1),('p2',2),('p3',3),('p4',4),('p5',5),('p6',6)]}])
    a=A(8,24);bb=a+A(1,40);c=random.randint(200,600);d=c+random.randint(100,2000)
    sl=(bb-a)/(d-c);ic=a-sl*c
    ca.append(['fluid',{'minpx':str(a),'maxpx':str(bb),'minvw':str(c),'maxvw':str(d)},{'slope':sl*100,'icp':ic,'icprem':ic/16,'minrem':a/16,'maxrem':bb/16,'css':'clamp(%srem, %srem + %svw, %srem)'%(r4(a/16),r4(ic/16),r4(sl*100),r4(bb/16))}])
    wp,hp=random.randint(100,8000),random.randint(100,8000);dg=A(1,80);dp=random.choice([72,150,300,600,A(50,800)]);ppi=math.hypot(wp,hp)/dg
    ca.append(['dpi',{'wpx':str(wp),'hpx':str(hp),'diag':str(dg),'dpi':str(dp)},{'ppi':ppi,'pitch':25.4/ppi,'win':wp/dp,'hin':hp/dp,'wcm':wp/dp*2.54,'hcm':hp/dp*2.54}])
    bs,m,rt=A(0,50),A(-10,40),random.choice([16,10,A(8,32)])
    ca.append(['spacing',{'base':str(bs),'mult':str(m),'root':str(rt)},{'px':bs*m,'rem':bs*m/rt}])
    chars='ab c\n#tag @me é日本😀\t_x.'
    t=''.join(random.choice(chars) for _ in range(random.randint(0,60)))
    n=len(t)
    ca.append(['counter',{'text':t},{'chars':n,'nospace':sum(1 for c in t if not c.isspace()),'words':len(t.split()),'lines':0 if t=='' else len(t.split('\n')),'tags':len(re.findall(r'#\w+',t)),'mentions':len(re.findall(r'@\w+',t)),'left_x':280-n,'left_ig':2200-n,'left_li':3000-n}])
for k,v in [('aspect',{'w':'0','h':'5','nw':''}),('aspect',{'w':'1.5','h':'5','nw':''}),('aspect',{'w':'4','h':'x','nw':''}),('typescale',{'base':'0','ratio':'1.2'}),('typescale',{'base':'16','ratio':'1'}),('fluid',{'minpx':'24','maxpx':'16','minvw':'320','maxvw':'1200'}),('fluid',{'minpx':'16','maxpx':'24','minvw':'800','maxvw':'800'}),('dpi',{'wpx':'1','hpx':'1','diag':'0','dpi':'300'}),('spacing',{'base':'4','mult':'2','root':'0'})]:ca.append([k,v,'ERR'])
json.dump({'tx':tx,'ca':ca},open('/tmp/pw/design-cases.json','w'),ensure_ascii=False);print(len(tx),len(ca))
