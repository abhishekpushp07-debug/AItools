import os,json,random,zipfile,gzip,bz2,lzma,tarfile,sqlite3,subprocess,hashlib,io,struct
from fractions import Fraction
random.seed(5);D='/tmp/pw/fx2/';os.makedirs(D,exist_ok=True);M={}
def put(name,data,key):
    open(D+name,'wb').write(data);M[name]=key
src='/tmp/pw/src/'
for n,k in [('s.png','png'),('s.jpg','jpeg'),('s.gif','gif'),('s.webp','webp'),('s.bmp','bmp'),('s.avif','avif')]:put(n,open(src+n,'rb').read(),k)
def ff(name,key,*args):
    r=subprocess.run(['ffmpeg','-y','-loglevel','error']+list(args)+[D+name],capture_output=True)
    if r.returncode==0 and os.path.getsize(D+name)>0:M[name]=key
    else:print('skip',name,r.stderr[-120:])
S=['-f','lavfi','-i','sine=frequency=440:duration=0.3']
V=['-f','lavfi','-i','testsrc=size=64x48:rate=10:duration=0.3']
ff('a.wav','wav',*S);ff('a.mp3','mp3',*S);ff('b.mp3','mp3',*S,'-write_id3v2','0','-write_xing','0');ff('a.flac','flac',*S);ff('a.ogg','ogg',*S,'-c:a','libvorbis');ff('a.m4a','m4a',*S,'-c:a','aac')
ff('v.mp4','mp4',*V,'-c:v','mpeg4');ff('v.avi','avi',*V,'-c:v','mpeg4');ff('v.mov','mov',*V,'-c:v','mpeg4');ff('v.mkv','mkv',*V,'-c:v','mpeg4');ff('v.webm','webm',*V,'-c:v','libvpx')
ff('i.ico','ico','-i',src+'s.png','-s','32x32');ff('i.tiff','tiff','-i',src+'s.png','-f','image2','-c:v','tiff')
M_pdf=b'%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n';put('d.pdf',M_pdf,'pdf')
def z(names,key,fn):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as f:
        for n in names:f.writestr(n,'x'*random.randint(1,50))
    put(fn,b.getvalue(),key)
z(['a.txt','b/c.txt'],'zip','a.zip');z(['[Content_Types].xml','word/document.xml'],'docx','a.docx');z(['[Content_Types].xml','xl/workbook.xml'],'xlsx','a.xlsx');z(['[Content_Types].xml','ppt/presentation.xml'],'pptx','a.pptx')
put('a.gz',gzip.compress(b'hello'*20),'gz');put('a.bz2',bz2.compress(b'hello'*20),'bz2');put('a.xz',lzma.compress(b'hello'*20),'xz')
b=io.BytesIO()
with tarfile.open(fileobj=b,mode='w') as t:
    i=tarfile.TarInfo('x.txt');i.size=5;t.addfile(i,io.BytesIO(b'hello'))
put('a.tar',b.getvalue(),'tar')
if os.path.exists(D+'a.db'):os.remove(D+'a.db')
c=sqlite3.connect(D+'a.db');c.execute('create table t(x)');c.commit();c.close();M['a.db']='sqlite'
put('a.exe',b'MZ'+os.urandom(60),'exe');put('a.elf',b'\x7fELF'+os.urandom(60),'elf');put('a.wasm',b'\0asm\1\0\0\0',  'wasm')
put('a.woff',b'wOFF'+os.urandom(30),'woff');put('a.woff2',b'wOF2'+os.urandom(30),'woff2');put('a.ttf',b'\0\1\0\0\0'+os.urandom(30),'ttf');put('a.otf',b'OTTO'+os.urandom(30),'otf')
put('a.rtf',b'{\\rtf1\\ansi hello}','rtf');put('a.ps',b'%!PS-Adobe-3.0\n','ps');put('a.doc',bytes.fromhex('d0cf11e0a1b11ae1')+os.urandom(50),'ole')
put('a.7z',bytes.fromhex('377abcaf271c')+os.urandom(40),'7z');put('a.rar',b'Rar!\x1a\x07\x00'+os.urandom(40),'rar');put('a.psd',b'8BPS\0\1'+os.urandom(40),'psd')
put('a.heic',b'\0\0\0\x18ftypheic\0\0\0\0mif1heic','heic')
put('t.txt','héllo\nworld\t日本\r\n'.encode(),'text');put('t2.txt',b'\xef\xbb\xbfhello bom','text');put('j.json',b'  {"a":[1,2,{"b":null}]}\n','json');put('j2.txt',b'{not json}','text')
put('h.html',b'\n <!DOCTYPE HTML><html></html>','html');put('h2.html',b'<html><body>x</body></html>','html')
put('s.svg',b'<svg xmlns="http://www.w3.org/2000/svg"/>','svg');put('s2.svg',b'<?xml version="1.0"?>\n<svg></svg>','svg');put('x.xml',b'<?xml version="1.0"?><r/>','xml')
put('empty.bin',b'','empty');put('nul.bin',b'abc\0def','bin');put('bad.bin',b'\xc3\x28ab','bin');put('ctl.bin',b'abc\x01def','bin');put('rand.bin',b'\xfe\xfe'+os.urandom(200),'bin')
put('big.txt',(b'line of text\n'*10000),'text')
put('cut.txt',(b'a'*65535)+'日'.encode(),'text')  # multibyte straddles the 64KB sniff window
put('nosig.mp3',b'\xff\xe3\x90\x00'+os.urandom(30),'mp3')
json.dump(M,open('/tmp/pw/files-manifest.json','w'),indent=0)
# expected inspector/compare/dup/size data
ex={}
for n in M:
    d=open(D+n,'rb').read();ex[n]={'size':len(d),'sha256':hashlib.sha256(d).hexdigest(),'sha1':hashlib.sha1(d).hexdigest(),'head':' '.join('%02x'%x for x in d[:16]),'mtime':int(os.stat(D+n).st_mtime*1000)}
def human(n):
    if n<1024:return '%d B'%n
    for i,u in enumerate(['KB','MB','GB','TB']):
        sc=1024**(i+1)
        if n<sc*1024 or i==3:
            c=(Fraction(n)/sc*100+Fraction(1,2)).__floor__();return '%d.%02d %s'%(c//100,c%100,u)
for n in ex:ex[n]['human']=human(ex[n]['size'])
def pct(b,t):
    if t==0:return '0.0'
    c=(Fraction(b*1000,t)+Fraction(1,2)).__floor__();return '%d.%d'%(c//10,c%10)
# human oracle table for odd sizes
H={str(n):human(n) for n in [0,1,1023,1024,1025,1152,1536,2048,10240,1048575,1048576,1572864,5*1024**2+123,1024**3,1024**3*3+7,1024**4,1024**4*5+99999]}
H.update({str(n):human(n) for n in [random.randint(0,10**random.randint(1,13)) for _ in range(300)]})
# size groups
def sz(names):
    L=[(n,ex[n]['size']) for n in names];tot=sum(s for _,s in L);by={}
    for n,s in L:
        e=n.rsplit('.',1)[1].lower() if '.' in n[1:] else '(none)'
        c,b=by.get(e,(0,0));by[e]=(c+1,b+s)
    rows=['%s\t%d\t%d\t%s\t%s%%'%(e,c,b,human(b),pct(b,tot)) for e,(c,b) in sorted(by.items(),key=lambda kv:(-kv[1][1],kv[0]))]
    big=max(L,key=lambda x:x[1]) if L else None;sm=min(L,key=lambda x:x[1]) if L else None
    # first max/min in input order
    for n,s in L:
        if s==big[1]:big=(n,s);break
    for n,s in L:
        if s==sm[1]:sm=(n,s);break
    avg=human((tot*2+len(L))//(2*len(L)))
    return {'count':str(len(L)),'total':str(tot),'totalh':human(tot),'avgh':avg,'largest':big[0],'largestsize':str(big[1]),'smallest':sm[0],'smallestsize':str(sm[1]),'rows':'\n'.join(rows)}
names=sorted(M);SZ=[sz(random.sample(names,random.randint(1,12))) for _ in range(0)]
sets=[random.sample(names,random.randint(1,10)) for _ in range(12)]+[names]
SZ=[{'names':s,'exp':sz(s)} for s in sets]
# dup groups
def dup(items):
    g={};order=[]
    for n,d in items:
        h=hashlib.sha256(d).hexdigest()
        if h not in g:g[h]=[];order.append(h)
        g[h].append((n,d))
    gr=[g[h] for h in order if len(g[h])>1]
    return {'files':str(len(items)),'groups':str(len(gr)),'extra':str(sum(len(a)-1 for a in gr)),'wasted':str(sum(len(a[0][1])*(len(a)-1) for a in gr)),'wastedh':human(sum(len(a[0][1])*(len(a)-1) for a in gr)),
     'detail':'\n'.join('Group %d (%d files, %s): %s'%(i+1,len(a),human(len(a[0][1])),', '.join(n for n,_ in a)) for i,a in enumerate(gr)) or 'No duplicates found.'}
# dup sets: copy files into fx2/dupe/ with different names
os.makedirs(D+'dupe',exist_ok=True);DU=[]
pool=['s.png','a.gz','t.txt','empty.bin','a.wasm','big.txt','a.pdf' if False else 'd.pdf']
for k in range(6):
    items=[];files=[]
    for j in range(random.randint(2,7)):
        base=random.choice(pool);d=open(D+base,'rb').read()
        if random.random()<.3 and d:d=d[:-1]+bytes([d[-1]^1])
        fn='c%d_%d.%s'%(k,j,random.choice(['dat','png','txt']));open(D+'dupe/'+fn,'wb').write(d);items.append((fn,d));files.append('dupe/'+fn)
    DU.append({'files':files,'exp':dup(items)})
# compare cases
def cmpx(a,b):
    same=len(a)==len(b);p=0
    while p<min(len(a),len(b)) and a[p]==b[p]:p+=1
    eq=same and p==len(a)
    return {'same':'yes' if eq else 'no','sizea':str(len(a)),'sizeb':str(len(b)),'sha_a':hashlib.sha256(a).hexdigest(),'sha_b':hashlib.sha256(b).hexdigest(),'first':'none' if eq else str(p),'diffs':str(sum(1 for i in range(len(a)) if a[i]!=b[i])) if same else 'n/a'}
CM=[]
os.makedirs(D+'cmp',exist_ok=True)
for k in range(14):
    a=os.urandom(random.choice([0,1,5,100,3000]));t=random.choice(['same','flip','multi','longer','shorter','prefix0'])
    if t=='same':b=a
    elif t=='flip' and a:i=random.randrange(len(a));b=a[:i]+bytes([a[i]^0xff])+a[i+1:]
    elif t=='multi' and a:b=bytes(x^1 if random.random()<.3 else x for x in a)
    elif t=='longer':b=a+os.urandom(random.randint(1,9))
    elif t=='shorter' and a:b=a[:random.randrange(len(a))]
    else:b=bytes([a[0]^1])+a[1:] if a else b'x'
    open(D+'cmp/a%d'%k,'wb').write(a);open(D+'cmp/b%d'%k,'wb').write(b);CM.append({'a':a.hex() if len(a)<200 else None,'fa':'cmp/a%d'%k,'fb':'cmp/b%d'%k,'exp':cmpx(a,b)})
# random sniff API cases: bytes hex with expected key
def textkey(d):
    try:s=d.decode('utf-8')
    except Exception:return 'bin'
    return 'text'
json.dump({'ex':ex,'H':H,'SZ':SZ,'DU':DU,'CM':CM},open('/tmp/pw/files-cases.json','w'))
print(len(M),'fixtures',len(H),'human cases')
