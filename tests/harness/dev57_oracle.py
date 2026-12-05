import wave,struct,math,json,os
SRC='/tmp/pw/src';os.makedirs(SRC,exist_ok=True)

def write_wav16(path,sr,channels):  # channels: list of int sample lists
    w=wave.open(path,'wb');w.setnchannels(len(channels));w.setsampwidth(2);w.setframerate(sr)
    inter=[]
    for i in range(len(channels[0])):
        for c in channels:inter.append(c[i])
    w.writeframes(struct.pack('<%dh'%len(inter),*inter));w.close()

def write_wav8(path,sr,samples):  # unsigned 8-bit mono
    w=wave.open(path,'wb');w.setnchannels(1);w.setsampwidth(1);w.setframerate(sr)
    w.writeframes(bytes(samples));w.close()

# f1: mono 8kHz sine, 1024 samples
write_wav16(f'{SRC}/a_sine.wav',8000,[[int(12000*math.sin(2*math.pi*3*i/64)) for i in range(1024)]])
# f2: stereo 44.1kHz: L ramp, R inverted ramp, 500 samples
L=[(i*53%65536)-32768 for i in range(500)];R=[max(-32768,min(32767,-v)) for v in L]
write_wav16(f'{SRC}/a_stereo.wav',44100,[L,R])
# f3: full-scale edges mono
write_wav16(f'{SRC}/a_edge.wav',16000,[[-32768,32767,0,-32768,32767,1,-1]*100])
# f4: 8-bit unsigned mono
write_wav8(f'{SRC}/a_u8.wav',8000,[(i*37)%256 for i in range(700)])

def write_wav24(path,sr,channels):
    n=nc=len(channels);nf=len(channels[0])
    frames=bytearray()
    for i in range(nf):
        for c in channels:
            v=c[i]&0xFFFFFF;frames+=bytes([v&255,(v>>8)&255,(v>>16)&255])
    data=bytes(frames)
    hdr=b'RIFF'+(36+len(data)).to_bytes(4,'little')+b'WAVE'
    fmt=b'fmt '+(16).to_bytes(4,'little')+(1).to_bytes(2,'little')+nc.to_bytes(2,'little')+sr.to_bytes(4,'little')+(sr*nc*3).to_bytes(4,'little')+(nc*3).to_bytes(2,'little')+(24).to_bytes(2,'little')
    open(path,'wb').write(hdr+fmt+b'data'+len(data).to_bytes(4,'little')+data)

def write_wavf32(path,sr,channels):
    nc=len(channels);nf=len(channels[0])
    frames=bytearray()
    for i in range(nf):
        for c in channels:frames+=struct.pack('<f',c[i])
    data=bytes(frames)
    hdr=b'RIFF'+(36+len(data)).to_bytes(4,'little')+b'WAVE'
    fmt=b'fmt '+(16).to_bytes(4,'little')+(3).to_bytes(2,'little')+nc.to_bytes(2,'little')+sr.to_bytes(4,'little')+(sr*nc*4).to_bytes(4,'little')+(nc*4).to_bytes(2,'little')+(32).to_bytes(2,'little')
    open(path,'wb').write(hdr+fmt+b'data'+len(data).to_bytes(4,'little')+data)

# f5: 24-bit mono, 600 samples
write_wav24(f'{SRC}/a_24.wav',22050,[[(i*7919%16777216)-8388608 for i in range(600)]])
# f6: float32 stereo
write_wavf32(f'{SRC}/a_f32.wav',48000,[[math.sin(i*0.05)*0.8 for i in range(400)],[math.cos(i*0.03)*0.6 for i in range(400)]])

def read_pcm(path):
    w=wave.open(path,'rb');n=w.getnchannels();sw=w.getsampwidth();nf=w.getnframes();sr=w.getframerate()
    raw=w.readframes(nf);w.close()
    chs=[[] for _ in range(n)]
    if sw==2:
        vals=struct.unpack('<%dh'%(len(raw)//2),raw)
        for i,v in enumerate(vals):chs[i%n].append(v/32768.0)
    elif sw==1:
        for i,v in enumerate(raw):chs[i%n].append((v-128)/128.0)
    return sr,chs

def read_any(path):
    if path.endswith('a_24.wav'):
        import struct as st
        vals=[]
        raw=open(path,'rb').read();i=raw.find(b'data');d=raw[i+8:]
        for j in range(0,len(d),3):
            v=d[j]|d[j+1]<<8|d[j+2]<<16
            if v>=1<<23:v-=1<<24
            vals.append(v/8388608.0)
        return 22050,[vals]
    if path.endswith('a_f32.wav'):
        raw=open(path,'rb').read();i=raw.find(b'data');d=raw[i+8:]
        vals=list(struct.unpack('<%df'%(len(d)//4),d))
        L=vals[0::2];R=vals[1::2]
        return 48000,[L,R]
    return read_pcm(path)

def peaks(chs,buckets):
    L=len(chs[0]);out=[]
    for b in range(buckets):
        s=(b*L)//buckets;e=((b+1)*L)//buckets
        if s>=e:out.append([0.0,0.0]);continue
        mn=1.0;mx=-1.0
        for c in chs:
            for v in c[s:e]:
                if v<mn:mn=v
                if v>mx:mx=v
        out.append([mn,mx])
    return out

cases={'files':[],'errs':[]}
for f in ['a_sine.wav','a_stereo.wav','a_edge.wav','a_u8.wav','a_24.wav','a_f32.wav']:
    sr,chs=read_any(f'{SRC}/{f}')
    cases['files'].append({'file':f,'sr':sr,'ch':len(chs),'len':len(chs[0]),
        'peaks':{str(b):peaks(chs,b) for b in [1,7,50,200]}})
json.dump(cases,open('/tmp/pw/dev56-cases.json','w')) if False else json.dump(cases,open('/tmp/pw/dev57-cases.json','w'))
for c in cases['files']:print(c['file'],c['sr'],c['ch'],c['len'],c['peaks']['7'][0],c['peaks']['7'][-1])
