import json,random
from PIL import Image
random.seed(27)
SETS={'standard':'@%#*+=-:. ','blocks':'\u2588\u2593\u2592\u2591 ','simple':'#. ','binary':'10'}
def ascii_map(d,w,h,s,inv):
    cs=list(SETS[s]);n=len(cs);L=[]
    for y in range(h):
        row=''
        for x in range(w):
            r,g,b,a=d[(y*w+x)*4:(y*w+x)*4+4]
            c=[(v*a+255*(255-a))//255 for v in (r,g,b)]
            gr=(299*c[0]+587*c[1]+114*c[2])//1000;k=gr*n//256
            if inv:k=n-1-k
            row+=cs[k]
        L.append(row)
    return '\n'.join(L)
def pixelate(d,w,h,b):
    o=[0]*len(d)
    for by in range(0,h,b):
        for bx in range(0,w,b):
            x1=min(w,bx+b);y1=min(h,by+b);cnt=(x1-bx)*(y1-by);s=[0]*4
            for y in range(by,y1):
                for x in range(bx,x1):
                    i=(y*w+x)*4
                    for k in range(4):s[k]+=d[i+k]
            m=[(v+cnt//2)//cnt for v in s]
            for y in range(by,y1):
                for x in range(bx,x1):
                    i=(y*w+x)*4;o[i:i+4]=m
    return o
def rgba(w,h):
    mode=random.choice(['rand','alpha','flat'])
    d=[]
    for _ in range(w*h):
        if mode=='rand':d+= [random.randint(0,255) for _ in range(4)][:3]+[255]
        elif mode=='alpha':d+=[random.randint(0,255) for _ in range(3)]+[random.choice([0,1,50,128,254,255])]
        else:d+=[200,100,50,255]
    return d
A=[];P=[]
for _ in range(60):
    w=random.randint(1,12);h=random.randint(1,8);d=rgba(w,h)
    for s in SETS:
        inv=random.random()<.5;A.append([d,w,h,s,inv,ascii_map(d,w,h,s,inv)])
for _ in range(60):
    w=random.randint(1,20);h=random.randint(1,15);d=rgba(w,h);b=random.choice([1,2,3,4,5,7,8,16,256])
    P.append([d,w,h,b,pixelate(d,w,h,b)])
# UI fixtures
im=Image.new('RGBA',(40,20),(0,0,0,255))
for x in range(20,40):
    for y in range(20):im.putpixel((x,y),(255,255,255,255))
im.save('/tmp/pw/src/halves.png')
random.seed(5);im2=Image.new('RGBA',(37,23));im2.putdata([tuple(random.randint(0,255) for _ in range(3))+(255,) for _ in range(37*23)]);im2.save('/tmp/pw/src/noise37.png')
d2=list(im2.tobytes());json.dump({'A':A,'P':P,'noise':{'w':37,'h':23,'b':8,'exp':pixelate(d2,37,23,8)}},open('/tmp/pw/dev27-cases.json','w'))
print(len(A),len(P))
