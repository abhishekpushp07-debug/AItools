import sys,json,subprocess,tempfile,os,re,base64
from cryptography.hazmat.primitives import serialization,hashes
from cryptography.hazmat.primitives.asymmetric import rsa,ec,padding
# usage: dev14_oracle.py <json file with {type,priv,pub,line,fp,comment,kind}> -> prints JSON list of failures
d=json.load(open(sys.argv[1]));fails=[]
t=d['type'];kind=d['kind']
def sh(*a):return subprocess.run(a,capture_output=True,text=True)
k=serialization.load_pem_private_key(d['priv'].encode(),None)
if not d['priv'].startswith('-----BEGIN PRIVATE KEY-----\n') or not d['priv'].endswith('-----END PRIVATE KEY-----\n'):fails.append('priv pem frame')
if any(len(l)>64 for l in d['priv'].split('\n') if not l.startswith('-----')):fails.append('priv wrap>64')
if t.startswith('rsa'):
    bits=int(t.split('-')[1])
    if not isinstance(k,rsa.RSAPrivateKey) or k.key_size!=bits:fails.append('rsa size')
    if k.public_key().public_numbers().e!=65537:fails.append('e')
    sig=k.sign(b'hello',padding.PKCS1v15(),hashes.SHA256());k.public_key().verify(sig,b'hello',padding.PKCS1v15(),hashes.SHA256())
else:
    cur={'p256':'secp256r1','p384':'secp384r1','p521':'secp521r1'}[t.split('-')[1]]
    if not isinstance(k,ec.EllipticCurvePrivateKey) or k.curve.name!=cur:fails.append('curve')
    sig=k.sign(b'hello',ec.ECDSA(hashes.SHA256()));k.public_key().verify(sig,b'hello',ec.ECDSA(hashes.SHA256()))
spki=k.public_key().public_bytes(serialization.Encoding.PEM,serialization.PublicFormat.SubjectPublicKeyInfo).decode()
if kind!='ssh':
    if d['pub']!=spki:fails.append('pub != derived spki')
else:
    with tempfile.TemporaryDirectory() as td:
        pf=os.path.join(td,'k');open(pf,'w').write(d['priv']);os.chmod(pf,0o600)
        r=sh('ssh-keygen','-y','-f',pf)
        if r.returncode!=0:fails.append('ssh-keygen -y: '+r.stderr[:100])
        else:
            want=r.stdout.strip().split()[:2]
            got=d['line'].split()
            if got[:2]!=want:fails.append('ssh pub mismatch')
            if ' '.join(got[2:])!=d['comment'].strip():fails.append('comment')
        qf=os.path.join(td,'k.pub');open(qf,'w').write(d['line']+'\n')
        r=sh('ssh-keygen','-lf',qf)
        m=re.search(r'(SHA256:\S+)',r.stdout)
        if not m or m.group(1)!=d['fp']:fails.append('fp '+r.stdout.strip()[:80]+' vs '+d['fp'])
print(json.dumps(fails))
