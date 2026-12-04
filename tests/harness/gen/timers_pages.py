import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const p2=n=>String(n).padStart(2,"0");
const wint=(s,lo,hi)=>{s=String(s).trim();if(!/^\d{1,12}$/.test(s))return null;const n=Number(s);return n>=lo&&n<=hi?n:null};
function parseAt(s){const m=String(s).trim().match(/^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?$/);if(!m)return null;const [y,mo,d,h,mi]=m.slice(1,6).map(Number),se=m[6]===undefined?0:Number(m[6]);if(y<1970||y>2200)return null;const t=Date.UTC(y,mo-1,d,h,mi,se);const q=new Date(t);if(q.getUTCFullYear()!==y||q.getUTCMonth()!==mo-1||q.getUTCDate()!==d||q.getUTCHours()!==h||q.getUTCMinutes()!==mi||q.getUTCSeconds()!==se)return null;return t}
function zoneInfo(tz,t){const f=new Intl.DateTimeFormat("en-US",{timeZone:tz,hourCycle:"h23",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",minute:"2-digit",second:"2-digit"});const o={};for(const p of f.formatToParts(new Date(t)))o[p.type]=p.value;
 const loc=Date.UTC(+o.year,+o.month-1,+o.day,+o.hour,+o.minute,+o.second);const off=Math.round((loc-Math.floor(t/1000)*1000)/60000);const a=Math.abs(off);
 return o.year+"-"+o.month+"-"+o.day+" "+o.hour+":"+o.minute+":"+o.second+" UTC"+(off<0?"-":"+")+p2(Math.floor(a/60))+":"+p2(a%60)}
const CALC={
 countdown(v){const tg=parseAt(v.target);if(tg===null)return E("Target must look like 2027-01-01 00:00 (UTC)");const ns=String(v.now).trim();let now;if(ns==="")now=Math.floor(Date.now()/1000)*1000;else{now=parseAt(ns);if(now===null)return E("Current time must look like 2026-12-04 09:30 (UTC)")}
  const diff=Math.floor((tg-now)/1000);const past=diff<0;const a=Math.abs(diff);return{status:diff===0?"reached":past?"passed":"counting down",days:Math.floor(a/86400),hours:Math.floor(a%86400/3600),minutes:Math.floor(a%3600/60),seconds:a%60,total:a}},
 world(v){const at=String(v.at).trim();let t;if(at==="")t=Math.floor(Date.now()/60000)*60000;else{t=parseAt(at);if(t===null)return E("Time must look like 2026-12-04 09:30 (UTC)")}
  const zs=String(v.zones).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(!zs.length)return E("Add at least one time zone, one per line");if(zs.length>12)return E("Up to 12 time zones");const out=[];
  for(const z of zs){try{out.push(z+"  "+zoneInfo(z,t))}catch(e){return E("Unknown time zone: "+z)}}return{list:out.join("\n"),count:zs.length}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('countdown-timer','Countdown Timer','countdown','See how many days, hours, minutes and seconds are left until a date and time (UTC).',[inp('target','Target (UTC, YYYY-MM-DD HH:MM)','2027-01-01 00:00'),inp('now','Current time (UTC, blank = live)','')],[('status','Status'),('days','Days'),('hours','Hours'),('minutes','Minutes'),('seconds','Seconds'),('total','Total seconds')],'Utilities'),
 ('world-clock','World Clock','world','See the time in several cities at once. Type IANA zone names, one per line.',[inp('at','At (UTC, blank = now)',''),inp('zones','Time zones','America/New_York\nEurope/London\nAsia/Kolkata\nAsia/Tokyo\nAustralia/Sydney','area')],[('list','Local times'),('count','Zones')],'Utilities'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat in CA:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
SJS=r'''(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);const p2=n=>String(n).padStart(2,"0");
let acc=0,start=null,running=false,laps=[],lastLap=0,done=false;const now=()=>Date.now();const el=()=>acc+(running?now()-start:0);
const val=(n,lo,hi)=>{const e=document.querySelector(".p[name="+n+"]");const s=String(e.value).trim();if(!/^\d{1,3}$/.test(s))return null;const v=Number(s);return v>=lo&&v<=hi?v:null};
function beep(){try{const C=window.AudioContext||window.webkitAudioContext;const c=new C();const o=c.createOscillator(),g=c.createGain();o.connect(g);g.connect(c.destination);g.gain.value=.2;o.frequency.value=880;o.start();o.stop(c.currentTime+.6)}catch(e){}}
function fmtSW(ms){const cs=Math.floor(ms/10);return p2(Math.floor(cs/360000))+":"+p2(Math.floor(cs/6000)%60)+":"+p2(Math.floor(cs/100)%60)+"."+p2(cs%100)}
function fmtHMS(sec){return p2(Math.floor(sec/3600))+":"+p2(Math.floor(sec/60)%60)+":"+p2(sec%60)}
function fmtMS(sec){return p2(Math.floor(sec/60))+":"+p2(sec%60)}
let total=0,cfg=null;
function readTimer(){const h=val("h",0,99),m=val("m",0,59),s=val("s",0,59);if(h===null||m===null||s===null)return null;return((h*60+m)*60+s)*1000}
function readPomo(){const w=val("work",1,120),s=val("short",1,60),l=val("long",1,120),r=val("rounds",2,12);if(w===null||s===null||l===null||r===null)return null;return{w:w*60000,s:s*60000,l:l*60000,r}}
function pdur(i){return i%2===0?cfg.w:(((i+1)/2)%cfg.r===0?cfg.l:cfg.s)}
function pstate(e){let i=0;for(;;){const d=pdur(i);if(e<d)return{i,rem:d-e};e-=d;i++}}
function render(){const e=el();
 if(KIND==="stopwatch"){$("disp").textContent=fmtSW(e);$("start").textContent=running?"Stop":"Start";$("laps").innerHTML=laps.map((l,i)=>"<li>Lap "+(i+1)+"  "+fmtSW(l[0])+"  "+fmtSW(l[1])+"</li>").join("");return}
 if(KIND==="timer"){if(running&&total-e<=0){acc=total;running=false;start=null;done=true;$("st").textContent="Time's up";beep()}
  const t=total>0?total:(readTimer()||0);const rem=Math.max(0,t-(running?el():acc));$("disp").textContent=fmtHMS(Math.ceil(rem/1000));$("start").textContent=running?"Pause":"Start";return}
 if(KIND==="pomodoro"){if(!cfg){const c=readPomo();$("disp").textContent=c?fmtMS(Math.ceil(c.w/1000)):"--:--";$("phase").textContent=c?"Ready":"Check the settings";$("done").textContent="0";$("start").textContent="Start";return}
  const s=pstate(e);const w=s.i%2===0;$("disp").textContent=fmtMS(Math.ceil(s.rem/1000));$("phase").textContent=w?"Work "+((Math.floor(s.i/2)%cfg.r)+1)+" of "+cfg.r:(((s.i+1)/2)%cfg.r===0?"Long break":"Short break");$("done").textContent=String(Math.floor((s.i+1)/2));$("start").textContent=running?"Pause":"Start";
  if(s.i!==lastPhase){if(lastPhase>=0)beep();lastPhase=s.i}}}
let lastPhase=-1;
function toggle(){$("st").textContent="";
 if(running){acc=el();running=false;start=null;render();return}
 if(KIND==="timer"){if(done){acc=0;done=false}if(!(total>0)||acc===0){const t=readTimer();if(t===null){$("st").textContent="Hours 0-99, minutes and seconds 0-59";return}if(t<=0){$("st").textContent="Set a time above zero";return}total=t}document.querySelectorAll(".p").forEach(x=>x.disabled=true)}
 if(KIND==="pomodoro"){if(!cfg){const c=readPomo();if(c===null){$("st").textContent="Work 1-120, short 1-60, long 1-120 minutes; rounds 2-12";render();return}cfg=c;lastPhase=-1;document.querySelectorAll(".p").forEach(x=>x.disabled=true)}}
 start=now();running=true;render()}
function lap(){if(KIND!=="stopwatch"||!running)return;const t=el();laps.push([t-lastLap,t]);lastLap=t;render()}
function reset(){acc=0;start=null;running=false;laps=[];lastLap=0;done=false;total=0;cfg=null;lastPhase=-1;$("st").textContent="";document.querySelectorAll(".p").forEach(x=>x.disabled=false);render()}
window.__clk={kind:KIND,render,fmtSW};
$("start").addEventListener("click",toggle);$("reset").addEventListener("click",reset);if($("lap"))$("lap").addEventListener("click",lap);
document.querySelectorAll(".p").forEach(x=>x.addEventListener("input",render));
setInterval(render,50);render()})();'''
def P(n,l,d,mx):return '<label>%s <input class="p" type="number" name="%s" value="%s" min="0" max="%s" step="1" inputmode="numeric"></label>'%(l,n,d,mx)
ST=[
 ('stopwatch','Stopwatch','stopwatch','A stopwatch with lap times, accurate to a hundredth of a second.',[],'<button id="start">Start</button> <button id="lap">Lap</button> <button id="reset">Reset</button>','<ol id="laps"></ol>','Utilities'),
 ('timer','Timer','timer','Set hours, minutes and seconds, then count down with a sound at zero.',[P('h','Hours','0','99'),P('m','Minutes','5','59'),P('s','Seconds','0','59')],'<button id="start">Start</button> <button id="reset">Reset</button>','','Utilities'),
 ('pomodoro-timer','Pomodoro Timer','pomodoro','Work and break cycles with a long break after your chosen number of rounds.',[P('work','Work (min)','25','120'),P('short','Short break (min)','5','60'),P('long','Long break (min)','15','120'),P('rounds','Rounds before long break','4','12')],'<button id="start">Start</button> <button id="reset">Reset</button>','<p>Phase: <b id="phase"></b> &middot; Work sessions finished: <b id="done"></b></p>','Utilities'),
]
for slug,name,kind,desc,fields,btns,extra,cat in ST:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="disp" style="font:700 3rem/1.1 ui-monospace,Menlo,Consolas,monospace;margin:.4em 0" role="timer" aria-live="off">00:00:00</p>
<div class="row">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
%s
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),btns,extra,SJS.replace('%KIND%',json.dumps(kind)))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['st','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/timers-pages.json','w'))
print(register(rows),'registered')
