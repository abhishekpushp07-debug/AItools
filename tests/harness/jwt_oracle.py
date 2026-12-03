import json,hmac,hashlib,base64,random
from datetime import datetime,timezone
random.seed(5)
def b(x):return base64.urlsafe_b64encode(x).rstrip(b'=').decode()
def enc(o):return b(json.dumps(o,separators=(',',':'),ensure_ascii=False).encode())
H={'HS256':hashlib.sha256,'HS384':hashlib.sha384,'HS512':hashlib.sha512}
def iso(n):return datetime.fromtimestamp(n,timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
def mk(alg,pl,secret,sigsecret=None,secb64=False):
    h={'alg':alg,'typ':'JWT'};a=enc(h)+'.'+enc(pl)
    key=base64.urlsafe_b64decode(secret+'='*(-len(secret)%4)) if secb64 else secret.encode()
    sig=hmac.new(key if sigsecret is None else sigsecret.encode(),a.encode(),H[alg]).digest() if alg in H else b'x'*32
    return h,a+'.'+b(sig)
cases=[]
secrets=['s3cret','pässwörd ✓','a'*100,'k']
for alg in H:
  for sec in secrets:
    for exp in [None,100,4102444800]:
      pl={'sub':'user-%d'%random.randint(1,999),'name':'Zoë 日本 \U0001F600','admin':True,'n':random.randint(0,10**9)}
      if exp:pl['exp']=exp
      if exp: pl['iat']=50
      h,t=mk(alg,pl,sec)
      st=' Expired.' if exp==100 else ' Not expired.' if exp else ''
      for case in ['ok','wrongsec','tamper','nosec','b64']:
        tok=t;secret=sec;sb=False
        if case=='wrongsec':secret=sec+'x';v=' Signature does NOT match.'
        elif case=='tamper':
            p=t.split('.');pl2=dict(pl);pl2['admin']=False;tok=p[0]+'.'+enc(pl2)+'.'+p[2];v=' Signature does NOT match.'
        elif case=='nosec':secret='';v=' Enter a secret to check the signature.'
        elif case=='b64':
            hh,tok=mk(alg,pl,b(sec.encode()),secb64=True);secret=b(sec.encode());sb=True;v=' Signature valid.'
        else:v=' Signature valid.'
        pls=json.loads(base64.urlsafe_b64decode(tok.split('.')[1]+'=='[:(-len(tok.split('.')[1]))%4]).decode())
        times=[k+': '+iso(pls[k]) for k in ('iat','nbf','exp') if k in pls]
        cases.append({'tok':tok,'sec':secret,'b64':sb,'sum':'Algorithm: %s.%s%s'%(alg,st,v),'h':json.dumps(h,indent=2,ensure_ascii=False),'p':json.dumps(pls,indent=2,ensure_ascii=False),'times':'  |  '.join(times)})
# wrappers
base=cases[0]
cases.append(dict(base,tok='Bearer '+base['tok']))
cases.append(dict(base,tok='  '+base['tok'][:20]+'\n'+base['tok'][20:]+'  '))
# alg none / RS256
for alg in ['none','RS256']:
    h={'alg':alg,'typ':'JWT'};tok=enc(h)+'.'+enc({'a':1})+'.'+b(b'sig')
    cases.append({'tok':tok,'sec':'x','b64':False,'sum':'Algorithm: %s. Signature check supports HS256, HS384 and HS512 only (this token uses %s).'%(alg,alg),'h':json.dumps(h,indent=2),'p':json.dumps({'a':1},indent=2),'times':''})
# errors
good=cases[0]['tok'].split('.')
errs=[('a.b','A JWT has 3 parts separated by dots; found 2.'),('a.b.c.d','A JWT has 3 parts separated by dots; found 4.'),(' ','Paste a token.'),
 ('!!!.'+good[1]+'.'+good[2],'Header is not valid base64url JSON.'),(good[0]+'.@@@.'+good[2],'Payload is not valid base64url JSON.'),
 (good[0]+'.'+b(b'notjson')+'.'+good[2],'Payload is not valid base64url JSON.'),(b(b'\xff\xfe')+'.'+good[1]+'.x','Header is not valid base64url JSON.')]
for t,m in errs:cases.append({'tok':t,'sec':'','b64':False,'sum':m,'h':'','p':'','times':''})
json.dump(cases,open('jwt-cases.json','w'),ensure_ascii=False);print(len(cases))
