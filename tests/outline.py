import sys,pypdf
r=pypdf.PdfReader(sys.argv[1])
def f(o):
    res=[]
    for x in o:
        res.append(f(x) if isinstance(x,list) else x.title+'@'+str(r.get_destination_page_number(x)))
    return res
print(f(r.outline))
