"""Compose original game cues from only the rendered Blood Sound layers.
SciPy postprocessing: trims, audio mixing, pitch/resampling, filters, fades.
No sampled third-party audio or learned generator. Deterministic per seed.
"""
import argparse, json, hashlib, math, re, subprocess, wave
from pathlib import Path
from fractions import Fraction
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,resample_poly
SR=48000
P=Path(__file__).resolve().parent
ap=argparse.ArgumentParser();ap.add_argument('--raw',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);args=ap.parse_args()
out=args.out;out.mkdir(parents=True,exist_ok=True)
raw=args.raw
def db(x): return 10**(x/20)
def filt(s,low=0,high=0):
    if low and high: sos=butter(2,[low,high],btype='bandpass',fs=SR,output='sos')
    elif low: sos=butter(2,low,btype='highpass',fs=SR,output='sos')
    elif high: sos=butter(2,high,btype='lowpass',fs=SR,output='sos')
    else:return s
    return sosfilt(sos,s,axis=0)
def read(name,k,mono=True,trim=True):
    p=raw/f'{name}_{k:02}.wav';rate,a=wavfile.read(p)
    assert rate==SR and a.ndim==2 and a.shape[1]==2 and np.all(np.isfinite(a)),p
    s=a.astype(np.float64)/(2**(a.dtype.itemsize*8-1)) if a.dtype.kind in 'iu' else a.astype(float)
    if mono:s=s.mean(1)
    if trim:
        m=np.max(np.abs(s),axis=1) if s.ndim==2 else abs(s)
        assert m.max()>1e-6,p
        idx=np.flatnonzero(m>max(1e-5,m.max()*db(-43)))
        # Preserve attack with a few ms of room before it.
        if len(idx): s=s[max(0,idx[0]-192):min(len(s),idx[-1]+720)]
    return s
# Each layer = preset, trigger delay (s), relative gain dB, pitch factor, highpass, lowpass.
def L(id,t=0,g=0,p=1,lo=35,hi=13000):return (id,t,g,p,lo,hi)
# (category, event, description, output peak dBFS, playback bus/event, ordered mixed layers)
E=[]
def add(cat,id,desc,peak,event,*layers,count=3,cap=None):
    E.append(dict(category=cat,id=id,description=desc,peak_dbfs=peak,event=event,layers=layers,variants=count,cap=cap))
# Surface footsteps and character movement.
for material,label,extra in [('stone_tile','Stone',L('stone_drop',.008,-19,1.55,110,3200)),('grass','Grass',L('fabric_rustle',.015,-14,1.2,450,8500)),('gravel','Gravel',L('stone_drop',.018,-18,1.65,150,6500)),('wood_floor','Wood',L('wood_light',.006,-18,1.45,70,6000)),('mud','Mud',L('wet_splat',.018,-16,1.25,110,4600)),('puddle','Shallow water',L('splash_small',.006,-13,1.2,140,9000)),('metal_grate','Metal grate',L('metal_tap',.01,-20,1.25,350,9500)),('snow','Snow',L('fabric_rustle',.008,-19,.95,300,5500))]:
    add('movement',f'footstep_{material}',f'{label} boot contact',-15,'StepContact',L(material,0,0,1,55,10000),extra,cap=.55)
    if material in ['stone_tile','grass','gravel','wood_floor','puddle']:
        add('movement',f'run_{material}',f'{label} heavier running footfall',-12,'StepContact:Run',L(material,0,0,.92,45,10000),L('punch_quick',.004,-14,1.05,60,2200),L('cape_whip',.032,-23,1.35,300,7500),cap=.40)
add('movement','dodge','Quick cloak sweep and grounded skid',-8.5,'DodgeStarted',L('swish',0,0,1.15,110,11000),L('cape_whip',.018,-8,1.05,100,9000),L('gravel',.105,-13,1.18,120,7000))
add('movement','land_light','Soft landing boot and gear',-11,'Landed',L('stone_tile',0,0,.85,45,8000),L('leather_creak',.032,-18,.9,150,7000))
add('movement','land_heavy','Heavy creature or fall landing',-6.5,'Landed:Heavy',L('heavy_thud',0,0,.87,38,6500),L('stone_drop',.029,-11,.85,80,6500),L('armor_clank',.045,-16,.8,400,9000))
add('movement','cloth_turn','Quiet cloth and leather motion',-19,'MoveCloth',L('fabric_rustle',0,0,1.06,300,8500),L('leather_creak',.025,-12,1.15,120,6500))
add('movement','gear_shift','Small armor/leather shift',-18,'GearShift',L('armor_clank',0,0,1.1,240,7500),L('leather_creak',.035,-8,.95,120,5500),cap=.6)
# Combat: swings and contacts separately, so a miss never sounds like impact.
add('combat','staff_swing_light','Tight wooden staff swish',-9,'AttackStarted:Staff',L('swish',0,0,1.18,120,10000),L('silk_cloth',.015,-13,1.3,250,8000))
add('combat','staff_swing_heavy','Broad low staff arc with air displacement',-7,'AttackStarted:Heavy',L('whoosh',0,0,.87,65,9000),L('cape_whip',.055,-9,.93,100,7500))
add('combat','blade_swing_light','Fast bright blade slice without collision',-8,'AttackStarted:Blade',L('whip_snap',0,0,1.15,140,12000),L('swish',.014,-8,1.16,200,10000))
add('combat','blade_swing_heavy','Long heavy blade movement',-7,'AttackStarted:HeavyBlade',L('whoosh',0,0,.88,85,10500),L('whip_snap',.10,-7,.85,160,11000))
add('combat','strike_flesh_light','Short dry body impact',-6.5,'HitConfirmed:Flesh',L('punch_quick',0,0,1,45,6800),L('wet_splat',.008,-12,1.35,180,7000))
add('combat','strike_flesh_heavy','Dense heavy contact, controlled low thump',-4.5,'HitConfirmed:Heavy',L('punch_heavy',0,0,.90,38,7800),L('heavy_thud',.007,-10,1.2,38,1800),L('wet_splat',.015,-15,1.12,180,8000))
add('combat','strike_bone','Dry cracking skeletal impact',-5.5,'HitConfirmed:Bone',L('wood_light',0,0,1.22,85,7800),L('ice_crack',.009,-12,1.45,420,9500),L('punch_quick',.004,-10,1.02,45,2200))
add('combat','strike_armor','Steel and dull plate-body thud',-5.5,'HitConfirmed:Armor',L('sword_clash',0,0,1.04,180,13500),L('punch_heavy',.005,-10,1.2,60,1800),L('armor_clank',.023,-15,1.1,350,9500))
add('combat','strike_stone','Stone chips from wall or guardian',-6,'HitConfirmed:Stone',L('stone_drop',0,0,1.08,60,9000),L('concrete_slam',.012,-10,1.2,50,3300),L('shard_scatter',.03,-16,1.1,600,10000))
add('combat','strike_wood','Crack and resonant wood',-7,'HitConfirmed:Wood',L('wood_heavy',0,0,1.05,65,7000),L('wood_light',.013,-12,1.33,120,9000))
add('combat','parry','Crisp steel clash with bright ring',-5.5,'HitBlocked:Parry',L('sword_clash',0,0,1.18,200,14000),L('metal_anvil',.014,-12,1.45,320,13000),L('glass_tap',.025,-17,1.37,800,10000))
add('combat','shield_block','Duller shield contact with scrape',-7,'HitBlocked:Shield',L('metal_sheet',0,0,.9,75,8500),L('heavy_thud',.008,-8,1.1,45,2500),L('metal_scrape',.045,-17,1.4,250,8500),cap=.60)
add('combat','guard_break','Strong shield collapse and metallic clatter',-4.5,'GuardBroken',L('sword_clash',0,0,.86,160,11500),L('heavy_thud',.012,-8,.86,45,2200),L('shard_scatter',.09,-12,.93,250,9000))
add('combat','bow_release','Bowstring release and short airy zip',-9,'ProjectileReleased:Bow',L('bow_release',0,0,1,80,11000),L('swish',.014,-16,1.8,250,9000),cap=.42)
add('combat','arrow_impact','Arrow bite into wood or bone',-9,'ProjectileHit:Arrow',L('arrow_impact',0,0,1.1,70,9000),L('wood_tap',.006,-10,1.2,140,9000))
add('combat','weapon_draw','Blade drawn from sheath',-12,'WeaponDraw',L('sword_draw',0,0,1,120,12500),L('leather_creak',.02,-17,.95,150,6000))
add('combat','weapon_sheathe','Blade sliding back into leather',-13,'WeaponSheathe',L('sword_sheathe',0,0,1,120,11000),L('leather_creak',.02,-14,.95,150,6000))
add('combat','enemy_windup','Low airy omen, avoid musical beeps',-12,'EnemyAnticipate',L('reverse_whoosh',0,0,.87,60,7500),L('armor_clank',.14,-18,.8,200,5500),cap=.65)
add('combat','enemy_pounce','Creature leap whoosh',-9,'EnemyPounce',L('whoosh',0,0,1.1,100,9000),L('cape_whip',.03,-10,1.2,150,9500))
add('combat','enemy_death','Heavy collapse and loose debris',-6,'EnemyDeath',L('body_fall',0,0,.94,40,6500),L('stone_drop',.035,-10,.9,65,7000),L('armor_clank',.09,-12,.87,200,9500))
add('combat','player_hurt','Short close body hit and cloth',-8,'PlayerHurt',L('punch_quick',0,0,1,65,6500),L('jacket_move',.01,-10,1.1,300,8500),cap=.5)
add('combat','creature_warning','Unnatural low rasp, constructed creature effect',-9,'CreatureAlert',L('crow_caw',0,0,.56,105,3400),L('inhale',.06,-5,.68,75,3000),L('distant_rumble',.15,-15,1.25,38,700),cap=1.15)
# Magic. All atonal foley blends, not musical cues. Each elemental material gets separate release and contact.
add('magic','cinder_charge','Air drawing inward with tiny ember crackle',-11,'CastStarted:Cinder',L('reverse_whoosh',0,0,1.3,100,7000),L('electric_spark',.09,-11,1.15,400,12500),L('steam_hiss',.05,-15,1.15,350,8000),cap=.46)
add('magic','cinder_release','Dry fiery rush with percussive ignition',-6.5,'SpellReleased:Cinder',L('swish',0,-2,1.1,110,8500),L('fireball',.035,0,1.3,90,10500),L('electric_spark',.04,-14,1.4,400,10500),cap=.70)
add('magic','cinder_impact','Fire pops into dense hot impact',-5,'HitConfirmed:Cinder',L('fireball',0,0,1.08,40,9000),L('punch_heavy',.003,-8,.97,55,1800),L('electric_spark',.032,-12,1.16,550,11000),cap=.78)
add('magic','cinder_ward','Short blazing boundary unfurls',-8,'WardSpawned:Cinder',L('fireball',0,0,.8,50,9500),L('whoosh',.018,-7,.8,100,8200),L('steam_hiss',.12,-14,.9,200,7000),cap=1.0)
add('magic','frost_charge','Frost breath grows into crisp crystalline air',-11,'CastStarted:Rime',L('reverse_whoosh',0,0,1.12,220,8200),L('glass_sweep',.025,-7,1.45,550,11000),L('ice_crack',.15,-18,1.6,600,11500),cap=.55)
add('magic','frost_release','Cold slicing gust with crystalline tick',-7.5,'SpellReleased:Rime',L('glass_sweep',0,-2,1.65,400,12500),L('swish',.020,-4,1.15,120,10500),L('ice_crack',.05,-8,1.38,440,12000),cap=.60)
add('magic','frost_impact','Shattering ice and hollow body contact',-6,'HitConfirmed:Rime',L('ice_crack',0,0,1.1,120,11000),L('shard_scatter',.065,-9,1.35,500,13000),L('punch_quick',.004,-12,1.22,60,1800))
add('magic','frost_ward','Ice spreading across stone',-7.5,'WardSpawned:Rime',L('ice_crack',0,0,.82,110,11500),L('glass_sweep',.08,-7,1.05,200,10000),L('steam_hiss',.035,-14,1.05,600,7500),cap=1.05)
add('magic','spore_charge','Rustling biological magic swelling',-12,'CastStarted:Spore',L('fabric_rustle',0,-2,.72,180,7500),L('bubbles',.06,-8,.88,200,6000),L('reverse_whoosh',.048,-5,1.12,150,7000),cap=.58)
add('magic','spore_release','Soft organic burst with dusty flutter',-8,'SpellReleased:Spore',L('small_pop',0,0,1.27,90,8500),L('cape_whip',.02,-9,1.28,200,8000),L('bubbles',.04,-13,1.08,90,7600))
add('magic','spore_impact','Wet organic puff, subtle and readable',-9,'HitConfirmed:Spore',L('wet_splat',0,0,1.14,100,6200),L('small_pop',.024,-11,1.6,180,10500),L('fabric_rustle',.015,-9,.95,150,6500))
add('magic','spore_aura','Gentle breathing cloud expands',-12,'AuraSpawned:Spore',L('silk_cloth',0,0,.75,100,6500),L('bubbles',.11,-9,.76,120,5000),L('steam_hiss',.14,-15,.75,300,6500),cap=1.0)
add('magic','shadow_charge','Subtle low vacuum and reverse breath',-10,'CastStarted:Shadow',L('deep_sub_pass',0,0,1.25,38,2800),L('reverse_whoosh',.02,-7,.85,90,5400),cap=.83)
add('magic','shadow_release','Hollow force rush with snap',-7,'SpellReleased:Shadow',L('deep_sub_pass',0,0,1.44,38,3900),L('whip_snap',.055,-9,.75,120,7500),L('sub_drop',.025,-11,1.1,50,3500),cap=.8)
add('magic','shadow_impact','Sucked-in hollow impact',-5.5,'HitConfirmed:Shadow',L('tight_blast',0,0,.95,40,5800),L('deep_sub_pass',.08,-9,.9,38,3300),L('metal_scrape',.04,-20,.7,200,5000),cap=1.0)
add('magic','spell_fizzle','Dry sputter then air, no successful cast',-13,'CastRejected',L('electric_spark',0,0,1.14,420,9000),L('small_pop',.02,-9,1.5,300,9000),L('steam_hiss',.04,-15,1.35,280,6800),cap=.40)
add('magic','spell_learn','Parchment and little glass seal',-11,'KnowledgeDiscovered',L('page_turn',0,-12,1.0,250,6500),L('glass_tap',.10,0,1.18,450,12000),L('micro_riser',.05,-10,1.18,180,6800),cap=.8)
add('magic','ward_break','Crystals and pressure collapsing',-6,'WardBroken',L('glass_tap',0,-4,.9,300,9000),L('shard_scatter',.022,0,.8,250,12000),L('small_pop',.008,-8,.86,90,7000))
add('magic','heal','Airy water droplets and soft shimmer',-12,'Healed',L('water_pour',0,-9,1.4,220,7000),L('glass_sweep',.025,-6,1.3,250,8500),L('single_drip',.13,0,1.35,350,10000),cap=.85)
# World interactions, crafting and UI
add('world','gather_herb','Dry leaf pull and tiny stem snap',-13,'Pickup:Herb',L('fabric_rustle',0,0,1.3,250,9500),L('wood_tap',.025,-13,1.9,200,9000),cap=.38)
add('world','gather_ore','Stone chisel tap and chip fall',-10,'Pickup:Ore',L('metal_tap',0,-2,1.04,180,12000),L('stone_drop',.032,-3,1.24,80,8000),L('shard_scatter',.055,-14,1.2,450,11000),cap=.6)
add('world','pickup_item','Quick cloth rustle and small glass tick',-15,'Pickup',L('fabric_rustle',0,-10,1.45,300,8000),L('glass_tap',.015,0,1.6,400,10000),cap=.35)
add('world','loot_chest','Wood lid and latch',-11,'ChestOpened',L('lock_latch',0,-1,.94,160,9500),L('wood_light',.055,-7,.8,90,6500),L('door_creak',.10,-9,1.22,130,7000),cap=.9)
add('world','door_open_wood','Hinge creak with short wooden movement',-12,'DoorOpened:Wood',L('door_creak',0,0,.95,85,8000),L('lock_latch',.012,-9,1.1,120,9000),L('wood_light',.15,-15,.8,60,6500))
add('world','door_close','Heavy wooden close',-10,'DoorClosed',L('door_slam',0,0,1,48,8000),L('lock_latch',.08,-12,.98,150,8000))
add('world','gate_stone','Stone gate sliding with low groan',-8,'DoorOpened:Stone',L('metal_scrape',0,-4,.6,120,3800),L('distant_rumble',0,-3,1.15,38,850),L('stone_drop',.42,-8,.76,65,6500),cap=1.3)
add('world','craft_hammer','Weighty single forge blow',-8,'CraftStrike',L('metal_anvil',0,0,.94,120,11500),L('heavy_thud',.003,-12,1.3,65,2100))
add('world','craft_complete','Tactile small seal/metal tool feedback',-11,'CraftCommitted',L('wood_tap',0,-7,1.2,90,7500),L('metal_tap',.04,0,1.25,500,11000),L('glass_tap',.10,-7,1.15,450,11000),cap=.65)
add('world','potion_drink','Liquid sip, bottle and cloth',-14,'PotionUsed',L('gulp',0,0,1,100,7000),L('glass_tap',.02,-14,1.4,450,10000),cap=.65)
add('world','torch_light','Small ignition snap',-12,'LanternLit',L('small_pop',0,0,1.3,120,9500),L('steam_hiss',.018,-11,1.2,250,8500),L('electric_spark',.05,-10,1.06,500,10000),cap=.55)
add('world','break_crate','Wood snapping and debris',-8,'PropBroken',L('crate_crash',0,0,1,60,9000),L('wood_light',.075,-10,1.2,100,9000),L('stone_drop',.12,-15,1.15,150,6500))
add('world','water_drip','Single dungeon drip',-18,'AmbientOneShot:Drip',L('single_drip',0,0,1,250,8500))
add('world','owl_call','Distant synthesized owl',-18,'AmbientOneShot:Owl',L('owl_hoot',0,0,1,250,4800),count=2)
add('world','crow_call','Distant synthesized crow',-17,'AmbientOneShot:Crow',L('crow_caw',0,0,1,220,5800),count=2)
add('ui','select','Quiet tactile hover/select tick',-18,'MenuSelect',L('ui_click',0,0,1.1,110,8500),cap=.22)
add('ui','confirm','Solid wooden confirmation',-15,'MenuConfirm',L('wood_tap',0,0,1.4,130,8500),L('ui_click',.006,-8,.9,200,8500),cap=.28)
add('ui','cancel','Soft closing latch',-17,'MenuCancel',L('pop_in',0,0,.8,95,6500),L('wood_tap',.012,-12,1.25,220,7500),cap=.25)
add('ui','invalid','Short dark muted impact',-16,'MenuInvalid',L('wood_light',0,0,1.3,85,4800),L('small_pop',.012,-9,1.25,180,7000),cap=.25)
add('ui','journal_open','Parchment turns',-16,'JournalOpened',L('page_turn',0,0,1,180,8500),L('fabric_rustle',.03,-13,1.2,250,7500),cap=.55)
add('ui','inventory_move','Tactile item moved',-17,'InventoryMoved',L('wood_tap',0,0,1.7,120,7000),L('fabric_rustle',.015,-13,1.4,300,8500),cap=.25)
add('ui','equip_spell','Coherent arcane slot click',-15,'SpellEquipped',L('glass_tap',0,0,1.42,400,11000),L('pop_in',.011,-8,1.2,150,7500),cap=.4)
add('ui','quest_complete','Soft seal stamp and airy closure',-12,'QuestCompleted',L('wood_tap',0,-4,.95,100,6500),L('glass_sweep',.02,-7,1.2,300,9000),L('glass_tap',.09,-3,.95,450,11000),cap=.9)
manifest=[]
def output(path,m,loop=False):
    path.parent.mkdir(parents=True,exist_ok=True)
    assert len(m)>100 and np.isfinite(m).all()
    assert np.max(np.abs(m))<.999
    b=np.round(np.clip(m,-1,1)*32767).astype(np.int16)
    wavfile.write(path,SR,b)
    peak=20*np.log10(max(1e-12,np.max(np.abs(m))));rms=20*np.log10(max(1e-12,np.sqrt(np.mean(m*m))))
    return dict(path=str(path.relative_to(out)),duration_ms=round(len(m)*1000/SR),channels=1 if m.ndim==1 else 2,rate=SR,peak_dbfs=round(float(peak),2),rms_dbfs=round(float(rms),2),sha256=hashlib.sha256(path.read_bytes()).hexdigest(),loop=loop)
for e in E:
    for k in range(1,e['variants']+1):
        signals=[]
        for id,t,g,p,lo,hi in e['layers']:
            s=read(id,k)
            # Tiny variant shifts keep repeated sounds organic. Different engine seeds also used.
            f=Fraction(p*[.97,1,1.03][k-1]).limit_denominator(160)
            if f!=1:s=resample_poly(s,f.denominator,f.numerator)
            s=filt(s,lo,hi)
            pk=max(abs(s));assert pk>1e-7,(id,k)
            s=s/pk*db(g)
            # 1 ms attack safeguard; natural initial transient preserved.
            n=min(len(s)//4,48);s[:n]*=np.linspace(0,1,n)
            n=min(len(s)//4,384);s[-n:]*=np.linspace(1,0,n)
            offset=round(SR*t);signals.append((offset,s))
        total=max(off+len(s) for off,s in signals)+480
        if e['cap']:total=min(total,round(e['cap']*SR))
        mix=np.zeros(total)
        for off,s in signals:
            if off<len(mix):mix[off:off+min(len(s),len(mix)-off)]+=s[:len(mix)-off]
        mix=filt(mix,30,15000)
        # Soft compression only for stacked attacks; preserve physical transient and avoid clip.
        mx=max(abs(mix)); mix=np.tanh(mix/mx*1.08)/np.tanh(1.08)
        mix*=db(e['peak_dbfs'] + [-.65,0,.5][k-1])/max(abs(mix))
        # Trim cap only if requested; remove potential cut click with 12 ms tail.
        n=min(len(mix)//4,576);mix[-n:]*=np.linspace(1,0,n)
        path=out/e['category']/f"{e['id']}_{k:02}.wav"
        result=output(path,mix)
        manifest.append(dict(**result,category=e['category'],id=e['id'],variant=k,description=e['description'],event=e['event'],source_layers=[dict(preset=l[0],delay_s=l[1],gain_db=l[2],pitch=l[3],highpass=l[4],lowpass=l[5],raw_variant=k) for l in e['layers']]))
# Stereo loop beds from Blood Sound, no music. Use cyclic seam correction with a 100ms overlap.
def loop(name,desc,event,preset,peak=-23):
    x=read(preset,1,mono=False,trim=False)
    # Cyclic overlap: blend last 100ms into first; shorten by overlap to avoid duplicated seam.
    n=4800;a=np.linspace(0,1,n)[:,None];x[:n]=x[-n:]*(1-a)+x[:n]*a;x=x[:-n]
    # DC remove and gain without filtering the seam.
    x-=x.mean(0)
    # Bring sparse procedural fire and quiet wind into a useful game bed level.
    # Soft saturation, not clipping; preserve cyclic seam and keep headroom.
    target=db(-34 if preset in ("fire_hearth","fire_torch") else -32)
    ceiling=db(-14 if preset in ("fire_hearth","fire_torch") else -17)
    gain=target/max(np.sqrt(np.mean(x*x)),1e-8)
    for _ in range(5):
        y=ceiling*np.tanh(x*gain/ceiling)
        rms=np.sqrt(np.mean(y*y))
        if rms>=target*.98:break
        gain*=min(2.0,target/max(rms,1e-9))
    x=y
    # Endpoint micro-correction (4 ms raised cosine) suppresses a loop-edge discontinuity.
    z=192; ramp=(.5-.5*np.cos(np.linspace(0,np.pi,z)))[:,None]
    x[-z:]+=ramp*(x[0]-x[-1])
    res=output(out/'ambience'/f'{name}_01.wav',x,True)
    res['loop_start_frame']=0;res['loop_end_frame']=len(x);res['seam_delta']=round(float(np.max(abs(x[0]-x[-1]))),6)
    manifest.append(dict(**res,category='ambience',id=name,variant=1,description=desc,event=event,source_layers=[dict(preset=preset,raw_variant=1)]))
for row in [
('village_breeze','Quiet village wind','Ambience:Village','wind_breeze',-24),
('crypt_draft','Cold dungeon air','Ambience:Crypt','indoor_draft',-25),
('hearth','Warm fireplace crackle','Emitter:Hearth','fire_hearth',-20),
('torch','Torch crackle','Emitter:Torch','fire_torch',-23),
('stream','Flowing stream','Emitter:Stream','stream',-23),
('night_insects','Night insects','Ambience:Night','night_crickets',-25),
('rain','Soft rain on foliage','Ambience:Rain','rain_foliage',-23),
]:loop(*row)
(out/'manifest.json').write_text(json.dumps({'title':'No Origin | Blood Sound SFX v1','rate':SR,'format':'PCM signed 16-bit WAV','source':'Blood Sound v0.2.0 930dbf1542c5fe4393a8729065f6dc88f4e59bcc + deterministic mixing','cues':manifest},indent=2))
print('Cues',len(manifest),'events',len(set(e['id'] for e in manifest)),'duration',round(sum(e['duration_ms'] for e in manifest)/1000,1),'seconds')
