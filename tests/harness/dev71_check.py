import sys,json,subprocess,os
kind=sys.argv[1];path=sys.argv[2];exp=json.loads(sys.argv[3])
def pr(*a):return json.loads(subprocess.run(['ffprobe','-v','error','-print_format','json']+list(a)+[path],capture_output=True,text=True).stdout)
res=[]
if kind=='gif':
    from PIL import Image,ImageSequence
    im=Image.open(path);frs=[f.convert('RGB').copy() for f in ImageSequence.Iterator(im)]
    durs=[f.info.get('duration') for f in ImageSequence.Iterator(Image.open(path))]
    res+= [('nframes',len(frs)==exp['n']),('size',list(im.size)==[exp['w'],exp['h']]),('delay',all(d==exp['dcs']*10 for d in durs)),('loop',Image.open(path).info.get('loop')==0)]
    def ref(t):
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i','/tmp/pw/src/v69.webm','-vf',f'scale={exp["w"]}:{exp["h"]},scale=32:32,format=gray','-frames:v','1','-f','rawvideo','-'],capture_output=True).stdout;return list(r)
    def mine(f):return list(f.resize((32,32)).convert('L').getdata())
    def mad(a,b):return sum(abs(x-y) for x,y in zip(a,b))/len(a)
    for i in (0,len(frs)-1):
        m=mad(mine(frs[i]),ref(exp['times'][i]));res.append((f'frame{i} matches',m<45))
    # a frame from a different time must be a worse or equal match than its own time is not guaranteed (static bg) so no wrong-time check
else:
    j=pr('-show_streams','-show_format');st=j['streams'];v=[x for x in st if x['codec_type']=='video'];a=[x for x in st if x['codec_type']=='audio']
    res+=[('video',len(v)==1),('audio',len(a)==1),('dims',(v[0]['width'],v[0]['height'])==(exp['w'],exp['h']))]
    if exp.get('codec'):res.append(('codec',v[0]['codec_name'] in (exp['codec'] if isinstance(exp['codec'],list) else [exp['codec']])))
    if exp.get('fmt'):res.append(('container',exp['fmt'] in j['format']['format_name']))
    pk=pr('-show_packets','-select_streams','v')['packets'];ts=[float(x['pts_time']) for x in pk if 'pts_time' in x];span=max(ts)-min(ts)
    res.append(('duration',exp['dur']-0.6<=span<=exp['dur']+0.9))
    if exp.get('maxbytes'):res.append(('smaller '+str(os.path.getsize(path)),os.path.getsize(path)<exp['maxbytes']))
print(json.dumps(res))
