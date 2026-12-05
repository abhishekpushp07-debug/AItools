import sys,json,subprocess
from PIL import Image
import numpy as np
e=sys.argv[1];meta=json.load(open(f'/tmp/pw/out/{e}_meta.json'));r=[]
def ok(n,c):r.append([n,bool(c)])
p=json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json','-show_streams','-show_format',f'/tmp/pw/out/{e}_rec.bin'],capture_output=True,text=True).stdout or '{}')
st=[s for s in p.get('streams',[]) if s.get('codec_type')=='audio']
ok('rec has audio stream',len(st)==1);ok('rec codec opus',st and st[0]['codec_name']=='opus')
pk=subprocess.run(['ffprobe','-v','error','-select_streams','a:0','-show_entries','packet=pts_time,duration_time','-of','json',f'/tmp/pw/out/{e}_rec.bin'],capture_output=True,text=True).stdout
pk=json.loads(pk or '{}').get('packets',[]);d=0.0
for q in pk:
    try:d=max(d,float(q['pts_time'])+float(q.get('duration_time',0) or 0))
    except Exception:pass
ok('rec duration plausible',0.8<=d<=4.0);ok('rec duration vs shown',abs(d-meta['shown_secs'])<1.0)
ok('rec size matches shown',meta['rec_size']==len(open(f'/tmp/pw/out/{e}_rec.bin','rb').read()))
for k in ('photo','photo_mirror'):
    im=Image.open(f'/tmp/pw/out/{e}_{k}.png');ok(k+' is PNG',im.format=='PNG');ok(k+' size matches shown',im.size==tuple(meta[k+'_size']))
    a=np.array(im.convert('RGB'));ok(k+' not uniform',a.std()>1)
print(json.dumps(r))
