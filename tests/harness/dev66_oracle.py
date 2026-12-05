import json,numpy as np
rng=np.random.default_rng(66)
cases=[]
for (w,h) in [(1,1),(2,1),(1,3),(5,4),(8,8),(17,3)]:
    a=rng.integers(0,256,(h,w,4),dtype=np.uint8);o=a[:,::-1,:].copy()
    cases.append({'w':w,'h':h,'px':a.reshape(-1).tolist(),'out':o.reshape(-1).tolist()})
errs=[{'w':0,'h':2,'px':[],'err':'Image is empty'},{'w':2.5,'h':2,'px':[0]*20,'err':'Image is empty'},{'w':2,'h':2,'px':[0]*15,'err':'Image data does not match its size'},{'w':2,'h':2,'px':None,'err':'Image data does not match its size'}]
m={'mic':{'NotAllowedError':'Microphone access was denied','SecurityError':'Microphone access was denied','NotFoundError':'No microphone was found','OverconstrainedError':'No microphone was found','NotReadableError':'The microphone is in use by another app','AbortError':'The microphone is in use by another app','TypeError':'Could not start the microphone','':'Could not start the microphone'},
 'cam':{'NotAllowedError':'Camera access was denied','SecurityError':'Camera access was denied','NotFoundError':'No camera was found','OverconstrainedError':'No camera was found','NotReadableError':'The camera is in use by another app','AbortError':'The camera is in use by another app','TypeError':'Could not start the camera','':'Could not start the camera'}}
json.dump({'flip':cases,'ferr':errs,'map':m},open('/tmp/pw/dev66-cases.json','w'))
print(len(cases))
