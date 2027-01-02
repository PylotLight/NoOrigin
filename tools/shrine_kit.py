"""Original No Origin shrine modular asset authoring, Blender >=4.3.
Run blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/shrine_kit.py
The optional -- --preview composes a separate CPU material/geometry preview (not game).
All coordinates are metres, Blender XY horizontal and Z height, exported Y-up.
"""
from pathlib import Path
import argparse, math, random, sys
from collections import defaultdict
import bpy
import bmesh
import numpy as np
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT/'game/no_origin/assets/shrine'
BUILD = ROOT/'game/build/shrine_kit'
OUT.mkdir(parents=True,exist_ok=True)
BUILD.mkdir(parents=True,exist_ok=True)
bpy.context.preferences.filepaths.save_version=0
bpy.context.preferences.filepaths.file_preview_type='NONE'

# Four reusable atlas swatches, each one 256x256: dry slate / damp blue slate /
# oxidised brass / living roots. All three maps share the same UV layout.
PALETTE = {
    'slate': ((0,0), (0.37,.41,.43), .85, .02, (.17,.23,.28)),
    'damp': ((1,0), (.22,.35,.39), .36, .02, (.12,.22,.28)),
    'brass': ((0,1), (.58,.44,.23), .45, .83, (.25,.35,.24)),
    'root': ((1,1), (.32,.39,.25), .84, .0, (.18,.26,.18)),
}
rng = random.Random(40277)
parts = defaultdict(list)
materials = {}
current_module = ""

def pack_image(name,pixels,non_color=False):
    img=bpy.data.images.new(name,width=512,height=512,alpha=False)
    if non_color:img.colorspace_settings.name='Non-Color'
    img.pixels.foreach_set(np.ascontiguousarray(pixels.astype('float32')).reshape(-1))
    img.pack()
    return img

def atlas():
    base=np.ones((512,512,4),np.float32)
    normal=np.ones_like(base)
    orm=np.ones_like(base)
    x,y=np.meshgrid(np.arange(256)/256,np.arange(256)/256)
    tau=2*np.pi
    broad=np.sin(tau*(x+0.21*np.sin(y*tau)))*0.45+np.cos(tau*(y*1.5+x*.39))*.23+np.sin(tau*(x*3-y*2.1))*.14
    grain=np.sin(tau*(x*11+y*3.2))*.18+np.cos(tau*(x*17-y*8.2))*.09+np.sin(tau*(x*31-y*22))*.035
    # Quantise slightly to keep lossless packed PNGs compact while keeping crisp stone detail.
    for k,((i,j),rgb,rough,metal,tint) in PALETTE.items():
        fold=np.sin(tau*(x*4+y*1.1+0.31*np.sin(y*tau*2)))
        crack=np.exp(-((np.sin(tau*(x*2.0+y*0.65+0.16*broad)))*5.2)**2)
        moss_patch=np.clip((np.sin(tau*(x*1.5-y*2.0+0.3*broad))+0.35)*0.75,0,1)**2
        h=0.19*broad+0.036*grain-0.055*crack
        streak=np.maximum(0,fold-.64)**1.5
        mix=np.clip(.08+.17*np.maximum(0,broad)+.08*streak,0,1)
        if k=='brass':
            patina=np.clip((broad+.23)*1.65,0,1)
            mix=patina*.62
            h=.08*broad+.018*grain+.006*np.sin(tau*y*24)
        elif k=='damp':
            mix=np.clip(mix*.70+moss_patch*.32,0,1)
            h=.14*broad+.022*grain-0.042*crack
        elif k=='root':
            h=.15*broad+.055*fold+.026*grain
            mix*=1.3
        # Base color uses encoded sRGB PNG values. Image.pack preserves these bytes;
        # glTF then decodes once at sampling. Normal/roughness/metal remain linear.
        c=(np.array(rgb)[None,None,:]*(1-mix[...,None])+np.array(tint)[None,None,:]*mix[...,None])*(1+.16*broad[...,None]+.05*grain[...,None]-0.09*crack[...,None])
        if k in ('slate','damp'):
            lichen=np.array([0.23,0.31,0.22])[None,None,:]
            c=c*(1-moss_patch[...,None]*(0.14 if k=='slate' else 0.25))+lichen*(moss_patch[...,None]*(0.14 if k=='slate' else 0.25))
        c=np.round(np.clip(c,0.01,1)*64.0)/64.0
        ys=slice(j*256,(j+1)*256);xs=slice(i*256,(i+1)*256)
        base[ys,xs,:3]=c
        dy,dx=np.gradient(h)
        nx=-dx*22;ny=-dy*22;nz=np.ones_like(nx)
        norm=np.sqrt(nx*nx+ny*ny+nz*nz)
        normal[ys,xs,:3]=np.round((np.stack([nx/norm,ny/norm,nz/norm],axis=-1)*.5+.5)*48.0)/48.0
        orm[ys,xs,0]=1.0
        orm[ys,xs,1]=np.round(np.clip(rough-.09*broad+0.07*crack,.16,.97)*32.0)/32.0
        orm[ys,xs,2]=np.round(np.clip(metal*(1-mix*.66),0,1)*32.0)/32.0
    images=(pack_image('shrine_512_color',base),pack_image('shrine_512_normal',normal,True),pack_image('shrine_512_orm',orm,True))
    return images

def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts.clear();materials.clear()
    imgs=atlas()
    for k,(_,rgb,rough,metal,_) in PALETTE.items():
        m=bpy.data.materials.new(k);m.use_nodes=True;m.use_backface_culling=True
        mat=m.node_tree.nodes.get('Principled BSDF')
        m.diffuse_color=tuple((c/12.92 if c<.04045 else ((c+.055)/1.055)**2.4) for c in rgb)+(1,)
        mat.inputs['Base Color'].default_value=m.diffuse_color
        mat.inputs['Roughness'].default_value=rough;mat.inputs['Metallic'].default_value=metal
        nt=m.node_tree;ts=[]
        for img in imgs:
            n=nt.nodes.new('ShaderNodeTexImage');n.image=img;ts.append(n)
        nt.links.new(ts[0].outputs['Color'],mat.inputs['Base Color'])
        nm=nt.nodes.new('ShaderNodeNormalMap');nm.inputs['Strength'].default_value=.45
        nt.links.new(ts[1].outputs['Color'],nm.inputs['Color']);nt.links.new(nm.outputs['Normal'],mat.inputs['Normal'])
        sep=nt.nodes.new('ShaderNodeSeparateColor');nt.links.new(ts[2].outputs['Color'],sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'],mat.inputs['Roughness']);nt.links.new(sep.outputs['Blue'],mat.inputs['Metallic'])
        materials[k]=m
    for name,col,glow in [('rune',(.72,.46,.19),.35),('pool_rune',(.09,.53,.5),.45),('fern',(.16,.24,.095),0),('fungus',(.20,.31,.23),0),('coal',(.047,.030,.022),0),('iron',(.075,.087,.10),0)]:
        m=bpy.data.materials.new(name);m.use_nodes=True;m.use_backface_culling=True;m.diffuse_color=col+(1,)
        p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color
        p.inputs['Roughness'].default_value=.8
        if glow:p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=glow
        materials[name]=m

def add(name,verts,faces,mat,smooth=False):
    # Meshes are closed independently; generated geometry is deliberately
    # joined by material after UV mapping to cap model draw submissions.
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if not all(e.is_manifold for e in bm.edges):raise RuntimeError('open mesh '+name)
    bm.to_mesh(me);bm.free();me.update()
    o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    me.materials.append(materials[mat])
    uv=me.uv_layers.new(name='AtlasUV')
    # UV islands repeat orientation per face but vary their offset in the tile;
    # avoid wrap discontinuities and texture bleed across quadrants.
    tx,ty=PALETTE.get(mat,((0,0),None,None,None,None))[0]
    for p in me.polygons:
        p.use_smooth=smooth
        plane=sorted(range(3),key=lambda i:abs(p.normal[i]))[:2]
        coords=[tuple(me.vertices[v].co[i] for i in plane) for v in p.vertices]
        mn=[min(c[i] for c in coords) for i in (0,1)]
        span=max(.003,*[max(c[i] for c in coords)-mn[i] for i in (0,1)])
        if span>2.0:span=2.0
        # Face UV density capped at one atlas tile per broad surface.
        nums=[[(c[i]-mn[i]) / max(span,max(c2[i] for c2 in coords)-mn[i],.65) for i in (0,1)] for c in coords]
        for li,co in zip(p.loop_indices,nums):
            uv.data[li].uv=((tx+.035+min(1,co[0])*.87)/2,(ty+.035+min(1,co[1])*.87)/2)
    # Collision comes from GLB mesh hulls. Keep each side of the pool
    # and each pier / overhead arch separate, never convexify the opening.
    cx=sum(v[0] for v in verts)/len(verts);cy=sum(v[1] for v in verts)/len(verts)
    if current_module=='basin':
        group=('north' if cy>0 else 'south') if abs(cy)>.86 else ('east' if cx>0 else 'west')
    elif current_module=='threshold':
        group='overhead' if min(v[2] for v in verts)>=1.75 else ('east' if cx>0 else 'west')
    else:group='module'
    parts[(group,mat)].append(o)
    return o

def bevel_ring(name,ring,z0,z1,mat,chop=.02):
    # Bevelled closed prism, single n-gon on either side triangulated by GLTF.
    n=len(ring);cx=sum(x for x,y in ring)/n;cy=sum(y for x,y in ring)/n
    def shrink(pt,amount):
        x,y=pt;d=max(1e-5,math.hypot(x-cx,y-cy));scale=max(.6,(d-amount)/d)
        return (cx+(x-cx)*scale,cy+(y-cy)*scale)
    b=min(chop,(z1-z0)*.33)
    verts=[(*shrink(p,b if i in (0,3) else 0),z) for i,z in enumerate([z0,z0+b,z1-b,z1]) for p in ring]
    faces=[tuple(reversed(range(n))),tuple(3*n+i for i in range(n))]
    for i in range(3):
        for j in range(n):
            k=(j+1)%n;faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    return add(name,verts,faces,mat)

def box(name,cx,cy,z0,z1,w,d,mat,bevel=.025,angle=0):
    c=min(w,d)*.12
    local=[(-w/2+c,-d/2),(w/2-c,-d/2),(w/2,-d/2+c),(w/2,d/2-c),(w/2-c,d/2),(-w/2+c,d/2),(-w/2,d/2-c),(-w/2,-d/2+c)]
    co,si=math.cos(angle),math.sin(angle)
    return bevel_ring(name,[(cx+x*co-y*si,cy+x*si+y*co) for x,y in local],z0,z1,mat,bevel)

def ringmesh(name,rings,mat,smooth=False,caps=True):
    n=len(rings[0]);verts=[p for row in rings for p in row];faces=[]
    for i in range(len(rings)-1):
        for j in range(n):
            k=(j+1)%n;faces.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j))
    if caps:faces+= [tuple(reversed(range(n))),tuple((len(rings)-1)*n+j for j in range(n))]
    else:faces += [((len(rings)-1)*n+j,(len(rings)-1)*n+(j+1)%n,(j+1)%n,j) for j in range(n)]
    return add(name,verts,faces,mat,smooth)

def lathe(name,cx,cy,prof,mat,n=24):
    return ringmesh(name,[[(cx+r*math.cos(j*math.tau/n),cy+r*math.sin(j*math.tau/n),z) for j in range(n)] for z,r in prof],mat,True)

def branch(name,points,rad,mat,n=6):
    pts=list(map(V,points));r=[]
    for i,pt in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
        u=d.cross(V((0,0,1)))
        if u.length<.001:u=d.cross(V((1,0,0)))
        u.normalize();v=d.cross(u).normalized()
        r.append([pt+rad[i]*(u*math.cos(j*math.tau/n)+v*math.sin(j*math.tau/n)) for j in range(n)])
    return ringmesh(name,r,mat,True)

def plate(name,points,z,mat,height=.009):
    return bevel_ring(name,points,z,z+height,mat,height*.2)

def save(name):
    # Join by material, not by whole room. Each mesh may therefore share one
    # compact PBR atlas, and only five to eight material draws per module.
    for (group,mat),objs in parts.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs:o.select_set(True)
        bpy.context.view_layer.objects.active=objs[0]
        if len(objs)>1:bpy.ops.object.join()
        o=bpy.context.object;o.name=name+'.'+group+'.'+mat
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.wm.save_as_mainfile(filepath=str(BUILD/(name+'.blend')),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(OUT/(name+'.glb')),export_format='GLB',use_selection=True,export_animations=False,export_skins=False,export_yup=True,export_materials='EXPORT',export_texcoords=True,export_normals=True,export_tangents=True)
    print('SHRINE MODULE',name, 'triangles',sum(len(o.data.loop_triangles) for o in bpy.context.scene.objects if o.type=='MESH'))

def floor():
    # Two large floor planes: broad, muted irregular flags in the central room,
    # with a sparse 1.18m ceremonial processional path. No geometry over the real water.
    hole=(-2.92,-.18,.53,2.90) # Blender XY, Y=-game Z
    # Note: arbitrary fill stops before poolrim, not a false ice/water surface.
    for row in range(9):
        y=-3.55+row*.81
        x=-3.72+(row%2)*-.42
        while x<3.72:
            w=rng.uniform(.77,1.35);l=max(x,-3.72);r=min(x+w,3.72);b=y;t=y+.795
            x+=w+.018
            if r-l<.25:continue
            if max(abs((l+r)/2),abs((b+t)/2))>3.67 and math.hypot((l+r)/2,(b+t)/2)>4.18:continue
            # For pool, leave rectangular hole precisely, including rim footprint.
            if l<hole[1] and r>hole[0] and b<hole[3] and t>hole[2]:
                if t>hole[3]+.24:b=hole[3]+.02
                elif b<hole[2]-.24:t=hole[2]-.02
                elif l<hole[0]-.24:r=hole[0]-.02
                elif r>hole[1]+.24:l=hole[1]+.02
                else:continue
            if l<.63 and r>-.63:
                if l<-.68 and -.65-l>.24:r=-.65
                elif r>.68 and r-.65>.24:l=.65
                else:continue
            if r-l<.2:continue
            clip=.055+rng.random()*.075
            poly=[(l+clip,b),(r-clip*.67,b+.015),(r,b+clip),(r-.01,t-clip*.75),(r-clip,t),(l+clip*.72,t-.015),(l,t-clip),(l+.014,b+clip*.61)]
            h=.026+rng.random()*.014
            damp=(r<-.7 and b>.0) or (row>=6 and rng.random()<.65)
            bevel_ring('slate flag',poly,0,h,'damp' if damp else 'slate',.008)
    # Large almost continuous causeway slabs: tiny seam, no raised collider.
    for i in range(8):
        y=-3.28+i*.88
        box('votive causeway',0,y,.002,.051,1.25,.86,'slate',.008)
    # Brass aisle decoration: narrow worn corner chevrons, no decorative circle occupying
    # the combat space. Runes face the actual direction of pilgrimage.
    for d in (-1,1):
        for i in range(6):
            y=-2.90+i*.95
            plate('dull aisle border',[(d*.603,y-.12),(d*.572,y-.12),(d*.572,y+.35),(d*.603,y+.35)],.051,'brass',.008)
        for i in range(4):
            y=-2.48+i*1.54
            plate('small chevron',[(d*.41,y),(d*.32,y-.10),(d*.30,y-.075),(d*.40,y+.045),(d*.48,y-.07),(d*.46,y-.095)],.052,'brass',.008)
    # Large chips at selected outer seams; minimal high-contrast visual noise.
    for i in range(24):
        d=rng.choice([-1,1]);x=d*rng.uniform(2.65,3.62);y=rng.uniform(-3.2,3.3)
        if hole[0]<x<hole[1] and hole[2]<y<hole[3]:continue
        box('broken edge',x,y,.001,.027,rng.uniform(.09,.23),rng.uniform(.07,.21),'damp',.006,rng.uniform(-1,1))

def arch():
    # The threshold keeps the 2.1m clear span and the original outer bounds.
    # Double archivolt and ribbed pilaster: a richer four-sided architectural silhouette.
    for d in (-1,1):
        x=d*1.30
        box('square plinth',x,0,0,.18,.68,.77,'damp',.035)
        box('plinth chamfer',x,0,.18,.28,.58,.67,'slate',.028)
        for i in range(5):
            z=.28+i*.268
            box('dressed ashlar',x,0,z,z+.262,.48,.56,'slate',.018)
        # Inner and outer half columns on the ceremonial side.
        for xx in [x-d*.17,x+d*.12]:
            lathe('engaged pilaster',xx,-.288,[(.27,.084),(.34,.103),(.43,.071),(1.51,.071),(1.59,.11),(1.65,.084)],'damp',12)
        box('carved impost',x,0,1.64,1.79,.66,.71,'slate',.02)
        # Stacked recessed carved tablet below spring line; directional stone wear.
        box('engraved tablet',x,-.313,.64,1.38,.285,.038,'damp',.01)
        branch('inlaid sigil',[(x,-.339,.77),(x-.09,-.339,.92),(x,-.339,1.12),(x+.09,-.339,.92),(x,-.339,.77)], [.013]*5,'brass')
        # Weathering footing wedges & creeping roots on the outer piers only (clear of 2.1m span).
        box('outer footing stone',x+d*.39,-.08,0,.13,.22,.34,'damp',.025,d*.18)
        if d<0:
            branch('pier root',[(x-.32,-.24,.04),(x-.30,-.30,.38),(x-.24,-.32,.78),(x-.29,-.31,1.25),(x-.26,-.33,1.66)],[.032,.026,.020,.015,.006],'root',6)
            branch('pier root fork',[(x-.24,-.32,.78),(x-.08,-.32,1.02),(x+.02,-.31,1.18)],[.016,.011,.004],'root',5)
    # Sculpt both faces with real wedges and a distinct inner carved ring.
    for row,(inner,outer,depth,zbase,mat) in enumerate([(1.05,1.55,.58,1.76,'slate'),(1.065,1.19,.07,1.76,'damp'),(1.43,1.54,.075,1.76,'damp')]):
        n=11 if row==0 else 13
        for i in range(n):
            a=i*math.pi/n+.005;b=(i+1)*math.pi/n-.005
            if row==0:ys=[-depth/2,depth/2]
            else:ys=[-.32-depth,-.32]
            verts=[(r*math.cos(t),y,zbase+r*math.sin(t)) for y in ys for r,t in [(inner,a),(outer,a),(outer,b),(inner,b)]]
            add('arch voussoir',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    # Keystones are large deliberate glyphs, no sharp high-frequency etching.
    box('keystone',0,-.39,2.96,3.26,.25,.12,'brass',.02)
    branch('keystone inlay',[(-.06,-.468,3.04),(0,-.468,3.17),(.06,-.468,3.04)], [.012,.012,.012],'rune')

def basin():
    # Polygon perimeter retains 2.20 x 1.66m rectangular opening. Every segment
    # remains outside the water's width/depth; outer size approximately 2.72x2.18.
    for d in (-1,1):
        for i in range(3):
            x=(i-1)*.84
            box('basin long dressed cap',x,d*.97,0,.18,.826,.256,'damp',.018)
        for i in range(2):
            y=(i-.5)*.82
            box('basin side dressed cap',d*1.23,y,0,.18,.256,.806,'damp',.018)
        # Top coping and lower aged-metal rail, avoiding the water interior.
        box('outer long coping',0,d*1.055,.02,.055,2.70,.05,'slate',.007)
        box('outer side coping',d*1.315,0,.02,.055,.05,1.67,'slate',.007)
        for i in range(4):
            x=(i-1.5)*.55
            plate('pool inlay',[(x-.03,d*.95),(x,d*.91),(x+.03,d*.95),(x,d*.99)],.181,'pool_rune',.009)
    # Slight corner blocks at stone corners only.
    for x in (-1.23,1.23):
        for y in (-.97,.97):
            box('corner plate',x,y,.168,.195,.17,.16,'brass',.013)

def ward():
    # Existing 0.62 x 0.62 m footprint. Octagonal relief, stepped base,
    # raised copper trim and a readable large central old-magic split gem.
    lathe('ward base',0,0,[(0,.30),(.12,.30),(.17,.27),(.20,.24)],'damp',8)
    lathe('stepped pedestal',0,0,[(.20,.24),(.26,.24),(.29,.18)],'slate',8)
    lathe('squared standing tablet',0,0,[(.29,.205),(.36,.194),(.96,.174),(1.05,.15)],'slate',8)
    lathe('tablet crest',0,0,[(1.05,.18),(1.10,.20),(1.14,.18),(1.34,.026)],'damp',8)
    box('inscription inset',0,-.18,.47,.91,.22,.035,'damp',.012)
    branch('old word left',[(-.08,-.206,.54),(0,-.206,.76),(.08,-.206,.54)], [.014,.014,.014],'rune')
    branch('old word cross',[(-.06,-.211,.61),(.06,-.211,.61)], [.012,.012],'rune')
    branch('aged brass frame',[(-.115,-.20,.47),(-.14,-.20,.90),(0,-.20,.99),(.14,-.20,.90),(.115,-.20,.47)], [.014]*5,'brass')

def brazier():
    # Retain the live flame anchor at 1.32m. Real cup silhouette absent from flame mesh.
    lathe('brazier plinth',0,0,[(0,.39),(.15,.39),(.20,.34),(.25,.31),(.29,.24)],'damp',8)
    lathe('carved pedestal',0,0,[(.29,.24),(.36,.27),(.43,.20),(1.03,.205),(1.08,.29),(1.14,.29)],'slate',12)
    lathe('aged metal cup',0,0,[(1.14,.19),(1.17,.28),(1.23,.34),(1.32,.33),(1.33,.29),(1.26,.265),(1.19,.17)],'brass',32)
    lathe('charred coal bed',0,0,[(1.19,.15),(1.255,.245),(1.265,.24)],'coal',16)
    for i in range(6):
        theta=i*math.tau/6
        x,y=.27*math.cos(theta),.27*math.sin(theta)
        branch('copper flame rib',[(x*.68,y*.68,1.08),(x*1.15,y*1.15,1.23),(x*1.28,y*1.28,1.36),(x*.995,y*.995,1.42)], [.027,.021,.014,.004],'brass')
    # Heaped dark charcoal chunks with warm glowing embers tucked deep between them.
    for i in range(9):
        a=i*math.tau/9+rng.uniform(-.25,.25);rad=rng.uniform(.04,.17)
        x,y=rad*math.cos(a),rad*math.sin(a)
        box('charcoal lump',x,y,1.235,1.285+rng.uniform(0,.025),rng.uniform(.05,.095),rng.uniform(.045,.085),'coal',.012,rng.uniform(0,3))
    for i in range(6):
        a=i*math.tau/6+rng.uniform(-.3,.3);rad=rng.uniform(.02,.13)
        x,y=rad*math.cos(a),rad*math.sin(a)
        box('glowing charcoal',x,y,1.255,1.282,rng.uniform(.025,.050),rng.uniform(.025,.045),'rune',.007,rng.uniform(0,3))

def ecology():
    # Three plant silhouettes: coarse sculpted roots, tapered lance leaves,
    # bracket fungi. Place as boundary cluster only, no identical center scattering.
    rootspots=[(-3.38,-1.6),(-3.3,2.9),(2.8,3.30),(3.40,-2.3)]
    for i,(x,y) in enumerate(rootspots):
        d=-1 if x>0 else 1
        pts=[(x,y,0.24),(x+d*.17,y+.12,.14),(x+d*.36,y-.08,.095),(x+d*.64,y+.15,.045),(x+d*.84,y+.34,.012)]
        branch('old root',pts,[.105,.092,.065,.039,.006],'root',9)
        for j in (1,2,3):
            a=pts[j];b=(a[0]+d*.17,a[1]-.20-rng.random()*.25,max(.025,a[2]*.4));c=(b[0]+d*.18,b[1]-.14,.012)
            branch('root fork',[a,b,c],[.038,.024,.003],'root',6)
        for j in range(5):
            xx=x+d*rng.uniform(.03,.38); yy=y+rng.uniform(-.35,.35)
            # Multiple thin pointed leaf blades as closed tetrahedral-ish lofts.
            a=j*math.tau/5+rng.uniform(-.2,.2);dx,dy=math.cos(a),math.sin(a)
            width=.038+rng.random()*.025;lng=.19+rng.random()*.20
            b=V((xx,yy,.024));mid=b+V((dx*lng*.48,dy*lng*.48,.19));t=b+V((dx*lng,dy*lng,.11));side=V((-dy*width,dx*width,0))
            add('lance leaf',[b,mid+side,mid+V((0,0,.018)),mid-side,t,mid-V((0,0,.012))],[(0,1,2),(0,2,3),(2,1,4),(3,2,4),(0,5,1),(0,3,5),(1,5,4),(5,3,4)],'fern')
        # Bracket fungi huddle at the underside of root; varied widths keep silhouettes.
        for j in range(3):
            xx=x+d*.16+j*d*.12;yy=y-.05+j*.065;r=.050+.024*(3-j)
            lathe('shelf fungus',xx,yy,[(.016,r*.38),(.06,r*.65),(.075,r),(.088,r*.72),(.098,r*.32)],'fungus',12)

def backdrop():
    # Asymmetric half-vault wings behind the existing threshold, with a
    # weathered cap and collapsed side. Keep the central 2.1m path unobstructed.
    for d in (-1,1):
        x=2.65*d
        box('wall foundation',x,.14,0,.27,1.84,.57,'damp',.03)
        levels=6 if d<0 else 4
        for i in range(levels):
            n=3 if i%2==0 else 2
            w=1.82/n
            for j in range(n):
                xx=x+(j-(n-1)/2)*w
                if d>0 and i==levels-1 and j==n-1:continue
                box('weathered block',xx,.20,.27+i*.28,.541+i*.28,w-.01,.43,'slate' if i>1 else 'damp',.023)
        z=.27+levels*.28
        box('broken wall cap',x,.16,z,z+.14,1.86 if d<0 else 1.15,.54,'damp',.018)
        xouter=d*3.40
        box('buttress foot',xouter,-.05,0,.17,.45,.58,'damp',.022)
        for i in range(5 if d<0 else 3):
            z=.17+i*.295
            box('buttress stone',xouter,-.035,z,z+.286,.38,.47,'slate',.018)
        # Root follows stone edges down from the collapsed top.
        if d<0:
            branch('hanging root',[(x-.81,-.06,1.92),(x-.67,-.12,1.50),(x-.72,-.11,1.15),(x-.38,-.13,.69),(x-.53,-.16,.09)],[.06,.05,.04,.03,.005],'root',8)
            branch('root fork',[(x-.72,-.11,1.15),(x-.29,-.16,.97),(x-.04,-.13,.52)],[.028,.022,.005],'root',7)
        else:
            box('collapsed ashlar',x+.48,-.40,.01,.17,.48,.28,'damp',.025,-.21)
            box('broken cap',x+.58,-.23,.14,.24,.43,.29,'slate',.02,.12)

MODULES={'floor': floor,'threshold':arch,'basin':basin,'ward':ward,'brazier':brazier,'ecology':ecology,'backdrop':backdrop}

def preview():
    # Offline geometry verification: preserve game positions and camera direction,
    # neutral lighting approximation, not an asserted match to realtime cel.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    transforms={'floor':(0,0,0),'threshold':(0,3.65,.04),'basin':(-1.55,1.72,.01),'ward':(1.95,2.12,.02),'brazier':(2.5,.80,.02),'ecology':(0,0,0),'backdrop':(0,3.98,0)}
    for name,pos in transforms.items():
        prior=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=str(OUT/(name+'.glb')))
        for o in set(bpy.data.objects)-prior:
            if o.parent is None:o.location+=V(pos)
    bpy.ops.mesh.primitive_plane_add(size=13, location=(0,0,-.01))
    mat=bpy.data.materials.new('Base');mat.diffuse_color=(.045,.064,.07,1);bpy.context.object.data.materials.append(mat)
    # Native water exists in game; preview only shows a blue material plane in the same location.
    bpy.ops.mesh.primitive_plane_add(size=1,location=(-1.55,1.72,.085));o=bpy.context.object;o.scale=(2.2,1.66,1)
    mat=bpy.data.materials.new('Illustrative water proxy');mat.use_nodes=True
    p=mat.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(.038,.15,.18,1);p.inputs['Roughness'].default_value=.28;p.inputs['Metallic'].default_value=.1;o.data.materials.append(mat)
    scene=bpy.context.scene
    def light(name,loc,target,col,energy,size):
        l=bpy.data.lights.new(name,'AREA');l.energy=energy;l.shape='DISK';l.size=size;l.color=col
        o=bpy.data.objects.new(name,l);scene.collection.objects.link(o);o.location=loc;o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
    light('cool crypt',(0,4,7),(0,0,0),(.42,.7,1),1250,7)
    light('warm shrine',(2.5,.8,2.5),(0,1,0),(1,.50,.22),170,2.2)
    light('pool fill',(-2,2,4),(-1.55,1.72,0),(.27,.9,1),120,2.8)
    scene.world=bpy.data.worlds.new('Crypt');scene.world.use_nodes=True
    scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.25,.28,.34,1);scene.world.node_tree.nodes.get('Background').inputs[1].default_value=.32
    c=bpy.data.cameras.new('Game angle');o=bpy.data.objects.new('Game angle',c);scene.collection.objects.link(o)
    o.location=(8,-10,12);o.rotation_euler=(V((0,.3,.35))-o.location).to_track_quat('-Z','Y').to_euler();c.type='ORTHO';c.ortho_scale=11.6;scene.camera=o
    scene.render.engine='CYCLES';scene.cycles.samples=28;scene.cycles.use_denoising=False
    scene.render.resolution_x=900;scene.render.resolution_y=720;scene.render.resolution_percentage=100
    scene.render.filepath=str(BUILD/'material_preview.png');bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--only',choices=MODULES);p.add_argument('--preview',action='store_true');p.add_argument('--preview-only',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
    if not args.preview_only:
        for name in ([args.only] if args.only else MODULES):
            current_module=name;setup();MODULES[name]();save(name)
    if args.preview or args.preview_only:preview()
