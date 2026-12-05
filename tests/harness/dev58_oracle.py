import json,numpy as np,importlib.util,sys
spec=importlib.util.spec_from_file_location('o57','/tmp/pw/dev57_oracle.py');
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    o57=importlib.util.module_from_spec(spec);spec.loader.exec_module(o57)
SRC='/tmp/pw/src'
files=['a_sine.wav','a_stereo.wav','a_edge.wav','a_u8.wav','a_24.wav','a_f32.wav']
def stft(chs,N,hop):
    x=np.mean(np.array(chs,dtype=np.float64),axis=0);L=len(x)
    w=0.5-0.5*np.cos(2*np.pi*np.arange(N)/N)
    fr=(L-N)//hop+1
    return [np.abs(np.fft.rfft(x[f*hop:f*hop+N]*w)).tolist() for f in range(fr)]
cases=[]
for f in files:
    sr,chs=o57.read_any(f'{SRC}/{f}')
    for N,hop in [(256,128),(256,256),(512,100),(512,512),(1024,300),(2048,400)]:
        if len(chs[0])<N:continue
        cases.append({'file':f,'N':N,'hop':hop,'chs':chs,'mags':stft(chs,N,hop)})
plans=[{'v':{'fft':'512','hop':'256','len':5000},'exp':{'N':512,'hop':256,'frames':18}},
 {'v':{'fft':'256','hop':'1','len':256},'exp':{'N':256,'hop':1,'frames':1}},
 {'v':{'fft':'1024','hop':'1024','len':10240},'exp':{'N':1024,'hop':1024,'frames':10}},
 {'v':{'fft':'2048','hop':' 7 ','len':20000},'exp':{'N':2048,'hop':7,'frames':2565}},
 {'v':{'fft':'512','hop':'512','len':511},'err':'Audio is shorter than the FFT size'},
 {'v':{'fft':'300','hop':'10','len':5000},'err':'FFT size must be 256, 512, 1024 or 2048'},
 {'v':{'fft':'512','hop':'0','len':5000},'err':'Hop must be from 1 to the FFT size'},
 {'v':{'fft':'512','hop':'513','len':5000},'err':'Hop must be from 1 to the FFT size'},
 {'v':{'fft':'512','hop':'2.5','len':5000},'err':'Hop must be a whole number of samples'},
 {'v':{'fft':'512','hop':'','len':5000},'err':'Hop must be a whole number of samples'},
 {'v':{'fft':'256','hop':'1','len':100000},'err':'Too many frames, increase the hop'},
 {'v':{'fft':'512','hop':'256','len':0},'err':'Choose an audio file'}]
for p in plans:
    if 'exp' in p:
        v=p['v'];assert (v['len']-int(v['fft']))//int(v['hop'].strip())+1==p['exp']['frames'],p
json.dump({'cases':cases,'plans':plans},open('/tmp/pw/dev58-cases.json','w'))
print(len(cases),'stft cases',len(plans),'plans')
