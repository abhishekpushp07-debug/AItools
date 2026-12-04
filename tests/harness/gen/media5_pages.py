import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
LIB=r'''
(function(){"use strict";
const $=id=>document.getElementById(id);const E=m=>{throw new Error(m)};
function encodeWav(ch,rate,data){const n=data.length,b=new Uint8Array(44+2*n),dv=new DataView(b.buffer);const w=(o,s)=>{for(let i=0;i<4;i++)b[o+i]=s.charCodeAt(i)};
 w(0,"RIFF");dv.setUint32(4,36+2*n,true);w(8,"WAVE");w(12,"fmt ");dv.setUint32(16,16,true);dv.setUint16(20,1,true);dv.setUint16(22,ch,true);dv.setUint32(24,rate,true);dv.setUint32(28,rate*ch*2,true);dv.setUint16(32,ch*2,true);dv.setUint16(34,16,true);w(36,"data");dv.setUint32(40,2*n,true);
 for(let i=0;i<n;i++)dv.setInt16(44+2*i,data[i],true);return b}
const cl=v=>v>32767?32767:v<-32768?-32768:v;const rd=x=>Math.floor(x+0.5);
function num(x,lo,hi,nm){const s=String(x).trim();const v=Number(s);if(s===""||!Number.isFinite(v)||v<lo||v>hi)E(nm+" must be a number from "+lo+" to "+hi);return v}
function rate(x){const v=num(x,8000,48000,"Sample rate");if(![8000,22050,44100,48000].includes(v))E("Sample rate must be 8000, 22050, 44100 or 48000");return v}
const TP=2*Math.PI;
const frac=p=>p-Math.floor(p);
function wave(kind,p){const f=frac(p);switch(kind){case"sine":return Math.sin(TP*f);case"square":return f<0.5?1:-1;case"triangle":return 1-4*Math.abs(f-0.5);case"saw":return 2*f-1}E("Unknown wave")}
const DT={"1":[697,1209],"2":[697,1336],"3":[697,1477],"A":[697,1633],"4":[770,1209],"5":[770,1336],"6":[770,1477],"B":[770,1633],"7":[852,1209],"8":[852,1336],"9":[852,1477],"C":[852,1633],"*":[941,1209],"0":[941,1336],"#":[941,1477],"D":[941,1633]};
const OPS={
 tone(p){const fr=num(p.freq,20,20000,"Frequency"),du=num(p.dur,0.1,30,"Duration"),r=rate(p.rate),vol=num(p.vol,1,100,"Volume");const n=Math.floor(du*r),d=new Int16Array(n);const g=vol/100*32767;for(let i=0;i<n;i++)d[i]=cl(rd(wave(p.wave,fr*i/r)*g));return{ch:1,rate:r,data:d}},
 binaural(p){const f=num(p.base,20,1000,"Base frequency"),bt=num(p.beat,0.5,40,"Beat frequency"),du=num(p.dur,0.1,30,"Duration"),r=rate(p.rate),vol=num(p.vol,1,100,"Volume");const n=Math.floor(du*r),d=new Int16Array(2*n);const g=vol/100*32767;for(let i=0;i<n;i++){d[2*i]=cl(rd(Math.sin(TP*frac(f*i/r))*g));d[2*i+1]=cl(rd(Math.sin(TP*frac((f+bt)*i/r))*g))}return{ch:2,rate:r,data:d}},
 dtmf(p){const keys=String(p.keys).trim().toUpperCase();if(!keys||keys.length>64)E("Keys must be 1 to 64 characters");for(const c of keys)if(!DT[c])E("Keys can use 0-9, *, #, A-D");const ms=num(p.tone,50,1000,"Tone length"),gp=num(p.gap,0,1000,"Gap length"),r=rate(p.rate),vol=num(p.vol,1,100,"Volume");
  const tf=Math.floor(ms*r/1000),gf=Math.floor(gp*r/1000);const n=keys.length*tf+(keys.length-1)*gf,d=new Int16Array(n);const g=vol/100*32767;let o=0;[...keys].forEach((c,k)=>{const [a,b]=DT[c];for(let i=0;i<tf;i++)d[o+i]=cl(rd((Math.sin(TP*frac(a*i/r))+Math.sin(TP*frac(b*i/r)))/2*g));o+=tf+(k<keys.length-1?gf:0)});return{ch:1,rate:r,data:d}},
 sweep(p){const f0=num(p.f0,20,20000,"Start frequency"),f1=num(p.f1,20,20000,"End frequency"),du=num(p.dur,0.5,30,"Duration"),r=rate(p.rate),vol=num(p.vol,1,100,"Volume");if(p.mode!=="linear"&&p.mode!=="log")E("Mode must be linear or log");
  const n=Math.floor(du*r),d=new Int16Array(n);const g=vol/100*32767;const k=f1/f0;for(let i=0;i<n;i++){const t=i/r;let ph;if(p.mode==="linear")ph=f0*t+(f1-f0)*t*t/(2*du);else ph=k===1?f0*t:f0*du/Math.log(k)*(Math.pow(k,t/du)-1);d[i]=cl(rd(Math.sin(TP*frac(ph))*g))}return{ch:1,rate:r,data:d}},
 metro(p){const bpm=num(p.bpm,20,300,"Tempo"),bpb=num(p.bpb,1,12,"Beats per bar"),bars=num(p.bars,1,16,"Bars"),r=rate(p.rate),vol=num(p.vol,1,100,"Volume");if(bpb!==Math.floor(bpb)||bars!==Math.floor(bars))E("Beats per bar and bars must be whole numbers");
  const sp=rd(60*r/bpm),len=Math.floor(0.03*r),tot=bpb*bars,d=new Int16Array(tot*sp);const g=vol/100*32767;for(let b=0;b<tot;b++){const f=(b%bpb===0)?1500:1000;for(let j=0;j<len&&j<sp;j++)d[b*sp+j]=cl(rd(Math.sin(TP*frac(f*j/r))*(1-j/len)*g))}return{ch:1,rate:r,data:d}}
};
const b64=u=>{let s="";for(let i=0;i<u.length;i+=8192)s+=String.fromCharCode.apply(null,u.subarray(i,i+8192));return btoa(s)};
window.__synth={kind:KIND,run(kind,p){const o=OPS[kind](p);return b64(encodeWav(o.ch,o.rate,o.data))},last:0};
function params(){const p={};document.querySelectorAll(".p").forEach(e=>p[e.name]=e.value);return p}
let url=null;
$("go").addEventListener("click",()=>{const st=$("st");$("dl").hidden=true;
 try{const o=OPS[KIND](params());const bytes=encodeWav(o.ch,o.rate,o.data);if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(new Blob([bytes],{type:"audio/wav"}));
  const dl=$("dl");dl.href=url;dl.download=OUTNAME;dl.hidden=false;dl.textContent="Download "+OUTNAME;const au=$("pv");au.src=url;au.hidden=false;st.textContent=(o.data.length/o.ch)+" frames, "+o.ch+" ch, "+o.rate+" Hz, "+(o.data.length/o.ch/o.rate).toFixed(2)+" s";window.__synth.last=Date.now()}
 catch(e){st.textContent="Error: "+e.message;$("pv").hidden=true}});
})();
'''
def P(n,l,d,step='any',lo='0'):return '<label>%s <input class="p" type="number" name="%s" value="%s" step="%s" min="%s"></label>'%(l,n,d,step,lo)
RT='<label>Sample rate <select class="p" name="rate"><option>44100</option><option>48000</option><option>22050</option><option>8000</option></select></label>'
def SEL(n,l,opts):return '<label>%s <select class="p" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s">%s</option>'%(v,t) for v,t in opts))
TOOLS=[
 ('tone-generator','Tone Generator','tone','Make a tone: sine, square, triangle or sawtooth at any pitch from 20 Hz to 20 kHz.',[P('freq','Frequency (Hz)','440'),P('dur','Duration (s)','2'),SEL('wave','Wave',[('sine','Sine'),('square','Square'),('triangle','Triangle'),('saw','Sawtooth')]),RT,P('vol','Volume %','50')],1,'tone.wav'),
 ('binaural-beats','Binaural Beats Generator','binaural','A stereo tone with a slightly different pitch in each ear. Use headphones.',[P('base','Left ear (Hz)','200'),P('beat','Beat (Hz)','10','any','0.5'),P('dur','Duration (s)','10'),RT,P('vol','Volume %','40')],1,'binaural.wav'),
 ('dtmf-generator','DTMF Tone Generator','dtmf','Phone keypad tones for the keys you type (0-9, *, #, A-D).',['<label>Keys <input class="p" type="text" name="keys" value="123#"></label>',P('tone','Tone length (ms)','200'),P('gap','Gap length (ms)','100','1','0'),RT,P('vol','Volume %','50')],1,'dtmf.wav'),
 ('frequency-sweep','Frequency Sweep Generator','sweep','A sine tone that glides from one pitch to another, linear or logarithmic.',[P('f0','Start (Hz)','20'),P('f1','End (Hz)','20000'),P('dur','Duration (s)','5','any','0.5'),SEL('mode','Sweep',[('log','Logarithmic'),('linear','Linear')]),RT,P('vol','Volume %','40')],1,'sweep.wav'),
 ('metronome','Metronome Click Track','metro','Download a metronome click track with an accented first beat.',[P('bpm','Tempo (BPM)','120'),P('bpb','Beats per bar','4'),P('bars','Bars','8'),RT,P('vol','Volume %','60')],1,'metronome.wav'),
]
rows=[];meta=[]
for slug,name,kind,desc,ps,nf,outn in TOOLS:
    path='media/%s.html'%slug;h=head(name,desc,path,name)
    fi=''
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s The sound is made in your browser and saved as a 16-bit WAV file. Nothing is uploaded.</p>
%s
<div class="row">%s</div>
<div class="row"><button id="go">%s</button><a id="dl" hidden>Download</a><audio id="pv" controls hidden></audio><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),fi,''.join(ps),'Make WAV',LIB.replace('KIND',json.dumps(kind),1) if False else ('const KIND=%s,OUTNAME=%s;'%(json.dumps(kind),json.dumps(outn)))+LIB)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Media',desc]);meta.append(['au','media/'+slug,kind,[p.split('name="')[1].split('"')[0] for p in ps],nf])
json.dump(meta,open('/tmp/pw/media5-pages.json','w'))
print(register(rows),'registered')
