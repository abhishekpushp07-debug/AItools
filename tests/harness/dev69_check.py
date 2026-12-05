import sys,json,subprocess
name,kind,exp=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
p=f'/tmp/pw/out/{name}_69_{kind}.webm'
def pr(*a):return subprocess.run(['ffprobe','-v','error','-print_format','json']+list(a)+[p],capture_output=True,text=True).stdout
s=json.loads(pr('-show_streams'))['streams']
v=[x for x in s if x['codec_type']=='video'];a=[x for x in s if x['codec_type']=='audio']
res=[]
res.append(('video stream',len(v)==exp['video']))
res.append(('audio stream',len(a)==exp['audio']))
if v and exp.get('w'):res.append(('dims',(v[0]['width'],v[0]['height'])==(exp['w'],exp['h'])))
pk=json.loads(pr('-show_packets','-select_streams','v' if v else 'a'))['packets']
ts=[float(x['pts_time']) for x in pk if 'pts_time' in x]
span=max(ts)-min(ts) if ts else 0
res.append(('duration '+str(round(span,2)),exp['dur']-0.6<=span<=exp['dur']+0.9))
if v:
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-vf','scale=16:16,format=gray','-frames:v','1','-f','rawvideo','-'],capture_output=True)
    d=r.stdout;res.append(('picture not blank',len(d)==256 and (max(d)-min(d))>40))
print(json.dumps(res))
