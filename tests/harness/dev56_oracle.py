import json,struct,os
from PIL import Image,ImageSequence
SRC='/tmp/pw/src'

def lzw_encode(indices,min_code=8):
    clear=1<<min_code;eoi=clear+1;bits=[];acc=0;acn=0
    def put(c,w):
        nonlocal acc,acn
        acc|=c<<w and 0 # placeholder never used
    out=bytearray();cur=0;nb=0
    def emit(c,w):
        nonlocal cur,nb
        cur|=c<<nb;nb+=w
        while nb>=8:out.append(cur&255);cur>>=8;nb-=8
    d={};nxt=eoi+1;width=min_code+1
    emit(clear,width);prev=indices[0]
    for k in indices[1:]:
        key=(prev,k)
        if key in d:prev=d[key]
        else:
            emit(prev,width);d[key]=nxt;nxt+=1
            if nxt==(1<<width) and width<12:width+=1
            if nxt==4096:emit(clear,width);d={};nxt=eoi+1;width=min_code+1
            prev=k
    emit(prev,width);emit(eoi,width)
    if nb:out.append(cur&255)
    return bytes(out)

def write_gif(path,w,h,indices,interlace):
    # 256-entry grayscale-ramp GCT
    gct=bytes([v for i in range(256) for v in (i,i,i)])
    data=lzw_encode(indices,8)
    b=bytearray(b'GIF89a')
    b+=struct.pack('<HH',w,h)+bytes([0xF7,0,0])+gct
    b+=bytes([0x2C])+struct.pack('<HHHH',0,0,w,h)+bytes([0x40 if interlace else 0])
    b+=bytes([8])
    for i in range(0,len(data),255):
        chunk=data[i:i+255];b+=bytes([len(chunk)])+chunk
    b+=bytes([0,0x3B])
    open(path,'wb').write(bytes(b))

# interlaced fixture: 16x16, pixel = (row*16+col)%256
w=h=16
idx=[(r*w+c)%256 for r in range(h) for c in range(w)]
order=[r for r in range(0,h,8)]+[r for r in range(4,h,8)]+[r for r in range(2,h,4)]+[r for r in range(1,h,2)]
stored=[v for r in order for v in idx[r*w:(r+1)*w]]
write_gif(f'{SRC}/g_ilace.gif',w,h,stored,True)
write_gif(f'{SRC}/g_nlace.gif',w,h,idx,False)

def decode_pil(path):
    im=Image.open(path)
    delays=[];frames=[];disps=[]
    for fr in ImageSequence.Iterator(im):
        delays.append(fr.info.get('duration'))
        disps.append(getattr(fr,'disposal_method',None))
        frames.append([list(p) for p in fr.convert('RGBA').getdata()])
    return {'w':im.size[0],'h':im.size[1],'loop':im.info.get('loop',None),'delays':delays,'disps':disps,'frames':frames}

# PIL-written fixtures
fr=[Image.new('RGB',(16,12),c) for c in [(204,0,0),(0,204,0),(0,0,204)]]
fr[0].save(f'{SRC}/g_solid.gif',save_all=True,append_images=fr[1:],duration=[50,100,200],loop=0)
pal=[0,0,0, 200,0,0, 0,200,0, 220,220,0]+[0,0,0]*252
f0=Image.new('P',(16,12),1);f0.putpalette(pal)
f1=Image.new('P',(16,12),0);f1.putpalette(pal);f1.paste(2,[4,3,10,8])
f2=Image.new('P',(16,12),0);f2.putpalette(pal);f2.paste(3,[12,9,16,12])
f0.save(f'{SRC}/g_trans.gif',save_all=True,append_images=[f1,f2],duration=[80,80,120],loop=1,transparency=0,disposal=[1,1,1])
# disposal-2 without transparency: restore to opaque background color
d0=Image.new('P',(16,12),0);d0.putpalette(pal)   # pal[0] would be black; make bg red via palette order
pal2=[200,0,0, 0,200,0, 220,220,0]+[0,0,0]*253
d0=Image.new('P',(16,12),0);d0.putpalette(pal2)
d1=Image.new('P',(16,12),0);d1.putpalette(pal2);d1.paste(1,[4,3,10,8])
d2=Image.new('P',(16,12),0);d2.putpalette(pal2);d2.paste(2,[12,9,16,12])
d0.save(f'{SRC}/g_disp2.gif',save_all=True,append_images=[d1,d2],duration=[40,40,40],loop=0,disposal=[0,2,0])
a=Image.new('RGB',(20,14),(10,20,30));b=a.copy();b.paste((250,240,230),[5,4,15,10])
a.save(f'{SRC}/g_loop3.gif',save_all=True,append_images=[b],duration=[30,60],loop=3)
files=['g_solid.gif','g_trans.gif','g_disp2.gif','g_loop3.gif','g_ilace.gif','g_nlace.gif','s.gif']
cases={'files':[]}
for f in files:
    p=os.path.join(SRC,f)
    d=decode_pil(p);d['file']=f;cases['files'].append(d)
json.dump(cases,open('/tmp/pw/dev56-cases.json','w'))
for c in cases['files']:
    print(c['file'],c['w'],c['h'],'loop',c['loop'],'delays',c['delays'],'disps',c['disps'],'nfr',len(c['frames']))
