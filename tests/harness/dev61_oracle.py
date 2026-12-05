import json,numpy as np,importlib.util,io,contextlib,wave,struct
spec=importlib.util.spec_from_file_location('o57','/tmp/pw/dev57_oracle.py')
with contextlib.redirect_stdout(io.StringIO()):
    o57=importlib.util.module_from_spec(spec);spec.loader.exec_module(o57)
SRC='/tmp/pw/src'
files=['a_sine.wav','a_stereo.wav','a_edge.wav','a_u8.wav','a_24.wav','a_f32.wav']
def encode(chs,sr,bits):
    a=np.array(chs,dtype=np.float64).T  # frames x nc
    nc=a.shape[1]
    if bits=='32f':
        body=a.astype('<f4').tobytes();bps=4;tag=3
    else:
        x=np.clip(a,-1,1);tag=1
        if bits=='8':body=(np.floor(x*127+0.5)+128).astype(np.uint8).tobytes();bps=1
        elif bits=='16':body=np.floor(x*32767+0.5).astype('<i2').tobytes();bps=2
        else:
            q=np.floor(x*8388607+0.5).astype(np.int64)&0xFFFFFF
            b=np.stack([q&255,(q>>8)&255,(q>>16)&255],axis=-1).astype(np.uint8);body=b.tobytes();bps=3
    dl=len(body);pad=b'\0' if dl&1 else b''
    hdr=b'RIFF'+struct.pack('<I',36+dl+len(pad))+b'WAVEfmt '+struct.pack('<IHHIIHH',16,tag,nc,sr,sr*nc*bps,nc*bps,bps*8)+b'data'+struct.pack('<I',dl)
    return list(hdr+body+pad)
def check_wave(b,bits,nc,sr):
    if bits=='32f':return
    w=wave.open(io.BytesIO(bytes(b)));assert w.getnchannels()==nc and w.getframerate()==sr and w.getsampwidth()=={'8':1,'16':2,'24':3}[bits]
def rs(a,f,n):
    a=np.array(a,dtype=np.float64);L=len(a);t=np.arange(n,dtype=np.float64)*f
    i0=np.minimum(L-1,np.floor(t).astype(np.int64));i1=np.minimum(L-1,i0+1);fr=t-i0
    return a[i0]+(a[i1]-a[i0])*fr
conv=[];pit=[]
for fn in files:
    sr,chs=o57.read_any(f'{SRC}/{fn}')
    for bits in ['8','16','24','32f']:
        for mono,rate in [(False,''),(True,''),(False,'22050'),(True,'48000'),(False,' 3000 '),(False,'192000')]:
            c=[list(x) for x in chs];r=sr
            if mono and len(c)>1:
                m=np.zeros(len(c[0]))
                for k in c:m=m+np.array(k)
                c=[(m/len(c)).tolist()]
            if rate.strip():
                r=int(rate);f=sr/r;n=max(1,int(np.floor(len(c[0])*r/sr+0.5)));c=[rs(k,f,n).tolist() for k in c]
            b=encode(c,r,bits);check_wave(b,bits,len(c),r)
            conv.append({'file':fn,'chs':chs,'sr':sr,'o':{'bits':bits,'rate':rate,'mono':mono},'bytes':b,'rate':r,'frames':len(c[0]),'ch':len(c)})
    for semi in ['2','-5','12','-12','0','0.5','7.25']:
        bits='16' if fn!='a_f32.wav' else '32f'
        f=2**(float(semi)/12);n=max(1,int(np.floor(len(chs[0])/f+0.5)))
        c=[rs(k,f,n).tolist() for k in chs];b=encode(c,sr,bits);check_wave(b,bits,len(c),sr)
        pit.append({'file':fn,'chs':chs,'sr':sr,'o':{'semi':semi,'bits':bits},'bytes':b,'frames':n})
sr,chs=o57.read_any(f'{SRC}/a_sine.wav')
cerr=[({'bits':'12','rate':'','mono':False},'Bit depth must be 8, 16, 24 or 32f'),({'bits':'16','rate':'2999','mono':False},'Sample rate must be a whole number from 3000 to 192000'),
 ({'bits':'16','rate':'192001','mono':False},'Sample rate must be a whole number from 3000 to 192000'),({'bits':'16','rate':'44100.5','mono':False},'Sample rate must be a whole number from 3000 to 192000'),
 ({'bits':'16','rate':'abc','mono':False},'Sample rate must be a whole number from 3000 to 192000'),({'bits':'16','rate':'-44100','mono':False},'Sample rate must be a whole number from 3000 to 192000')]
perr=[({'semi':'13','bits':'16'},'Semitones must be a number from -12 to 12'),({'semi':'-12.5','bits':'16'},'Semitones must be a number from -12 to 12'),({'semi':'','bits':'16'},'Semitones must be a number from -12 to 12'),
 ({'semi':'abc','bits':'16'},'Semitones must be a number from -12 to 12'),({'semi':'1.234','bits':'16'},'Semitones must be a number from -12 to 12'),({'semi':'2','bits':'7'},'Bit depth must be 8, 16, 24 or 32f')]
import base64
I={}
for k in (conv,pit):
    for c in k:
        I[c['file']]=c.pop('chs');c['bytes']=base64.b64encode(bytes(c['bytes'])).decode()
json.dump({'conv':conv,'pit':pit,'cerr':cerr,'perr':perr,'inputs':I},open('/tmp/pw/dev61-cases.json','w'),separators=(',',':'))
print(len(conv),len(pit),len(cerr),len(perr))
