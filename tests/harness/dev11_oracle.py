import json,random
from barcode import EAN13,UPCA,Code39
random.seed(11)
ca=[]
def eanf(d12):
    o=EAN13(d12);return o.get_fullcode(),o.build()[0]
def upcf(d11):
    o=UPCA(d11);return o.get_fullcode(),o.build()[0]
def c39f(t):
    o=Code39(t,add_checksum=False);return o.build()[0]
def e13(d):
    full,b=eanf(d[:12]);return {'code':full,'check':int(full[12]),'bars':b,'modules':len(b)}
def u12(d):
    full,b=upcf(d[:11]);return {'code':full,'check':int(full[11]),'bars':b,'modules':len(b)}
def c39(t):
    b=c39f(t);return {'code':t.upper(),'check':'n/a','bars':b,'modules':len(b)}
def rd(n):return ''.join(random.choice('0123456789') for _ in range(n))
for d in ['590123412345','000000000000','999999999999','978020137962','400638133393','012345678905']+[rd(12) for _ in range(150)]:
    e=e13(d)
    ca.append(['eanbc',{'code':d},e]);ca.append(['eanbc',{'code':e['code']},e]);ca.append(['barcode',{'type':'ean13','code':d},e])
    bad=e['code'][:12]+str((int(e['code'][12])+random.randint(1,9))%10);ca.append(['eanbc',{'code':bad},'ERR'])
for d in ['03600029145','00000000000','99999999999','04210000526','01234567890']+[rd(11) for _ in range(150)]:
    u=u12(d)
    ca.append(['upcbc',{'code':d},u]);ca.append(['upcbc',{'code':u['code']},u]);ca.append(['barcode',{'type':'upca','code':d},u])
    bad=u['code'][:11]+str((int(u['code'][11])+random.randint(1,9))%10);ca.append(['upcbc',{'code':bad},'ERR'])
import string
al='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-. $/+%'
for t in ['A','AB-12 $','HELLO WORLD','CODE39','0123456789','$/+%','a-b.c']+[''.join(random.choice(al) for _ in range(random.randint(1,20))) for _ in range(150)]:
    ca.append(['barcode',{'type':'code39','code':t},c39(t)])
for bad in ['','12345','abc','12345678901234','5901234123 45','59012341234a','１２３']:
    ca.append(['eanbc',{'code':bad},'ERR']);ca.append(['upcbc',{'code':bad},'ERR'])
for t in ['','a*b','é','a_b','a#']:ca.append(['barcode',{'type':'code39','code':t},'ERR'])
ca.append(['barcode',{'type':'qr','code':'1'},'ERR'])
json.dump({'tx':[],'ca':ca},open('dev11-cases.json','w'))
print(len(ca))
# cv2 decode cross-check of bar patterns
import cv2,numpy as np
ok=0;tot=0
for c in ca:
    if c[0]=='eanbc' and c[2]!='ERR' and tot<60:
        b=c[2]['bars'];px=np.array([0 if x=='1' else 255 for x in b],dtype=np.uint8)
        img=np.tile(np.repeat(px,4),(120,1));img=cv2.copyMakeBorder(img,20,20,60,60,cv2.BORDER_CONSTANT,value=255)
        r=cv2.barcode.BarcodeDetector().detectAndDecode(img)
        tot+=1;ok+=(r[0]==c[2]['code'])
print('cv2 decode',ok,tot)
