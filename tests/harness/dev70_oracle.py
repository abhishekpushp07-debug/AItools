import json,random
random.seed(70)
def even(n):return n-n%2
def crop(sw,sh,x,y,w,h):
    if x<0 or y<0:return {"error":"Left and top cannot be negative"}
    if w<16 or h<16:return {"error":"Crop width and height must be at least 16"}
    if x+w>sw or y+h>sh:return {"error":"The crop area is outside the video"}
    return {"x":x,"y":y,"w":even(w),"h":even(h)}
def rot(sw,sh,d):
    if d not in(90,180,270):return {"error":"Rotation must be 90, 180 or 270 degrees"}
    return {"w":even(sw),"h":even(sh)} if d==180 else {"w":even(sh),"h":even(sw)}
def rate(r):
    if not(0.25<=r<=4):return {"error":"Speed must be from 0.25 to 4"}
    return {"v":r}
D={"crop":[],"rot":[],"rate":[]}
for _ in range(80):
    sw=random.randint(40,2000);sh=random.randint(40,2000)
    if random.random()<.65:
        x=random.randint(0,sw-16);y=random.randint(0,sh-16);w=random.randint(16,sw-x);h=random.randint(16,sh-y)
    else:
        x=random.randint(-5,sw);y=random.randint(-5,sh);w=random.randint(0,sw+10);h=random.randint(0,sh+10)
    D["crop"].append({"a":[sw,sh,x,y,w,h],"out":crop(sw,sh,x,y,w,h)})
for _ in range(30):
    sw=random.randint(16,4000);sh=random.randint(16,4000);d=random.choice([90,180,270,0,45,360,-90,90,270])
    D["rot"].append({"a":[sw,sh,d],"out":rot(sw,sh,d)})
for r in [0.25,0.3,0.5,1,2,3.99,4,0.24,0,-1,4.01,10,1.5,0.1]:
    D["rate"].append({"a":r,"out":rate(r)})
json.dump(D,open('/tmp/pw/dev70-cases.json','w'))
print({k:(sum('error' in c['out'] for c in v),len(v)) for k,v in D.items()})
