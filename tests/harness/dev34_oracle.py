import json,random,re
random.seed(34);ca=[]
def ua(s):
    s=s.strip()
    if s=='' or len(s)>1000:return 'ERR'
    b,bv='Unknown','n/a'
    for pat,name in [(r'Edg(?:e|A|iOS)?/([\d.]+)','Edge'),(r'OPR/([\d.]+)','Opera'),(r'(?:Firefox|FxiOS)/([\d.]+)','Firefox'),(r'(?:Chrome|CriOS)/([\d.]+)','Chrome')]:
        m=re.search(pat,s)
        if m:b,bv=name,m.group(1);break
    else:
        m=re.search(r'Version/([\d.]+)',s)
        if m and 'Safari/' in s:b,bv='Safari',m.group(1)
    os='Unknown'
    for pat,f in [(r'Windows NT ([\d.]+)',lambda x:'Windows NT '+x),(r'(?:iPhone|CPU) OS (\d+(?:_\d+)*)',lambda x:'iOS '+x.replace('_','.')),(r'Android ([\d.]+)',lambda x:'Android '+x),(r'Mac OS X (\d+(?:[_.]\d+)*)',lambda x:'macOS '+x.replace('_','.'))]:
        m=re.search(pat,s)
        if m:os=f(m.group(1));break
    else:
        if 'CrOS' in s:os='ChromeOS'
        elif 'Linux' in s:os='Linux'
    if 'iPad' in s or ('Android' in s and 'Mobile' not in s):d='Tablet'
    elif 'Mobi' in s or 'iPhone' in s:d='Mobile'
    else:d='Desktop'
    return {'browser':b,'version':bv,'os':os,'device':d}
U=['Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36 Edg/120.0.2210.91',
'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36 OPR/105.0.0.0',
'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Safari/605.1.15',
'Mozilla/5.0 (iPhone; CPU iPhone OS 17_2_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.2 Mobile/15E148 Safari/604.1',
'Mozilla/5.0 (iPad; CPU OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/120.0.6099.119 Mobile/15E148 Safari/604.1',
'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.6099.144 Mobile Safari/537.36',
'Mozilla/5.0 (Linux; Android 12; SM-T870) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36',
'Mozilla/5.0 (X11; Linux x86_64; rv:121.0) Gecko/20100101 Firefox/121.0','Mozilla/5.0 (X11; CrOS x86_64 14541.0.0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:109.0) Gecko/20100101 Firefox/118.0','curl/8.4.0','Googlebot/2.1 (+http://www.google.com/bot.html)','Mozilla/5.0 (Windows Phone 10.0; Android 4.2.1; Lumia 950) Edge/15.15063','  ','','x'*1001,'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) FxiOS/121.0 Mobile/15E148 Safari/605.1.15']
for u in U:ca.append(['ua',{'text':u},ua(u)])
for _ in range(150):
    u=random.choice(U[:12]+U);u=re.sub(r'\d+',lambda m:str(random.randint(0,200)) if random.random()<.3 else m.group(0),u)
    ca.append(['ua',{'text':u},ua(u)])
json.dump({'ca':ca},open('/tmp/pw/dev34-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
