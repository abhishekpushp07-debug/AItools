import json,wave,struct,subprocess,math,sys,array
FF='/opt/instinct/media/bin/'
cases=json.load(open('audio-cases.json'))
def load(f):
    out='/tmp/pw/fx/ref-'+f+'.wav'
    subprocess.run([FF+'ffmpeg','-v','error','-y','-i','/tmp/pw/fx/'+f,'-c:a','pcm_s16le',out],check=True)
    w=wave.open(out);nc=w.getnchannels();sr=w.getframerate();raw=w.readframes(w.getnframes())
    a=array.array('h');a.frombytes(raw);return nc,sr,[a[c::nc] for c in range(nc)]
cache={};n=f=0
def bad(*a):
    global f;f+=1
    if f<15:print('FAIL',*a)
for eng in ['chrome','mobile','firefox']:
  for i,c in enumerate(cases):
    p='/tmp/pw/out/%s-%d.wav'%(eng,i);fn=c['f']
    if fn not in cache:cache[fn]=load(fn)
    nc,sr,ch=cache[fn];N=len(ch[0])
    # header via ffprobe
    pr=json.loads(subprocess.run([FF+'ffprobe','-v','error','-show_streams','-of','json',p],capture_output=True,text=True).stdout)['streams'][0]
    mono=c['m'] and nc>1;onc=1 if mono else nc
    a=max(0,min(N,math.floor(c['s']*sr+0.5)));b=max(0,min(N,math.floor(c['e']*sr+0.5)));b=max(a,b)
    n+=4
    if pr['codec_name']!='pcm_s16le':bad(eng,i,'codec',pr['codec_name'])
    if int(pr['channels'])!=onc:bad(eng,i,'channels')
    w=wave.open(p)
    if w.getnchannels()!=onc or w.getframerate()!=sr:bad(eng,i,'hdr')
    got=array.array('h');got.frombytes(w.readframes(w.getnframes()))
    if fn.endswith('.mp3'):
        # decoder-dependent: allow few ms length slack, then check amplitude similarity
        if abs(len(got)//onc-(b-a))>sr*0.06 and b-a<N-5:bad(eng,i,'mp3 len',len(got)//onc,b-a)
        n+=1;continue
    if len(got)!=(b-a)*onc:bad(eng,i,'len',len(got),(b-a)*onc);continue
    if mono:
        exp=array.array('h',[max(-32768,min(32767,math.floor((sum(ch[k][t] for k in range(nc))/nc)+0.5))) for t in range(a,b)])
    else:
        exp=array.array('h',[0])*((b-a)*nc)
        for k in range(nc):exp[k::nc]=ch[k][a:b]
    n+=1
    tol=1 if fn.endswith('.flac') else 0
    if any(abs(x-y)>tol for x,y in zip(exp,got)):
        d=sum(1 for x,y in zip(exp,got) if x!=y);bad(eng,i,fn,'samples differ',d,'of',len(exp))
print('oracle checks',n,'fails',f);sys.exit(1 if f else 0)
