#pragma once
#include <Arduino.h>

static const char INDEX_HTML[] PROGMEM = R"HTML(<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>DiceMon</title>
<style>
:root{--bg:#141726;--card:#1f2438;--line:#2e3552;--text:#eef0fa;--dim:#9aa0bd;--acc:#ffd166;--good:#5ad48a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.4 system-ui,-apple-system,sans-serif}
main{max-width:720px;margin:0 auto;padding:16px}
h1{font-size:22px;margin:4px 0 2px}.sub{color:var(--dim);font-size:13px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px;margin:14px 0}
.bar{height:10px;background:var(--line);border-radius:6px;overflow:hidden;margin-top:8px}.bar i{display:block;height:100%;background:linear-gradient(90deg,#5ad48a,#ffd166)}
.roll{display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center}
#die{font-size:96px;line-height:1;user-select:none}
#die.spin{animation:wob .18s infinite}@keyframes wob{0%{transform:rotate(-12deg)}50%{transform:rotate(12deg)}100%{transform:rotate(-12deg)}}
button{font:inherit;border:0;border-radius:10px;padding:12px 22px;font-weight:600;cursor:pointer}
#rollBtn{background:var(--acc);color:#2a1d00;font-size:18px}#rollBtn:disabled{background:var(--line);color:var(--dim);cursor:default}
.ghost{background:var(--line);color:var(--text)}.danger{background:#5a2330;color:#ffc9d2}
#reveal{display:none;flex-direction:column;align-items:center}#reveal canvas{width:160px;height:160px;image-rendering:pixelated}
.new{color:var(--acc);font-weight:700;letter-spacing:2px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px}
.mon{background:#181c2e;border:1px solid var(--line);border-radius:10px;padding:6px;text-align:center;font-size:12px}
.mon canvas{width:64px;height:64px;image-rendering:pixelated;display:block;margin:0 auto}
.mon .n{font-weight:600}.mon .t{color:var(--dim);font-size:11px}.mon.miss .n{color:#555c7a}
.t2{color:#ffd166}.t1{color:#7cc4ff}
.row{display:flex;gap:10px;align-items:center;flex-wrap:wrap}label{color:var(--dim)}
input[type=range]{flex:1;min-width:140px}a{color:#7cc4ff}
</style></head><body><main>
<h1>&#127922; DiceMon</h1><div class="sub">Roll once a day, catch them all.</div>
<div class="card"><div class="row" style="justify-content:space-between"><b id="count">-</b><span class="sub" id="days"></span></div><div class="bar"><i id="prog" style="width:0"></i></div></div>
<div class="card roll">
 <div id="die">&#9856;</div>
 <div id="msg" class="sub">Loading...</div>
 <button id="rollBtn" disabled>Roll today's dice</button>
 <div id="reveal"><div class="new" id="newTag">NEW!</div><canvas id="rc" width="16" height="16"></canvas><div style="font-size:20px;font-weight:700" id="rName"></div><div class="sub" id="rInfo"></div></div>
</div>
<div class="card"><b>Collection</b><div class="sub" style="margin-bottom:10px">Dice 1-3: Common &middot; 4-5: Uncommon &middot; 6: Rare</div><div class="grid" id="grid"></div></div>
<div class="card"><b>Screen</b>
 <div class="row" style="margin-top:8px"><label>Brightness</label><input type="range" id="bri" min="5" max="100"></div>
 <div class="row" style="margin-top:10px"><button class="ghost" id="flip">Screen dark? Flip backlight</button></div>
</div>
<div class="card"><b>Device</b><div class="sub" id="dev"></div>
 <div class="row" style="margin-top:10px"><a href="/update">Firmware update</a><button class="danger" id="reset">Reset progress</button></div></div>
</main>
<script src="/data.js"></script>
<script>
const $=id=>document.getElementById(id),EL=["Fire","Water","Leaf","Volt","Rock","Ghost","Ice","Sky"],TIER=["Common","Uncommon","Rare"],FACES="⚀⚁⚂⚃⚄⚅";
let S=null,frame=0,canv=[];
function draw(cv,id,f,sil){const c=cv.getContext('2d'),s=DM.s[id][f],p=DM.p[id];c.clearRect(0,0,16,16);
 for(let i=0;i<256;i++){const b=parseInt(s.substr((i>>1)*2,2),16),v=(i&1)?(b&15):(b>>4);if(!v)continue;c.fillStyle=sil?'#2b3150':'#'+p[v];c.fillRect(i&15,i>>4,1,1);}}
function fmt(s){const h=Math.floor(s/3600),m=Math.floor(s%3600/60);return h+'h '+String(m).padStart(2,'0')+'m'}
function buildGrid(){const g=$('grid');g.innerHTML='';canv=[];const have=new Set(S.order);
 for(let i=0;i<DM.n.length;i++){const d=document.createElement('div'),ok=have.has(i);d.className='mon'+(ok?'':' miss');
  const cv=document.createElement('canvas');cv.width=cv.height=16;d.appendChild(cv);
  d.insertAdjacentHTML('beforeend','<div class="n">'+(ok?DM.n[i]:'???')+'</div><div class="t t'+DM.t[i]+'">#'+(i+1)+' '+(ok?EL[DM.e[i]]+' &middot; ':'')+TIER[DM.t[i]]+'</div>');
  g.appendChild(d);canv.push([cv,i,!ok]);}}
function render(){const n=S.order.length;$('count').textContent=n+' / '+DM.n.length+' caught';$('prog').style.width=(100*n/DM.n.length)+'%';
 $('days').textContent=S.rolls+' roll'+(S.rolls==1?'':'s');$('bri').value=S.bri;
 $('dev').textContent='IP '+S.ip+' · firmware '+S.ver+(S.timeOk?'':' · waiting for clock sync');
 const b=$('rollBtn');if(n>=DM.n.length){b.disabled=true;$('msg').textContent='You caught them all! \u{1F3C6}';}
 else if(!S.timeOk){b.disabled=true;$('msg').textContent='Syncing the clock...';}
 else if(S.canRoll){b.disabled=false;$('msg').textContent='Your daily roll is ready!';}
 else{b.disabled=true;$('msg').textContent='Next roll in '+fmt(S.next);}
 buildGrid();}
async function load(){S=await (await fetch('/api/state')).json();render();}
$('rollBtn').onclick=async()=>{const b=$('rollBtn');b.disabled=true;$('reveal').style.display='none';
 const r=await (await fetch('/api/roll',{method:'POST'})).json();if(!r.ok){$('msg').textContent=r.reason;return;}
 const die=$('die');die.classList.add('spin');$('msg').textContent='Rolling...';let t=0;
 const iv=setInterval(()=>{die.textContent=FACES[Math.floor(Math.random()*6)];},90);
 setTimeout(()=>{clearInterval(iv);die.classList.remove('spin');die.textContent=FACES[r.dice-1];$('msg').textContent='You rolled a '+r.dice+'! '+TIER[r.dice>=6?2:r.dice>=4?1:0]+' pool';},1800);
 setTimeout(()=>{const id=r.creature;$('rName').textContent=DM.n[id];$('rInfo').textContent='#'+(id+1)+' · '+EL[DM.e[id]]+' · '+TIER[DM.t[id]];
  $('reveal').style.display='flex';load();},2800);};
$('bri').onchange=e=>fetch('/api/set?bri='+e.target.value,{method:'POST'});
$('flip').onclick=()=>fetch('/api/set?flip=1',{method:'POST'});
$('reset').onclick=()=>{if(confirm('Erase your whole collection? This cannot be undone.'))fetch('/api/reset?confirm=yes',{method:'POST'}).then(load);};
setInterval(()=>{frame^=1;for(const [cv,i,sil] of canv)draw(cv,i,sil?0:frame,sil);if($('reveal').style.display=='flex'&&S&&S.last>=0)draw($('rc'),S.last,frame,false);},450);
setInterval(load,60000);load();
</script></body></html>)HTML";

static const char WIFI_HTML[] PROGMEM = R"HTML(<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DiceMon Wi-Fi</title>
<style>body{font:16px system-ui,sans-serif;background:#141726;color:#eef0fa;max-width:420px;margin:0 auto;padding:20px}input,button{font:inherit;width:100%;padding:12px;margin:6px 0;border-radius:8px;border:1px solid #2e3552;background:#1f2438;color:#eef0fa}button{background:#ffd166;color:#2a1d00;font-weight:700;border:0}</style></head>
<body><h2>DiceMon Wi-Fi setup</h2><form method="POST" action="/wifi"><input name="s" placeholder="Wi-Fi name (SSID)" required><input name="p" type="password" placeholder="Password"><button>Save &amp; reboot</button></form>
<p><a style="color:#7cc4ff" href="/update">Firmware update</a></p></body></html>)HTML";
