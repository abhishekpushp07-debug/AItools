import json,random
random.seed(48)
KEYS=[('a','KeyA',65,0),('A','KeyA',65,0),('1','Digit1',49,0),('Enter','Enter',13,0),(' ','Space',32,0),('ArrowLeft','ArrowLeft',37,0),('Control','ControlLeft',17,1),('Shift','ShiftRight',16,2),('3','Numpad3',99,3),('F5','F5',116,0),('Escape','Escape',27,0),('@','Digit2',50,0),('\u00e9','KeyE',69,0),('Tab','Tab',9,0)]
def describe(k,c,w,loc,ctrl,alt,shift,meta):
    LOCN=['Standard','Left','Right','Numpad']
    l=LOCN[loc] if 0<=loc<=3 else 'Unknown (%d)'%loc
    m='+'.join([x for x,f in zip(['Ctrl','Alt','Shift','Meta'],[ctrl,alt,shift,meta]) if f]) or 'None'
    return {'key':k,'code':c,'which':w,'loc':l,'mods':m}
cases=[]
for (k,c,w,loc) in KEYS:
    for mods in [(False,False,False,False),(True,False,True,False)] if k in ('a','1') else [(False,False,False,False)]:
        cases.append({'ev':{'key':k,'code':c,'which':w,'keyCode':w,'location':loc,'ctrlKey':mods[0],'altKey':mods[1],'shiftKey':mods[2],'metaKey':mods[3]},'exp':describe(k,c,w,loc,*mods)})
# history case: sequence of 12 presses -> history shows last 10, newest first
seq=[random.choice(KEYS) for _ in range(12)]
histexp=[]
for (k,c,w,loc) in seq:
    histexp.insert(0,'%s (%s)'%(c,k))
histexp=histexp[:10]
json.dump({'cases':cases,'histseq':[{'key':k,'code':c,'which':w,'keyCode':w,'location':loc,'ctrlKey':False,'altKey':False,'shiftKey':False,'metaKey':False} for (k,c,w,loc) in seq],'histexp':', '.join(histexp)},open('/tmp/pw/dev48-cases.json','w'))
print('cases',len(cases))
