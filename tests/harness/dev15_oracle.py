import sys,json,hashlib,zlib,os
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
def key(pw,salt):return PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=600000).derive(pw.encode())
def enc(data,pw):
    salt=os.urandom(16);iv=os.urandom(12);return b'AIT1'+salt+iv+AESGCM(key(pw,salt)).encrypt(iv,data,None)
def dec(blob,pw):
    if blob[:4]!=b'AIT1':return None
    try:return AESGCM(key(pw,blob[4:20])).decrypt(blob[20:32],blob[32:],None)
    except Exception:return None
a=json.load(sys.stdin);m=a['mode']
if m=='enc':print(json.dumps({'hex':enc(bytes.fromhex(a['hex']),a['pw']).hex()}))
elif m=='dec':
    r=dec(bytes.fromhex(a['hex']),a['pw']);print(json.dumps({'hex':None if r is None else r.hex()}))
elif m=='hash':
    b=bytes.fromhex(a['hex']);print(json.dumps({'sha1':hashlib.sha1(b).hexdigest(),'sha256':hashlib.sha256(b).hexdigest(),'sha384':hashlib.sha384(b).hexdigest(),'sha512':hashlib.sha512(b).hexdigest(),'crc32':'%08x'%(zlib.crc32(b)&0xffffffff),'size':len(b)}))
