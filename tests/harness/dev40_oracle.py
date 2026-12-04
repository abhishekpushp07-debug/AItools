import json,random
from PIL import Image
random.seed(40)
def halftone(d,w,h,cell,inv):
    o=[0]*len(d);bg=0 if inv else 255;fg=255 if inv else 0
    for by in range(0,h,cell):
        for bx in range(0,w,cell):
            x1=min(w,bx+cell);y1=min(h,by+cell);cnt=(x1-bx)*(y1-by);s=0
            for y in range(by,y1):
                for x in range(bx,x1):
                    i=(y*w+x)*4;r,g,b,a=d[i:i+4]
                    c=[(v*a+255*(255-a))//255 for v in (r,g,b)]
                    s+=(299*c[0]+587*c[1]+114*c[2])//1000
            L=(s+cnt//2)//cnt;cov=L if inv else 255-L
            for y in range(by,y1):
                for x in range(bx,x1):
                    dx=2*(x-bx)+1-cell;dy=2*(y-by)+1-cell
                    v=fg if (dx*dx+dy*dy)*255*355<=4*cov*cell*cell*113 else bg
                    i=(y*w+x)*4;o[i:i+4]=[v,v,v,255]
    return o
def rgba(w,h):
    m=random.choice(['rand','alpha','flat','grad']);d=[]
    for k in range(w*h):
        if m=='rand':d+=[random.randint(0,255) for _ in range(3)]+[255]
        elif m=='alpha':d+=[random.randint(0,255) for _ in range(3)]+[random.choice([0,1,50,128,254,255])]
        elif m=='grad':v=(k%w)*255//max(1,w-1);d+=[v,v,v,255]
        else:d+=[200,100,50,255]
    return d
H=[]
for _ in range(80):
    w=random.randint(1,40);h=random.randint(1,40);d=rgba(w,h);c=random.choice([2,3,4,5,8,13,16,64]);inv=random.random()<.4
    H.append([d,w,h,c,inv,halftone(d,w,h,c,inv)])
im=Image.open('/tmp/pw/src/noise37.png').convert('RGBA');W,Hh=im.size;nd=list(im.tobytes())
ui={'w':W,'h':Hh,'exp':halftone(nd,W,Hh,8,False),'expi':halftone(nd,W,Hh,5,True)}
json.dump({'H':H,'ui':ui},open('/tmp/pw/dev40-cases.json','w'));print(len(H),W,Hh)
