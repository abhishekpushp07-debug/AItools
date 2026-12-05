import json,re,sys
s=open('/downloads/AItools/lib/i18n.js',encoding='utf8').read()
I=json.loads(s[s.index('window.I18N=')+12:s.rindex('};')+1])
ix=open('/downloads/AItools/index.html',encoding='utf8').read()
i=ix.index('const REG=[');j=ix.index('\n];',i)
REG=[json.loads('['+m+']') for m in re.findall(r'\[((?:"(?:[^"\\]|\\.)*",?){4})\]',ix[i:j])]
names=[r[1] for r in REG];cats=sorted({r[2] for r in REG})
EX={('ar','URL'),('de','WiFi'),('ar','WiFi')}
L=['hi','es','fr','de','pt','ar']
res=[];bad=[]
res.append(('reg parsed',len(REG)>=567 and len(names)==len(REG)))
FMT="JSON CSV TSV PDF HTML CSS SQL XML YAML URL UTM JWT ASCII PNG JPG WebP AVIF BMP GIF ICO SVG EXIF HTTP IPv4 IPv6 CIDR QR UUID RSA SSH TOTP DPI PPI DTMF ISBN IBAN CRC32 Adler-32 Base32 Base58 Base64 Base85 ROT13 Regex Markdown GitHub Semver TypeScript JavaScript IEEE EAN-13 UPC-A MIME ROAS CTR CPM CPC EMI SIP ROI IP BCD macOS Windows Axios cURL Git HTTPie UUencode Punycode Unicode WiFi chmod robots.txt .gitignore .htaccess Fetch Cron PIN OCR CAD DOCX".split()
def tech(t):
    out=[]
    for k in FMT:
        if re.search(r'(?<![A-Za-z0-9.])'+re.escape(k)+r's?(?![A-Za-z0-9-])',t):out.append(k)
    return out
def norm(x):return re.sub(r'[\s]','',x).lower()
dev=re.compile('[\u0900-\u097f]');arab=re.compile('[\u0600-\u06ff]');latin=re.compile('[A-Za-z]')
for l in L:
    N=I['names'][l];C=I['cats'][l]
    miss=[n for n in names if n not in N];res.append((l+' names coverage',not miss));bad+=miss[:3]
    missc=[c for c in cats if c not in C];res.append((l+' cats coverage',not missc))
    for n in names:
        t=N.get(n,'')
        if not t or t!=t.strip() or '\u2014' in t or '\u2013' in t:bad.append((l,n,'ws/dash'));continue
        for k in tech(n):
            if (l,k) in EX or (l=='hi' and k in('Unicode','Punycode')):continue
            if norm(k) not in norm(t.replace('Wi-Fi','WiFi').replace('वाई-फ़ाई','WiFi')):bad.append((l,n,'lost token '+k))
        if l=='hi' and not dev.search(t) and not re.search(r'[A-Z]{2,}',t):bad.append((l,n,'hi no devanagari'))
        if l=='ar' and not arab.search(t):bad.append((l,n,'ar no arabic'))
        if l in('es','fr','de','pt'):
            if dev.search(t) or arab.search(t):bad.append((l,n,'wrong script'))
    inv={}
    for n in names:inv.setdefault(N.get(n),[]).append(n)
    dup=[v for v in inv.values() if len(v)>1];res.append((l+' unique',not dup))
    if dup:bad.append((l,'dups',dup[:3]))
print(json.dumps(res));print(json.dumps(bad[:25],ensure_ascii=False))
