import json,sys
W,H=320,240;FS=W*H*3
raw=open('/tmp/pw/fx/v.rgb','rb').read()
frames=json.load(open('/tmp/pw/vf-frames.json'))
def px(k,x,y):o=k*FS+(y*W+x)*3;return list(raw[o:o+3])
n=f=0;worst=0
for eng in ['chrome','mobile','firefox']:
    for k in frames:
        r=json.load(open('/tmp/pw/out/vf-%s-%d.json'%(eng,k)))
        n+=3
        if (r['w'],r['h'])!=(W,H) or r['type']!='image/png':f+=1;print('FAIL dims/type',eng,k,r['w'],r['h'],r['type']);continue
        for got,(x,y) in zip(r['c'],[(160,120),(10,10),(310,230)]):
            e=px(k,x,y);d=max(abs(a-b) for a,b in zip(got,e));worst=max(worst,d)
            if d>10:
                f+=1
                if f<15:print('FAIL color',eng,'frame',k,(x,y),'got',got,'exp',e)
        # distinguishing: the frame must be closer to its own color than to neighbours
        own=max(abs(a-b) for a,b in zip(r['c'][0],px(k,160,120)))
        for kk in (k-1,k+1):
            if 0<=kk<30:
                n+=1
                if max(abs(a-b) for a,b in zip(r['c'][0],px(kk,160,120)))<=own:f+=1;print('FAIL wrong frame',eng,k,'closer to',kk)
print('oracle checks',n,'fails',f,'worst channel diff',worst);sys.exit(1 if f else 0)
