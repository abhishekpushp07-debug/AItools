import json,subprocess,base64,math
F={'a':'/tmp/pw/vfx/a.webm','b':'/tmp/pw/vfx/b.webm'}
def probe(p):
    o=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-show_entries','format=duration','-of','json',p]);j=json.loads(o)
    return j['streams'][0]['width'],j['streams'][0]['height'],float(j['format']['duration'])
def rgb(p,t,w,h):
    o=subprocess.check_output(['ffmpeg','-v','error','-ss','%.4f'%t,'-i',p,'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
    if len(o)<w*h*3:return None
    i=((h>>1)*w+(w>>1))*3;return list(o[i:i+3])
def b64(p):return base64.b64encode(open(p,'rb').read()).decode()
cases={'info':[],'frames':[],'thumbs':[]}
for k,p in F.items():
    w,h,d=probe(p);g=math.gcd(w,h)
    cases['info'].append({'f':k,'in':b64(p),'size':len(open(p,'rb').read()),'exp':{'duration':d,'width':w,'height':h,'aspect':'%d:%d'%(w//g,h//g)}})
    ts=[0.3,d*0.25,d*0.5+0.07,d-0.2,0,d-0.15] if k=='a' else [0.1,0.35,0.6,0.85,1.2,1.7,1.95]
    for t in ts:
        t=round(t,3)
        cases['frames'].append({'f':k,'in':b64(p),'times':str(t),'exp':[{'t':t,'w':w,'h':h,'rgb':rgb(p,t,w,h)}]})
    ts2=[0.3,1.5,2.5,5.5] if k=='a' else [0.1,0.6,1.1,1.6]
    cases['frames'].append({'f':k,'in':b64(p),'times':', '.join(str(t) for t in ts2)+',','exp':[{'t':t,'w':w,'h':h,'rgb':rgb(p,t,w,h)} for t in ts2]})
    for bad in ['','  ','abc','-1',str(d+5),'1,x','0,'+','.join(['1']*51)]:
        cases['frames'].append({'f':k,'in':b64(p),'times':bad,'exp':None})
    for n,c,tw in [(6,3,160),(4,2,100),(1,1,320),(5,4,64),(12,5,80),(7,3,40),(24,8,50)]:
        th=max(1,int(tw*h/w+0.5));rows=-(-n//c);times=[d*(i+.5)/n for i in range(n)]
        cells=[]
        for t in times:
            a=rgb(p,max(0,t-0.07),w,h);b=rgb(p,min(d-0.02,t+0.07),w,h)
            cells.append(rgb(p,t,w,h) if a and b and max(abs(x-y) for x,y in zip(a,b))<8 else None)
        cases['thumbs'].append({'f':k,'in':b64(p),'p':{'count':str(n),'cols':str(c),'tw':str(tw)},'exp':{'w':c*tw,'h':rows*th,'rows':rows,'cols':c,'count':n,'cells':cells,'times':times}})
    for bp in [{'count':'0','cols':'3','tw':'160'},{'count':'25','cols':'3','tw':'160'},{'count':'4','cols':'9','tw':'160'},{'count':'4','cols':'2','tw':'39'},{'count':'4.5','cols':'2','tw':'100'},{'count':'x','cols':'2','tw':'100'}]:
        cases['thumbs'].append({'f':k,'in':b64(p),'p':bp,'exp':None})
cases['bad']=base64.b64encode(b'not a video at all').decode()
json.dump(cases,open('/tmp/pw/media4-cases.json','w'));print({k:len(v) for k,v in cases.items() if isinstance(v,list)})
