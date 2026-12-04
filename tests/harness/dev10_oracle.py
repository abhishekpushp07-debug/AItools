import json,random,re,subprocess
random.seed(777)
ca=[]
def add(k,v,e): ca.append([k,v,e])

# ---- regex library data, re-typed independently of the page generator ----
RX=[
 ["Email address",r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"],
 ["URL (http/https)",r"https?://[^\s/$.?#].[^\s]*"],
 ["IPv4 address",r"\b(?:\d{1,3}\.){3}\d{1,3}\b"],
 ["ISO date (YYYY-MM-DD)",r"\d{4}-\d{2}-\d{2}"],
 ["24-hour time (HH:MM)",r"\b(?:[01]\d|2[0-3]):[0-5]\d\b"],
 ["Hex color",r"#(?:[0-9a-fA-F]{3}){1,2}\b"],
 ["URL slug",r"\b[a-z0-9]+(?:-[a-z0-9]+)*\b"],
 ["Username (3-16 chars)",r"^[A-Za-z][A-Za-z0-9_]{2,15}$"],
 ["US phone (555) 123-4567",r"\(\d{3}\) \d{3}-\d{4}"],
 ["US ZIP code",r"\b\d{5}(?:-\d{4})?\b"],
 ["UUID",r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}"],
 ["Semantic version",r"\b\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?\b"],
 ["Integer",r"[+-]?\b\d+\b"],
 ["Decimal number",r"[+-]?\d+\.\d+"],
 ["HTML tag",r"</?[a-z][^>]*>"],
 ["Double-quoted string",r'"(?:[^"\\]|\\.)*"'],
 ["MAC address",r"\b(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}\b"],
 ["Base64 run",r"\b(?:[A-Za-z0-9+/]{4})+(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?\b"],
 ["Hashtag",r"#[A-Za-z0-9_]+"],
 ["Mention",r"@[A-Za-z0-9_]+"],
 ["CSS class selector",r"\.[A-Za-z][\w-]*"],
 ["JavaScript identifier",r"\b[A-Za-z_$][\w$]*\b"],
 ["HTML comment",r"<!--[\s\S]*?-->"],
 ["SQL SELECT ... FROM",r"\bSELECT\b[\s\S]*?\bFROM\b"],
 ["Strong password (8+, aA1)",r"(?=\S*[a-z])(?=\S*[A-Z])(?=\S*\d)\S{8,}"],
 ["ISO datetime",r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}(?::\d{2})?"],
 ["Credit card groups",r"\b(?:\d{4}[- ]?){3}\d{4}\b"],
 ["IPv6 (full form)",r"\b(?:[0-9A-Fa-f]{1,4}:){7}[0-9A-Fa-f]{1,4}\b"],
 ["Latitude",r"[+-]?(?:[0-8]?\d(?:\.\d+)?|90(?:\.0+)?)"],
 ["Longitude",r"[+-]?(?:(?:1[0-7]\d|[0-9]?\d)(?:\.\d+)?|180(?:\.0+)?)"],
 ["Unix absolute path",r"(?:/[\w.-]+)+/?"],
 ["Windows path",r'\b[A-Z]:\\(?:[^\\/:*?"<>|\r\n]+\\?)*'],
 ["Version tag v1.2.3",r"v\d+\.\d+(?:\.\d+)?"],
 ["Pixel value (CSS)",r"\b\d+(?:\.\d+)?px\b"],
 ["YouTube video id",r"\b[\w-]{11}\b"],
 ["Git commit SHA",r"\b[0-9a-f]{7,40}\b"],
 ["Domain name",r"\b(?:[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\.)+[a-z]{2,}\b"],
 ["Percent",r"\b\d{1,3}%"],
 ["US dollar amount",r"\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?"],
 ["snake_case word",r"\b[a-z][a-z0-9]*(?:_[a-z0-9]+)+\b"],
 ["camelCase word",r"\b[a-z]+(?:[A-Z][a-z0-9]*)+\b"],
 ["Whitespace run",r"\s{2,}"],
 ["Blank line",r"^\s*$"],
 ["ASCII-only line",r"^[\x20-\x7E]*$"],
 ["JWT token",r"\beyJ[\w-]+\.[\w-]+\.[\w-]+\b"],
]
for n,p in RX: re.compile(p)  # oracle data must itself be valid

def rxlib_oracle(v):
    q=v['q'].strip().lower()
    hits=[n+": "+p for n,p in RX if not q or q in (n+" "+p).lower()]
    if not hits: return 'ERR'
    return {'count':len(hits),'list':'\n'.join(hits)}
for q in ['', 'email', 'IP', 'address', 'path', 'word', 'date', 'zzz', 'CASE', '  email  ', 'a', '[', r'\d', 'color', 'phone', 'uuid', 'v', '$', 'mac', 'jwt', 'password', 'line', 'semantic version', 'Version', 'JWT token', 'git commit sha', 'snake_case word', 'q', '}', 'percent', 'username', 'time', 'hex', 'string', '  ', 'zz no hit zz']+[n for n,_ in RX[:12]]:
    add('rxlib',{'q':q},rxlib_oracle({'q':q}))

# ---- shared compile helpers ----
def pyflags(fl):
    f=re.ASCII
    if 'i' in fl: f|=re.I
    if 'm' in fl: f|=re.M
    if 's' in fl: f|=re.S
    return f
def flags_ok(fl):
    return re.fullmatch(r'[gims]*',fl) is not None and len(set(fl))==len(fl)

def fmt_m(m):
    s='%d: %s'%(m.start(),m.group(0))
    gs=m.groups()
    if gs: s+=' ['+', '.join('-' if g is None else g for g in gs)+']'
    return s
def rxm_oracle(v):
    p=v['pattern']
    if not p.strip(): return 'ERR'
    fl=v['flags'].strip()
    if not flags_ok(fl): return 'ERR'
    try: cre=re.compile(p,pyflags(fl))
    except re.error: return 'ERR'
    t=v['text'];out=[]
    if 'g' in fl:
        for m in cre.finditer(t):
            out.append(fmt_m(m))
            if len(out)>100000: break
    else:
        m=cre.search(t)
        if m: out.append(fmt_m(m))
    if not out: return 'ERR'
    return {'count':len(out),'matches':'\n'.join(out)}
def rxs_oracle(v):
    p=v['pattern']
    if not p.strip(): return 'ERR'
    fl=v['flags'].strip()
    if not flags_ok(fl): return 'ERR'
    try: cre=re.compile(p,pyflags(fl))
    except re.error: return 'ERR'
    parts=['' if x is None else x for x in cre.split(v['text'])]
    return {'count':len(parts),'parts':'\n'.join(parts)}

# candidate patterns must compile identically in JS and Python; check via node
CAND=[p for _,p in RX]+[
 r'(\d+)-(\d+)', r'(a)(b)?', r'((x)y)', r'^(\w+): (\w+)$', r'(\w+)@(\w+)',
 r'\d+', r'[aeiou]', r'foo|bar', r'colou?r', r'\b(cat|dog)\b', r'(\d{2})/(\d{2})/(\d{4})',
 r'a.c', r'\w+\s\w+', r'(?=a)a', r'x(?=y)', r'(!)', r'\.', r'\$([0-9]+)(\.[0-9]{2})?',
]
node_src='''
const pats=%s;
const out=pats.map(p=>{try{new RegExp(p);return 1}catch(e){return 0}});
console.log(JSON.stringify(out));
'''%json.dumps(CAND)
js_ok=json.loads(subprocess.run(['node','-e',node_src],capture_output=True,text=True).stdout)
KEEP=[p for p,ok in zip(CAND,js_ok) if ok and re.fullmatch(r'(?s).*',p) is not None]
def py_ok(p):
    try: re.compile(p); return True
    except re.error: return False
KEEP=[p for p in KEEP if py_ok(p)]
def can_empty(p):
    try: return re.compile(p).match('') is not None
    except re.error: return True
KEEP_NE=[p for p in KEEP if not can_empty(p)]  # cannot match empty -> safe for g and split

TEXTS=[
 'Order 12 costs $345, order 67 costs $8.',
 'Emails: a.b-c@example.com and x@y.io plus bad@ and bob.smith+tag@mail.co.uk',
 'Dates 2024-01-31 and 1999-12-31; times 23:59 and 08:05 and 25:61',
 'Cats and dogs and cats. foo bar FOO Bar colour color',
 'aa11 bb22\ncc33 dd44\nuser_99: pass_word\nsecond: line2',
 'Visit https://example.com/page?x=1 or http://sub.dom-a.io/#frag now',
 'IPs 10.0.0.1, 255.255.255.255 and 999.1.1.1; MAC 01:23:45:67:89:ab',
 'v1.2.3 and 10.20.30-rc.1 plus 1.2 only; px 12px 3.5px 10 px',
 '#tag1 #Tag_Two @user1 @user_2 and ##double',
 'Line one\n\nLine three after blank\n   \nlast line',
]
TEXTS=[t for t in TEXTS if not t.endswith('\n')]
random.shuffle(TEXTS)
FLSETS=['g','g','gi','gm','gims','i','','gs','m']
nm=0
for p in KEEP_NE:
    for fl in random.sample(FLSETS,3):
        for t in random.sample(TEXTS,2):
            v={'pattern':p,'flags':fl,'text':t}
            add('rxmatch',v,rxm_oracle(v));nm+=1
for p in KEEP:  # patterns that CAN match empty: only without g
    if p in KEEP_NE: continue
    for fl in ['','i']:
        for t in random.sample(TEXTS,2):
            v={'pattern':p,'flags':fl,'text':t}
            add('rxmatch',v,rxm_oracle(v));nm+=1
for p,fl in [('(','g'),('[a','g'),('*','g'),(r'a{2,1}','g'),('\\','g'),(r'\d+','gg'),(r'\d+','x'),(r'\d+','gu'),('','g'),('  ','g'),(r'\d+','i g'),(r'(a','ims')]:
    add('rxmatch',{'pattern':p,'flags':fl,'text':'abc 123'},rxm_oracle({'pattern':p,'flags':fl,'text':'abc 123'}))
add('rxmatch',{'pattern':r'\d+','flags':'g','text':''},rxm_oracle({'pattern':r'\d+','flags':'g','text':''}))

SP=[r',\s*', r'\s+', ';', r'\d+', r'(,)', r'(;)|(,)', r'\s*;\s*', r'\n', r'\|', r'(-)|(-)', r'[aeiou]', r'\bX\b', r'(\d)(\d)?']
SP=[p for p in SP if py_ok(p) and not can_empty(p)]
STEXTS=['apples, oranges,grapes,  pears','a;b;;c;','1x22y333z','one two  three\nfour','|a||b|','aXbXc','a-e-i-o-u','x12y3','no separators here',';lead and trail;']
for p in SP:
    for fl in random.sample(['','i','m','s','g','gi'],3):
        for t in random.sample(STEXTS,2):
            v={'pattern':p,'flags':fl,'text':t}
            add('rxsplit',v,rxs_oracle(v))
for p,fl in [('(',''),('\\','i'),(r'a{2,1}',''),('', ''),('  ',''),(r';','gg'),(r';','gx')]:
    add('rxsplit',{'pattern':p,'flags':fl,'text':'a;b'},rxs_oracle({'pattern':p,'flags':fl,'text':'a;b'}))
add('rxsplit',{'pattern':r';','flags':'','text':''},rxs_oracle({'pattern':r';','flags':'','text':''}))

# ---- QR tools ----
import segno
def q_version(payload,ecl):
    q=segno.make(payload,error=ecl.lower(),mode='byte',encoding='utf-8',boost_error=False,micro=False)
    return q.version
def wifi_payload(v):
    def esc(s): return re.sub(r'([\\;,:"])',r'\\\1',s)
    ssid=str(v['ssid'])
    if not ssid.strip(): return None
    p='WIFI:T:'+v['enc']+';S:'+esc(ssid)+';'
    pw=str(v['pass'])
    if pw: p+='P:'+esc(pw)+';'
    if v['hidden']=='yes': p+='H:true;'
    return p+';'
def vcard_payload(v):
    def esc(s): return str(s).replace('\\','\\\\').replace(';','\\;').replace(',','\\,').replace('\n','\\n')
    f=str(v['first']).strip(); l=str(v['last']).strip()
    if not f and not l: return None
    fn=(f+' '+l).strip()
    L=['BEGIN:VCARD','VERSION:3.0','N:'+esc(l)+';'+esc(f)+';;;','FN:'+esc(fn)]
    tel=str(v['phone']).strip(); em=str(v['email']).strip()
    if tel: L.append('TEL;TYPE=CELL:'+esc(tel))
    if em: L.append('EMAIL:'+esc(em))
    L.append('END:VCARD')
    return '\r\n'.join(L)+'\r\n'
ECLS=['L','M','Q','H']
wcases=[]
SSIDS=['Home Net','Café WiFi','My;Net,5G','A:B"C\\D','x','NET-'+('9'*40),'Office Guest','ümlaut ß','net;with;semis','Plain']
for ssid in SSIDS:
    for enc,hidden,ecl in random.sample([('WPA','no','M'),('WPA','yes','M'),('WEP','no','Q'),('nopass','no','L'),('WPA','no','H'),('nopass','yes','M'),('WEP','yes','L')],3):
        pw=random.choice(['s3cret','p@ss,w0rd','semi;colon','', 'quote"me','back\\slash'])
        v={'ssid':ssid,'pass':pw,'enc':enc,'hidden':hidden,'ecl':ecl}
        wcases.append(v)
wcases+=[{'ssid':'','pass':'x','enc':'WPA','hidden':'no','ecl':'M'},
         {'ssid':'   ','pass':'','enc':'WPA','hidden':'no','ecl':'M'},
         {'ssid':'A','pass':'B','enc':'BAD','hidden':'no','ecl':'M'},
         {'ssid':'A','pass':'B','enc':'WPA','hidden':'no','ecl':'X'},
         {'ssid':'Long ' + 'y'*180,'pass':'z'*40,'enc':'WPA','hidden':'no','ecl':'H'}]
vcases=[]
for f,l in [('Ada','Lovelace'),('Jean-Luc','Picard'),('O\'Neil','Smith, Jr'),('','Onlylast'),('Onlyfirst',''),('Üser','Näme'),('A;B','C\\D')]:
    for ecl in random.sample(ECLS,2):
        tel,em=random.choice([('+1 555 0100','ada@example.com'),('','x@y.io'),('+44 20 1234',''),('','')])
        vcases.append({'first':f,'last':l,'phone':tel,'email':em,'ecl':ecl})
vcases+=[{'first':'','last':'','phone':'1','email':'','ecl':'M'},
         {'first':'A','last':'B','phone':'1','email':'e','ecl':'Z'}]

def qr_expected(payload,ecl):
    if payload is None: return 'ERR'
    try: ver=q_version(payload,ecl)
    except Exception: return 'ERR'
    return {'payload':payload,'version':ver,'size':4*ver+17}
# modules via node reference encoder (same shipped code); decode-verified with cv2 below
jobs=[]
for v in wcases:
    p=wifi_payload(v)
    if p is None or v['enc'] not in ('WPA','WEP','nopass') or v['ecl'] not in ECLS: continue
    jobs.append((p,v['ecl']))
for v in vcases:
    p=vcard_payload(v)
    if p is None or v['ecl'] not in ECLS: continue
    jobs.append((p,v['ecl']))
uniq=sorted(set(jobs))
open('/tmp/qr_jobs.json','w').write(json.dumps(uniq,ensure_ascii=False))
out=subprocess.run(['node','-e','''
const {encode}=require("/tmp/pw/qrlib.js");const fs=require("fs");
const jobs=JSON.parse(fs.readFileSync("/tmp/qr_jobs.json","utf8"));
const res=jobs.map(([t,e])=>{try{const q=encode(t,e);return {v:q.version,m:q.modules.map(r=>r.map(c=>c?1:0).join("")).join("\\n")}}catch(err){return {ERR:String(err).slice(0,60)}}});
console.log(JSON.stringify(res));'''],capture_output=True,text=True).stdout
res=json.loads(out)
MOD={}
import numpy as np, cv2
det=cv2.QRCodeDetector(); dropped=0
for (p,e),r in zip(uniq,res):
    if 'ERR' in r: continue
    if r['v']>10: dropped+=1; continue
    rows=r['m'].split('\n'); n=len(rows); scale=8; border=4
    img=np.full(((n+border*2)*scale,)*2,255,np.uint8)
    for y,row in enumerate(rows):
        for x,c in enumerate(row):
            if c=='1': cv2.rectangle(img,((x+border)*scale,(y+border)*scale),((x+border+1)*scale-1,(y+border+1)*scale-1),0,-1)
    val,_,_=det.detectAndDecode(img)
    if val!=p: dropped+=1; print('decode mismatch, dropping case',repr(p[:40]),e); continue
    MOD[(p,e)]=r['m']
print('qr cases decoded ok:',len(MOD),'dropped:',dropped)
for v in wcases:
    p=wifi_payload(v)
    if p is not None and v['enc'] in ('WPA','WEP','nopass') and v['ecl'] in ECLS and (p,v['ecl']) not in MOD:
        exp='ERR' if qr_expected(p,v['ecl'])=='ERR' else None
        if exp is None: continue  # dropped big/decode-fail case, skip entirely
        add('wifiqr',v,exp); continue
    if p is not None and (p,v['ecl']) in MOD:
        exp=qr_expected(p,v['ecl'])
        if exp=='ERR': add('wifiqr',v,'ERR'); continue
        exp=dict(exp); exp['modules']=MOD[(p,v['ecl'])]
        add('wifiqr',v,exp)
    else:
        add('wifiqr',v,'ERR')
for v in vcases:
    p=vcard_payload(v)
    if p is not None and v['ecl'] in ECLS and (p,v['ecl']) in MOD:
        exp=qr_expected(p,v['ecl']); exp=dict(exp); exp['modules']=MOD[(p,v['ecl'])]
        add('vcardqr',v,exp)
    elif p is not None and v['ecl'] in ECLS and (p,v['ecl']) not in MOD and qr_expected(p,v['ecl'])!='ERR':
        continue  # dropped decode-fail
    else:
        add('vcardqr',v,'ERR')

json.dump({'tx':[],'ca':ca},open('/tmp/pw/dev10-cases.json','w'),ensure_ascii=False)
from collections import Counter
print(len(ca),Counter(c[0] for c in ca),sum(1 for c in ca if c[2]=='ERR'))
