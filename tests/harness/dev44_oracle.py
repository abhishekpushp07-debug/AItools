import json,random
from PIL import Image
random.seed(44)
def hexc(c):return tuple(int(c[i:i+2],16) for i in (1,3,5))+(255,)
def layout(style,iw,ih,pad):
    iw=int(iw//1);ih=int(ih//1);pad=int(pad//1)
    if style not in('phone','laptop','browser'):return 'ERR'
    if not(1<=iw<=8192 and 1<=ih<=8192):return 'ERR'
    if not 0<=pad<=128:return 'ERR'
    if style=='phone':return {'w':iw+28+2*pad,'h':ih+28+2*pad,'img':{'x':pad+14,'y':pad+14},'rects':[{'x':pad,'y':pad,'w':iw+28,'h':ih+28,'c':'#111111'}],'dots':[]}
    if style=='laptop':return {'w':iw+64+2*pad,'h':ih+38+2*pad,'img':{'x':pad+32,'y':pad+12},'rects':[{'x':pad+20,'y':pad,'w':iw+24,'h':ih+24,'c':'#1b1b1b'},{'x':pad,'y':pad+ih+24,'w':iw+64,'h':14,'c':'#c9c9c9'}],'dots':[]}
    rects=[{'x':pad,'y':pad,'w':iw,'h':40,'c':'#f1f3f4'}]
    if iw>=120:rects.append({'x':pad+72,'y':pad+10,'w':iw-88,'h':20,'c':'#ffffff'})
    return {'w':iw+2*pad,'h':ih+40+2*pad,'img':{'x':pad,'y':pad+40},'rects':rects,'dots':[{'x':pad+14+i*16,'y':pad+20,'r':5,'c':'#c7c7c7'} for i in range(3)]}
L=[]
for _ in range(150):
    L.append([random.choice(['phone','laptop','browser']*5+['tablet']),random.choice([1,37,119,120,200,640,8192,200,640,119,8193,12.9]),random.choice([1,23,120,480,8192,120,480,23,0]),random.choice([0,1,16,64,128,16,0,1,129,3.5]),None])
for c in L:c[4]=layout(*c[:4])
src=Image.open('/tmp/pw/src/noise37.png').convert('RGBA')
big=Image.new('RGBA',(160,50),(40,90,160,255))
ui={}
for name,im in (('noise',src),('wide',big)):
  for style in('phone','laptop','browser'):
    iw,ih=im.size;pad=16;lay=layout(style,iw,ih,pad);sh=Image.new('RGBA',(lay['w'],lay['h']),(0,0,0,0))
    for r in lay['rects']:sh.paste(Image.new('RGBA',(r['w'],r['h']),hexc(r['c'])),(r['x'],r['y']))
    sh.paste(im,(lay['img']['x'],lay['img']['y']))
    ix,iy=lay['img']['x'],lay['img']['y']
    probes=[[0,0],[lay['w']-1,lay['h']-1],[ix,iy],[ix+iw-1,iy+ih-1],[ix+3,iy+3]]
    for r in lay['rects']:probes+= [[r['x'],r['y']],[r['x']+r['w']-1,r['y']+r['h']-1]]
    for d in lay['dots']:sh.putpixel((d['x'],d['y']),hexc(d['c']));probes.append([d['x'],d['y']])
    for _ in range(20):probes.append([random.randint(ix,ix+iw-1),random.randint(iy,iy+ih-1)])
    ui[name+'_'+style]={'w':lay['w'],'h':lay['h'],'probes':[[x,y,list(sh.getpixel((x,y)))] for x,y in probes]}
json.dump({'L':L,'ui':ui},open('/tmp/pw/dev44-cases.json','w'))
from PIL import Image as I
big.save('/tmp/pw/src/mk_wide.png');print(len(L),sum(c[4]=='ERR' for c in L),len(ui))
