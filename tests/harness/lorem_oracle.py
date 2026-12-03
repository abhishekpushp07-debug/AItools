import json,math,random
M=0xFFFFFFFF
W=("lorem ipsum dolor sit amet consectetur adipiscing elit sed do eiusmod tempor incididunt ut labore et dolore magna aliqua enim ad minim veniam quis nostrud exercitation ullamco laboris nisi aliquip ex ea commodo consequat duis aute irure in reprehenderit voluptate velit esse cillum fugiat nulla pariatur excepteur sint occaecat cupidatat non proident sunt culpa qui officia deserunt mollit anim id est laborum").split(" ")
CL=W[:8]
def mk(seed):
    st=[seed&M]
    def rng():
        st[0]=(st[0]+0x6D2B79F5)&M;t=st[0]
        t=(( (t^(t>>15)) * (t|1)) )&M
        t=(t ^ ((t+(((t^(t>>7))*(t|61))&M))&M))&M
        return ((t^(t>>14))&M)/4294967296
    return rng
def gen(unit,n,classic,seed):
    rng=mk(seed)
    ri=lambda a,b:a+math.floor(rng()*(b-a+1))
    def nw(prev):
        while True:
            w=W[math.floor(rng()*len(W))]
            if w!=prev:return w
    cap=lambda s:s[0].upper()+s[1:]
    def sent(cl):
        if cl:return "Lorem ipsum dolor sit amet, consectetur adipiscing elit."
        ln=ri(5,15);ws=[];prev=""
        for k in range(ln):
            w=nw(prev);ws.append(w);prev=w
        out=[]
        for k in range(ln):
            out.append(ws[k])
            if k<ln-2 and ln>=8 and rng()<0.12:out[k]=ws[k]+","
        out[0]=cap(out[0]);return " ".join(out)+"."
    def para(cl):
        ns=ri(3,6);return " ".join(sent(cl and k==0) for k in range(ns))
    if unit=="w":
        ws=[];prev=""
        if classic:
            ws=CL[:min(n,8)];prev=ws[-1] if ws else ""
        while len(ws)<n:
            w=nw(prev);ws.append(w);prev=w
        return cap(" ".join(ws))+"."
    a=[(sent if unit=="s" else para)(classic and k==0) for k in range(n)]
    return (" " if unit=="s" else "\n\n").join(a)
if __name__=="__main__":
    random.seed(9);cases=[]
    for i in range(300):
        u=random.choice("wsp");n=random.choice([1,2,3,5,8,9,20,50]) if u!="p" else random.choice([1,2,3,6]);cl=random.random()<.5;sd=random.choice([0,1,42,2**31,2**32-1,random.getrandbits(32)])
        cases.append(dict(u=u,n=n,cl=cl,sd=sd,exp=gen(u,n,cl,sd)))
    json.dump(dict(cases=cases,W=W),open('lorem-cases.json','w'))
