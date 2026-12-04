import json,random,math
random.seed(33)
fl=lambda x:math.floor(x+0.5)
def proc(kind,d,w,h,o):
    if kind=='flip':
        fh=o['mode'] in('h','both');fv=o['mode'] in('v','both');out=[0]*len(d)
        for y in range(h):
            for x in range(w):
                sx=w-1-x if fh else x;sy=h-1-y if fv else y
                out[(y*w+x)*4:(y*w+x)*4+4]=d[(sy*w+sx)*4:(sy*w+sx)*4+4]
        return w,h,out
    if kind=='border':
        b=o['width'];W,H=w+2*b,h+2*b;col=[int(o['color'][k:k+2],16) for k in (1,3,5)];out=[]
        for y in range(H):
            for x in range(W):
                if b<=x<b+w and b<=y<b+h:s=((y-b)*w+(x-b))*4;out+=d[s:s+4]
                else:out+=col+[255]
        return W,H,out
    if kind=='circle':
        s=min(w,h);ox=(w-s)//2;oy=(h-s)//2;r=s/2;out=[0]*(s*s*4)
        for y in range(s):
            for x in range(s):
                dx=x+.5-r;dy=y+.5-r
                if dx*dx+dy*dy<=r*r:
                    j=((y+oy)*w+x+ox)*4;out[(y*s+x)*4:(y*s+x)*4+4]=d[j:j+4]
        return s,s,out
    if kind=='round':
        rad=fl(min(w,h)*o['pct']/100);out=list(d)
        for y in range(h):
            for x in range(w):
                cx=rad if x<rad else (w-rad if x>=w-rad else None);cy=rad if y<rad else (h-rad if y>=h-rad else None)
                if cx is not None and cy is not None:
                    dx=x+.5-cx;dy=y+.5-cy
                    if dx*dx+dy*dy>rad*rad:out[(y*w+x)*4+3]=0
        return w,h,out
OPT={'flip':lambda:{'mode':random.choice(['h','v','both'])},'border':lambda:{'width':random.randint(0,12),'color':'#%06x'%random.randint(0,2**24-1)},'circle':lambda:{},'round':lambda:{'pct':random.choice([0,10,20,33,50,7])}}
cases=[]
for k in OPT:
    for _ in range(50):
        w,h=random.randint(1,14),random.randint(1,14);d=[random.randint(0,255) for _ in range(w*h*4)]
        o=OPT[k]();W,H,out=proc(k,d,w,h,o);cases.append([k,w,h,d,o,W,H,out])
json.dump(cases,open('/tmp/pw/img2-cases.json','w'))
# e2e source pixels = s.png
W,H=64,48;rgba=[]
for y in range(H):
    for x in range(W):
        r=int(255*x/(W-1));g=int(255*y/(H-1));b=128
        if 10<=x<26 and 8<=y<24:r,g,b=240,240,240
        if (x-44)**2+(y-30)**2<=100:r,g,b=20,30,60
        rgba+=[r,g,b,255]
e={}
for k,o in [('flip',{'mode':'h'}),('circle',{}),('round',{'pct':20}),('border',{'width':10,'color':'#222222'})]:
    w,h,out=proc(k,rgba,W,H,o);e[k]=[w,h,out]
json.dump(e,open('/tmp/pw/img2-e2e.json','w'))
print(len(cases))
