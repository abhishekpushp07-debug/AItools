import sys,json,subprocess
key=sys.argv[1];meta=json.load(open(f'/tmp/pw/out/{key}_meta.json'));r=[]
def ok(n,c):r.append([n,bool(c)])
f=f'/tmp/pw/out/{key}_rec.bin'
p=json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json','-show_streams',f],capture_output=True,text=True).stdout or '{}')
v=[s for s in p.get('streams',[]) if s.get('codec_type')=='video'];a=[s for s in p.get('streams',[]) if s.get('codec_type')=='audio']
ok('has one video stream',len(v)==1);ok('video codec',v and v[0]['codec_name'] in('vp8','vp9','h264'))
ok('size matches shown resolution',v and f"{v[0]['width']} x {v[0]['height']}"==meta['res'])
if meta.get('audio'):ok('has audio stream',len(a)==1)
pk=json.loads(subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','json',f],capture_output=True,text=True).stdout or '{}').get('packets',[])
t=[float(q['pts_time']) for q in pk if q.get('pts_time') not in (None,'N/A')]
d=(max(t) if t else 0)+0.1
ok('has frames',len(t)>=5);ok('duration plausible',0.8<=d<=4.5);ok('duration vs shown',abs(d-meta['secs'])<1.2)
import os;ok('size matches shown',meta['size']==os.path.getsize(f))
print(json.dumps(r))
