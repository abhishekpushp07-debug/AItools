import json,math,re
import xml.etree.ElementTree as ET
from decimal import Decimal
INK='http://www.inkscape.org/namespaces/inkscape';SODI='http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd'
NUMATTR={"d","points","viewBox","x","y","width","height","cx","cy","r","rx","ry","x1","x2","y1","y2","transform","stroke-width","offset"}
NUM=re.compile(r'-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?')
def fmt(v):
    if v==0:return '0'
    s=format(Decimal(repr(v)),'f')
    if '.' in s:s=s.rstrip('0').rstrip('.')
    return s
def rnd(s,p):
    k=10**p
    def f(m):
        x=float(m.group(0));return fmt(math.floor(x*k+0.5)/k)
    return NUM.sub(f,s)
def split(k):
    return (k[1:].split('}')[0],k.split('}')[1]) if k.startswith('{') else ('',k)
def canon(e,p=None):
    items=[]
    if e.text and e.text.strip():items.append(e.text)
    for c in e:
        loc=split(c.tag)
        if not callable(c.tag):
            if p is not None and (loc[0] in (INK,SODI) or loc[1].lower()=='metadata'):
                pass
            else:items.append(canon(c,p))
        if c.tail and c.tail.strip():items.append(c.tail)
    at={}
    for k,v in e.attrib.items():
        ns,loc=split(k)
        if p is not None and ns in (INK,SODI):continue
        if p is not None and ns=='' and loc in NUMATTR:v=rnd(v,p)
        at[k]=v
    # merge adjacent strings (removed elements between texts)
    out=[]
    for it in items:
        if isinstance(it,str) and out and isinstance(out[-1],str):out[-1]+=it
        else:out.append(it)
    return [e.tag,sorted(at.items()),out]
H='<?xml version="1.0" encoding="UTF-8" standalone="no"?>\n<!-- Created with Inkscape -->\n<!DOCTYPE svg PUBLIC "-//W3C//DTD SVG 1.1//EN" "http://www.w3.org/Graphics/SVG/1.1/DTD/svg11.dtd">\n'
NS='xmlns="http://www.w3.org/2000/svg" xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape" xmlns:sodipodi="http://sodipodi.sourceforge.net/DTD/sodipodi-0.dtd" xmlns:xlink="http://www.w3.org/1999/xlink"'
svgs=[
 H+f'<svg {NS} width="210.000mm" height="297.0mm" viewBox="0 0 210.123456 297.987654" inkscape:version="1.2">\n  <sodipodi:namedview id="nv" inkscape:zoom="0.5"/>\n  <metadata><rdf>junk</rdf></metadata>\n  <!-- layer -->\n  <g inkscape:label="L1" id="g1">\n    <path d="M10.123456 20.987654L-0.0004 0.5 .25 1e2z" style="fill:#ff0000"/>\n    <rect x="1.005" y="2.5" width="10.0" height="3.14159" rx="0.5"/>\n  </g>\n</svg>\n',
 f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><circle cx="12.3456" cy="12.5555" r="9.99999"/><text x="1" y="2">  Hello   &amp; &lt;world&gt;  </text></svg>',
 f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"><defs>\n<linearGradient id="a" x1="0" y1="0" x2="0.33333" y2="1"><stop offset="0.12345" stop-color="#fff"/><stop offset="1.0" stop-color="#000"/></linearGradient>\n</defs>\n<use xlink:href="#a" x="-0.00001" y="123456.789"/></svg>',
 '<svg xmlns="http://www.w3.org/2000/svg"><style>\n  .a { fill: red; }\n</style><g transform="translate(1.23456 2.34567) rotate(45.5555)"><polygon points="0,0 10.55,0.049 5,8.5"/></g></svg>',
 '<svg xmlns="http://www.w3.org/2000/svg">a<!-- c --> b<g/> <title>T i t l e</title></svg>',
 '<svg xmlns="http://www.w3.org/2000/svg"><![CDATA[x < y]]><path d="M-5.5-5.5L5.5,5.5-0.4999.5"/></svg>',
 '<svg xmlns="http://www.w3.org/2000/svg" xml:space="preserve" width="100%" height="10.5px"><path stroke-width="0.0049" d="M0 0l.5.5.55.55"/></svg>',
 '<svg xmlns="http://www.w3.org/2000/svg"><path d="M99999999.55 0.0000005 1.9999999 2.5 3.5 -2.5"/></svg>',
 '<svg><g id="n"/></svg>',
 '\ufeff<svg xmlns="http://www.w3.org/2000/svg"><text>caf\u00e9 \u2603 \u4e2d</text></svg>',
]
cases=[]
for i,s in enumerate(svgs):
    for p in range(7):
        try:t=ET.fromstring(s.lstrip('\ufeff').encode('utf-8') if s.startswith('\ufeff') else s.encode('utf-8'))
        except Exception as e:raise SystemExit(f'fixture {i} bad {e}')
        cases.append({'src':s,'p':str(p),'exp':canon(t,p),'before':len(s.encode('utf-8'))})
errs=[('','2','Paste or choose an SVG first'),('   \n','2','Paste or choose an SVG first'),('<svg','2','That is not valid SVG or XML'),('hello','2','That is not valid SVG or XML'),
 ('<html xmlns="http://www.w3.org/1999/xhtml"><body/></html>','2','The root element is not svg'),('<a/>','2','The root element is not svg'),
 ('<svg xmlns="http://www.w3.org/2000/svg"/>','7','Precision must be a whole number from 0 to 6'),('<svg xmlns="http://www.w3.org/2000/svg"/>','-1','Precision must be a whole number from 0 to 6'),
 ('<svg xmlns="http://www.w3.org/2000/svg"/>','x','Precision must be a whole number from 0 to 6'),('<svg xmlns="http://www.w3.org/2000/svg"/>','1.5','Precision must be a whole number from 0 to 6'),('<svg xmlns="http://www.w3.org/2000/svg"/>','','Precision must be a whole number from 0 to 6'),
 ('<svg><g></svg>','2','That is not valid SVG or XML')]
json.dump({'cases':cases,'errs':errs},open('/tmp/pw/dev63-cases.json','w'))
print(len(cases),len(errs))
