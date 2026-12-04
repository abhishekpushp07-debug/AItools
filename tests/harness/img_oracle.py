import json,random,math,colorsys,zlib,struct,os
random.seed(21)
fl=lambda x:math.floor(x+0.5)
cl=lambda x:0 if x<0 else 255 if x>255 else x
gray=lambda r,g,b:fl(0.299*r+0.587*g+0.114*b)
KER={'blur':([1]*9,9,0),'sharpen':([0,-1,0,-1,5,-1,0,-1,0],1,0),'emboss':([-2,-1,0,-1,1,1,0,1,2],1,128),'edge':([-1,-1,-1,-1,8,-1,-1,-1,-1],1,0)}
def px(d,w,i):return d[i*4:i*4+4]
def proc(kind,d,w,h,o):
    out=list(d)
    if kind in KER:
        K,div,off=KER[kind]
        for y in range(h):
            for x in range(w):
                for c in range(3):
                    s=0
                    for j in range(9):
                        yy=min(h-1,max(0,y+j//3-1));xx=min(w-1,max(0,x+j%3-1))
                        s+=K[j]*d[(yy*w+xx)*4+c]
                    out[(y*w+x)*4+c]=cl(fl(s/div)+off)
        return out
    if kind=='pixelate':
        b=o['size']
        for by in range(0,h,b):
            for bx in range(0,w,b):
                ys=range(by,min(h,by+b));xs=range(bx,min(w,bx+b));n=len(ys)*len(xs)
                for c in range(4):
                    v=fl(sum(d[(y*w+x)*4+c] for y in ys for x in xs)/n)
                    for y in ys:
                        for x in xs:out[(y*w+x)*4+c]=v
        return out
    for i in range(w*h):
        r,g,b,a=d[i*4:i*4+4]
        if kind=='gray':R=G=B=gray(r,g,b)
        elif kind=='sepia':
            am=o['amount']/100
            t=[0.393*r+0.769*g+0.189*b,0.349*r+0.686*g+0.168*b,0.272*r+0.534*g+0.131*b]
            s=[fl(min(255,v)) for v in t]
            R,G,B=[fl(c+(sv-c)*am) for c,sv in zip((r,g,b),s)]
        elif kind=='invert':R,G,B=255-r,255-g,255-b
        elif kind=='posterize':
            n=o['levels'];q=lambda c:fl(math.floor(c*n/256)*255/(n-1));R,G,B=q(r),q(g),q(b)
        elif kind=='threshold':R=G=B=255 if gray(r,g,b)>=o['t'] else 0
        elif kind=='solarize':t=o['t'];R,G,B=[c if c<t else 255-c for c in (r,g,b)]
        elif kind=='gamma':
            e=1/o['g'];R,G,B=[fl(255*math.pow(c/255,e)) for c in (r,g,b)]
        elif kind=='hue':
            hh,l,s=colorsys.rgb_to_hls(r/255,g/255,b/255)
            q=colorsys.hls_to_rgb((hh+o['deg']/360)%1,l,s);R,G,B=[fl(v*255) for v in q]
        elif kind=='duotone':
            lo=[int(o['dark'][k:k+2],16) for k in (1,3,5)];hi=[int(o['light'][k:k+2],16) for k in (1,3,5)];y=gray(r,g,b)
            R,G,B=[fl(lo[k]+(hi[k]-lo[k])*y/255) for k in range(3)]
        out[i*4:i*4+3]=[R,G,B]
    return out
OPT={'sepia':lambda:{'amount':random.choice([0,25,50,100,73])},'posterize':lambda:{'levels':random.randint(2,16)},'threshold':lambda:{'t':random.randint(0,255)},'solarize':lambda:{'t':random.randint(0,255)},'gamma':lambda:{'g':random.choice([0.1,0.5,1,1.5,2.2,5])},'hue':lambda:{'deg':random.randint(-180,180)},'duotone':lambda:{'dark':'#%06x'%random.randint(0,2**24-1),'light':'#%06x'%random.randint(0,2**24-1)},'pixelate':lambda:{'size':random.randint(2,10)}}
KINDS=['gray','sepia','invert','posterize','threshold','solarize','gamma','hue','duotone','pixelate','blur','sharpen','emboss','edge']
cases=[]
for k in KINDS:
    for _ in range(40):
        w,h=random.randint(1,9),random.randint(1,9)
        d=[random.randint(0,255) for _ in range(w*h*4)]
        if random.random()<.3:
            for i in range(w*h):
                v=random.randint(0,255);d[i*4:i*4+3]=[v,v,v] if random.random()<.5 else d[i*4:i*4+3]
        o=OPT.get(k,lambda:{})()
        cases.append([k,w,h,d,o,proc(k,d,w,h,o)])
json.dump(cases,open('/tmp/pw/img-cases.json','w'))
# e2e png (opaque 8x6)
def png(w,h,rgb):
    raw=b''.join(b'\x00'+bytes(rgb[y*w*3:(y+1)*w*3]) for y in range(h))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b'')
W,H=11,7;rgb=[random.randint(0,255) for _ in range(W*H*3)]
open('/tmp/pw/e2e.png','wb').write(png(W,H,rgb))
rgba=[]
for i in range(W*H):rgba+=rgb[i*3:i*3+3]+[255]
e2e={'w':W,'h':H,'exp':{k:proc(k,rgba,W,H,{**{'sepia':{'amount':100},'posterize':{'levels':4},'threshold':{'t':128},'solarize':{'t':128},'gamma':{'g':1.5},'hue':{'deg':90},'duotone':{'dark':'#1a1a40','light':'#ffd27f'},'pixelate':{'size':8}}.get(k,{})}) for k in KINDS}}
json.dump(e2e,open('/tmp/pw/img-e2e.json','w'))
print(len(cases))
