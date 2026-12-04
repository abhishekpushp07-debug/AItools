import json,random
random.seed(20);ca=[]
class Bad(Exception):pass
def pi(s):
    s=s.strip()
    import re
    if not re.fullmatch(r'-?[0-9]+',s):raise Bad()
    return int(s)
def sgn(n):return '-' if n<0 else ''
def bitw(v):
    a=pi(v['a']);op=v['op']
    if op=='not':r=~a
    else:
        b=pi(v['b'])
        if op=='and':r=a&b
        elif op=='or':r=a|b
        elif op=='xor':r=a^b
        elif op in('shl','shr'):
            if not 0<=b<=256:raise Bad()
            r=a<<b if op=='shl' else a>>b
        else:raise Bad()
    return {'dec':str(r),'hex':sgn(r)+'0x'+format(abs(r),'x'),'bin':sgn(r)+'0b'+format(abs(r),'b')}
import calendar
def leap(v):
    try:
        y=int(v['year'].strip());z=int(v['year2'].strip())
    except ValueError:raise Bad()
    import re
    if not re.fullmatch(r'-?[0-9]+',v['year'].strip()) or not re.fullmatch(r'-?[0-9]+',v['year2'].strip()):raise Bad()
    if not 1<=y<=9999 or not y<=z<=9999:raise Bad()
    nx=y
    while not calendar.isleap(nx):nx+=1
    return {'leap':'yes' if calendar.isleap(y) else 'no','next':nx,'count':calendar.leapdays(y,z+1)}
def collatz(v):
    import re
    s=v['n'].strip()
    if not re.fullmatch(r'[0-9]+',s):raise Bad()
    n=int(s)
    if not 1<=n<=10**9:raise Bad()
    seq=[n]
    while n!=1:
        n=n//2 if n%2==0 else 3*n+1;seq.append(n)
    return {'steps':len(seq)-1,'peak':max(seq),'sequence':', '.join(map(str,seq[:30]))+(', ...' if len(seq)>30 else '')}
def ordn(v):
    n=pi(v['n']);a=abs(n)
    s='th' if 11<=a%100<=13 else {1:'st',2:'nd',3:'rd'}.get(a%10,'th')
    return {'ordinal':str(n)+s}
F={'bitw':bitw,'leap':leap,'collatz':collatz,'ord':ordn}
def add(k,v):
    try:e=F[k](v)
    except Bad:e='ERR'
    ca.append([k,v,e])
def rn():return random.choice([0,1,-1,255,256,-256,2**64,-2**64-1,random.randint(-10**6,10**6),random.randint(-2**200,2**200),12])
for _ in range(250):
    add('bitw',{'a':str(rn()),'op':random.choice(['and','or','xor','shl','shr','not']),'b':str(random.choice([rn(),random.randint(0,70),256,257,-1]))})
for x in ['','x','1.5','0x10',' 7 ']:add('bitw',{'a':x,'op':'not','b':'0'});add('bitw',{'a':'5','op':'and','b':x})
for _ in range(150):
    y=random.choice([1,4,100,400,1900,1996,2000,2023,2024,2100,9999,random.randint(1,9999),0,10000,-4]);z=random.choice([y,y+random.randint(0,500),9999,10000,y-1])
    add('leap',{'year':str(y),'year2':str(z)})
for x in ['','abc','2024.5']:add('leap',{'year':x,'year2':'2100'})
for n in [1,2,3,6,7,27,97,871,9663,10**9,10**9+1,0,-5]+[random.randint(1,10**6) for _ in range(40)]:add('collatz',{'n':str(n)})
for x in ['','a','1.5',' 12 ']:add('collatz',{'n':x})
for n in [0,1,2,3,4,11,12,13,21,22,23,101,111,112,113,1000,-1,-11,-21,10**30+1]+[random.randint(-10**6,10**6) for _ in range(60)]:add('ord',{'n':str(n)})
for x in ['','x','1.5']:add('ord',{'n':x})
json.dump({'ca':ca},open('/tmp/pw/dev20-cases.json','w'))
print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
