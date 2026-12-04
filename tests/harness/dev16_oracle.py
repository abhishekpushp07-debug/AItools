import json,random,math
random.seed(16)
fl=lambda x:math.floor(x+0.5)
cl=lambda x:0 if x<0 else 255 if x>255 else x
M32=0xFFFFFFFF
def mb(a):
    st=[a&M32]
    def f():
        a=(st[0]+0x6D2B79F5)&M32;st[0]=a
        t=((a^(a>>15))*(1|a))&M32
        t=((t+(((t^(t>>7))*(61|t))&M32))&M32)^t
        return ((t^(t>>14))&M32)/4294967296
    return f
def lin(c):
    c=c/255;return c/12.92 if c<=0.04045 else math.pow((c+0.055)/1.055,2.4)
def unl(v):
    v=v*12.92 if v<=0.0031308 else 1.055*math.pow(v,1/2.4)-0.055
    return cl(fl(v*255))
CB={'protan':[[0.152286,1.052583,-0.204868],[0.114503,0.786281,0.099216],[-0.003882,-0.048116,1.051998]],
'deutan':[[0.367322,0.860646,-0.227968],[0.280085,0.672501,0.047413],[-0.011820,0.042940,0.968881]],
'tritan':[[1.255528,-0.076749,-0.178779],[-0.078411,0.930809,0.147602],[0.004733,0.691367,0.303900]],
'achroma':[[0.2126,0.7152,0.0722]]*3}
def proc(kind,d,w,h,o):
    if kind=='noisetex':
        W=max(1,min(2048,int(o['w'])));H=max(1,min(2048,int(o['h'])));r=mb(int(o['seed']));out=[]
        for i in range(W*H):
            if o['color']=='color':
                a=int(r()*256);b=int(r()*256);c=int(r()*256);out+=[a,b,c,255]
            else:
                v=int(r()*256);out+=[v,v,v,255]
        return W,H,out
    out=[0]*len(d)
    if kind=='cbsim':
        M=CB[o['mode']]
        for i in range(0,len(d),4):
            l=[lin(d[i]),lin(d[i+1]),lin(d[i+2])]
            for c in range(3):
                v=M[c][0]*l[0]+M[c][1]*l[1]+M[c][2]*l[2];v=0 if v<0 else 1 if v>1 else v
                out[i+c]=unl(v)
            out[i+3]=d[i+3]
    elif kind=='vignette':
        s=o['amount']/100
        for y in range(h):
            for x in range(w):
                nx=(x+.5-w/2)/(w/2);ny=(y+.5-h/2)/(h/2);f=1-s*((nx*nx+ny*ny)/2);i=(y*w+x)*4
                for c in range(3):out[i+c]=cl(fl(d[i+c]*f))
                out[i+3]=d[i+3]
    elif kind=='grain':
        a=o['amount']*2.55;r=mb(int(o['seed']))
        for i in range(0,len(d),4):
            n=(r()-.5)*2*a
            for c in range(3):out[i+c]=cl(fl(d[i+c]+n))
            out[i+3]=d[i+3]
    return w,h,out
OPT={'cbsim':lambda:{'mode':random.choice(['protan','deutan','tritan','achroma'])},'vignette':lambda:{'amount':random.choice([0,10,60,100,33,77])},
'grain':lambda:{'amount':random.choice([0,5,25,100,50]),'seed':random.choice([0,1,42,9999,random.randint(0,9999)])},
'noisetex':lambda:{'w':random.randint(8,60),'h':random.randint(8,60),'seed':random.randint(0,9999),'color':random.choice(['mono','color'])}}
cases=[]
for k in OPT:
    for _ in range(50):
        w,h=random.randint(1,14),random.randint(1,14);d=[random.randint(0,255) for _ in range(w*h*4)]
        if random.random()<.3:d=[random.choice([0,255,128]) for _ in range(w*h*4)]
        o=OPT[k]();W,H,out=proc(k,d,w,h,o);cases.append([k,w,h,d,o,W,H,out])
json.dump(cases,open('dev16-cases.json','w'))
Wd,Hd=64,48;rgba=[]
for y in range(Hd):
    for x in range(Wd):
        r=int(255*x/(Wd-1));g=int(255*y/(Hd-1));b=128
        if 10<=x<26 and 8<=y<24:r,g,b=240,240,240
        if (x-44)**2+(y-30)**2<=100:r,g,b=20,30,60
        rgba+=[r,g,b,255]
e={}
for k,o in [('cbsim',{'mode':'protan'}),('vignette',{'amount':60}),('grain',{'amount':25,'seed':1}),('noisetex',{'w':64,'h':48,'seed':1,'color':'mono'})]:
    e[k]=list(proc(k,rgba,Wd,Hd,o))
json.dump(e,open('dev16-e2e.json','w'));print(len(cases))
