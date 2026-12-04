import json,random
from decimal import Decimal,ROUND_HALF_UP
from math import floor
random.seed(91)
ca=[]
def r4(x):
    s=str(Decimal(x).quantize(Decimal('0.0001'),rounding=ROUND_HALF_UP)).rstrip('0').rstrip('.')
    return '0' if s in('-0','') else s
px=lambda x:r4(x)+'px'
def hexc():return '#'+''.join(random.choice('0123456789abcdef') for _ in range(6))
def inp(): return random.choice([0,1,2,3,5,8,12,16,24,-4,-12,2.5,0.25,7.75,100,33.3333,0.00004])
def rgba(h,p):return 'rgba(%d, %d, %d, %s)'%(int(h[1:3],16),int(h[3:5],16),int(h[5:7],16),r4(p/100))
def S(x):return str(x)
def short(c):
    c=c.upper() if random.random()<.5 else c
    return c
for _ in range(100):
    x,y,b,s=inp(),inp(),abs(inp()),inp();c=hexc();o=random.choice([0,100,35,12.5,99.99,7]);ins=random.choice(['yes','no'])
    cc=c.upper() if random.random()<.3 else c
    ca.append(['boxshadow',{'x':S(x),'y':S(y),'blur':S(b),'spread':S(s),'color':cc,'opacity':S(o),'inset':ins},{'css':'box-shadow: %s%s %s %s %s %s;'%('inset ' if ins=='yes' else '',px(x),px(y),px(b),px(s),rgba(c,o))}])
    ca.append(['textshadow',{'x':S(x),'y':S(y),'blur':S(b),'color':c,'opacity':S(o)},{'css':'text-shadow: %s %s %s %s;'%(px(x),px(y),px(b),rgba(c,o))}])
    q=[random.choice([0,4,8,24,12.5]) for _ in range(4)]
    tl,tr,br,bl=q
    l=[tl] if tl==tr==br==bl else [tl,tr] if (tl==br and tr==bl) else [tl,tr,br] if tr==bl else [tl,tr,br,bl]
    ca.append(['radius',dict(zip(['tl','tr','br','bl'],map(S,q))),{'css':'border-radius: %s;'%' '.join(px(z) for z in l)}])
    typ=random.choice(['linear','radial']);a=random.choice([0,45,90,135,180,270,12.5]);p=random.choice([0,10,25.5]);q2=random.choice([50,75,100]);c1,c2=hexc(),hexc()
    st=' %s %s%%, %s %s%%'%(c1,r4(p),c2,r4(q2))
    ca.append(['gradient',{'type':typ,'angle':S(a),'c1':c1,'s1':S(p),'c2':c2,'s2':S(q2)},{'css':'background: %s;'%('radial-gradient(circle,%s)'%st if typ=='radial' else 'linear-gradient(%sdeg,%s)'%(r4(a),st))}])
    gc=hexc();bl,op,bo,ra=abs(inp()),random.choice([0,20,100,5.5]),random.choice([0,30,100]),abs(inp())
    ca.append(['glass',{'color':gc,'opacity':S(op),'blur':S(bl),'border':S(bo),'radius':S(ra)},{'css':'background: %s;\nbackdrop-filter: blur(%s);\n-webkit-backdrop-filter: blur(%s);\nborder: 1px solid %s;\nborder-radius: %s;'%(rgba(gc,op),px(bl),px(bl),rgba(gc,bo),px(ra))}])
    bg=hexc();d,bb,k,ra=abs(inp()),abs(inp()),random.choice([0,12,50,100,33.3,7.5]),abs(inp());f=k/100
    rg=[int(bg[i:i+2],16) for i in (1,3,5)];H=lambda a:'#'+''.join('%02x'%v for v in a)
    lt=H([min(255,floor(v+(255-v)*f+0.5)) for v in rg]);dk=H([max(0,floor(v*(1-f)+0.5)) for v in rg])
    ca.append(['neu',{'bg':bg,'dist':S(d),'blur':S(bb),'int':S(k),'radius':S(ra)},{'light':lt,'dark':dk,'css':'background: %s;\nborder-radius: %s;\nbox-shadow: %s %s %s %s, %s %s %s %s;'%(bg,px(ra),px(d),px(d),px(bb),dk,px(-d),px(-d),px(bb),lt)}])
    bc=hexc();w,off,ra=abs(inp()),inp(),abs(inp())
    ca.append(['brutal',{'bg':bg,'bcolor':bc,'width':S(w),'offset':S(off),'radius':S(ra)},{'css':'background: %s;\nborder: %s solid %s;\nborder-radius: %s;\nbox-shadow: %s %s 0 %s;'%(bg,px(w),bc,px(ra),px(off),px(off),bc)}])
    fg=hexc();ra,py,pp=abs(inp()),abs(inp()),abs(inp());fs=random.choice([10,14,16,18.5,0.5])
    ca.append(['button',{'bg':bg,'fg':fg,'radius':S(ra),'py':S(py),'px':S(pp),'size':S(fs)},{'css':'background: %s;\ncolor: %s;\nborder: none;\nborder-radius: %s;\npadding: %s %s;\nfont-size: %s;\ncursor: pointer;'%(bg,fg,px(ra),px(py),px(pp),px(fs))}])
ca.append(['boxshadow',{'x':'1','y':'1','blur':'1','spread':'0','color':'#abc','opacity':'50','inset':'no'},{'css':'box-shadow: 1px 1px 1px 0px rgba(170, 187, 204, 0.5);'}])
ca.append(['neu',{'bg':'#fff','dist':'5','blur':'10','int':'10','radius':'4'},{'light':'#ffffff','dark':'#e6e6e6','css':'background: #ffffff;\nborder-radius: 4px;\nbox-shadow: 5px 5px 10px #e6e6e6, -5px -5px 10px #ffffff;'}])
for k,v in [('boxshadow',{'x':'1','y':'1','blur':'-1','spread':'0','color':'#000000','opacity':'5','inset':'no'}),('boxshadow',{'x':'1','y':'1','blur':'1','spread':'0','color':'red','opacity':'5','inset':'no'}),('boxshadow',{'x':'1','y':'1','blur':'1','spread':'0','color':'#000000','opacity':'101','inset':'no'}),('boxshadow',{'x':'','y':'1','blur':'1','spread':'0','color':'#000000','opacity':'5','inset':'no'}),('textshadow',{'x':'1','y':'1','blur':'1','color':'#12345','opacity':'5'}),('radius',{'tl':'-1','tr':'1','br':'1','bl':'1'}),('gradient',{'type':'linear','angle':'0','c1':'#000000','s1':'60','c2':'#ffffff','s2':'40'}),('gradient',{'type':'linear','angle':'0','c1':'#000000','s1':'0','c2':'white','s2':'40'}),('glass',{'color':'#ffffff','opacity':'20','blur':'-1','border':'30','radius':'4'}),('neu',{'bg':'#e0e5ec','dist':'9','blur':'18','int':'101','radius':'4'}),('brutal',{'bg':'#ffd166','bcolor':'#11','width':'3','offset':'6','radius':'0'}),('button',{'bg':'#3366ff','fg':'#ffffff','radius':'8','py':'12','px':'24','size':'0'})]:ca.append([k,v,'ERR'])
json.dump({'tx':[],'ca':ca},open('/tmp/pw/css-cases.json','w'));print(len(ca))
