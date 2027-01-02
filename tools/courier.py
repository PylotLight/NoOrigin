"""Build No Origin's Ash courier with Blender 4.3+ (5.3 preferred). Units are metres, -Y is front.
Run from the project root with sh tools/courier.sh. No scene or downloaded art required.
"""
from math import sin, cos, pi, tau, radians
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector as V

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
mesh = bpy.data.meshes.new("Ash • fitted clothes")
hero = bpy.data.objects.new("Ash", mesh)
scene.collection.objects.link(hero)
arm = bpy.data.armatures.new("Courier")
rig = bpy.data.objects.new("Courier", arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')


def bone(name, parent, a, b):
    joint = arm.edit_bones.new(name)
    joint.head, joint.tail = a, b
    if parent:
        joint.parent = arm.edit_bones[parent]


bone("Hips", "", (0, 0, .845), (0, 0, .965))
bone("Spine", "Hips", (0, 0, .965), (0, 0, 1.11))
bone("Chest", "Spine", (0, 0, 1.11), (0, 0, 1.296))
bone("Neck", "Chest", (0, 0, 1.296), (0, -.012, 1.36))
bone("Head", "Neck", (0, -.012, 1.36), (0, -.012, 1.64))
sides = ((1, "Left"), (-1, "Right"))
for d, s in sides:
    bone(s+"Shoulder", "Chest", (.048*d, 0, 1.265), (.193*d, 0, 1.255))
    bone(s+"UpperArm", s+"Shoulder", (.193*d, 0, 1.255), (.467*d, .015, 1.25))
    bone(s+"LowerArm", s+"UpperArm", (.467*d, .015, 1.25), (.717*d, 0, 1.25))
    bone(s+"Hand", s+"LowerArm", (.717*d, 0, 1.25), (.845*d, 0, 1.25))
    bone(s+"UpperLeg", "Hips", (.095*d, 0, .838), (.103*d, -.027, .455))
    bone(s+"LowerLeg", s+"UpperLeg", (.103*d, -.027, .455), (.106*d, 0, .095))
    bone(s+"Foot", s+"LowerLeg", (.106*d, 0, .095), (.106*d, -.14, .047))
    bone(s+"Toes", s+"Foot", (.106*d, -.14, .047), (.106*d, -.218, .047))
# Both scarf tails exist in both outfit variants. Their independent bone
# chains survive Bones adoption and use its named `scarf` spring solver.
# Keep all existing humanoid joint names and parent relationships unchanged.
def scarf_point(i, d, t):
    return (d*(.038+.096*t+.03*sin(5*t)),
            .138+.129*t+.034*sin(pi*t),
            1.28-(.43-.10*i)*t)

for i,d in enumerate([-1,1]):
    chain_t = (0,.25,.54,.85,1)
    for j,(start,stop) in enumerate(zip(chain_t,chain_t[1:])):
        bone(f"scarf_{i}_{j}", "Chest" if j == 0 else f"scarf_{i}_{j-1}",
             scarf_point(i,d,start), scarf_point(i,d,stop))

bpy.ops.object.mode_set(mode='OBJECT')
hero.parent = rig
hero.modifiers.new("Skin", 'ARMATURE').object = rig
groups = {b.name: hero.vertex_groups.new(name=b.name) for b in arm.bones}
palette = {
    "night": "252237", "indigo": "39354c", "fold": "2a273e", "edge": "575065",
    "ink": "171325", "scarf": "ce3329", "lining": "822031", "scarlet": "f15b36",
    "brass": "d99448", "gold": "ffce78", "buckle": "764438",
    "leather": "653832", "saddle": "995038", "boot": "402938", "sole": "241c2d",
    "Skin": "f7bc8d", "warm": "c67759", "lip": "854638",
    "Hair": "ffefd5", "honey": "d99866", "silver": "e6c7ac",
    "Mantle": "363654", "MantleHem": "bb7951", "MantleFold": "272540",
    "Eye": "fff1dc", "iris": "34847f", "shine": "fff9e9"
}
for name, code in palette.items():
    m = bpy.data.materials.new(name)
    rgb = [int(code[i:i+2], 16)/255 for i in (0, 2, 4)]
    m.diffuse_color = [((x+.055)/1.055)**2.4 for x in rgb]+[1]
    m.metallic, m.roughness = (.57, .34) if name in ("gold", "brass") else (0, .78)
    m.use_nodes = True  # explicit for Blender 4.x and 5.x
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = m.diffuse_color
    bsdf.inputs["Metallic"].default_value = m.metallic
    bsdf.inputs["Roughness"].default_value = m.roughness
    m.use_backface_culling = True
    mesh.materials.append(m)

vertices, faces, colors, weights = [], [], [], []


def mix(a, b, w):
    w = min(1, max(0, w))
    return {a: 1-w, b: w}


def vertex(p, skin):
    vertices.append(tuple(p))
    w = skin(*p) if callable(skin) else skin
    weights.append({w: 1} if isinstance(w, str) else w)
    return len(vertices)-1


def face(indices, mat):
    faces.append(tuple(indices))
    colors.append(mesh.materials.find(mat))


def loft(rows, mat, skin, caps=True):
    loops = [[vertex(p, skin) for p in row] for row in rows]
    for r, (a, b) in enumerate(zip(loops, loops[1:])):
        for j in range(len(a)):
            face((a[j-1], a[j], b[j], b[j-1]), mat(r, j) if callable(mat) else mat)
    if caps:
        face(loops[0][::-1], mat(0, 0) if callable(mat) else mat)
        face(loops[-1], mat(len(loops)-2, 0) if callable(mat) else mat)


def rings(profile, mat, skin, x=0, y=0, n=24, shape=None):
    rows = []
    for z, a, b, *shift in profile:
        row = []
        for j in range(n):
            t = j*tau/n
            p = (x+a*sin(t), y-b*cos(t)+(shift[0] if shift else 0), z)
            row.append(shape(*p, t) if shape else p)
        rows.append(row)
    loft(rows, mat, skin)


def oval(c, radius, mat, skin, tilt=0, n=14):
    a, b, h = radius
    rows = []
    for r in range(9):
        lat = (r/8-.5)*3.08
        row = []
        for j in range(n):
            t = j*tau/n
            x, y, z = a*sin(t)*cos(lat), -b*cos(t)*cos(lat), h*sin(lat)
            row.append((c[0]+x*cos(tilt)-z*sin(tilt), c[1]+y, c[2]+x*sin(tilt)+z*cos(tilt)))
        rows.append(row)
    loft(rows, mat, skin)


def cord(path, radius, mat, skin, n=8, loop=False):
    pts = [V(p) for p in path]
    rings = []
    for j, p in enumerate(pts):
        axis = (pts[(j+1) % len(pts) if loop else min(j+1, len(pts)-1)] -
                pts[j-1 if j or loop else 0]).normalized()
        if j == 0:
            side = axis.orthogonal().normalized()
        side = (side-axis*side.dot(axis)).normalized()
        up = axis.cross(side)
        w = radius[j] if isinstance(radius, list) else radius
        rings.append([p+w*(side*cos(i*tau/n)+up*sin(i*tau/n)) for i in range(n)])
    if loop:
        rings.append(rings[0])
    loft(rings, mat, skin, not loop)


def patch(outline, mat, skin, thick=.004):
    loft([outline, [(x, y+thick, z) for x, y, z in outline]], mat, skin)


def trunk(x, y, z):
    if z < 1.04:
        return mix("Hips", "Spine", (z-.86)/.18)
    return mix("Spine", "Chest", (z-1.04)/.16)


# Only sew the visible surfaces. No second skin inside the sleeves or boots.
rings([(.79,.159,.124),(.91,.147,.111),(.982,.147,.106),(1.054,.16,.114),
       (1.135,.192,.134),(1.21,.208,.13),(1.265,.198,.11),(1.304,.103,.085)],
      "indigo", trunk, n=32)
rings([(1.23,.09,.076),(1.385,.077,.068)], "Skin", "Neck")
for d,s in sides:
    def leg(x, y, z):
        if z < .24:
            return mix(s+"Foot", s+"LowerLeg", (z-.075)/.102)
        return mix(s+"LowerLeg", s+"UpperLeg", (z-.382)/.15)
    x = d*.106
    rings([(.255,.064,.069),(.375,.075,.078,-.02),(.447,.074,.081,-.028),
           (.49,.084,.091,-.022),(.612,.098,.102,-.01),(.78,.099,.108),(.86,.091,.089)],
          "fold", leg, x)
    rings([(.005,.084,.154,-.06),(.017,.093,.16,-.06),(.044,.092,.158,-.06),
           (.056,.085,.153,-.06),(.089,.081,.143,-.06),(.134,.072,.093,-.026),
           (.155,.073,.076),(.19,.071,.073),(.278,.085,.085,-.01),(.34,.084,.089,-.014)],
          lambda j,_: "sole" if j<3 else "boot", leg, x)
    for z, w, depth, mat in ((.143,.026,.082,"leather"),(.29,.058,.094,"leather"),(.346,.012,.096,"brass")):
        rings([(z,depth,depth),(z+w,depth+.003,depth+.003)],mat,leg,x,-.012,16)
    oval((x+d*.069,-.078,.307),(.018,.012,.024),"brass",leg)
    def sleeve(x,y,z):
        u = abs(x)
        if u < .29:
            return mix(s+"Shoulder", s+"UpperArm", (u-.142)/.115)
        if u < .6:
            return mix(s+"UpperArm", s+"LowerArm", (u-.407)/.125)
        return mix(s+"LowerArm", s+"Hand", (u-.672)/.079)
    def cuff(prof, color):
        loft([[(d*u, .014*max(0,1-abs(u-.46)*4)+w*cos(i*tau/16),
                1.25+h*sin(i*tau/16)) for i in range(16)] for u,w,h in prof], color, sleeve)
    cuff([(.128,.093,.081),(.175,.108,.101),(.227,.097,.099),(.29,.084,.083),
          (.4,.074,.068),(.452,.069,.073),(.485,.078,.079),(.524,.073,.072),
          (.56,.063,.066),(.69,.05,.05),(.74,.047,.045)],"indigo")
    cuff([(.151,.105,.092),(.207,.114,.114),(.267,.109,.108),(.292,.103,.102),
          (.301,.104,.103)],lambda j,_: "brass" if j==3 else "night")
    cuff([(.516,.083,.083),(.551,.082,.081),(.56,.079,.08),(.663,.058,.056),
          (.686,.062,.059),(.70,.058,.056)],lambda j,_: ["leather","brass","boot","saddle","brass"][j])
    cuff([(.674,.05,.051),(.734,.052,.052),(.772,.057,.062),(.819,.054,.062),(.84,.04,.039)],"boot")
    for i in range(4):
        oval((.797*d,-.039,1.202+i*.03),(.043,.029,.019),"leather",s+"Hand",n=10)
    oval((.77*d,-.054,1.274),(.049,.026,.024),"saddle",s+"Hand",-.42*d)

# Flared split panels: a raised front frees the knees and each half follows its thigh.
def skirt(x,y,z):
    follow = min(.72,max(0,(.89-z)*2.1))
    left = max(0,min(1,.5+6*x))
    return {"Hips":1-follow, "LeftUpperLeg":left*follow, "RightUpperLeg":(1-left)*follow}


def pleat(x,y,z,t):
    f = min(1,max(0,(.91-z)/.36))
    fold = 1+f*(.032*cos(t*10)+.018*sin(t*6))
    return (x*fold,y*fold,z+f*(.045*cos(t)+.125*max(0,cos(t))**14+.012*sin(5*t)))


rings([(.515,.274,.231),(.528,.271,.23),(.54,.268,.229),(.58,.256,.215),
       (.685,.224,.187),(.805,.184,.151),(.902,.155,.119)],
      lambda j,i: ("night" if j==0 else "brass" if j==1 else "fold" if i%8 in (0,1) else "indigo"),
      skirt, n=48,shape=pleat)
rings([(.874,.177,.146),(.884,.175,.143),(.948,.166,.132),(.96,.166,.133)],
      lambda j,_:"leather" if j==1 else "saddle",trunk,shape=lambda x,y,z,t:(x,y,z+.024*sin(t)))
oval((-.018,-.144,.914),(.052,.016,.043),"brass",trunk)
oval((-.018,-.157,.914),(.035,.009,.027),"boot",trunk)
cord([(-.038,-.166,.914),(.017,-.166,.914)],.005,"gold",trunk)
# Cross-body baldric and the dispatch case, offset from the lantern.
cord([(.148,-.082,1.26),(.071,-.14,1.167),(-.02,-.13,1.086),(-.128,-.089,.959)],
     .025,"leather",trunk,10)
for x,y,z in [(.033,-.161,1.13),(.068,-.158,1.166)]:
    oval((x,y,z),(.01,.008,.01),"gold",trunk)
rings([(.748,.065,.049),(.759,.087,.055),(.889,.088,.061),(.916,.074,.051)],"saddle","Hips",-.164,-.089,10)
rings([(.81,.089,.062),(.87,.093,.064),(.923,.081,.059)],"leather","Hips",-.166,-.094,10)
oval((-.166,-.157,.83),(.018,.007,.022),"gold","Hips")

# Hood opening is a pointed arch in the XZ plane. The crown slopes into a
# deep overhang and the second, inset lip shades the sides of the face.
def hood(a,b,y,z):
    row = []
    for i in range(36):
        t = tau*i/36
        row.append((a*sin(t), y-.073*cos(t)+.016*abs(sin(t)),
                    z+b*cos(t)+.023*max(0,cos(t))**8))
    return row


loft([hood(*p) for p in [(.05,.07,.194,1.424),(.157,.184,.145,1.46),
      (.203,.213,.059,1.468),(.207,.214,-.048,1.471),(.20,.209,-.103,1.479),
      (.193,.204,-.115,1.48),(.183,.196,-.116,1.48),(.18,.185,-.098,1.48),
      (.164,.17,-.046,1.48)]],
      lambda j,_: ["fold","night","night","indigo","edge","brass","boot","ink"][j],"Head")
rings([(1.335,.037,.064,-.06),(1.368,.085,.10,-.047),(1.413,.124,.121,-.038),
       (1.491,.141,.13,-.029),(1.56,.14,.127,-.024),(1.62,.102,.096,-.016),
       (1.649,.05,.05,-.012)], "Skin","Head",n=32)
for d,_ in sides:
    def cheek(x,z,offset=0):
        return (d*x,-.164+.40*x*x/.139+offset,z)
    def detail(points,col,offset):
        patch([cheek(x,z,offset) for x,z in points],col,"Head",.002)
    detail([(.019,1.469),(.095,1.487),(.084,1.442),(.044,1.438)],"ink",-.002)
    detail([(.025,1.464),(.089,1.477),(.081,1.445),(.044,1.442)],"Eye",-.005)
    oval(cheek(.057,1.458,-.009),(.016,.009,.019),"iris","Head")
    oval(cheek(.056,1.462,-.016),(.009,.005,.014),"ink","Head")
    oval(cheek(.051,1.467,-.021),(.004,.003,.004),"shine","Head",n=8)
    detail([(.017,1.486),(.079,1.51),(.103,1.507),(.076,1.499),(.021,1.477)],"ink",-.006)
    cord([cheek(.022,1.468,-.012),cheek(.066,1.479,-.013),cheek(.101,1.486,-.01)],
         [.003,.005,.001],"ink","Head")
patch([(-.008,-.16,1.425),(.002,-.177,1.438),(.013,-.161,1.424)],"warm","Head")
cord([(-.026,-.161,1.397),(.003,-.163,1.396),(.023,-.161,1.4)],[.001,.003,.001],"lip","Head")

# Swept forelocks, tapered in three dimensions rather than alpha cards.
def lock(path, widths, color):
    rows = []
    for (x,y,z),w in zip(path,widths):
        rows.append([(x+w*cos(j*tau/9), y+.42*w*sin(j*tau/9), z) for j in range(9)])
    loft(rows,color,"Head")


for d,_ in sides:
    lock([(.113*d,-.09,1.576),(.136*d,-.112,1.537),(.144*d,-.113,1.464),(.115*d,-.098,1.39)],
         [.02,.033,.025,.001],"silver")
    lock([(.115*d,-.138,1.58),(.113*d,-.146,1.54),(.121*d,-.144,1.48),(.106*d,-.137,1.434)],
         [.018,.028,.017,.001],"Hair")
for a,b,c,z,y,col in [(-.06,-.109,-.131,1.47,-.148,"silver"),(.07,.094,.117,1.5,-.158,"silver"),
                      (.065,.04,.025,1.487,-.171,"Hair"),(.02,-.044,-.095,1.48,-.174,"Hair"),
                      (.05,.01,-.042,1.466,-.187,"Hair"),(.062,.069,.08,1.511,-.181,"Hair")]:
    lock([(a,-.12,1.624),(a,y+.01,1.585),(b,y,1.55),(.5*(b+c),y-.003,(1.55+z)/2),(c,y-.007,z)],
         [.015,.045,.043,.025,.001],col)

# Folded red scarf. Two tails with contrasting undersides fall clear of the pack.
for z,a,b,col,angle in [(1.247,.235,.162,"lining",-.08),(1.271,.235,.166,"scarf",.13),
                         (1.30,.217,.177,"scarlet",-.12),(1.319,.213,.176,"scarf",-.10)]:
    rings([(z-.02,a*.94,b*.94),(z,a,b),(z+.033,a*.93,b*.93)],col,"Chest",
          shape=lambda x,y,h,t:(x,y,h+angle*x-.019*cos(t*2)))
oval((-.145,-.124,1.257),(.042,.02,.044),"brass","Chest")
oval((-.145,-.144,1.257),(.026,.009,.028),"night","Chest")
patch([(-.145,-.156,1.28),(-.129,-.156,1.257),(-.145,-.156,1.234),(-.161,-.156,1.257)],"gold","Chest")
for i,d in enumerate([-1,1]):
    rows = []
    for t,w in [(0,.041),(.25,.058),(.54,.068),(.85,.053),(1,.004)]:
        x,y,z = scarf_point(i,d,t)
        rows.append([(x-w,y,z+.014),(x,y+.019,z),(x+w,y,z-.014),(x,y-.011,z)])
    # Smooth skin from the fixed collar to each loose segment. Explicit
    # weights, not nearest joint assignment, keep both faces of the fold
    # together and never bind one tail to the other.
    def scarf_skin(x,y,z):
        u = min(1,max(0,(1.28-z)/(.43-.10*i)))
        edges = (0,.25,.54,.85,1)
        for j,(a,b) in enumerate(zip(edges,edges[1:])):
            if u <= b or j == 3:
                parent = "Chest" if j == 0 else f"scarf_{i}_{j-1}"
                return mix(parent, f"scarf_{i}_{j}", (u-a)/(b-a))
    loft(rows,lambda j,k:"lining" if k in (0,3) else ("scarlet" if j==2 else "scarf"),scarf_skin)

# One rig and one export. Dedicated material slots let the game detach
# just the mantle, leaving identical joint indices for both outfits.
rows = []
for t in [0,.12,.30,.56,.81,.94,.965,1]:
    row = []
    for i in range(25):
        u = i/12-1
        x = u*(.166+.161*t)
        y = .145+.194*t-(.08+.05*t)*u*u+.013*cos(u*5*pi)*t
        z = 1.26-.622*t+.116*u*u*t
        row.append((x,y,z))
    rows.append(row+[(x,y-.012,z) for x,y,z in reversed(row)])
loft(rows,lambda j,k:"MantleHem" if j==5 or k in (1,24,26,49)
     else "MantleFold" if k%5 in (1,2) else "Mantle",trunk)

assert min(colors) >= 0 and len(set(colors)) >= 20
mesh.from_pydata(vertices, [], faces)
for poly, index in zip(mesh.polygons, colors):
    poly.material_index = index
    poly.use_smooth = len(poly.vertices) <= 4
for i,weight in enumerate(weights):
    assert 0 < len(weight) <= 4 and abs(sum(weight.values())-1)<1.e-6
    for j,w in weight.items():
        if w > 0:
            groups[j].add([i],w,'REPLACE')
bm = bmesh.new()
bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
assert all(e.is_manifold for e in bm.edges)
bm.to_mesh(mesh)
bm.free()
assert not mesh.validate()
mesh.update()
mesh.calc_loop_triangles()
print(f"Ash: {len(mesh.vertices)} vertices, {len(mesh.loop_triangles)} triangles, {len(arm.bones)} bones")
hero.select_set(True)
bpy.context.view_layer.objects.active = hero
out = root / "game/build"
out.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.filepaths.file_preview_type = "NONE"
bpy.ops.wm.save_as_mainfile(filepath=str(out/"ash.blend"), compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/"game/no_origin/assets/ash.glb"),
                          export_format='GLB', export_skins=True, export_animations=False,
                          export_yup=True, export_materials='EXPORT', export_texcoords=False,
                          export_normals=True, export_influence_nb=4)
