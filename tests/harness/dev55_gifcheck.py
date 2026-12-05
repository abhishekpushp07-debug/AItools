import sys,json
from PIL import Image,ImageSequence
path=sys.argv[1];case=json.load(open(sys.argv[2]));idx=int(sys.argv[3])
c=case['enc'][idx]
im=Image.open(path)
expdur=c['dcs']*10
durs=[];pix=[]
for fr in ImageSequence.Iterator(im):
    durs.append(fr.info.get('duration'))
    pix.append([list(p) for p in fr.convert('RGB').getdata()])
res={"nfr":len(pix),"size":list(im.size),"loop":im.info.get('loop',1),"dur0":durs[0] if durs else None}
ok=len(pix)==len(c['frames']) and list(im.size)==[c['w'],c['h']] and all(d==expdur for d in durs)
ok=ok and ((im.info.get('loop',None)==0) if c['loop'] else (im.info.get('loop',None) is None))
for got,expf in zip(pix,c['exp']):
    if got!=expf:ok=False
res["ok"]=bool(ok)
print(json.dumps(res))
