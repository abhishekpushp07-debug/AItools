import json,random,io,struct
from PIL import Image
from fractions import Fraction
random.seed(28)
NAMES={271:'Make',272:'Model',274:'Orientation',305:'Software',306:'DateTime',33434:'ExposureTime',33437:'FNumber',34855:'ISO',36867:'DateTimeOriginal',37386:'FocalLength',42036:'LensModel'}
def val(v):
    if isinstance(v,str):return v.split('\x00')[0]
    if isinstance(v,int):return str(v)
    if hasattr(v,'numerator'):return '%d/%d'%(v.numerator,v.denominator)
    if isinstance(v,tuple):return ','.join(val(x) for x in v)
    return None
def expect(data):
    e=Image.open(io.BytesIO(data)).getexif();m=dict(e);m.update(dict(e.get_ifd(0x8769)))
    t={k:val(v) for k,v in m.items() if k in NAMES}
    return {NAMES[k]:t[k] for k in sorted(t)}
def strip(d):
    out=bytearray(d[:2]);p=2
    while p+4<=len(d) and d[p]==0xFF:
        m=d[p+1]
        if m in(0xDA,0xD9):break
        L=struct.unpack('>H',d[p+2:p+4])[0]
        if m==0xE1 and d[p+4:p+10]==b'Exif\0\0':p+=2+L;continue
        out+=d[p:p+2+L];p+=2+L
    out+=d[p:];return bytes(out)
cases=[];txt=['Canon','Nikon Z','Sony α7','','x'*30,'Ünï','Pixel 8 Pro']
for i in range(40):
    im=Image.new('RGB',(random.randint(4,40),random.randint(4,40)));im.putdata([tuple(random.randint(0,255) for _ in range(3)) for _ in range(im.width*im.height)])
    ex=Image.Exif();ex.endian=random.choice('<>')
    if random.random()<.8:ex[271]=random.choice(txt[:3]+txt[4:5]+txt[6:])
    if random.random()<.7:ex[272]=random.choice(txt[:3]+txt[6:])
    if random.random()<.7:ex[274]=random.randint(1,8)
    if random.random()<.5:ex[305]='App '+str(i)
    if random.random()<.6:ex[306]='2021:0%d:1%d 10:11:12'%(random.randint(1,9),random.randint(0,9))
    ifd=ex.get_ifd(0x8769)
    if random.random()<.6:ifd[33434]=(1,random.choice([30,125,250,1000]))
    if random.random()<.6:ifd[33437]=(random.randint(10,80),10)
    if random.random()<.6:ifd[34855]=random.choice([50,100,400,3200,65535])
    if random.random()<.5:ifd[36867]='2022:02:03 04:05:06'
    if random.random()<.5:ifd[37386]=(random.randint(10,200),random.choice([1,10]))
    b=io.BytesIO();
    try:im.save(b,'JPEG',exif=ex,quality=random.choice([50,90]))
    except Exception as e:continue
    d=b.getvalue();fn='/tmp/pw/src/exif_%d.jpg'%i;open(fn,'wb').write(d)
    s=strip(d);ok=Image.open(io.BytesIO(s))
    assert not dict(ok.getexif()) and list(Image.open(io.BytesIO(d)).convert('RGB').getdata())==list(ok.convert('RGB').getdata())
    cases.append({'file':fn,'tags':expect(d),'stripped':list(s),'n':len(d)})
# no-exif jpeg and non-jpeg
b=io.BytesIO();Image.new('RGB',(5,5),(1,2,3)).save(b,'JPEG');open('/tmp/pw/src/noexif.jpg','wb').write(b.getvalue())
b=io.BytesIO();Image.new('RGB',(5,5)).save(b,'PNG');open('/tmp/pw/src/plain.png','wb').write(b.getvalue())
json.dump({'cases':[{**c,'bytes':list(open(c['file'],'rb').read())} for c in cases],'noexif':list(open('/tmp/pw/src/noexif.jpg','rb').read())},open('/tmp/pw/dev28-cases.json','w'))
print(len(cases))
