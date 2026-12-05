import json,random
from PIL import Image
random.seed(43)
BAR={'mac':28,'win':32}
BARC={'mac':(236,236,236,255),'win':(255,255,255,255)}
DOTS=[(255,95,87,255),(254,188,46,255),(40,200,64,255)]
def layout(style,iw,ih,pad):
    iw=int(iw//1);ih=int(ih//1);pad=int(pad//1)
    if style not in BAR:return 'ERR'
    if not(1<=iw<=8192 and 1<=ih<=8192):return 'ERR'
    if not 0<=pad<=128:return 'ERR'
    bar=BAR[style]
    return {'w':iw+2*pad,'h':ih+bar+2*pad,'bar':bar,'barColor':'#ececec' if style=='mac' else '#ffffff','img':{'x':pad,'y':pad+bar,'w':iw,'h':ih},'bar_rect':{'x':pad,'y':pad,'w':iw,'h':bar},'dots':[{'x':pad+16+i*20,'y':pad+14,'r':6,'c':c} for i,c in enumerate(['#ff5f57','#febc2e','#28c840'])] if style=='mac' else []}
L=[]
for _ in range(120):
    L.append([random.choice(['mac','win','mac','win','linux']),random.choice([1,37,200,640,8192,8193,0,12.9]),random.choice([1,23,120,480,8192,8193,0]),random.choice([0,1,16,64,128,129,-1,3.5]),None])
for c in L:c[4]=layout(*c[:4])
im=Image.open('/tmp/pw/src/noise37.png').convert('RGBA');iw,ih=im.size
ui={}
for style in ('mac','win'):
    pad=16;lay=layout(style,iw,ih,pad);sh=Image.new('RGBA',(lay['w'],lay['h']),(0,0,0,0))
    bar=Image.new('RGBA',(iw,lay['bar']),BARC[style]);sh.paste(bar,(pad,pad));sh.paste(im,(pad,pad+lay['bar']))
    probes=[[0,0],[lay['w']-1,lay['h']-1],[pad+2,pad+2],[pad+iw-2,pad+2],[pad,pad+lay['bar']],[pad+iw-1,pad+lay['bar']+ih-1],[pad+5,pad+lay['bar']+7]]
    if style=='mac':
        for i in range(2):probes.append([pad+16+i*20,pad+14])
    for _ in range(25):probes.append([random.randint(pad,pad+iw-1),random.randint(pad+lay['bar'],pad+lay['bar']+ih-1)])
    if style=='mac':
        for i in range(2):sh.putpixel((pad+16+i*20,pad+14),DOTS[i])
    ui[style]={'w':lay['w'],'h':lay['h'],'probes':[[x,y,list(sh.getpixel((x,y)))] for x,y in probes]}
json.dump({'L':L,'ui':ui},open('/tmp/pw/dev43-cases.json','w'));print(len(L),sum(c[4]=='ERR' for c in L),ui['mac']['w'],ui['mac']['h'])
