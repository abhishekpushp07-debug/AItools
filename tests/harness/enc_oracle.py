import json,random,base64,re
from urllib.parse import quote
random.seed(5)
M=json.load(open('/tmp/pw/morse.json'))
POOL=['a','Z','0',' ','é','ü','日','本','☕','😀','&','<','>','"',"'",'/','?','=','%','+','\n','\t','~','!','*','(',')','\\','_','-','.','#','ñ','Ω']
def rs(n,pool=POOL):return ''.join(random.choice(pool) for _ in range(n))
U8=lambda s:s.encode('utf-8')
def units(s):
    b=s.encode('utf-16-be');return [int.from_bytes(b[i:i+2],'big') for i in range(0,len(b),2)]
def esc(t):return t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;').replace('"','&quot;').replace("'",'&#39;')
cases=[]
def add(k,t,o,e):cases.append([k,t,o,e])
for _ in range(80):
    t=rs(random.randint(0,12))
    add('base64',t,{},base64.b64encode(U8(t)).decode())
    add('base64d',base64.b64encode(U8(t)).decode(),{},t)
    add('base64d',base64.urlsafe_b64encode(U8(t)).decode().rstrip('='),{},t)
    q=quote(t,safe="-_.!~*'()")
    add('urlenc',t,{},q);add('urldec',q,{},t)
    e=esc(t);ea=''.join('&#%d;'%ord(c) if ord(c)>127 else c for c in e)
    add('htmlenc',t,{},e);add('htmlenc',t,{'all':True},ea)
    add('htmldec',e,{},t);add('htmldec',ea,{},t)
    add('htmldec',''.join('&#x%X;'%ord(c) if ord(c)>127 else c for c in e),{},t)
    for sep,s in [('space',' '),('none',''),('colon',':')]:
        for up in (False,True):
            h=U8(t).hex();h=h.upper() if up else h
            add('hexenc',t,{'sep':sep,'upper':up},s.join(h[i:i+2] for i in range(0,len(h),2)))
    hx=U8(t).hex()
    add('hexdec',' '.join(hx[i:i+2] for i in range(0,len(hx),2)),{},t)
    add('hexdec',','.join('0x'+hx[i:i+2] for i in range(0,len(hx),2)),{},t)
    add('hexdec',hx.upper(),{},t)
    add('rot13',t,{},t.translate(str.maketrans('ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz','NOPQRSTUVWXYZABCDEFGHIJKLMnopqrstuvwxyzabcdefghijklm')))
    b=U8(t)
    bi=' '.join(format(x,'08b') for x in b)
    add('binary',t,{'dir':'enc'},bi);add('binary',bi,{'dir':'dec'},t);add('binary',bi.replace(' ',''),{'dir':'dec'},t)
    oc=' '.join('%03o'%x for x in b);add('octal',t,{'dir':'enc'},oc);add('octal',oc,{'dir':'dec'},t)
    de=' '.join(str(x) for x in b);add('ascii',t,{'dir':'enc'},de);add('ascii',de,{'dir':'dec'},t)
    cp=' '.join('U+%04X'%ord(c) for c in t);add('codepoint',t,{'dir':'enc'},cp);add('codepoint',cp,{'dir':'dec'},t)
    add('codepoint',' '.join('%x'%ord(c) for c in t),{'dir':'dec'},t)
    ue=''.join(c if 32<=ord(c)<=126 else ''.join('\\u%04x'%u for u in units(c)) for c in t)
    add('unicode',t,{'dir':'enc'},ue);add('unicode',ue,{'dir':'dec'},t)
    b32=base64.b32encode(b).decode();add('base32',t,{'dir':'enc'},b32);add('base32',b32,{'dir':'dec'},t)
    add('base32',b32.lower().rstrip('='),{'dir':'dec'},t)
MP=list('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.,?\'!/()&:;=+-_"$@')
for _ in range(80):
    ws=[rs(random.randint(1,6),MP) for _ in range(random.randint(0,5))]
    t=' '.join(ws);enc=' / '.join(' '.join(M[c] for c in w) for w in ws)
    add('morse',t,{'dir':'enc'},enc);add('morse',enc,{'dir':'dec'},t)
    t2=' '.join(w.lower() for w in ws)+'  é☕ '
    ew=[' '.join(M[c] for c in w.upper() if c in M) for w in t2.split()]
    add('morse',t2,{'dir':'enc'},' / '.join(x for x in ew if x))
for k,t,o in [('base64d','a',{}),('base64d','@@@@',{}),('urldec','%E0%A4%A',{}),('hexdec','abc',{}),('hexdec','zz',{}),('binary','0101',{'dir':'dec'}),('binary','0102 0000',{'dir':'dec'}),('octal','999',{'dir':'dec'}),('octal','777',{'dir':'dec'}),('ascii','256',{'dir':'dec'}),('ascii','x',{'dir':'dec'}),('codepoint','D800',{'dir':'dec'}),('codepoint','110000',{'dir':'dec'}),('base32','1',{'dir':'dec'})]:
    add(k,t,o,None)
json.dump(cases,open('/tmp/pw/enc-cases.json','w'),ensure_ascii=False)
print(len(cases))
