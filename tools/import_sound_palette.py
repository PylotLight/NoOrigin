#!/usr/bin/env python3
"""Import the game subset from the original No Origin Blood Sound palette.
Fetch the pinned source branch first. Writes only the audio/runtime directory.
"""
import hashlib, json, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[1]
PIN='5db341d404a2e2ce19e023b8d53090913e91c66f'
SOURCE='assets/audio/noorigin-sfx-v1/'
TARGET=ROOT/'game/no_origin/assets/audio/runtime'
# Gameplay and world events (not the whole 251-clip audition pack).
CUES={
 'footstep_stone_tile','footstep_grass','footstep_gravel','footstep_puddle','run_stone_tile','run_grass','run_puddle','run_gravel','dodge',
 'staff_swing_light','blade_swing_light','blade_swing_heavy','bow_release','strike_flesh_light','strike_flesh_heavy','strike_wood','strike_armor','strike_stone','arrow_impact','shield_block','player_hurt','enemy_death',
 'cinder_charge','cinder_release','cinder_impact','frost_charge','frost_release','frost_impact','shadow_charge','shadow_release','shadow_impact','spore_charge','spore_release','spore_impact','spell_fizzle','spell_learn','cinder_ward',
 'gather_herb','pickup_item','craft_complete','gate_stone','torch_light','village_breeze','crypt_draft'
}
def blob(path):
 return subprocess.check_output(['git','show',f'{PIN}:{SOURCE}{path}'],cwd=ROOT)
def sha(data): return hashlib.sha256(data).hexdigest()
TARGET.mkdir(parents=True,exist_ok=True)
manifest=json.loads(blob('manifest.json'))
records=[]
for c in manifest['cues']:
 if c['id'] not in CUES or c['variant']> (1 if c['loop'] else 2): continue
 source=blob(c['path']); assert sha(source)==c['sha256'],c['path']
 name=f"{c['id']}_{c['variant']:02}.ogg"
 # Runtime audio is compressed; PCM sources stay on the pinned sound branch.
 data=subprocess.check_output(['ffmpeg','-hide_banner','-loglevel','error','-f','wav','-i','pipe:0','-map_metadata','-1','-c:a','libvorbis','-q:a','5','-f','ogg','pipe:1'],input=source)
 (TARGET/name).write_bytes(data)
 records.append(dict(file=name, cue=c['id'],variant=c['variant'],loop=c['loop'],source=c['path'],source_sha256=c['sha256'],sha256=sha(data),duration_ms=c['duration_ms']))
assert {r['cue'] for r in records}==CUES
(TARGET/'manifest.json').write_text(json.dumps(dict(source_commit=PIN,codec='Vorbis quality 5',records=records),indent=2)+'\n')
print(f'{len(records)} runtime sounds, {sum((TARGET/r["file"]).stat().st_size for r in records):,} bytes')
# Generate scene declarations instead of doing runtime file-system I/O: Bones
# level loader and web asset scanner already know how to decode recordings.
print('entity sound_palette tags=ghost')
for r in records:
 print(f'  sound name=nr_{r["cue"]}_{r["variant"]:02} file=audio/runtime/{r["file"]} loop=no')
