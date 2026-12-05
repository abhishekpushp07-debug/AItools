import sys,json
from PIL import Image
path=sys.argv[1];w,h=int(sys.argv[2]),int(sys.argv[3]);px=json.load(open(sys.argv[4]))
im=Image.open(path);im.load();rgb=im.convert('RGB')
q=lambda x:min(5,x*6//256)
ok=im.size==(w,h)
got=list(rgb.getdata());bad=0
for i in range(w*h):
    r,g,b=px[i*4:i*4+3];e=(q(r)*51,q(g)*51,q(b)*51)
    if got[i]!=e:bad+=1
print(json.dumps([ok,bad]))
