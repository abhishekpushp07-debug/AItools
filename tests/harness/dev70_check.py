import sys,json,subprocess
name,kind,exp=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
p=f'/tmp/pw/out/{name}_70_{kind}.webm'
def pr(*a):return subprocess.run(['ffprobe','-v','error','-print_format','json']+list(a)+[p],capture_output=True,text=True).stdout
s=json.loads(pr('-show_streams'))['streams']
v=[x for x in s if x['codec_type']=='video'];a=[x for x in s if x['codec_type']=='audio']
res=[('video stream',len(v)==1),('audio stream',len(a)==exp['audio']),('dims',(v[0]['width'],v[0]['height'])==(exp['w'],exp['h']))]
pk=json.loads(pr('-show_packets','-select_streams','v'))['packets']
ts=[float(x['pts_time']) for x in pk if 'pts_time' in x];span=max(ts)-min(ts)
res.append(('duration '+str(round(span,2)),exp['dur']-0.6<=span<=exp['dur']+0.9))
def g32(vf,src):
    r=subprocess.run(['ffmpeg','-v','error','-i',src,'-vf',(vf+',' if vf else '')+'scale=32:32,format=gray','-frames:v','1','-f','rawvideo','-'],capture_output=True).stdout
    return list(r)
def mad(a,b):return sum(abs(x-y) for x,y in zip(a,b))/len(a)
if 'ref' in exp:
    o=g32('',p);r=mad(o,g32(exp['ref'],'/tmp/pw/src/v69.webm'))
    res.append(('matches reference',len(o)==1024 and r<45))
    res.append(('beats wrong',all(r<mad(o,g32(w,'/tmp/pw/src/v69.webm'))-3 for w in exp['wrong'])))
print(json.dumps(res))
