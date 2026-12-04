import json,random,struct,math,base64
random.seed(99)
TP=2*math.pi
def rd(x):return math.floor(x+0.5)
def cl(v):return max(-32768,min(32767,v))
def frac(p):return p-math.floor(p)
def wav(ch,rate,d):
    n=len(d);return b'RIFF'+struct.pack('<I',36+2*n)+b'WAVEfmt '+struct.pack('<IHHIIHH',16,1,ch,rate,rate*ch*2,ch*2,16)+b'data'+struct.pack('<I',2*n)+struct.pack('<%dh'%n,*d)
class Bad(Exception):pass
def nm(x,lo,hi):
    s=x.strip()
    try:v=float(s)
    except ValueError:raise Bad()
    if s=='' or v!=v or v in(float('inf'),float('-inf')) or v<lo or v>hi:raise Bad()
    return v
def rate(x):
    v=nm(x,8000,48000)
    if v not in(8000,22050,44100,48000):raise Bad()
    return int(v)
def wave(k,p):
    f=frac(p)
    if k=='sine':return math.sin(TP*f)
    if k=='square':return 1 if f<0.5 else -1
    if k=='triangle':return 1-4*abs(f-0.5)
    if k=='saw':return 2*f-1
    raise Bad()
DT={'1':(697,1209),'2':(697,1336),'3':(697,1477),'A':(697,1633),'4':(770,1209),'5':(770,1336),'6':(770,1477),'B':(770,1633),'7':(852,1209),'8':(852,1336),'9':(852,1477),'C':(852,1633),'*':(941,1209),'0':(941,1336),'#':(941,1477),'D':(941,1633)}
def tone(p):
    fr=nm(p['freq'],20,20000);du=nm(p['dur'],.1,30);r=rate(p['rate']);vol=nm(p['vol'],1,100);n=math.floor(du*r);g=vol/100*32767
    return 1,r,[cl(rd(wave(p['wave'],fr*i/r)*g)) for i in range(n)]
def binaural(p):
    f=nm(p['base'],20,1000);bt=nm(p['beat'],.5,40);du=nm(p['dur'],.1,30);r=rate(p['rate']);vol=nm(p['vol'],1,100);n=math.floor(du*r);g=vol/100*32767;d=[]
    for i in range(n):d+=[cl(rd(math.sin(TP*frac(f*i/r))*g)),cl(rd(math.sin(TP*frac((f+bt)*i/r))*g))]
    return 2,r,d
def dtmf(p):
    k=p['keys'].strip().upper()
    if not k or len(k)>64:raise Bad()
    for c in k:
        if c not in DT:raise Bad()
    ms=nm(p['tone'],50,1000);gp=nm(p['gap'],0,1000);r=rate(p['rate']);vol=nm(p['vol'],1,100);tf=math.floor(ms*r/1000);gf=math.floor(gp*r/1000);g=vol/100*32767;d=[]
    for q,c in enumerate(k):
        a,b=DT[c];d+=[cl(rd((math.sin(TP*frac(a*i/r))+math.sin(TP*frac(b*i/r)))/2*g)) for i in range(tf)]
        if q<len(k)-1:d+=[0]*gf
    return 1,r,d
def sweep(p):
    f0=nm(p['f0'],20,20000);f1=nm(p['f1'],20,20000);du=nm(p['dur'],.5,30);r=rate(p['rate']);vol=nm(p['vol'],1,100)
    if p['mode'] not in('linear','log'):raise Bad()
    n=math.floor(du*r);g=vol/100*32767;k=f1/f0;d=[]
    for i in range(n):
        t=i/r
        if p['mode']=='linear':ph=f0*t+(f1-f0)*t*t/(2*du)
        else:ph=f0*t if k==1 else f0*du/math.log(k)*(math.pow(k,t/du)-1)
        d.append(cl(rd(math.sin(TP*frac(ph))*g)))
    return 1,r,d
def metro(p):
    bpm=nm(p['bpm'],20,300);bpb=nm(p['bpb'],1,12);bars=nm(p['bars'],1,16);r=rate(p['rate']);vol=nm(p['vol'],1,100)
    if bpb!=math.floor(bpb) or bars!=math.floor(bars):raise Bad()
    sp=rd(60*r/bpm);ln=math.floor(0.03*r);tot=int(bpb*bars);g=vol/100*32767;d=[0]*(tot*sp)
    for b in range(tot):
        f=1500 if b%int(bpb)==0 else 1000
        for j in range(min(ln,sp)):d[b*sp+j]=cl(rd(math.sin(TP*frac(f*j/r))*(1-j/ln)*g))
    return 1,r,d
F={'tone':tone,'binaural':binaural,'dtmf':dtmf,'sweep':sweep,'metro':metro}
cases=[]
def add(k,p):
    try:
        ch,r,d=F[k](p);e=base64.b64encode(wav(ch,r,d)).decode()
    except Bad:e=None
    cases.append({'kind':k,'p':p,'exp':e})
R=lambda:random.choice(['8000','22050','44100','48000'])
for _ in range(14):
    add('tone',{'freq':random.choice(['440','20','20000','1000.5','19','20001','abc']),'dur':random.choice(['0.1','0.5','1','0.05','31']),'wave':random.choice(['sine','square','triangle','saw','zzz']),'rate':R(),'vol':random.choice(['50','100','1','0','101','33.3'])})
    add('binaural',{'base':random.choice(['200','20','1000','19']),'beat':random.choice(['10','0.5','40','0.4','41']),'dur':random.choice(['0.2','1','0.1']),'rate':R(),'vol':random.choice(['40','100','1'])})
    add('dtmf',{'keys':random.choice(['123#','1','abcd','*0#','A B','x','','9876543210*#ABCD','1'*65]),'tone':random.choice(['50','200','1000','49']),'gap':random.choice(['0','100','1000','1001']),'rate':R(),'vol':random.choice(['50','100'])})
    add('sweep',{'f0':random.choice(['20','100','1000','20000']),'f1':random.choice(['20000','100','1000','20']),'dur':random.choice(['0.5','1','2','0.4']),'mode':random.choice(['log','linear','x']),'rate':R(),'vol':random.choice(['40','100'])})
    add('metro',{'bpm':random.choice(['120','20','300','61.5','19','301']),'bpb':random.choice(['4','1','12','3','13','2.5']),'bars':random.choice(['1','2','3','16','17']),'rate':R(),'vol':random.choice(['60','100'])})
add('tone',{'freq':'440','dur':'30','wave':'sine','rate':'8000','vol':'50'})
add('sweep',{'f0':'500','f1':'500','dur':'1','mode':'log','rate':'8000','vol':'50'})
json.dump({'cases':cases},open('/tmp/pw/media5-cases.json','w'));print(len(cases),sum(1 for c in cases if c['exp'] is None))
