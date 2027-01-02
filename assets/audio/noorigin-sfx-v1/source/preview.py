"""Create a self-contained offline sound audition page and a mock gameplay reel."""
import argparse,base64, json,subprocess,tempfile,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy.io import wavfile
from scipy.signal import resample_poly
p=argparse.ArgumentParser();p.add_argument('--pack',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
root=a.pack;dest=a.output;dest.mkdir(parents=True,exist_ok=True);m=json.loads((root/'manifest.json').read_text());c=m['cues']
SR=48000
def wav(p):
    r,x=wavfile.read(p);assert r==SR
    x=x.astype(float)/32768
    return np.repeat(x[:,None],2,axis=1) if x.ndim==1 else x
# Audition sequence. All timings and groups explicit; no copyrighted music.
def cue(id,k=1):return next(y for y in c if y['id']==id and y['variant']==k)
def render_sequence(seq,path,sec):
    y=np.zeros((round(sec*SR),2))
    for id,k,t,g,pan in seq:
        q=cue(id,k);s=wav(root/q['path']);pos=round(t*SR);gain=10**(g/20)
        if q['loop']:
            n=int((sec-t)*SR);s=np.tile(s,(int(np.ceil(n/len(s))),1))[:n].copy()
            n=min(len(s)//2,SR//2);s[:n]*=np.linspace(0,1,n)[:,None];s[-n:]*=np.linspace(1,0,n)[:,None]
        s=s.copy()
        if q['channels']==1:s*=np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
        length=min(len(s),len(y)-pos)
        if length>0:y[pos:pos+length]+=s[:length]*gain
    peak=np.max(abs(y));y*=min(1,.79/max(peak,1e-8));n=4800;y[-n:]*=np.linspace(1,0,n)[:,None]
    wavfile.write(path,SR,np.round(y*32767).astype(np.int16))
    return y
sequence=[('village_breeze',1,0,0,0),('hearth',1,0,-3,0),('gather_herb',1,3.1,0,0),('door_open_wood',1,4.1,0,0),
('gate_stone',1,5.8,-2,0),('crypt_draft',1,7.8,2,0),('water_drip',1,9.2,4,-.65),('torch',1,8.3,-4,0)]
sequence += [('footstep_gravel',1+i%3,.6+i*.45,2,(-1)**i*.1) for i in range(6)]
sequence += [('footstep_stone_tile',1+i%3,8.5+i*.46,2,(-1)**i*.12) for i in range(6)]
sequence += [('creature_warning',1,11.0,-2,.55),('enemy_windup',1,12.4,2,.2),('dodge',1,12.85,0,-.2),('blade_swing_heavy',1,13.25,-1,.3),('staff_swing_light',1,13.9,2,0),('strike_bone',1,14.13,0,.25),('cinder_charge',1,15.0,1,0),('cinder_release',1,15.42,0,0),('cinder_impact',1,15.82,-1,.4),('enemy_pounce',1,16.9,-1,.25),('parry',1,17.19,0,.1),('frost_charge',2,18.2,0,0),('frost_release',2,18.65,1,0),('frost_impact',2,19.03,0,.45),('enemy_death',1,19.52,0,.4),('loot_chest',2,21.0,1,-.25),('pickup_item',1,22.2,4,0),('craft_hammer',2,23.8,-1,0),('craft_complete',1,24.5,2,0),('spell_learn',2,26.0,2,0),('frost_ward',1,27.0,0,0),('quest_complete',1,29.1,1,0)]
# Reel with footsteps, combat and elemental spells under ambience.
with tempfile.TemporaryDirectory() as td:
    tmp=Path(td)/'reel.wav';render_sequence(sequence,tmp,32.0)
    subprocess.run(['ffmpeg','-v','error','-y','-i',str(tmp),'-codec:a','libmp3lame','-b:a','160k',str(dest/'NoOrigin-combat-audition.mp3')],check=True)
# Encode compact per-cue audition clips; loop beds use exact PCM WAV for seamless preview.
def encode(q):
    f=root/q['path']
    if q['loop']:
        return {**q,'mime':'audio/wav','audio':base64.b64encode(f.read_bytes()).decode()}
    x=subprocess.run(['ffmpeg','-v','error','-i',str(f),'-codec:a','libmp3lame','-b:a','96k','-f','mp3','pipe:1'],check=True,capture_output=True).stdout
    assert len(x)>100
    # Independent decode verification for each encoded preview.
    subprocess.run(['ffmpeg','-v','error','-f','mp3','-i','pipe:0','-f','null','-'],input=x,check=True,capture_output=True)
    return {**q,'mime':'audio/mpeg','audio':base64.b64encode(x).decode()}
with ThreadPoolExecutor(max_workers=6) as ex:data=list(ex.map(encode,c))
# Data for screen: no need to embed all mix manifest details, but include useful cue metadata.
data=[{k:q[k] for k in ('category','id','variant','description','event','duration_ms','peak_dbfs','rms_dbfs','loop','audio','mime')} for q in data]
reel=base64.b64encode((dest/'NoOrigin-combat-audition.mp3').read_bytes()).decode()
html=r'''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>No Origin · Sound Lab</title>
<style>:root{color-scheme:dark;--bg:#10191b;--panel:#192629;--text:#ebdfc7;--muted:#a6b8b0;--accent:#eab877;--line:#354b49}*{box-sizing:border-box}body{margin:0;background:radial-gradient(ellipse at top,#203934,#10191b 62%);font:15px system-ui,sans-serif;color:var(--text)}main{max-width:1100px;margin:auto;padding:32px 24px 64px}h1{font:600 42px Georgia;letter-spacing:.07em;margin:0 0 8px}h2{font:500 24px Georgia;margin:24px 0 12px}small,p{color:var(--muted)}button,input{font:inherit;color:inherit}button{background:#263936;border:1px solid var(--line);border-radius:8px;padding:10px 14px;cursor:pointer}button:hover,button:focus-visible{border-color:var(--accent)}button.sel{background:#634b30;border-color:#ba9560}.toolbar{position:sticky;top:0;background:#152326f8;border-bottom:1px solid var(--line);z-index:2;padding:12px 0;display:flex;gap:8px;align-items:center;flex-wrap:wrap}input[type=search]{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px;min-width:160px;flex:1}.tabs{display:flex;flex-wrap:wrap;gap:6px;margin:16px 0}.row{display:grid;grid-template-columns:1fr auto;gap:12px;align-items:center;border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--panel);margin:8px 0}.row strong{display:block;font-weight:650}.row small{display:block;margin-top:4px}.variants{display:flex;gap:6px;flex-wrap:wrap}.variants button{min-width:44px}.badge{font-size:12px;color:var(--accent);margin-left:8px}#status{font-size:13px;color:var(--accent)}.reel{padding:16px;background:#182a29;border:1px solid var(--line);border-radius:12px}.reel audio{width:100%}label{display:flex;gap:8px;align-items:center}footer{margin-top:32px;color:var(--muted)}@media(max-width:640px){main{padding:20px 12px}.row{grid-template-columns:1fr}.toolbar{position:static}h1{font-size:32px}}</style></head><body><main>
<header><small>NO ORIGIN / AUDIO LAB 01</small><h1>Sound palette</h1><p>Original game effects rendered with Blood Sound v0.2.0, layered and mixed for dark-fantasy action. No sampled music or external assets. Each button plays one variant. Loop previews use the real WAV; other previews use MP3.</p></header>
<section class="reel"><b>32-second gameplay audio test</b><p>Village footsteps → crypt entrance → melee → fire and frost spells → loot and return. This is an audio mockup, not a recording from the game.</p><audio controls preload="none" src="data:audio/mpeg;base64,__REEL__"></audio></section>
<div class="toolbar"><input id="search" type="search" placeholder="Find stone, staff, frost, UI…"><label>Volume <input id="volume" type="range" min="0" max="100" value="75"></label><label><input id="match" type="checkbox"> Level-match preview</label><button id="stop">Stop all</button><span id="status" role="status"></span></div>
<div class="tabs" id="tabs"></div><div id="list"></div><footer>Source, event map and full-resolution 48 kHz PCM WAV files in the sound pack. Use preview level match to compare character, not actual in-game relative level.</footer>
<script>const items=__DATA__; const tabs=document.getElementById('tabs'), list=document.getElementById('list'), search=document.getElementById('search'), volume=document.getElementById('volume'), match=document.getElementById('match'), status=document.getElementById('status');let cat='all',playing=new Map(),ctx=null;const caps=s=>s.replaceAll('_',' ').replace(/\b\w/g,x=>x.toUpperCase());
function stopAll(){for (const [key,entry] of playing){entry.audio.pause();entry.audio.currentTime=0;entry.button.classList.remove('sel')}playing.clear();document.querySelector('.reel audio').pause();status.textContent='Stopped'}
function setVolume(entry){let g=match.checked?Math.min(10**((-22-entry.item.rms_dbfs)/20),10**((-2-entry.item.peak_dbfs)/20)):1;if(entry.gain){entry.audio.volume=1;entry.gain.gain.value=Number(volume.value)/100*g}else entry.audio.volume=Math.min(1,Number(volume.value)/100*g)}
function play(q,button){let key=q.category+'/'+q.id+'/'+q.variant;if(playing.has(key)){let e=playing.get(key);e.audio.pause();playing.delete(key);button.classList.remove('sel');status.textContent='Stopped '+caps(q.id);return}let audio=new Audio('data:'+q.mime+';base64,'+q.audio);audio.loop=q.loop;let entry={audio,button,item:q};try{ctx??=new AudioContext();ctx.resume();let src=ctx.createMediaElementSource(audio);entry.gain=ctx.createGain();src.connect(entry.gain).connect(ctx.destination);entry.src=src}catch{}setVolume(entry);playing.set(key,entry);audio.onended=()=>{playing.delete(key);button.classList.remove('sel')};audio.onerror=()=>{playing.delete(key);button.classList.remove('sel');status.textContent='Could not decode '+q.id};audio.play().then(()=>{button.classList.add('sel');status.textContent=caps(q.id)+' · '+q.variant+(q.loop?' · Looping':'')}).catch(()=>{playing.delete(key);status.textContent='Audio blocked; click again'});}
function draw(){tabs.replaceChildren();for(const k of ['all','movement','combat','magic','world','ui','ambience']){let b=document.createElement('button');b.textContent=caps(k)+' ('+items.filter(q=>k==='all'||q.category===k).length+')';if(k===cat)b.classList.add('sel');b.onclick=()=>{stopAll();cat=k;draw()};tabs.append(b)}list.replaceChildren();let map=new Map(),term=search.value.toLowerCase();for(const q of items){if(cat!=='all'&&q.category!==cat)continue;if(!(q.id+' '+q.description+' '+q.event).toLowerCase().includes(term))continue;let key=q.category+'/'+q.id;if(!map.has(key))map.set(key,[]);map.get(key).push(q)}for(const [key,qs] of map){let q=qs[0],row=document.createElement('div');row.className='row';let left=document.createElement('div'),name=document.createElement('strong'),desc=document.createElement('small'),detail=document.createElement('small');name.textContent=caps(q.id)+(q.loop?'  •  LOOP':'');desc.textContent=q.description+' · '+q.event;detail.textContent=qs.map(x=>x.duration_ms+' ms').join(' / ')+' · peak '+q.peak_dbfs+' dBFS';left.append(name,desc,detail);let v=document.createElement('div');v.className='variants';for(const e of qs){let b=document.createElement('button');b.textContent=e.loop?'Play loop':'▶ '+e.variant;b.setAttribute('aria-label','Play '+caps(e.id)+' variant '+e.variant);b.onclick=()=>play(e,b);v.append(b)}row.append(left,v);list.append(row)}status.textContent=map.size+' cue types'}
search.oninput=()=>{stopAll();draw()};volume.oninput=match.onchange=()=>{for(const e of playing.values())setVolume(e)};document.getElementById('stop').onclick=stopAll;draw();</script></main></body></html>'''
html=html.replace('__REEL__',reel).replace('__DATA__',json.dumps(data,separators=(',',':')))
(dest/'NoOrigin-sound-lab.html').write_text(html)
print('Encoded and decoded',len(data),'previews')
