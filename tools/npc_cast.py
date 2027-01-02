"""Original No Origin NPC asset author. Blender 4.3+; no donor art or fonts.

Usage: blender -b --factory-startup -t 3 --python-exit-code 1 --python tools/npc_cast.py
Each role is specifically sculpted via low-poly closed lofts, then individually
weighted to the Ash-compatible humanoid naming convention. Garment/prop mesh
nodes remain separate, but each uses the same 21-joint skin. All original
procedural painted fabric textures are packed into the GLB. Build in metres.
"""
from pathlib import Path
from math import sin,cos,pi,tau,atan2,sqrt
from mathutils import Vector as V, Quaternion
from array import array
from collections import defaultdict
import bpy, bmesh, random, argparse, sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'game/no_origin/assets/characters'
BLENDS=ROOT/'game/build/npc_cast'
OUT.mkdir(parents=True,exist_ok=True)
BLENDS.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'

CAST={
    'maren': dict(height=1.67, label='Maren Holt', palette={'coat':'465f60','fold':'31474b','apron':'b48250','trim':'e0b984','cloth':'725444','belt':'644536','boots':'503c38','metal':'c6a363','skin':'c98d6e','shadow':'8e5d49','hair':'a9a5a0','brow':'5d5655','eye':'f9dfc8','iris':'626b60','lip':'79483a','ink':'403439','glow':'ffc686'}, chest=.225,hip=.197,head=.132,depth=.139),
    'pell': dict(height=1.51,label='Pell',palette={'coat':'6b8754','fold':'3c593c','apron':'a69967','trim':'d9cc89','cloth':'544f69','belt':'73553b','boots':'5e463b','metal':'cfb875','skin':'e8b180','shadow':'b5754d','hair':'a45d37','brow':'724327','eye':'f8ecdb','iris':'6c9d86','lip':'9c6148','ink':'44382e','glow':'dfdb9a'},chest=.17,hip=.145,head=.139,depth=.119),
    'cantor': dict(height=1.96,label='The Drowned Cantor',palette={'coat':'385865','fold':'223742','apron':'527a84','trim':'a3bcb8','cloth':'526069','belt':'6a7d78','boots':'30414d','metal':'98c4c0','skin':'b6c2b2','shadow':'637f80','hair':'596d72','brow':'455e65','eye':'b9e5d9','iris':'295c69','lip':'537370','ink':'1c313d','glow':'8cf7df'},chest=.205,hip=.167,head=.12,depth=.125),
}
# For compatible role mapping, exactly the same humanoid skeleton names and
# hierarchy as Ash (without Ash's separate scarf accessory chains).
JOINTS=[
    ('Hips','',(0,0,.845),(0,0,.965)),('Spine','Hips',(0,0,.965),(0,0,1.11)),
    ('Chest','Spine',(0,0,1.11),(0,0,1.296)),('Neck','Chest',(0,0,1.296),(0,-.012,1.36)),
    ('Head','Neck',(0,-.012,1.36),(0,-.012,1.64))]
for d,s in [(1,'Left'),(-1,'Right')]:
    JOINTS += [(s+'Shoulder','Chest',(.048*d,0,1.265),(.193*d,0,1.255)),
               (s+'UpperArm',s+'Shoulder',(.193*d,0,1.255),(.467*d,.015,1.25)),
               (s+'LowerArm',s+'UpperArm',(.467*d,.015,1.25),(.717*d,0,1.25)),
               (s+'Hand',s+'LowerArm',(.717*d,0,1.25),(.845*d,0,1.25)),
               (s+'UpperLeg','Hips',(.095*d,0,.838),(.103*d,-.027,.455)),
               (s+'LowerLeg',s+'UpperLeg',(.103*d,-.027,.455),(.106*d,0,.095)),
               (s+'Foot',s+'LowerLeg',(.106*d,0,.095),(.106*d,-.14,.047)),
               (s+'Toes',s+'Foot',(.106*d,-.14,.047),(.106*d,-.218,.047))]

def srgb(hex):
    return tuple((int(hex[i:i+2],16)/255) for i in (0,2,4))

def lin(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4

def mix(a,b,t):
    t=max(0,min(1,t)); return {a:1-t,b:t}

def trunk(x,y,z): return mix('Hips','Spine',(z-.86)/.18) if z<1.04 else mix('Spine','Chest',(z-1.04)/.18)

def skirt(x,y,z):
    # The physical lower legs remain; weight loose textile towards upper legs.
    t=min(.78,max(0,(.9-z)*1.35)); d=max(0,min(1,.5+4*x))
    return {'Hips':1-t,'LeftUpperLeg':d*t,'RightUpperLeg':(1-d)*t}

class Mesh:
    def __init__(self,name,actor):
        self.name=name; self.actor=actor; self.v=[]; self.f=[]; self.w=[]; self.m=[]; self.uv=[]
    def loft(self,rows,mat,weight,caps=True):
        loops=[]
        n=len(rows[0])
        for i,row in enumerate(rows):
            rr=[]
            assert len(row)==n
            for j,p in enumerate(row):
                rr.append(len(self.v)); self.v.append(tuple(p))
                w=weight(*p) if callable(weight) else weight
                self.w.append({w:1.} if isinstance(w,str) else w)
            loops.append(rr)
        for i,(a,b) in enumerate(zip(loops,loops[1:])):
            for j in range(n):
                k=(j+1)%n
                self.f.append((a[j],a[k],b[k],b[j]))
                self.m.append(mat(i,j) if callable(mat) else mat)
                self.uv.append(((j/n,i/(len(rows)-1)),((j+1)/n,i/(len(rows)-1)),((j+1)/n,(i+1)/(len(rows)-1)),(j/n,(i+1)/(len(rows)-1))))
        if caps:
            for i,l in [(0,loops[0][::-1]),(len(rows)-2,loops[-1])]:
                self.f.append(tuple(l));self.m.append(mat(i,0) if callable(mat) else mat)
                self.uv.append(tuple((.5+.47*cos(j*tau/n),.5+.47*sin(j*tau/n)) for j in range(n)))
    def rings(self,profile,mat,weight,x=0,y=0,n=24,shape=None):
        rows=[]
        for z,a,b,*shift in profile:
            row=[]
            for j in range(n):
                t=j*tau/n
                p=(x+a*sin(t), y-b*cos(t)+(shift[0] if shift else 0), z)
                row.append(shape(*p,t) if shape else p)
            rows.append(row)
        self.loft(rows,mat,weight)
    def oval(self,c,rr,mat,weight,n=16,tilt=0):
        a,b,h=rr; rows=[]
        for r in range(8):
            lat=(r/7-.5)*3.08
            row=[]
            for j in range(n):
                t=j*tau/n; x=a*sin(t)*cos(lat);y=-b*cos(t)*cos(lat);z=h*sin(lat)
                row.append((c[0]+x*cos(tilt)-z*sin(tilt),c[1]+y,c[2]+x*sin(tilt)+z*cos(tilt)))
            rows.append(row)
        self.loft(rows,mat,weight)
    def cord(self,path,radius,mat,weight,n=8):
        pts=[V(p) for p in path]; rows=[]
        for j,p in enumerate(pts):
            axis=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
            if j==0: side=axis.orthogonal().normalized()
            side=(side-axis*side.dot(axis)).normalized(); up=axis.cross(side)
            r=radius[j] if isinstance(radius,(tuple,list)) else radius
            rows.append([p+r*(side*cos(k*tau/n)+up*sin(k*tau/n)) for k in range(n)])
        self.loft(rows,mat,weight)
    def patch(self,pts,mat,weight,th=.006):
        self.loft([pts,[(x,y+th,z) for x,y,z in pts]],mat,weight)
    def finish(self):
        actor=self.actor; rig=actor.rig; s=actor.scale
        me=bpy.data.meshes.new(self.name);o=bpy.data.objects.new(self.name,me)
        bpy.context.scene.collection.objects.link(o);o.parent=rig
        me.from_pydata([(x*s,y*s,z*s) for x,y,z in self.v],[],self.f)
        names=list(dict.fromkeys(self.m))
        for n in names: me.materials.append(actor.materials[n])
        uv=me.uv_layers.new(name='paintedUV')
        for p,name,tex in zip(me.polygons,self.m,self.uv):
            p.material_index=names.index(name); p.use_smooth=len(p.vertices)<=4
            for i,t in zip(p.loop_indices,tex): uv.data[i].uv=t
        groups={b.name:o.vertex_groups.new(name=b.name) for b in rig.data.bones}
        for i,w in enumerate(self.w):
            assert 0<len(w)<=4 and abs(sum(w.values())-1)<1e-5, w
            for n,a in w.items():
                if a>0: groups[n].add([i],a,'REPLACE')
        # Per-shell winding fixed; no unclosed islands in the source geometry.
        bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges),self.name
        bm.to_mesh(me);bm.free();assert not me.validate()
        me.update();me.calc_loop_triangles()
        mod=o.modifiers.new('Rig weights','ARMATURE');mod.object=rig
        actor.meshes.append(o)
        return o

class Actor:
    def __init__(self,kind):
        self.kind=kind; self.config=CAST[kind]; self.scale=self.config['height']/1.68; self.meshes=[]
        bpy.ops.wm.read_factory_settings(use_empty=True)
        arm=bpy.data.armatures.new(kind+'_humanoid');self.rig=bpy.data.objects.new(kind+'_rig',arm)
        bpy.context.scene.collection.objects.link(self.rig)
        bpy.context.view_layer.objects.active=self.rig;self.rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
        for name,parent,a,b in JOINTS:
            joint=arm.edit_bones.new(name);joint.head=V(a)*self.scale;joint.tail=V(b)*self.scale
            if parent: joint.parent=arm.edit_bones[parent]
        bpy.ops.object.mode_set(mode='OBJECT')
        self.materials={}
        for k,h in self.config['palette'].items(): self.materials[k]=self.material(k,h)
    def material(self,k,h):
        name={'skin':'Skin','eye':'Eye','hair':'Hair'}.get(k,k.title())
        m=bpy.data.materials.new(self.kind+'.'+name);rgb=srgb(h);m.diffuse_color=tuple(lin(c) for c in rgb)+(1,)
        m.use_nodes=True; m.use_backface_culling=True; p=m.node_tree.nodes.get('Principled BSDF')
        rough=.83 if k in ('coat','fold','apron','cloth','trim','hair') else .68 if k in ('boots','belt') else .48
        m.roughness=rough;m.metallic=.63 if k=='metal' else 0
        p.inputs['Base Color'].default_value=m.diffuse_color;p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=m.metallic
        if k=='glow':
            p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=.65
        # Purposeful broad brush variations and small thread-like fiber accents:
        # original compact UV swatches, not photographs/noise on skin.
        if k in ('coat','fold','apron','cloth','trim','belt','boots'):
            n=64;im=bpy.data.images.new(self.kind+'_'+k+'_Paint',width=n,height=n,alpha=False)
            # Byte-backed image packing preserves the supplied numeric channels.
            # Base-color PNGs must contain sRGB values; the runtime decodes once.
            pixels=array('f')
            for y in range(n):
                for x in range(n):
                    u,v=x/n,y/n
                    shape=.87+.09*sin(pi*v)+.04*sin(tau*(u*1.0+.23*v))+.026*cos(tau*(u*4+v*.64))
                    fiber=.012*cos(tau*(u*19+v*3))+.009*sin(tau*(v*13+u*1.8))
                    if k=='apron' and self.kind=='maren': shape+=.035*cos(tau*(v*4+.12*sin(tau*u)))
                    fac=shape+fiber
                    pixels.extend(tuple(min(1,max(0,c*fac)) for c in rgb)+(1,))
            im.pixels.foreach_set(pixels);im.pack();tex=m.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
            m.node_tree.links.new(tex.outputs['Color'],p.inputs['Base Color'])
        return m
    def part(self,n):return Mesh(self.kind.title()+'.'+n,self)

def make_base(a):
    c=a.config; kind=a.kind; wide=c['chest'];depth=c['depth'];hip=c['hip']
    m=a.part('FittedTunic')
    m.rings([(.80,hip,.114),(.92,hip*.89,.12),(1.00,hip*.87,.104),(1.115,wide*.82,depth),(1.21,wide,depth*.94),(1.27,wide*.91,depth*.73),(1.305,.095,.074)],lambda i,j:'fold' if i<2 or j in (9,10,15,16) else 'coat',trunk)
    m.rings([(1.255,.08,.071),(1.385,.057,.057)],'skin','Neck',n=16)
    m.finish()
    for d,s in [(1,'Left'),(-1,'Right')]:
        leg=a.part(s+'LegAndBoot')
        x=.106*d
        def lw(x,y,z):return mix(s+'Foot',s+'LowerLeg',(z-.08)/.15) if z<.24 else mix(s+'LowerLeg',s+'UpperLeg',(z-.39)/.16)
        leg.rings([(.21,.065,.067),(.43,.078,.078,-.02),(.50,.078,.083),(.69,.085,.088),(.855,.089,.086)],'fold',lw,x,n=16)
        # Pell has low ankle boots; Maren/Cantor use taller service boots.
        top=.25 if kind=='pell' else .34
        leg.rings([(.005,.074,.132,-.059),(.021,.083,.145,-.055),(.055,.083,.141,-.052),(.09,.074,.119,-.04),(.145,.063,.075),(top-.035,.075,.076),(top,.078,.079)],lambda i,j:'ink' if i==0 else 'belt' if i==5 else 'boots',lw,x,n=16)
        for zz in [.105,.15]:
            leg.cord([(x-.032,-.078,zz),(x+.026,-.077,zz+.018)],.004,'trim',lw,n=6)
        leg.finish()
        arm=a.part(s+'SleeveAndHand')
        def aw(x,y,z):
            u=abs(x)
            return mix(s+'Shoulder',s+'UpperArm',(u-.15)/.12) if u<.3 else mix(s+'UpperArm',s+'LowerArm',(u-.408)/.13) if u<.61 else mix(s+'LowerArm',s+'Hand',(u-.67)/.09)
        def cuff(prof,mat):
            arm.loft([[(d*u,.012*cos((u-.42)*3)+w*cos(i*tau/16),1.25+h*sin(i*tau/16)) for i in range(16)] for u,w,h in prof],mat,aw)
        if kind=='cantor':
            cuff([(.14,.108,.102),(.24,.118,.114),(.4,.103,.105),(.48,.105,.117),(.62,.137,.15),(.70,.151,.157),(.72,.143,.151)],lambda i,j:'trim' if i==5 else 'fold' if j%6==0 else 'coat')
        elif kind=='maren':
            cuff([(.145,.11,.101),(.22,.112,.108),(.40,.086,.09),(.48,.09,.09),(.63,.071,.068),(.69,.058,.055),(.74,.05,.047)],lambda i,j:'apron' if i==4 else 'cloth' if i==5 else 'coat')
        else:
            cuff([(.13,.085,.081),(.22,.10,.092),(.42,.073,.071),(.53,.066,.061),(.66,.053,.054),(.72,.05,.047)],lambda i,j:'trim' if i==4 else 'coat')
        cuff([(.70,.045,.045),(.75,.05,.05),(.81,.044,.052),(.84,.037,.035)],'skin')
        for j in range(3): arm.oval((d*.823,-.028,1.215+j*.027),(.022,.018,.011),'skin',s+'Hand',n=8)
        arm.oval((d*.774,-.04,1.275),(.024,.017,.024),'skin',s+'Hand',n=10)
        arm.finish()

def make_head(a):
    kind=a.kind;r=a.config['head'];h=a.part('Head')
    y0=-.02
    h.rings([(1.335,r*.28,.045,-.025),(1.368,r*.63,.079,-.018),(1.413,r*.91,.107,-.012),(1.477,r,.12,-.008),(1.555,r*.97,.123),(1.613,r*.72,.088),(1.65,r*.37,.045)],'skin','Head',n=28)
    for d in (1,-1):
        h.oval((d*r*.96,-.019,1.445),(.024,.035,.043),'skin','Head',n=12)
        h.oval((d*r*.982,-.044,1.448),(.013,.008,.025),'shadow','Head',n=10)
        if kind=='cantor':
            # Porcelain drowned mask eye-slot, with distinct luminous pupil.
            h.oval((d*.050,-.138,1.475),(.035,.014,.025),'ink','Head',n=12)
            h.oval((d*.05,-.151,1.475),(.018,.006,.009),'glow','Head',n=10)
            continue
        def front(x,z,dy=0):return(d*x,-.149+.32*x*x/r+dy,z)
        eye_z=1.473 if kind=='pell' else 1.458;eye_width=.092 if kind=='pell' else .081
        h.patch([front(.016,eye_z),front(eye_width,eye_z+.018),front(eye_width-.01,eye_z-.021),front(.025,eye_z-.021)],'ink','Head',.004)
        h.patch([front(.023,eye_z-.002,-.004),front(eye_width-.012,eye_z+.009,-.004),front(eye_width-.017,eye_z-.015,-.004),front(.031,eye_z-.015,-.004)],'eye','Head',.002)
        h.oval(front(.051,eye_z-.004,-.009),(.018,.009,.016),'iris','Head',n=12)
        h.oval(front(.051,eye_z-.003,-.017),(.009,.004,.012),'ink','Head',n=9)
        h.oval(front(.047,eye_z+.003,-.021),(.004,.002,.003),'eye','Head',n=8)
        h.cord([front(.018,eye_z+.03,-.008),front(.059,eye_z+.043 if kind=='pell' else eye_z+.032,-.01),front(.09,eye_z+.034,-.007)],[.002,.006,.002],'brow','Head',n=7)
        if kind=='maren':
            h.cord([front(.071,eye_z-.035,-.002),front(.101,eye_z-.052,-.002)],.002,'shadow','Head',n=6)
    h.patch([(-.012,-.145,1.417),(.0,-.175,1.443),(.013,-.144,1.416)],'shadow','Head',.003)
    h.cord([(-.028,-.147,1.389),(.002,-.156,1.386),(.028,-.147,1.39)],[.002,.004,.002],'lip','Head',n=8)
    h.finish()
    if kind=='cantor':return
    hair=a.part('Hair')
    hair.rings([(1.485,r*.98,.130,.021),(1.555,r*1.12,.152,-.002),(1.611,r*.96,.139,-.006),(1.66,r*.66,.088,-.004),(1.679,r*.32,.046,.002),(1.688,r*.082,.014,.004)],'hair','Head',n=28)
    if kind=='maren':
        hair.oval((0,.112,1.55),(.125,.092,.105),'hair','Head',n=16)
        hair.cord([(-.10,.151,1.5),(-.12,.18,1.553),(0,.20,1.59),(.10,.152,1.57)],.016,'brow','Head',n=8)
        # Sweep from one coherent side part, with narrow tapered seams.
        for i in range(5):
            x=-.087+i*.038
            hair.cord([(x+.046,-.05,1.653),(x-.014,-.112,1.612),(x-.038,-.119,1.557),(x-.043,-.108,1.512+.020*abs(x)/.1)],[.018,.028,.019,.002],'hair','Head',n=10)
        for d in (-1,1): hair.cord([(d*.065,-.092,1.616),(d*.125,-.061,1.55),(d*.126,-.044,1.493)],[.034,.024,.004],'hair','Head')
    else:
        for i in range(6):
            x=-.105+i*.040; end=x+.022
            hair.loft([[(x+.033*cos(j*tau/8),-.075+.022*sin(j*tau/8),1.61) for j in range(8)],[(x+.040*cos(j*tau/8),-.125+.022*sin(j*tau/8),1.565) for j in range(8)],[(end+.006*cos(j*tau/8),-.14+.005*sin(j*tau/8),1.49+.026*abs(x)/.12) for j in range(8)]],'hair' if i%3 else 'brow','Head')
    hair.finish()

def make_clothes(a):
    kind=a.kind
    if kind=='maren':
        robe=a.part('WoolSkirt')
        robe.rings([(.23,.32,.235),(.27,.319,.238),(.38,.292,.218),(.52,.27,.203),(.70,.23,.169),(.91,.177,.13)],lambda i,j:'trim' if i==0 else 'fold' if j in (4,5,12,13,19,20,27,28) else 'coat',skirt,n=32,shape=lambda x,y,z,t:(x*(1+.055*cos(t*8)),y*(1+.04*cos(t*8)),z+.012*cos(t*4)))
        robe.finish()
        apr=a.part('HearthApron')
        # Hand-cut tapered canvas with curved hem and deliberate large seams.
        rows=[]
        for z,w,dep in [(1.14,.105,.146),(1.02,.125,.144),(.90,.155,.157),(.75,.185,.197),(.53,.223,.225),(.37,.246,.247)]:
            row=[(w*(j/5-1),-dep+.04*(j/5-1)**2-.006*cos(j*pi*.6),z+.012*abs(j/5-1)) for j in range(11)]
            rows.append(row+[(x,y+.009,z) for x,y,z in row[::-1]])
        apr.loft(rows,lambda i,j:'trim' if i==4 else 'fold' if j>=11 else 'apron',lambda x,y,z:trunk(x,y,z) if z>.88 else skirt(x,y,z))
        # apron pocket and cross-stitches
        apr.patch([(-.11,-.211,.745),(.10,-.211,.745),(.095,-.226,.59),(-.102,-.226,.59)],'cloth',skirt,.01)
        for i in range(5): apr.cord([(-.098+i*.046,-.220,.721),(-.098+i*.046,-.224,.70)],.003,'trim',skirt,n=6)
        for d in (-1,1): apr.cord([(d*.105,-.137,1.13),(d*.133,-.095,1.25),(d*.12,.007,1.28),(d*.10,.104,1.11)],.016,'apron',trunk)
        apr.finish()
        wrap=a.part('WoolShoulderWrap')
        wrap.rings([(1.14,.215,.15),(1.20,.25,.167),(1.28,.207,.14),(1.33,.13,.091)],lambda i,j:'trim' if i==2 else 'fold' if j%7==0 else 'cloth','Chest',n=32,shape=lambda x,y,z,t:(x,y,z+.035*sin(2*t)))
        wrap.oval((-.09,-.144,1.235),(.037,.018,.039),'metal','Chest',n=10)
        wrap.finish()
    elif kind=='pell':
        tun=a.part('ApprenticeOvertunic')
        tun.rings([(.59,.225,.167),(.63,.224,.165),(.75,.193,.146),(.90,.151,.121)],lambda i,j:'trim' if i==0 else 'fold' if j%8==0 else 'coat',skirt,n=32,shape=lambda x,y,z,t:(x,y,z+.06*max(0,cos(t))))
        tun.finish()
        cape=a.part('ShortTravelHood')
        cape.rings([(1.105,.211,.16),(1.18,.211,.167),(1.29,.176,.144),(1.345,.114,.083)],lambda i,j:'trim' if i==0 else 'fold','Chest',n=28,shape=lambda x,y,z,t:(x,y,z+.04*cos(t*2)))
        # Hood actually slumps between shoulders, letting copper hair read.
        cape.rings([(1.07,.095,.087,.13),(1.15,.15,.109,.17),(1.24,.129,.087,.19),(1.275,.045,.036,.17)],'coat','Chest',n=20)
        cape.oval((.05,-.15,1.234),(.035,.012,.031),'metal','Chest',n=12)
        cape.finish()
        bag=a.part('LedgerSatchel')
        bag.rings([(.854,.115,.063,.052),(.91,.128,.067,.070),(1.09,.128,.067,.104),(1.13,.101,.056,.095)],'belt','Spine',x=.10,y=.11,n=16)
        bag.rings([(1.042,.132,.075,.093),(1.11,.135,.082,.093),(1.14,.106,.055,.091)],'apron','Spine',x=.10,y=.11,n=16)
        bag.oval((.08,.289,1.062),(.026,.009,.025),'metal','Spine',n=12)
        bag.cord([(-.15,-.08,1.25),(-.075,-.14,1.16),(.06,-.126,1.02),(.17,-.10,.915)],.019,'belt',trunk)
        bag.finish()
    else:
        robe=a.part('TidalVestment')
        robe.rings([(.105,.299,.24),(.14,.30,.241),(.30,.275,.213),(.59,.23,.185),(.89,.175,.135),(1.06,.171,.134)],lambda i,j:'trim' if i==0 else 'fold' if j%6==0 else 'coat',skirt,n=40,shape=lambda x,y,z,t:(x*(1+.045*cos(8*t)),y*(1+.045*cos(8*t)),z+.04*cos(t*5)+.025*cos(t*3) if z<.18 else z))
        robe.finish()
        # Open shoulder cope drapes towards the thighs, offset back, and avoids
        # putting a literal shell through the character's face.
        cope=a.part('ShoulderCope')
        rows=[]
        for z,w,y in [(1.292,.16,.065),(1.22,.245,.15),(1.06,.286,.19),(.89,.28,.23),(.68,.25,.26)]:
            row=[(w*(j/10-1),y-.09*(j/10-1)**2+.015*cos(j*1.3),z+.035*abs(j/10-1)) for j in range(21)]
            rows.append(row+[(x,y-.015,z) for x,y,z in row[::-1]])
        cope.loft(rows,lambda i,j:'trim' if i==3 or j in (0,19,20,41) else 'fold' if j>20 or j%5==0 else 'apron',trunk)
        cope.finish()
        stole=a.part('CeremonialStole')
        for d in (-1,1):
            rows=[]
            for z,x,y in [(1.32,.077,-.08),(1.22,.126,-.135),(1.10,.10,-.153),(.85,.105,-.152),(.61,.13,-.193),(.45,.17,-.218)]:
                w=.038 if z>.7 else .058;rows.append([(d*x-w,y,z),(d*x,y-.012,z),(d*x+w,y,z),(d*x,y+.012,z)])
            stole.loft(rows,lambda i,j:'trim' if i==4 else 'apron' if j!=2 else 'fold',lambda x,y,z:trunk(x,y,z) if z>.9 else skirt(x,y,z))
            stole.oval((d*.14,-.22,.51),(.02,.01,.027),'glow',skirt,n=10)
        stole.finish()
        hood=a.part('HighDrownedHood')
        # Deep pointed hood around mask, opening built in the XZ plane.
        def frame(w,h,y,z):
            return [(w*sin(t),y-.025*cos(t),z+h*cos(t)+.04*max(0,cos(t))**8) for t in [j*tau/32 for j in range(32)]]
        # Four rings: front outer -> back taper -> inside rear -> front inner.
        # A cyclic loft along depth leaves the front hollow. Close by connecting
        # first and final cross-sections without coincident duplicated vertices.
        rings=[frame(*p) for p in [(.162,.22,-.08,1.5),(.19,.24,.02,1.50),(.155,.20,.12,1.49),(.035,.055,.18,1.47),(.030,.049,.174,1.47),(.145,.19,.111,1.49),(.176,.223,.014,1.50),(.143,.19,-.086,1.5)]]
        hood.loft(rings,lambda i,j:'trim' if i in (0,6) else 'fold' if i>=5 else 'coat','Head',caps=False)
        n=32;last=(len(rings)-1)*n
        for j in range(n):
            k=(j+1)%n;hood.f.append((last+j,last+k,k,j));hood.m.append('trim');hood.uv.append(((j/n,0),((j+1)/n,0),((j+1)/n,1),(j/n,1)))
        hood.finish()
    bel=a.part('BeltAndTools')
    bel.rings([(.87,.171,.142),(.88,.174,.145),(.935,.167,.132),(.947,.165,.13)],lambda i,j:'metal' if i==0 else 'belt',trunk,n=24)
    bel.oval((-.015,-.147,.913),(.045,.014,.035),'metal','Hips',n=12)
    bel.oval((-.015,-.16,.913),(.021,.006,.019),'ink','Hips',n=10)
    if kind=='maren':
        for i in range(3):
            x=.152+i*.016
            bel.cord([(x,-.075,.904),(x+.015,-.099,.855),(x+.018,-.105,.805)],.006,'metal','Hips')
            bel.cord([(x+.016,-.105,.81),(x+.052,-.105,.81)],.005,'metal','Hips')
    elif kind=='pell':
        bel.rings([(.72,.066,.047),(.78,.07,.049),(.84,.06,.039)],'belt','Hips',x=-.173,y=-.045,n=12)
        bel.oval((-.175,-.102,.8),(.018,.01,.022),'metal','Hips',n=10)
    else:
        # Suspended votive bell on the waist, distinct ritual silhouette.
        bel.cord([(-.17,-.02,.92),(-.20,-.03,.83),(-.22,-.05,.73)],.007,'metal','Hips')
        bel.rings([(.62,.064,.058),(.64,.067,.058),(.68,.051,.043),(.74,.031,.026),(.767,.016,.016)],'metal','Hips',x=-.22,y=-.05,n=18)
        bel.oval((-.22,-.05,.606),(.018,.015,.025),'glow','Hips',n=10)
    bel.finish()

def render(a):
    # Named neutral rest GLB exported first; preview is a posed separate view.
    for d,s in [(1,'Left'),(-1,'Right')]:
        p=a.rig.pose.bones[s+'UpperArm'];p.rotation_mode='QUATERNION'
        axis=p.bone.matrix_local.to_3x3().inverted() @ V((0,1,0))
        p.rotation_quaternion=Quaternion(axis,d*(.97 if a.kind!='cantor' else .73))
    scene=bpy.context.scene
    scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
    scene.render.resolution_x=600;scene.render.resolution_y=600;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.film_transparent=False
    scene.world=bpy.data.worlds.new('PreviewSky');scene.world.color=(.1,.1,.1);scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.15,.17,.21,1)
    scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
    a.rig.hide_render=False
    def area(name,loc,color,energy,size):
        data=bpy.data.lights.new(name,'AREA');data.color=color;data.energy=energy;data.shape='DISK';data.size=size
        ob=bpy.data.objects.new(name,data);scene.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(V((0,0,.9))-ob.location).to_track_quat('-Z','Y').to_euler()
    area('Key',(-3,-4,4),(1,.76,.50),500,4)
    area('Fill',(3,-2,2),(.55,.75,1),240,3)
    area('Rim',(1,2,4),(.57,1,.93),340,3)
    bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.005))
    floor=bpy.context.object;mat=bpy.data.materials.new('Preview.Stage');mat.diffuse_color=(.09,.10,.13,1);mat.use_nodes=True;mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=mat.diffuse_color;floor.data.materials.append(mat)
    cam=bpy.data.cameras.new('Portrait');camera=bpy.data.objects.new('Portrait',cam);scene.collection.objects.link(camera)
    camera.location=(2.7,-5.1,2.9);target=V((0,0,a.config['height']*.51));camera.rotation_euler=(target-camera.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=a.config['height']*1.22
    scene.camera=camera
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    scene.render.filepath=str(BLENDS/(a.kind+'.png'));bpy.ops.render.render(write_still=True)

def build(kind,preview=True):
    a=Actor(kind);make_base(a);make_head(a);make_clothes(a)
    bpy.ops.object.select_all(action='DESELECT')
    for obj in [a.rig]+a.meshes:obj.select_set(True)
    bpy.context.view_layer.objects.active=a.rig
    print(kind, 'triangles',sum(len(o.data.loop_triangles) for o in a.meshes),'nodes',len(a.meshes),'joints',len(a.rig.data.bones))
    bpy.ops.wm.save_as_mainfile(filepath=str(BLENDS/(kind+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/(kind+'.glb')),export_format='GLB',use_selection=True,export_skins=True,export_animations=False,export_yup=True,export_materials='EXPORT',export_texcoords=True,export_normals=True,export_influence_nb=4)
    if preview:render(a)

if __name__=='__main__':
    ps=argparse.ArgumentParser();ps.add_argument('--only',choices=CAST);ps.add_argument('--no-preview',action='store_true');args=ps.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    for kind in ([args.only] if args.only else CAST):build(kind,not args.no_preview)
