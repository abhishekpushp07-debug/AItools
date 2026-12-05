import json,re
P='/downloads/AItools/lib/i18n.js'
s=open(P,encoding='utf8').read()
a=s.index('window.I18N=')+len('window.I18N=');b=s.rindex('};')+1
I=json.loads(s[a:b])
LANGS=['hi','es','fr','de','pt','ar']
rows=[]
for c in ('chunk1','chunk2','chunk3'):
    rows+=[l.split(' | ') for l in open(f'/tmp/pw/tr/{c}.txt',encoding='utf8').read().strip().split('\n')]
assert all(len(r)==7 for r in rows)
added=0
for r in rows:
    for i,l in enumerate(LANGS):
        if r[0] not in I['names'][l]:I['names'][l][r[0]]=r[i+1];added+=1
CATS={'Business':['बिज़नेस','Negocios','Affaires','Geschäft','Negócios','أعمال'],'Social':['सोशल','Redes sociales','Réseaux sociaux','Soziale Medien','Redes sociais','التواصل الاجتماعي'],'Files':['फ़ाइलें','Archivos','Fichiers','Dateien','Arquivos','الملفات']}
for k,v in CATS.items():
    for i,l in enumerate(LANGS):
        if k not in I['cats'][l]:I['cats'][l][k]=v[i];added+=1
out=s[:a]+json.dumps(I,ensure_ascii=False,separators=(',',':'))+s[b:]
open(P,'w',encoding='utf8').write(out)
print('added',added,len(rows))
