import json,glob,os,shutil,struct
from fontTools.ttLib import TTFont
SRC='/tmp/pw/src/fonts';os.makedirs(SRC,exist_ok=True)
base=['/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf','/usr/share/fonts/truetype/crosextra/Caladea-Italic.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/DejaVuSans-BoldOblique.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/STIXGeneral.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/cmr10.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/STIXSizOneSymBol.ttf',
 '/usr/local/lib/python3.10/dist-packages/matplotlib/mpl-data/fonts/ttf/cmtt10.ttf']
files=[]
for i,p in enumerate(base):
    d=f'{SRC}/f{i}.ttf';shutil.copy(p,d);files.append(d)
# woff versions
for i in [0,2,5]:
    f=TTFont(f'{SRC}/f{i}.ttf');f.flavor='woff';d=f'{SRC}/w{i}.woff';f.save(d);files.append(d)
# synthetic OTTO header (label test only: CFF flavor tag, same tables)
b=bytearray(open(f'{SRC}/f5.ttf','rb').read());b[0:4]=b'OTTO';open(f'{SRC}/o5.otf','wb').write(b);files.append(f'{SRC}/o5.otf')
def best(n,i):
    r=n.getName(i,3,1,0x409)
    if r is None:r=n.getName(i,1,0,0)
    return r.toUnicode() if r is not None else '-'
def expect(path):
    f=TTFont(path);n=f['name'];sv=f.sfntVersion
    if f.flavor=='woff':fmt='WOFF (%s)'%('CFF' if sv=='OTTO' else 'TrueType')
    else:fmt='OpenType (CFF)' if sv=='OTTO' else 'TrueType'
    tags=sorted(f.reader.tables.keys())
    return {'format':fmt,'family':best(n,1),'subfamily':best(n,2),'fullname':best(n,4),'version':best(n,5),'psname':best(n,6),
     'glyphs':str(f['maxp'].numGlyphs),'upem':str(f['head'].unitsPerEm),'weight':str(f['OS/2'].usWeightClass) if 'OS/2' in f else '-',
     'tables':str(len(tags)),'taglist':' '.join(tags)}
cases=[{'file':os.path.relpath(p,'/tmp/pw/src'),'exp':expect(p)} for p in files]
# errors: build files
g=open(f'{SRC}/f0.ttf','rb').read()
nt=struct.unpack('>H',g[4:6])[0]
errs=[('e_txt.bin',b'hello world, not a font at all','That file is not a font'),
 ('e_tiny.bin',b'abc','That file is not a font'),
 ('e_png.bin',open('/tmp/pw/src/s.png','rb').read(),'That file is not a font'),
 ('e_dir.bin',g[:12+16*nt-5],'Font file is truncated'),
 ('e_cut.bin',g[:len(g)//2],'Font file is truncated'),
 ('e_woff2.bin',b'wOF2'+b'\0'*40,'WOFF2 is not supported, use TTF, OTF or WOFF'),
 ('e_ttc.bin',b'ttcf'+b'\0'*40,'Font collections (TTC) are not supported'),
 ('e_woffcut.bin',open(f'{SRC}/w0.woff','rb').read()[:60],'Font file is truncated'),
 ('e_notab.bin',b'\0\1\0\0'+struct.pack('>HHHH',0,0,0,0),'Font is missing required tables')]
ecases=[]
for nme,data,msg in errs:
    open(f'{SRC}/{nme}','wb').write(data);ecases.append({'file':'fonts/'+nme,'err':msg})
json.dump({'cases':cases,'errs':ecases},open('/tmp/pw/dev60-cases.json','w'))
for c in cases:print(c['file'],c['exp']['family'],'|',c['exp']['version'][:20],c['exp']['glyphs'],c['exp']['weight'],c['exp']['tables'])
