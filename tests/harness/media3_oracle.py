import json,random,struct,math,base64,os
random.seed(21)
def wav(ch,rate,data):
    n=len(data);b=b'RIFF'+struct.pack('<I',36+2*n)+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,ch,rate,rate*ch*2,ch*2,16)+b'data'+struct.pack('<I',2*n)+struct.pack('<%dh'%n,*data);return b
def rw(b):
    ch,rate=struct.unpack('<HI',b[22:24]+b[24:28]);n=struct.unpack('<I',b[40:44])[0]//2
    return ch,rate,list(struct.unpack('<%dh'%n,b[44:44+2*n]))
def rd(x):return math.floor(x+0.5)
def cl(v):return max(-32768,min(32767,v))
def gen():
    ch=random.choice([1,2,2,3]);rate=random.choice([8000,22050,44100,11025]);fr=random.choice([0,1,2,5,100,rate//40,rate//8,rate//5]);d=[]
    mode=random.choice(['noise','tone','gaps','extreme'])
    for i in range(fr):
        for k in range(ch):
            if mode=='noise':v=random.randint(-32768,32767)
            elif mode=='tone':v=int(12000*math.sin(i*0.05*(k+1)))
            elif mode=='extreme':v=random.choice([-32768,32767,0,-1,1])
            else:
                on=(i//max(1,rate//20))%3==0;v=random.randint(-20000,20000) if on else random.randint(-100,100)
            d.append(v)
    return ch,rate,d
def mapall(ch,rate,d,fn):
    fr=len(d)//ch;o=[]
    for i in range(fr):
        g=fn(i,fr)
        for k in range(ch):o.append(cl(rd(d[i*ch+k]*g)))
    return ch,rate,o
def op(kind,A,p):
    ch,rate,d=A[0];fr=len(d)//ch
    if kind=='volume':
        g=float(p['pct'])/100;return mapall(ch,rate,d,lambda i,f:g)
    if kind=='fade':
        ni=min(fr,math.floor(float(p['fin'])*rate));no=min(fr,math.floor(float(p['fout'])*rate))
        def g(i,f):
            x=1
            if i<ni:x*=i/ni
            if i>=f-no:x*=(f-1-i)/no
            return x
        return mapall(ch,rate,d,g)
    if kind=='reverse':
        o=[];[o.extend(d[(fr-1-i)*ch:(fr-i)*ch]) for i in range(fr)];return ch,rate,o
    if kind=='mono':
        if ch==1:return A[0]
        return 1,rate,[sum(d[i*ch:(i+1)*ch])//ch for i in range(fr)]
    if kind=='normalize':
        pk=max([abs(v) for v in d] or [0])
        if pk==0:raise ValueError
        g=(float(p['pct'])/100*32767)/pk;return mapall(ch,rate,d,lambda i,f:g)
    if kind=='speed':
        f=float(p['factor']);m=math.floor(fr/f)
        if m<1:raise ValueError
        o=[]
        for j in range(m):
            pos=j*f;i0=math.floor(pos);fr_=pos-i0;i1=min(i0+1,fr-1)
            for k in range(ch):
                x=d[i0*ch+k];y=d[i1*ch+k];o.append(cl(rd(x+(y-x)*fr_)))
        return ch,rate,o
    if kind=='silence':
        thr=float(p['thr'])/100*32768;mn=float(p['min']);minF=max(1,math.ceil(mn*rate/1000))
        sil=[1 if max(abs(v) for v in d[i*ch:(i+1)*ch])<=thr else 0 for i in range(fr)];keep=[1]*fr;i=0
        while i<fr:
            if not sil[i]:i+=1;continue
            j=i
            while j<fr and sil[j]:j+=1
            if j-i>=minF:
                for q in range(i,j):keep[q]=0
            i=j
        if sum(keep)==0:raise ValueError
        o=[];[o.extend(d[q*ch:(q+1)*ch]) for q in range(fr) if keep[q]];return ch,rate,o
    if kind=='join':
        a,b=A[0],A[1]
        if a[0]!=b[0] or a[1]!=b[1]:raise ValueError
        return a[0],a[1],a[2]+b[2]
cases=[];fx={}
def mk(g):
    b=wav(*g);return b
def add(kind,gs,p):
    bs=[mk(g) for g in gs]
    try:
        r=op(kind,[(g[0],g[1],g[2]) for g in gs],p)
        exp=base64.b64encode(wav(r[0],r[1],r[2])).decode()
    except (ValueError,ZeroDivisionError):exp=None
    cases.append({'kind':kind,'in':[base64.b64encode(b).decode() for b in bs],'p':p,'exp':exp})
for _ in range(30):
    g=gen()
    add('volume',[g],{'pct':random.choice(['150','50','0','100','250.5','1000'])})
    add('fade',[g],{'fin':random.choice(['0','0.01','0.5','1']),'fout':random.choice(['0','0.02','0.3','5'])})
    add('reverse',[g],{});add('mono',[g],{})
    add('normalize',[g],{'pct':random.choice(['100','90','50','1'])})
    add('speed',[g],{'factor':random.choice(['0.25','0.5','1','1.5','2','3.7','4'])})
    add('silence',[g],{'thr':random.choice(['0','1','0.5','5']),'min':random.choice(['1','20','100','300'])})
    g2=gen() if random.random()<.4 else (g[0],g[1],[random.randint(-3000,3000) for _ in range(g[0]*random.choice([0,1,50]))])
    add('join',[g,g2],{})
# errors/validation
g=gen()
for kind,p in [('volume',{'pct':'-5'}),('fade',{'fin':'-1','fout':'0'}),('speed',{'factor':'0'}),('speed',{'factor':'5'}),('normalize',{'pct':'0'}),('silence',{'thr':'60','min':'100'}),('silence',{'thr':'1','min':'0'})]:
    cases.append({'kind':kind,'in':[base64.b64encode(mk(g)).decode()],'p':p,'exp':None})
cases.append({'kind':'volume','in':[base64.b64encode(b'not audio at all').decode()],'p':{'pct':'100'},'exp':None})
# info
infos=[]
for _ in range(40):
    ch,rate,d=gen();pk=max([abs(v) for v in d] or [0]);ss=sum(v*v for v in d)
    infos.append({'in':base64.b64encode(wav(ch,rate,d)).decode(),'exp':{'channels':ch,'rate':rate,'frames':len(d)//ch,'duration':(len(d)//ch)/rate,'peak':pk,'peakpct':pk/32768*100,'rms':math.sqrt(ss/len(d)) if d else 0}})
json.dump({'cases':cases,'infos':infos},open('/tmp/pw/media3-cases.json','w'));print(len(cases),len(infos))
