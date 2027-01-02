"""Original procedural No Origin village blockout: faceted carved stone, hand-shaped slopes, individually lap-shingled roofs and timber joinery.
Coordinates are Blender Z-up, exported glTF Y-up. No downloaded materials or models."""
import bpy, math, random, os, struct, zlib, numpy as np
from mathutils import Vector
from collections import defaultdict
R=random.Random(653)
bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
P={}
def palette(name, colors, rough=.8, metallic=0, emission=0):
    arr=[]
    for i,c in enumerate(colors):
        m=bpy.data.materials.new(f'{name}_{i:02}'); m.use_nodes=True
        b=m.node_tree.nodes.get('Principled BSDF'); b.inputs['Base Color'].default_value=(*c,1)
        b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metallic
        if emission:
            b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emission
        m.diffuse_color=(*c,1); arr.append(m.name); P[m.name]=[[],[]]
    return arr
stone=palette('slate_limestone',[(.17,.23,.24),(.21,.28,.27),(.27,.32,.30),(.13,.20,.21),(.29,.31,.27),(.24,.25,.22)])
cobble=palette('weathered_cobbles',[(.16,.20,.19),(.24,.29,.25),(.28,.31,.27),(.19,.25,.25),(.31,.30,.25),(.22,.24,.20)])
plaster=palette('lime_plaster',[(.55,.42,.29),(.46,.35,.24),(.61,.48,.32),(.42,.35,.27),(.49,.42,.30)])
wood=palette('split_dark_oak',[(.12,.075,.046),(.18,.10,.051),(.24,.14,.075),(.15,.09,.05),(.10,.08,.06)])
tile=palette('copper_slate',[(.12,.21,.22),(.17,.28,.28),(.10,.19,.20),(.21,.30,.27),(.18,.24,.23),(.17,.22,.20)])
rust=palette('oxblood_cloth',[(.38,.065,.045),(.50,.09,.055),(.27,.045,.038)],.83)
bronze=palette('aged_brass',[(.46,.26,.09),(.65,.39,.13),(.32,.18,.065)],.42,.65)
iron=palette('forged_iron',[(.07,.09,.10),(.12,.13,.13)],.5,.7)
soil=palette('earth',[(.12,.16,.12),(.17,.21,.14),(.20,.22,.14),(.11,.17,.14),(.22,.24,.16)])
leaf=palette('forest',[(.09,.19,.13),(.14,.26,.15),(.20,.30,.14),(.08,.15,.14),(.19,.32,.20)])
goldleaf=palette('autumn',[(.38,.17,.045),(.51,.23,.062),(.30,.12,.04),(.62,.30,.075),(.42,.21,.055)])
glass=palette('warm_lantern_glass',[(1,.43,.08),(.94,.66,.23)],.34,0,3.0)
dark=palette('deep_recess',[(.025,.035,.03)],.94)
water=palette('river',[(.035,.10,.12),(.052,.15,.17)],.23,.28)
snow=palette('distant_peak',[(.25,.34,.37),(.34,.42,.44),(.44,.48,.47),(.18,.28,.32)])
herbs=palette('glow_herbs',[(.24,.48,.15),(.35,.55,.21),(.13,.33,.13)],.7)
flowers=palette('ember_flower',[(.71,.22,.08),(.9,.39,.1),(.22,.47,.55)],.6)
def mat(a): return R.choice(a)
def mesh(m,vs,fs):
    v,f=P[m]; n=len(v); v.extend(tuple(p) for p in vs); f.extend(tuple(n+i for i in x) for x in fs)
def box(m,c,s,rot=0):
    x,y,z=c; a,b,d=[k/2 for k in s]; q=math.cos(rot); w=math.sin(rot)
    vs=[(x+u*q-v*w,y+u*w+v*q,z+h) for u,v,h in [(-a,-b,-d),(a,-b,-d),(a,b,-d),(-a,b,-d),(-a,-b,d),(a,-b,d),(a,b,d),(-a,b,d)]]
    mesh(m,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
def prism(m, xy,z0,z1):
    N=len(xy); vs=[(x,y,z) for z in (z0,z1) for x,y in xy]
    mesh(m,vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)])
# Bevel stone: variable octagonal footprint and slanted upper and lower edges, real carved highlights.
def rock(m,c,s,rot=0,n=8,rough=.15):
    x,y,z=c; a,b,h=[k/2 for k in s]; pts=[]
    for i in range(n):
        u=2*math.pi*i/n; amp=1+R.uniform(-rough,rough)
        pts.append((math.cos(u)*a*amp,math.sin(u)*b*amp))
    vs=[]
    for ht,r in [(-h,.72),(-h*.68,1),(h*.72,1),(h,.78)]:
        for u,v in pts:
            vs.append((x+(u*math.cos(rot)-v*math.sin(rot))*r,y+(u*math.sin(rot)+v*math.cos(rot))*r,z+ht))
    fs=[tuple(reversed(range(n))),tuple(range(3*n,4*n))]
    for k in range(3):
        for i in range(n): fs.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i))
    mesh(m,vs,fs)
def beam(m,a,b,width,depth=None,n=4,r2=None):
    a,b=Vector(a),Vector(b); u=(b-a).normalized(); side=u.cross(Vector((0,0,1)))
    if side.length<.001: side=u.cross(Vector((0,1,0)))
    side.normalize(); top=u.cross(side)
    vs=[]; depth=depth or width; r2=r2 or 1
    for p,f in ((a,1),(b,r2)):
        for i in range(n):
            t=2*math.pi*i/n+math.pi/n
            vs.append(p+side*(math.cos(t)*width*.5*f)+top*(math.sin(t)*depth*.5*f))
    mesh(m,vs,[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def ring(m,c,r,w,normal='y',n=28):
    x,y,z=c; vs=[]
    for rr in (r-w/2,r+w/2):
        for i in range(n):
            t=math.tau*i/n
            if normal=='y': vs.append((x+rr*math.cos(t),y,z+rr*math.sin(t)))
            else: vs.append((x+rr*math.cos(t),y+rr*math.sin(t),z))
    mesh(m,vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)])
def terrain():
    # irregular height-meshed riverbanks, and distant jagged peaks with varied strata
    for a,b in [(-16,-5.8),(-3.2,23)]:
        X=list(range(-24,25,2)); Y=[a+(b-a)*i/18 for i in range(19)]
        vs=[]
        for y in Y:
            for x in X:
                e=max(0,abs(x)-12)*.14+max(0,y-14)*.14
                z=e+R.uniform(-.12,.07)
                if abs(y+3.2)<.01 or abs(y+5.8)<.01: z=-.10
                vs.append((x,y,z-.08))
        for j in range(len(Y)-1):
            for i in range(len(X)-1):
                k=j*len(X)+i
                mesh(mat(soil),[vs[l] for l in [k,k+1,k+1+len(X),k+len(X)]],[(0,1,2,3)])
    box(water[0],(0,-4.5,-.25),(49,3.1,.13))
    for i in range(100):
        x=R.uniform(-24,24); y=R.uniform(-5.75,-3.25)
        box(mat(water),(x,y,-.178),(R.uniform(.25,1.8),.018,.009),R.uniform(-.08,.08))
    for s in [-1,1]:
        for x in range(-24,25):
            rock(mat(stone),(x+R.uniform(-.2,.2),-4.5+s*1.42,-.02),(R.uniform(.75,1.25),R.uniform(.48,.85),R.uniform(.22,.45)),R.random())
    # distant spires as layered angular massing, not single cones
    for band in range(3):
        for i in range(10):
            x=(i-4.5)*7.5+R.uniform(-2,2); y=32+band*18+R.uniform(-2,2); h=R.uniform(8,15)+band*5
            radi=R.uniform(5,10); n=11; vs=[]
            for k,scale in [(0,1.25),(.22,1),(.54,.61),(.78,.38),(1,.03)]:
                ox=x+R.uniform(-1.0,1.0); oy=y+R.uniform(-.9,.9)
                for j in range(n):
                    t=math.tau*j/n; rr=radi*R.uniform(.83,1.15)*scale
                    vs.append((ox+math.cos(t)*rr,oy+math.sin(t)*rr,1+h*k+R.uniform(-.35,.35)))
            for k in range(4):
                for j in range(n):
                    a=k*n+j; b=k*n+(j+1)%n
                    mesh(mat(snow if k>1 else stone),[vs[a],vs[b],vs[b+n],vs[a+n]],[(0,1,2),(0,2,3)])
def lane():
    # cobbles along winding road and central courtyard, with uneven small stones joints
    for j in range(43):
        y=-3.1+j*.37
        for i in range(-10,11):
            x=i*.41+.12*math.sin(y*.4)+(j%2)*.19
            if abs(x)>2.3 and (y<1 or y>8): continue
            rock(mat(cobble),(x+R.uniform(-.045,.045),y+R.uniform(-.04,.04),.055),(R.uniform(.37,.43),R.uniform(.33,.39),R.uniform(.08,.14)),R.uniform(-.17,.17),8,.10)
    # bridge: repeated plank crossmembers, stone abutments, rope railing
    for j in range(13):
        y=-5.85+j*.255; z=.3+.30*math.sin(math.pi*j/12)
        box(mat(wood),(0,y,z),(2.8,.235,.14))
        for x in [-1.18,1.18]:
            box(iron[0],(x,y,z+.078),(.065,.06,.023))
    for x in [-1.43,1.43]:
        for y in [-5.9,-4.5,-3.1]:
            z=.35+.28*(1-abs(y+4.5)/1.4)
            box(mat(wood),(x,y,z+.5),(.15,.15,1))
            rock(mat(bronze),(x,y,z+1.03),(.22,.21,.09),n=6)
        for j in range(16):
            ya=-5.9+j*2.8/16; yb=ya+2.8/16
            def z(y): return 1.16+.23*math.sin(math.pi*(y+5.9)/2.8)-.13*abs(math.sin(math.pi*(y+5.9)/1.4))
            beam(mat(wood),(x,ya,z(ya)),(x,yb,z(yb)),.07,n=6)
def window(x,y,z,w=.60,h=.98):
    box(dark[0],(x,y,z),(w+.19,.09,h+.22))
    box(glass[1],(x,y-.07,z),(w,.035,h))
    for dx in (-w/2,0,w/2): box(mat(wood),(x+dx,y-.12,z),(.065,.085,h+.18))
    for dz in (-h/2,0,h/2): box(mat(wood),(x,y-.12,z+dz),(w+.15,.10,.07))
    rock(mat(stone),(x,y-.15,z-h/2-.10),(w+.27,.37,.14),n=8)
def lantern(x,y,z):
    # open-sided hexagonal brass cage with amber diffuser and hanging hooks
    for r,e in [(.16,z-.22),(.16,z+.20),(.10,z+.27)]:
        rock(mat(bronze),(x,y,e),(r*2,r*2,.065),n=6,rough=.01)
    rock(glass[0],(x,y,z),(.20,.20,.37),n=6,rough=.01)
    for i in range(6):
        a=math.tau*i/6; xx=x+.14*math.cos(a); yy=y+.14*math.sin(a)
        beam(iron[1],(xx,yy,z-.2),(xx,yy,z+.19),.037,n=6)
    beam(iron[0],(x,y,z+.26),(x,y,z+.45),.045,n=6)
def roof_panel(cx,cy,w,d,eave,rise,tiles):
    # each roof ridge runs along X, pitched along Y. Tile strips overlap, slightly curled edges.
    for side in (-1,1):
        slope=math.atan2(rise,d/2)
        y1=cy+side*(d/2+.25); z1=eave-.15
        # ridge to eave base
        vs=[(cx-w/2-.35,cy,eave+rise),(cx+w/2+.35,cy,eave+rise),(cx+w/2+.35,y1,z1),(cx-w/2-.35,y1,z1)]
        mesh(mat(tiles),vs if side>0 else list(reversed(vs)),[(0,1,2,3)])
        rows=math.ceil((d/2+.25)/.35); cols=math.ceil((w+.70)/.42)
        for r in range(rows):
            t=r/rows; t2=min(1,(r+1.19)/rows); y0=cy+side*(d/2+.25)*t; y2=cy+side*(d/2+.25)*t2
            za=eave+rise-(rise+.15)*t+.06; zb=eave+rise-(rise+.15)*t2+.06
            for i in range(cols):
                xa=cx-w/2-.35+i*(w+.7)/cols+(r%2)*.08; xb=min(cx+w/2+.35,xa+(w+.7)/cols-.021)
                if xb<=xa: continue
                dz=R.uniform(-.012,.018)
                v=[(xa,y0,za+dz),(xb,y0,za+dz),(xb-.015,y2,zb+dz+.025),(xa+.015,y2,zb+dz+.025),(xa+.05,y2+side*.018,zb+dz-.035),(xb-.05,y2+side*.018,zb+dz-.035)]
                mesh(mat(tiles),v,[(0,1,2,3),(3,2,5,4)] if side>0 else [(3,2,1,0),(4,5,2,3)])
        for x in (cx-w/2-.37,cx+w/2+.37):
            beam(mat(wood),(x,cy,eave+rise+.04),(x,y1,z1),.27,.20,n=6)
    for i in range(math.ceil((w+.7)/.32)):
        x=cx-w/2-.35+.16+i*.32
        rock(mat(tiles),(x,cy,eave+rise+.09),(.37,.34,.24),n=8,rough=.02)
def house(cx,cy,w,d,h,rise):
    front=cy-d/2; rear=cy+d/2
    box(mat(plaster),(cx,cy,h/2),(w,d,h))
    for x in (cx-w/2,cx+w/2):
        mesh(mat(plaster),[(x,front,h),(x,rear,h),(x,cy,h+rise)],[(0,1,2)] if x>cx else [(2,1,0)])
    # stone foundation irregular masonry
    for i in range(math.ceil(w/.54)):
        x=cx-w/2+.25+i*.54
        for row in range(2): rock(mat(stone),(x,front-.035,.15+row*.25),(.52,.28,.25),n=8,rough=.07)
    for side in (-1,1):
        x=cx+side*w/2
        for i in range(math.ceil(d/.5)):
            y=front+.25+i*.5
            for row in range(2): rock(mat(stone),(x,y,.15+row*.25),(.29,.48,.24),n=8,rough=.07)
    # main timber frame and chamfer highlights, framed plaster infill
    for y in [front-.07,rear+.07]:
        for i in range(4):
            x=cx-w/2+i*w/3
            beam(mat(wood),(x,y,.50),(x,y,h),.23,.20,n=4)
        for z in [.52,h*.57,h-.03]:
            beam(mat(wood),(cx-w/2-.05,y,z),(cx+w/2+.05,y,z),.24,.22,n=4)
        for dsgn in (-1,1):
            a=cx+dsgn*w*.49; b=cx+dsgn*w*.19
            beam(mat(wood),(a,y,.6),(b,y,h*.54),.16,.14)
    for x in (cx-w/2-.06,cx+w/2+.06):
        for y in [front,cy,rear]: beam(mat(wood),(x,y,.45),(x,y,h),.23,.19)
        beam(mat(wood),(x,front,h),(x,rear,h),.19)
        beam(mat(wood),(x,front,h),(x,cy,h+rise),.18)
        beam(mat(wood),(x,rear,h),(x,cy,h+rise),.18)
        beam(mat(wood),(x,cy,h),(x,cy,h+rise),.18)
    # carved door, planks, metal hinges, steps, windows 
    dx=cx
    box(dark[0],(dx,front-.14,.99),(.98,.13,1.89))
    for i in range(5):
        box(mat(wood),(dx-.36+i*.18,front-.20,1.0),(.173,.08,1.82))
    for z in [.52,1.4]: box(iron[0],(dx,front-.26,z),(.79,.04,.075))
    ring(bronze[1],(dx+.32,front-.285,1.0),.078,.025)
    for s in (-1,1): box(mat(wood),(dx+s*.50,front-.18,1.0),(.16,.20,1.97))
    beam(mat(wood),(dx-.53,front-.21,1.98),(dx+.53,front-.21,1.98),.18,.20)
    rock(mat(stone),(dx,front-.43,.19),(1.25,.65,.22),n=8)
    for s in (-1,1):
        window(cx+s*w*.285,front-.035,h*.43,.70,.95)
        if h>3.2: window(cx+s*w*.23,front-.035,h*.78,.54,.73)
    # side-wall window and wood braces, seam-covered awnings, layered fascia.
    for s in (-1,1):
        x=cx+s*(w/2+.08)
        for y in [cy-d*.29,cy+d*.24]:
            box(dark[0],(x,y,h*.49),(.10,.84,.91))
            box(glass[1],(x+s*.065,y,h*.49),(.045,.63,.73))
            for dY in (-.34,0,.34): box(mat(wood),(x+s*.10,y+dY,h*.49),(.11,.065,.84))
            for dz in (-.38,0,.38): box(mat(wood),(x+s*.10,y,h*.49+dz),(.12,.79,.06))
            rock(stone[2],(x+s*.13,y,h*.49-.47),(.35,.94,.16),n=8,rough=.02)
        for y in [front+.20,rear-.20]:
            beam(mat(wood),(x,y,.58),(x,cy,h*.57),.15,.17)
    roof_panel(cx,cy,w,d,h,rise,tile)
    # curved or sloped porch at main entrance, projecting into street
    porch=front-.82; eave=2.30
    for s in (-1,1):
        x=cx+s*.78
        beam(mat(wood),(x,porch,.22),(x,porch,eave),.16,.14,n=6)
        beam(mat(wood),(x,porch,eave-.42),(x-s*.35,porch,eave-.06),.13,.12,n=6)
    # twelve individually weathered awning slats
    for j in range(7):
        xx=cx-.88+j*.28
        mesh(mat(tile),[(xx,front+.03,eave+.38),(xx+.265,front+.03,eave+.38),(xx+.265,porch-.2,eave),(xx,porch-.2,eave)],[(3,2,1,0)])
        box(mat(wood),(xx+.13,porch-.20,eave-.035),(.24,.14,.12))
    beam(mat(wood),(cx-.94,porch-.12,eave-.10),(cx+.94,porch-.12,eave-.10),.18,.15,n=6)
    # ornamental carved gable plaque
    ring(bronze[0],(cx,front-.14,h-.18),.22,.029,n=16)
    beam(bronze[1],(cx-.18,front-.18,h-.18),(cx+.18,front-.18,h-.18),.035,n=4)
    # capped flue and chimney blocks
    chx=cx+w*.31; chy=cy+.35; base=h+rise*.56
    for i in range(6): rock(mat(stone),(chx,chy,base+i*.23),(.63,.54,.24),n=8,rough=.04)
    box(stone[2],(chx,chy,base+1.29),(.82,.72,.16)); box(dark[0],(chx,chy,base+1.38),(.46,.37,.055))
    # window boxes with sprouting leaves
    for s in (-1,1):
        x=cx+s*w*.285; y=front-.35; z=h*.43-.67
        box(mat(wood),(x,y,z),(.94,.37,.26))
        for j in range(9):
            a=x+R.uniform(-.41,.41); b=y+R.uniform(-.13,.13)
            beam(mat(herbs),(a,b,z+.1),(a+R.uniform(-.09,.09),b,z+R.uniform(.25,.40)),.035,n=5)
            rock(mat(flowers),(a,b,z+.33),(.10,.12,.11),n=6)
    lantern(cx+.77,front-.25,1.72)
def gate():
    # Gothic dry-stone arch rising behind central altar; separate voussoirs with ornament.
    y=9.0; cx=0; Rr=1.72; inner=1.18; spring=2.30
    for s in (-1,1):
        x=s*1.45
        for j in range(8):
            rock(mat(stone),(x,y,.22+j*.29),(.72,.98,.30),n=8,rough=.05)
        for z in [.27,1.97,2.28]: rock(stone[2],(x,y,z),(.91,1.22,.18),n=8,rough=.01)
        # buttress and inset carved brass vertical details 
        for j in range(6):
            rock(mat(stone),(s*2.0,y+.16,.18+j*.32),(1.0-j*.095,1.15-j*.10,.36),n=7,rough=.03)
        x=s*1.46; yy=y-.54
        beam(bronze[1],(x,yy,.5),(x,yy,1.95),.07,n=6)
        for z in [.78,1.46,1.87]:
            ring(bronze[1],(x,yy-.02,z),.12,.025,n=12)
    for j in range(13):
        a=.018+math.pi*j/13; b=math.pi*(j+1)/13-.018
        profile=[(math.cos(a)*inner,spring+math.sin(a)*inner),(math.cos(a)*Rr,spring+math.sin(a)*Rr),(math.cos(b)*Rr,spring+math.sin(b)*Rr),(math.cos(b)*inner,spring+math.sin(b)*inner)]
        pts=[(x,Y,z) for Y in [y-.49,y+.49] for x,z in profile]
        mesh(mat(stone),pts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    # four concentric inner trim bands, with radial sigils
    for rad in [1.12,1.20,1.61]:
        for j in range(22):
            a=j*math.pi/22; b=(j+1)*math.pi/22
            beam(bronze[0],(rad*math.cos(a),y-.52,spring+rad*math.sin(a)),(rad*math.cos(b),y-.52,spring+rad*math.sin(b)),.045,n=5)
    for s in (-1,1):
        lantern(s*2.04,y-.7,1.82)
    for j in range(4):
        rock(mat(stone),(0,y-.47-j*.40,.20-j*.048),(3.7+j*.25,.50,.28-j*.03),n=10,rough=.02)
    # faint cobalt aperture: deep stone tunnel, not a solid glowing wall
    box(dark[0],(0,y+1.65,1.60),(2.45,.15,3.3))
    for j in range(5):
        for s in [-1,1]:
            rock(mat(stone),(s*1.22,y+.22+j*.30,1.55),(.35,.35,3.0),n=6)
    # focal ruby ward on carved pedestal in courtyard
    for z,r,h in [(.18,.68,.32),(.40,.51,.16),(.78,.33,.65),(1.17,.48,.14),(1.30,.55,.12)]:
        rock(stone[2],(0,4,z),(r*2,r*2,h),n=8,rough=.01)
    for i in range(8):
        a=math.tau*i/8
        x=.41*math.cos(a); yy=4+.41*math.sin(a)
        beam(bronze[1],(x,yy,1.35),(x*.66,4+(yy-4)*.66,1.92),.07,n=6)
    em=palette('ward_heart',[(.65,.019,.034),(.94,.11,.06),(.38,.016,.035),(.86,.045,.012)],.22,.42,.20)
    # hand-cut crown and pavilion facets, with jagged secondary mineral needles.
    def jewel(x,y,z,r,h):
        pts=[(x,y,z+h*.5)]
        for rad,height in [(r*.71,h*.27),(r,0),(r*.68,-h*.18)]:
            for j in range(8):
                a=math.tau*j/8;pts.append((x+rad*math.cos(a),y+rad*math.sin(a),z+height))
        pts.append((x,y,z-h*.5))
        for j in range(8):
            a=j;b=(j+1)%8
            mesh(mat(em),[pts[0],pts[1+a],pts[1+b]],[(0,1,2)])
            for k in range(2):
                i=1+k*8
                mesh(mat(em),[pts[i+a],pts[i+8+a],pts[i+8+b],pts[i+b]],[(0,1,2),(0,2,3)])
            mesh(mat(em),[pts[-1],pts[17+b],pts[17+a]],[(0,1,2)])
    jewel(0,4,1.72,.22,.69)
    for j in range(5):
        a=math.tau*j/5; jewel(.22*math.cos(a),4+.22*math.sin(a),1.47,.075,.28)
    for i in range(8):
        a=math.tau*i/8
        r=.30; x=r*math.cos(a);yy=4+r*math.sin(a)
        beam(bronze[0],(x,yy,.48),(x,yy,1.11),.052,n=6)
    for rad in [0.68,1.11,1.23]:
        ring(bronze[0],(0,4,.16),rad,.038,normal='z',n=44)
    # glowing cyan inlaid ward sigil beyond the entrance, carved threshold.
    teal=palette('ancient_ward',[(.06,.62,.63),(.09,.38,.54)],.31,.22,1.3)
    for rad in [.64,.79,.97]:
        ring(teal[0],(0,y+1.44,2.0),rad,.03,n=36)
    for j in range(8):
        a=math.tau*j/8
        a2=math.tau*(j+3)/8
        beam(teal[1],(.67*math.cos(a),y+1.43,2+.67*math.sin(a)),(.67*math.cos(a2),y+1.43,2+.67*math.sin(a2)),.028,n=5)
    # moss and creeping stems near the arch foot. No foliage hanging in the walk path.
    for s in (-1,1):
        for j in range(25):
            x=s*(1.85+R.uniform(0,.36));yy=y-.55+R.uniform(-.11,.10);z=R.uniform(.28,2.85)
            a=R.uniform(-1.0,1.0)
            beam(mat(herbs),(x,yy,z),(x+.1*a,yy-.08,z+.21),.026,n=5)
            rock(mat(leaf),(x+.10*a,yy-.07,z+.12),(.18,.08,.14),n=6,rough=.16)
def foliage_ball(x,y,z,s,pal):
    # triangulated irregular broad foliage clusters with facet color variation
    n=9; vs=[(x,y,z+s*.75),(x,y,z-s*.62)]
    for lat,hh,scale in [(1,.31,.72),(2,-.08,1),(3,-.38,.78)]:
        for j in range(n):
            a=math.tau*(j+.35*(lat%2))/n; r=R.uniform(.85,1.15)*s*scale
            vs.append((x+math.cos(a)*r,y+math.sin(a)*r,z+hh*s+R.uniform(-.11,.11)*s))
    for j in range(n):
        mesh(mat(pal),[vs[0],vs[2+j],vs[2+(j+1)%n]],[(0,1,2)])
        mesh(mat(pal),[vs[1],vs[2+2*n+(j+1)%n],vs[2+2*n+j]],[(0,1,2)])
    for k in range(2):
        for j in range(n):
            a=2+k*n+j;b=2+k*n+(j+1)%n
            mesh(mat(pal),[vs[a],vs[a+n],vs[b],vs[b+n]],[(0,1,2),(2,1,3)])
def tree(x,y,h,pal):
    trunk=[(x,y,.03),(x+.10,y+.07,h*.28),(x-.12,y+.18,h*.55),(x+.16,y+.20,h*.84)]
    for i in range(3): beam(mat(wood),trunk[i],trunk[i+1],h*(.13-.025*i),n=7,r2=.71)
    for i in range(7):
        a=math.tau*i/7+R.uniform(-.2,.2); mid=(x+math.cos(a)*h*.25,y+math.sin(a)*h*.25,h*R.uniform(.60,.76))
        end=(mid[0]+math.cos(a)*h*.16,mid[1]+math.sin(a)*h*.16,mid[2]+h*.10)
        beam(mat(wood),trunk[1+i%2],mid,h*.043,n=6,r2=.65); beam(mat(wood),mid,end,h*.027,n=5,r2=.45)
        # Shelved canopy lobes and secondary clusters produce a broken organic silhouette.
        for l in range(5):
            a2=a+l*1.78; rr=h*R.uniform(.025,.12)
            ex=end[0]+math.cos(a2)*rr; ey=end[1]+math.sin(a2)*rr; ez=end[2]+h*R.uniform(-.065,.075)
            foliage_ball(ex,ey,ez,h*R.uniform(.08,.14),pal)
            for q in range(3):
                aa=a2+q*2.09; r2=h*.105
                foliage_ball(ex+math.cos(aa)*r2,ey+math.sin(aa)*r2,ez+h*R.uniform(-.03,.07),h*R.uniform(.045,.08),pal)
    for j in range(8):
        a=math.tau*j/8
        foliage_ball(x+.12+math.cos(a)*h*.13,y+.19+math.sin(a)*h*.13,h*R.uniform(.88,1.00),h*R.uniform(.085,.155),pal)
def scatter():
    for x,y,h,pal in [(-8,-1,5.1,goldleaf),(7,-.5,4.7,goldleaf),(-9,8,5.8,leaf),(9,10,6.3,leaf),(-6,12,5.6,leaf),(5,15,5.8,leaf),(-12,5,6,leaf),(12,4,6,leaf),(-7,-8,4.7,leaf),(6,-9,4.8,leaf)]:
        tree(x,y,h,pal)
    for i in range(20): tree(R.uniform(-19,19),R.uniform(15,21),R.uniform(3.2,5.8),leaf)
    # grasses, stone edgings and wild plants, clustered out of path
    for _ in range(380):
        x=R.uniform(-14,14); y=R.uniform(-14,16)
        if abs(x)<3 or -5.9<y<-3 or (abs(x)<8 and 1<y<7): continue
        for j in range(3):
            a=R.random()*math.tau; h=R.uniform(.12,.32)
            xx=x+math.cos(a)*.10; yy=y+math.sin(a)*.10
            mesh(mat(herbs),[(x-.03,y,0),(x+.03,y,0),(xx,yy,h)],[(0,1,2)])
        if R.random()<.11: rock(mat(stone),(x,y,.10),(.42,.30,.24),R.random(),n=7)
    for j in range(220):
        x=R.uniform(-10,10);y=R.uniform(-2.8,11)
        if abs(x)>3 and 1<y<7: continue
        theta=R.random()*math.tau; a=.13*math.cos(theta); b=.13*math.sin(theta); z=.11
        mesh(mat(goldleaf),[(x-a,y-b,z),(x+b*.44,y-a*.44,z+.016),(x+a,y+b,z+.025),(x-b*.44,y+a*.44,z+.014)],[(0,1,2),(0,2,3)])
    # crafted objects by smith: crates, barrels
    for x,y in [(-3.3,.9),(-3.7,.4),(3.6,3.7),(4.3,3.35),(-6,-.5)]:
        for j in range(5): box(mat(wood),(x,y-.32+j*.14,.41),(.73,.131,.72))
        for z in [.12,.67]: box(mat(wood),(x,y-.40,z),(.78,.10,.12))
        beam(mat(wood),(x-.36,y-.45,.13),(x+.36,y-.45,.70),.11,.10)
    for x,y in [(-4.3,1.0),(3.3,5.1),(4.0,5.5),(-8.0,4.2)]:
        n=12; vs=[]
        for z,r in [(0,.28),(.15,.32),(.51,.36),(.86,.30),(.99,.28)]:
            for j in range(n):
                a=math.tau*j/n; vs.append((x+r*math.cos(a),y+r*math.sin(a),z))
        for j in range(n):
            for k in range(4):
                a=k*n+j;b=k*n+(j+1)%n
                mesh(wood[j%len(wood)],[vs[a],vs[b],vs[b+n],vs[a+n]],[(0,1,2,3)])
        for z,r in [(.17,.33),(.78,.33)]:
            for j in range(n): 
                a=math.tau*j/n;b=math.tau*(j+1)/n
                beam(iron[1],(x+r*math.cos(a),y+r*math.sin(a),z),(x+r*math.cos(b),y+r*math.sin(b),z),.08,.07,n=4)
        rock(mat(wood),(x,y,1.0),(.58,.58,.05),n=12,rough=.02)
    # Alchemist's outdoor workbench: shaped trestles, planked top, satchels, glass bottles and flowers.
    bx,by=-3.2,6.5
    for x in (bx-.65,bx+.65):
        for sy in (-1,1):
            beam(mat(wood),(x,by+sy*.36,.06),(x,by+sy*.26,1.00),.17,.14,n=6)
        beam(wood[2],(x,by-.38,.39),(x,by+.38,.39),.14,.11,n=5)
    for j in range(5):
        box(mat(wood),(bx,by-.33+j*.165,1.02),(1.75,.153,.15))
    for j in range(5):
        x=bx-.65+j*.26; yy=by+.06*math.sin(j); r=.085+R.random()*.04; h=.24+R.random()*.24
        rock(mat(herbs if j%2 else flowers),(x,yy,1.13+h*.34),(r*2,r*2,h*.7),n=10,rough=.015)
        rock(bronze[0],(x,yy,1.13+h*.82),(r*.8,r*.8,h*.33),n=8,rough=0)
        box(wood[2],(x,yy,1.13+h),(r*.84,r*.84,.065))
    # Cloth and bound field journal
    box(rust[1],(bx+.54,by-.15,1.11),(.44,.32,.025),.15)
    box(wood[2],(bx+.56,by-.12,1.135),(.29,.24,.047),.19)
    box(plaster[2],(bx+.56,by-.12,1.16),(.26,.21,.025),.19)
    # ceremonial banners, folds shaped in mesh
    for s in (-1,1):
        x=s*2.4; y=7.35
        beam(mat(wood),(x,y,0),(x,y,3.4),.13,n=8); beam(bronze[1],(x-.48,y,3.37),(x+.48,y,3.37),.075,n=6)
        vs=[]
        for row in range(9):
            for col in range(10):
                u=col/9; v=row/8
                vs.append((x+(u-.5)*.68,y+.08*math.sin(u*math.tau*2+v*.8),3.36-v*(1.38+.25*(1-abs(u-.5)*2))))
        for row in range(8):
            for col in range(9):
                a=row*10+col; mesh(rust[(col//3)%3],[vs[a],vs[a+1],vs[a+11],vs[a+10]],[(0,1,2,3)])
        # small emblem inscribed in gold
        ring(bronze[1],(x,y-.11,2.80),.20,.034,n=18)
        beam(bronze[1],(x,y-.13,2.59),(x,y-.13,3.00),.037,n=4)
terrain(); lane()
house(-5.5,3.9,4.65,4.0,3.7,1.92)
house(5.7,6.4,4.8,4.0,3.25,1.85)
house(-6.3,10.1,4.4,3.5,2.9,1.56)
gate(); scatter()
# Authored tileable procedural albedo maps. Layer fine grain over broad staining, never random
# per-pixel sparkle. UVs are planar world projections, so size stays consistent across modules.
N=256
Y,X=np.mgrid[0:N,0:N]/N
rng=np.random.default_rng(60)
def cloudy(freq_x,freq_y):
    noise=rng.normal(size=(N,N))
    kx=np.fft.fftfreq(N)*N; ky=kx[:,None]
    filt=np.exp(-.5*((kx/freq_x)**2+(ky/freq_y)**2))
    z=np.real(np.fft.ifft2(np.fft.fft2(noise)*filt)); return z/max(z.std(),1e-6)
lo=cloudy(3,3); med=cloudy(12,12); fine=cloudy(55,55)
woodgrain=np.sin(2*np.pi*(18*X+.60*cloudy(2,1)))+.45*cloudy(45,3)
def png(path,rgb):
    def chunk(k,d): return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
    with open(path,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',N,N,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+row.tobytes() for row in rgb),6))+chunk(b'IEND',b''))
texdir=os.path.join(os.path.dirname(__file__),'textures'); os.makedirs(texdir,exist_ok=True)
def texify(name,ob):
    if not name.startswith(('slate_','weathered_','lime_','split_','copper_','earth_','forest_','autumn_','oxblood_')): return
    m=ob.data.materials[0]; b=m.node_tree.nodes.get('Principled BSDF'); color=np.array(b.inputs['Base Color'].default_value[:3])
    if name.startswith('split_'): pattern=.12*lo+.085*woodgrain+.035*med
    elif name.startswith('lime_'): pattern=.12*lo+.06*med+.022*fine
    elif name.startswith('oxblood_'): pattern=.055*lo+.03*np.sin(X*2*np.pi*54)*np.sin(Y*2*np.pi*54)
    else: pattern=.095*lo+.07*med+.028*fine
    rgb=np.clip(color[None,None,:]*(1+pattern[:,:,None]),0,1)
    rgb=np.where(rgb<=.0031308,12.92*rgb,1.055*np.power(rgb,1/2.4)-.055)
    path=os.path.join(texdir,name+'.png'); png(path,np.uint8(np.clip(rgb*255+.5,0,255)))
    im=bpy.data.images.load(path,check_existing=True); im.pack()
    node=m.node_tree.nodes.new('ShaderNodeTexImage'); node.image=im; node.interpolation='Linear'; node.extension='REPEAT'
    m.node_tree.links.new(node.outputs['Color'],b.inputs['Base Color']); b.inputs['Base Color'].default_value=(1,1,1,1)
    uv=ob.data.uv_layers.new(name='UVMap')
    for poly in ob.data.polygons:
        n=poly.normal; i=max(range(3),key=lambda i:abs(n[i])); a,c=[j for j in range(3) if j!=i]
        for loop in poly.loop_indices:
            co=ob.data.vertices[ob.data.loops[loop].vertex_index].co
            uv.data[loop].uv=(co[a]*.55,co[c]*.55)
# Make one mesh per material, glTF-friendly flat facets.
for name,(vs,fs) in P.items():
    if not fs: continue
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    ob.data.materials.append(bpy.data.materials[name])
    # two-sided material except actual solids, so foliage/banners are not invisible
    ob.data.materials[0].use_backface_culling=False
    texify(name,ob)
    ob.select_set(True)
bpy.ops.export_scene.gltf(filepath=os.path.join(os.path.dirname(__file__),'village.glb'),export_format='GLB',export_materials='EXPORT',export_yup=True,export_apply=True)
print('TOTAL vertices',sum(len(v) for v,f in P.values()),'faces',sum(len(f) for v,f in P.values()))
