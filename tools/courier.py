"""Build No Origin's modular sculpted protagonist (Ash) with Blender 4.3+ (5.3 preferred).
Units are metres, -Y is front. Run from project root with: sh tools/courier.sh

Modular Character-Creator-ready asset:
- Single 21-bone humanoid rig + 8 scarf spring bones (100% compatible with Bones cast.adopt
  and all movement/climb/mantle/impact systems).
- Clean material prefixes allow runtime outfit, hood, mantle, hair-style, and palette swapping:
    * Shared core: Skin, SkinWarm, SkinLip, Eye, EyeIris, EyeShine, Ink, Boots, BootsSole, BootsStrap, Brass, Gold
    * Hair styles: HairSwept / HairSweptShade (layered swept adventurer cut)
                   HairShort / HairShortShade (cropped alternate cut for character creator)
    * Road (Wayfarer starter outfit): RoadShirt, RoadShirtFold, RoadLace, RoadBelt, RoadTrousers, RoadWrap
    * Courier (full ranger outfit):   CourierCoat, CourierFold, CourierNight, CourierEdge,
                                      CourierLeather, CourierSaddle, CourierScarf, CourierLining,
                                      CourierScarlet, CourierGlove
    * Hood (optional):                HoodOuter, HoodInner, HoodTrim
    * Mantle (optional cloak):        Mantle, MantleFold, MantleHem
- Every garment/leather/metal/hair material includes packed procedural PBR Albedo,
  Tangent-Space Normal Map, and Roughness Map textures for crisp close-up cel + PBR relief.
"""
from array import array
from math import sin, cos, pi, tau, sqrt
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector as V

root = Path(__file__).resolve().parents[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---- Rig (identical joint hierarchy and naming to existing Ash & NPCs) ------
arm = bpy.data.armatures.new("Courier")
rig = bpy.data.objects.new("Courier", arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active = rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')


def add_bone(name, parent, a, b):
    joint = arm.edit_bones.new(name)
    joint.head, joint.tail = a, b
    if parent:
        joint.parent = arm.edit_bones[parent]


add_bone("Hips", "", (0, 0, .845), (0, 0, .965))
add_bone("Spine", "Hips", (0, 0, .965), (0, 0, 1.11))
add_bone("Chest", "Spine", (0, 0, 1.11), (0, 0, 1.296))
add_bone("Neck", "Chest", (0, 0, 1.296), (0, -.010, 1.362))
add_bone("Head", "Neck", (0, -.010, 1.362), (0, -.010, 1.645))

sides = ((1, "Left"), (-1, "Right"))
for d, s in sides:
    add_bone(s+"Shoulder", "Chest", (.048*d, 0, 1.265), (.185*d, 0, 1.255))
    add_bone(s+"UpperArm", s+"Shoulder", (.185*d, 0, 1.255), (.455*d, .012, 1.250))
    add_bone(s+"LowerArm", s+"UpperArm", (.455*d, .012, 1.250), (.705*d, 0, 1.250))
    add_bone(s+"Hand", s+"LowerArm", (.705*d, 0, 1.250), (.835*d, 0, 1.250))
    add_bone(s+"UpperLeg", "Hips", (.094*d, 0, .838), (.100*d, -.024, .455))
    add_bone(s+"LowerLeg", s+"UpperLeg", (.100*d, -.024, .455), (.104*d, 0, .095))
    add_bone(s+"Foot", s+"LowerLeg", (.104*d, 0, .095), (.104*d, -.140, .047))
    add_bone(s+"Toes", s+"Foot", (.104*d, -.140, .047), (.104*d, -.215, .047))


def scarf_point(i, d, t):
    return (d*(.036 + .092*t + .028*sin(5*t)),
            .132 + .126*t + .032*sin(pi*t),
            1.285 - (.42 - .09*i)*t)


for i, d in enumerate([-1, 1]):
    chain_t = (0, .25, .54, .85, 1)
    for j, (start, stop) in enumerate(zip(chain_t, chain_t[1:])):
        add_bone(f"scarf_{i}_{j}", "Chest" if j == 0 else f"scarf_{i}_{j-1}",
                 scarf_point(i, d, start), scarf_point(i, d, stop))

bpy.ops.object.mode_set(mode='OBJECT')

# ---- Procedural PBR Material Generator (Albedo + Normal + Roughness) --------
def srgb_hex(code):
    return tuple(int(code[i:i+2], 16) / 255.0 for i in (0, 2, 4))


def srgb_to_lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hash2(ix, iy, seed=0):
    n = (ix * 374761393 + iy * 668265263 + seed * 1442695041) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def smooth_noise(u, v, freq, seed=0):
    x, y = u * freq, v * freq
    ix, iy = int(x), int(y)
    fx, fy = x - ix, y - iy
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    ix0, ix1 = ix % freq, (ix + 1) % freq
    iy0, iy1 = iy % freq, (iy + 1) % freq
    a = hash2(ix0, iy0, seed) * (1 - ux) + hash2(ix1, iy0, seed) * ux
    b = hash2(ix0, iy1, seed) * (1 - ux) + hash2(ix1, iy1, seed) * ux
    return a * (1 - uy) + b * uy


def surface_height(kind, u, v):
    if kind == "linen":
        # Crisp woven plain-weave linen + soft drape creases
        warp = sin(tau * u * 32.0) * cos(tau * v * 16.0)
        weft = cos(tau * v * 32.0) * sin(tau * u * 16.0)
        slub = (smooth_noise(u, v, 8, 11) - 0.5) * 0.45 + (smooth_noise(u, v, 20, 23) - 0.5) * 0.25
        return 0.5 + 0.16 * warp + 0.14 * weft + slub * 0.35
    if kind == "wool":
        # Dense brushed dark-fantasy twill wool
        twill = sin(tau * (u * 26.0 + v * 26.0)) * 0.14 + cos(tau * (u * 13.0 - v * 26.0)) * 0.08
        grain = (smooth_noise(u, v, 10, 31) - 0.5) * 0.40 + (smooth_noise(u, v, 24, 37) - 0.5) * 0.22
        return 0.5 + twill + grain * 0.35
    if kind == "leather":
        # Pebbled full-grain saddle leather with subtle crease lines
        pebble = smooth_noise(u, v, 16, 41) * 0.55 + smooth_noise(u, v, 32, 43) * 0.30
        crease = 0.08 * sin(tau * (v * 4.0 + 0.18 * sin(tau * u * 2.0)))
        return 0.2 + pebble * 0.68 + crease
    if kind == "hair":
        # Directional hair strand grooves along V
        s1 = sin(tau * u * 22.0 + 0.7 * sin(tau * v * 3.0)) * 0.26
        s2 = sin(tau * u * 44.0 - 0.4 * cos(tau * v * 5.0)) * 0.14
        var = (smooth_noise(u, v, 12, 53) - 0.5) * 0.24
        return 0.5 + s1 + s2 + var
    if kind == "metal":
        # Hand-forged hammered & brushed brass/gold
        brush = (smooth_noise(u, v, 6, 61) - 0.5) * 0.35 + sin(tau * u * 18.0) * 0.06
        dent = (smooth_noise(u, v, 12, 67) - 0.5) * 0.30
        return 0.5 + brush * 0.4 + dent * 0.4
    if kind == "skin":
        # Subtle organic warm shading without noisy pores
        soft = (smooth_noise(u, v, 8, 71) - 0.5) * 0.14
        return 0.5 + soft
    return 0.5


def make_pbr_maps(name, hex_code, kind, base_rough, normal_strength=0.65, n=64):
    rgb = srgb_hex(hex_code)
    heights = [[surface_height(kind, x / n, y / n) for x in range(n)] for y in range(n)]

    # 1. Albedo map (sRGB)
    alb_img = bpy.data.images.new(f"{name}_Alb", width=n, height=n, alpha=False)
    alb_px = array('f')
    # 2. Tangent-space Normal map (Non-Color)
    nrm_img = bpy.data.images.new(f"{name}_Nrm", width=n, height=n, alpha=False)
    nrm_img.colorspace_settings.name = 'Non-Color'
    nrm_px = array('f')
    # 3. Roughness map (Non-Color)
    rgh_img = bpy.data.images.new(f"{name}_Rgh", width=n, height=n, alpha=False)
    rgh_img.colorspace_settings.name = 'Non-Color'
    rgh_px = array('f')

    contrast = {"linen": 0.24, "wool": 0.22, "leather": 0.26, "hair": 0.30, "metal": 0.20, "skin": 0.08}.get(kind, 0.12)
    r_spread = {"linen": 0.12, "wool": 0.10, "leather": 0.22, "hair": 0.18, "metal": 0.20, "skin": 0.08}.get(kind, 0.10)

    for y in range(n):
        ym, yp = (y - 1) % n, (y + 1) % n
        for x in range(n):
            xm, xp = (x - 1) % n, (x + 1) % n
            h = heights[y][x]
            # Subtle vertical drape shading + texture micro-contrast
            drape = 0.94 + 0.08 * sin(pi * (y / n))
            fac = drape * (1.0 + (h - 0.5) * contrast)
            alb_px.extend((min(1.0, max(0.0, rgb[0] * fac)),
                           min(1.0, max(0.0, rgb[1] * fac)),
                           min(1.0, max(0.0, rgb[2] * fac)), 1.0))

            # Central-difference tangent-space normal
            dx = (heights[y][xp] - heights[y][xm]) * normal_strength * 2.8
            dy = (heights[yp][x] - heights[ym][x]) * normal_strength * 2.8
            nx, ny, nz = -dx, -dy, 1.0
            inv = 1.0 / sqrt(nx * nx + ny * ny + nz * nz)
            nrm_px.extend((nx * inv * 0.5 + 0.5, ny * inv * 0.5 + 0.5, nz * inv * 0.5 + 0.5, 1.0))

            # Roughness: creases slightly rougher, raised threads/leather peaks slightly smoother
            r_val = min(0.98, max(0.08, base_rough - (h - 0.5) * r_spread))
            rgh_px.extend((r_val, r_val, r_val, 1.0))

    alb_img.pixels.foreach_set(alb_px); alb_img.pack()
    nrm_img.pixels.foreach_set(nrm_px); nrm_img.pack()
    rgh_img.pixels.foreach_set(rgh_px); rgh_img.pack()
    return alb_img, nrm_img, rgh_img


MATERIAL_SPECS = {
    # Shared core anatomy & boots (Skin/Eye/Hair names map automatically to Bones material classes)
    "Skin":           ("e8b08a", "skin",    0.58, 0.0, 0.12),
    "SkinWarm":       ("c47d5f", "skin",    0.62, 0.0, 0.12),
    "SkinLip":        ("965244", "skin",    0.46, 0.0, 0.08),
    "Eye":            ("f8f1e6", None,      0.18, 0.0, 0.0),
    "EyeIris":        ("327d78", None,      0.16, 0.0, 0.0),
    "EyeShine":       ("fffdf6", None,      0.08, 0.0, 0.0),
    "Ink":            ("1a1524", None,      0.75, 0.0, 0.0),
    "BootsLeather":   ("4a3128", "leather", 0.56, 0.0, 0.70),
    "BootsSole":      ("261d24", "leather", 0.74, 0.0, 0.55),
    "BootsStrap":     ("6b4430", "leather", 0.50, 0.0, 0.65),
    "Brass":          ("d89a4e", "metal",   0.30, 0.72, 0.45),
    "Gold":           ("f5ca74", "metal",   0.26, 0.78, 0.40),
    # Modular Hair Style 1: Swept layered adventurer cut (front bangs + hideable back volume for hood)
    "HairSwept":      ("ede1cb", "hair",    0.56, 0.0, 0.55),
    "HairSweptShade": ("c4b299", "hair",    0.62, 0.0, 0.55),
    "HairBack":       ("ede1cb", "hair",    0.56, 0.0, 0.55),
    "HairBackShade":  ("c4b299", "hair",    0.62, 0.0, 0.55),
    # Modular Hair Style 2: Cropped cut (ready for Character Creator)
    "HairShort":      ("ede1cb", "hair",    0.56, 0.0, 0.55),
    "HairShortShade": ("c4b299", "hair",    0.62, 0.0, 0.55),
    # Road / Wayfarer Starter Outfit (minimalist weathered clothes, rolled linen sleeves)
    "RoadShirt":      ("bfb095", "linen",   0.82, 0.0, 0.78),
    "RoadShirtFold":  ("99886e", "linen",   0.86, 0.0, 0.78),
    "RoadLace":       ("5e4532", "leather", 0.70, 0.0, 0.50),
    "RoadBelt":       ("5a3626", "leather", 0.52, 0.0, 0.70),
    "RoadBrass":      ("c8904a", "metal",   0.34, 0.68, 0.45),
    "RoadTrousers":   ("332e38", "wool",    0.84, 0.0, 0.65),
    "RoadWrap":       ("9c8c72", "linen",   0.84, 0.0, 0.72),
    # Full Courier Outfit (iconic dark-indigo ranger coat + dynamic crimson scarf)
    "CourierCoat":    ("34324a", "wool",    0.78, 0.0, 0.72),
    "CourierFold":    ("252338", "wool",    0.84, 0.0, 0.72),
    "CourierNight":   ("1e1c2e", "wool",    0.80, 0.0, 0.65),
    "CourierEdge":    ("555069", "wool",    0.74, 0.0, 0.60),
    "CourierLeather": ("643a2e", "leather", 0.52, 0.0, 0.72),
    "CourierSaddle":  ("8f4f36", "leather", 0.48, 0.0, 0.70),
    "CourierGlove":   ("3b282e", "leather", 0.54, 0.0, 0.65),
    "CourierBrass":   ("d89a4e", "metal",   0.30, 0.72, 0.45),
    "CourierGold":    ("f5ca74", "metal",   0.26, 0.78, 0.40),
    "CourierScarf":   ("c93228", "wool",    0.80, 0.0, 0.75),
    "CourierLining":  ("7c1e2e", "wool",    0.84, 0.0, 0.70),
    "CourierScarlet": ("e85535", "wool",    0.76, 0.0, 0.72),
    # Toggleable Hood
    "HoodOuter":      ("2c2a42", "wool",    0.78, 0.0, 0.72),
    "HoodInner":      ("1c192b", "wool",    0.86, 0.0, 0.65),
    "HoodTrim":       ("c48546", "leather", 0.50, 0.15, 0.55),
    "HoodBrass":      ("d89a4e", "metal",   0.30, 0.72, 0.45),
    # Toggleable Mantle Cloak
    "Mantle":         ("32324f", "wool",    0.80, 0.0, 0.74),
    "MantleFold":     ("23223b", "wool",    0.85, 0.0, 0.74),
    "MantleHem":      ("b8784c", "wool",    0.66, 0.15, 0.60),
}

MATERIALS = {}
for m_name, (hex_col, kind, rough, metal, nrm_str) in MATERIAL_SPECS.items():
    m = bpy.data.materials.new(m_name)
    rgb = srgb_hex(hex_col)
    m.diffuse_color = tuple(srgb_to_lin(c) for c in rgb) + (1.0,)
    m.metallic = metal
    m.roughness = rough
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = m.diffuse_color
    bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Roughness"].default_value = rough
    if kind is not None:
        alb_img, nrm_img, rgh_img = make_pbr_maps(m_name, hex_col, kind, rough, nrm_str, n=64)
        tex_a = nt.nodes.new('ShaderNodeTexImage'); tex_a.image = alb_img
        nt.links.new(tex_a.outputs['Color'], bsdf.inputs['Base Color'])

        tex_r = nt.nodes.new('ShaderNodeTexImage'); tex_r.image = rgh_img
        nt.links.new(tex_r.outputs['Color'], bsdf.inputs['Roughness'])

        if nrm_str > 0.05:
            tex_n = nt.nodes.new('ShaderNodeTexImage'); tex_n.image = nrm_img
            nrm_node = nt.nodes.new('ShaderNodeNormalMap')
            nrm_node.inputs['Strength'].default_value = nrm_str
            nt.links.new(tex_n.outputs['Color'], nrm_node.inputs['Color'])
            nt.links.new(nrm_node.outputs['Normal'], bsdf.inputs['Normal'])
    MATERIALS[m_name] = m


# ---- Mesh Builder with automatic cylindrical/loft UVs & clean skinning ------
def mix(a, b, w):
    w = min(1.0, max(0.0, w))
    return {a: 1.0 - w, b: w}


def trunk_skin(x, y, z):
    if z < 1.04:
        return mix("Hips", "Spine", (z - .86) / .18)
    return mix("Spine", "Chest", (z - 1.04) / .16)


def leg_skin_fn(side):
    def fn(x, y, z):
        if z < .24:
            return mix(side + "Foot", side + "LowerLeg", (z - .075) / .115)
        return mix(side + "LowerLeg", side + "UpperLeg", (z - .385) / .15)
    return fn


def arm_skin_fn(side):
    def fn(x, y, z):
        u = abs(x)
        if u < .28:
            return mix(side + "Shoulder", side + "UpperArm", (u - .140) / .115)
        if u < .585:
            return mix(side + "UpperArm", side + "LowerArm", (u - .395) / .125)
        return mix(side + "LowerArm", side + "Hand", (u - .660) / .080)
    return fn


def skirt_skin(x, y, z):
    follow = min(.72, max(0.0, (.89 - z) * 2.1))
    left = max(0.0, min(1.0, .5 + 6.0 * x))
    return {"Hips": 1.0 - follow, "LeftUpperLeg": left * follow, "RightUpperLeg": (1.0 - left) * follow}


class Part:
    def __init__(self, name):
        self.name = name
        self.verts = []
        self.faces = []
        self.mats = []
        self.weights = []
        self.uvs = []

    def add_v(self, p, skin):
        self.verts.append(tuple(p))
        w = skin(*p) if callable(skin) else skin
        self.weights.append({w: 1.0} if isinstance(w, str) else w)
        return len(self.verts) - 1

    def loft(self, rows, mat, skin, caps=True, uv_scale=(2.0, 2.0)):
        loops = [[self.add_v(p, skin) for p in row] for row in rows]
        n_rows = max(1, len(rows) - 1)
        n_cols = len(rows[0])
        us, vs = uv_scale
        for r, (a, b) in enumerate(zip(loops, loops[1:])):
            v0 = (r / n_rows) * vs
            v1 = ((r + 1) / n_rows) * vs
            for j in range(n_cols):
                k = (j + 1) % n_cols
                u0 = (j / n_cols) * us
                u1 = ((j + 1) / n_cols) * us
                self.faces.append((a[j], a[k], b[k], b[j]))
                self.mats.append(mat(r, j) if callable(mat) else mat)
                self.uvs.append(((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        if caps:
            c0 = loops[0][::-1]
            self.faces.append(tuple(c0))
            self.mats.append(mat(0, 0) if callable(mat) else mat)
            self.uvs.append(tuple((.5 + .45 * cos(i * tau / n_cols), .5 + .45 * sin(i * tau / n_cols)) for i in range(n_cols)))
            c1 = loops[-1]
            self.faces.append(tuple(c1))
            self.mats.append(mat(len(loops) - 2, 0) if callable(mat) else mat)
            self.uvs.append(tuple((.5 + .45 * cos(i * tau / n_cols), .5 + .45 * sin(i * tau / n_cols)) for i in range(n_cols)))

    def rings(self, profile, mat, skin, x=0.0, y=0.0, n=24, shape=None, uv_scale=(2.0, 2.0)):
        rows = []
        for z, a, b, *shift in profile:
            dy = shift[0] if shift else 0.0
            row = []
            for j in range(n):
                t = j * tau / n
                p = (x + a * sin(t), y - b * cos(t) + dy, z)
                row.append(shape(*p, t) if shape else p)
            rows.append(row)
        self.loft(rows, mat, skin, caps=True, uv_scale=uv_scale)

    def oval(self, c, radius, mat, skin, tilt=0.0, n=14):
        a, b, h = radius
        rows = []
        for r in range(9):
            lat = (r / 8 - 0.5) * 3.06
            row = []
            for j in range(n):
                t = j * tau / n
                x, y, z = a * sin(t) * cos(lat), -b * cos(t) * cos(lat), h * sin(lat)
                row.append((c[0] + x * cos(tilt) - z * sin(tilt),
                            c[1] + y,
                            c[2] + x * sin(tilt) + z * cos(tilt)))
            rows.append(row)
        self.loft(rows, mat, skin, caps=True, uv_scale=(1.0, 1.0))

    def cord(self, path, radius, mat, skin, n=8, loop=False):
        pts = [V(p) for p in path]
        rings_l = []
        for j, p in enumerate(pts):
            axis = (pts[(j + 1) % len(pts) if loop else min(j + 1, len(pts) - 1)] -
                    pts[j - 1 if j or loop else 0]).normalized()
            if j == 0:
                side = axis.orthogonal().normalized()
            side = (side - axis * side.dot(axis)).normalized()
            up = axis.cross(side)
            w = radius[j] if isinstance(radius, (list, tuple)) else radius
            rings_l.append([p + w * (side * cos(i * tau / n) + up * sin(i * tau / n)) for i in range(n)])
        if loop:
            rings_l.append(rings_l[0])
        self.loft(rings_l, mat, skin, caps=not loop, uv_scale=(1.0, 2.0))

    def patch(self, outline, mat, skin, thick=.004):
        self.loft([outline, [(x, y + thick, z) for x, y, z in outline]], mat, skin, caps=True, uv_scale=(1.0, 1.0))

    def tube_x(self, d, prof, mat, skin, n=18, uv_scale=(2.0, 2.0)):
        rows = []
        for entry in prof:
            u, w, h = entry[0], entry[1], entry[2]
            dy = entry[3] if len(entry) > 3 else 0.0
            dz = entry[4] if len(entry) > 4 else 0.0
            elbow = 0.012 * max(0.0, 1.0 - abs(u - .455) * 4.2)
            rows.append([(d * u,
                          elbow + dy + w * cos(i * tau / n),
                          1.250 + dz + h * sin(i * tau / n)) for i in range(n)])
        self.loft(rows, mat, skin, caps=True, uv_scale=uv_scale)

    def lock(self, path, widths, mat, flat=0.48, n=10):
        """Smoothly tapered, ribbon-profiled hair lock following a 3D spine curve."""
        pts = [V(p) for p in path]
        rows = []
        for j, (p, w) in enumerate(zip(pts, widths)):
            t_vec = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            radial = V((p.x, p.y + 0.015, p.z - 1.50)).normalized()
            side = t_vec.cross(radial)
            if side.length < 1e-4:
                side = t_vec.orthogonal()
            side.normalize()
            out = side.cross(t_vec).normalized()
            row = []
            for i in range(n):
                ang = i * tau / n
                # Softly beveled almond cross-section reads like sculpted hair strands
                row.append(p + side * (w * cos(ang)) + out * (w * flat * sin(ang)))
            rows.append(row)
        self.loft(rows, mat, "Head", caps=True, uv_scale=(1.0, 2.5))

    def finish(self):
        me = bpy.data.meshes.new(self.name)
        obj = bpy.data.objects.new(self.name, me)
        scene.collection.objects.link(obj)
        obj.parent = rig
        me.from_pydata(self.verts, [], self.faces)

        used_mats = list(dict.fromkeys(self.mats))
        for m_name in used_mats:
            me.materials.append(MATERIALS[m_name])

        uv_layer = me.uv_layers.new(name="UVMap")
        for poly, m_name, face_uv in zip(me.polygons, self.mats, self.uvs):
            poly.material_index = used_mats.index(m_name)
            poly.use_smooth = len(poly.vertices) <= 4
            for loop_idx, uv in zip(poly.loop_indices, face_uv):
                uv_layer.data[loop_idx].uv = uv

        groups = {b.name: obj.vertex_groups.new(name=b.name) for b in arm.bones}
        for vi, w_map in enumerate(self.weights):
            assert 0 < len(w_map) <= 4 and abs(sum(w_map.values()) - 1.0) < 1e-5, (self.name, w_map)
            for b_name, w_val in w_map.items():
                if w_val > 0.0:
                    groups[b_name].add([vi], w_val, 'REPLACE')

        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
        assert all(e.is_manifold for e in bm.edges), f"non-manifold edges in {self.name}"
        ngons = [f for f in bm.faces if len(f.verts) > 4]
        if ngons:
            bmesh.ops.triangulate(bm, faces=ngons)
        bm.to_mesh(me)
        bm.free()
        assert not me.validate(), f"invalid mesh in {self.name}"
        me.update()
        me.calc_loop_triangles()

        mod = obj.modifiers.new("Skin", 'ARMATURE')
        mod.object = rig
        return obj, len(me.vertices), len(me.loop_triangles)


parts_stats = []

# =============================================================================
# 1. SHARED CORE: Sculpted Head, Neck, Face, Eyes, Ears, and Sculpted Boots
# =============================================================================
head = Part("Ash.Head")
# Smooth athletic neck joining cleanly into collar
head.rings([
    (1.245, .076, .068, -.004),
    (1.295, .062, .058, -.006),
    (1.340, .058, .056, -.008),
    (1.372, .059, .057, -.010),
], "Skin", "Neck", n=24, uv_scale=(1.0, 1.0))

# Sculpted stylized head with natural jawline, tapered chin, full cheeks & rounded cranium
def head_shape(x, y, z, t):
    # Subtle cheekbone fullness and refined chin taper at front (-Y)
    front = max(0.0, -cos(t))
    if z < 1.43:
        # Taper chin forward slightly and narrow jaw cleanly
        k = max(0.0, (1.43 - z) / 0.095)
        y -= 0.008 * k * front
        x *= 1.0 - 0.14 * k * (1.0 - front * 0.4)
    elif 1.43 <= z <= 1.50:
        # Gentle cheekbone contour
        side_fac = abs(sin(t))
        x *= 1.0 + 0.03 * side_fac * front
    return (x, y, z)


head.rings([
    (1.340, .034, .052, -.042),
    (1.366, .072, .086, -.036),
    (1.402, .106, .112, -.030),
    (1.448, .122, .122, -.024),
    (1.498, .126, .126, -.020),
    (1.552, .124, .124, -.016),
    (1.602, .104, .104, -.012),
    (1.638, .066, .068, -.010),
    (1.652, .028, .030, -.010),
], "Skin", "Head", n=32, shape=head_shape, uv_scale=(1.5, 1.5))

# Sculpted ears & expressive eyes/brows/nose/mouth
for d, _ in sides:
    head.oval((d * .124, -.016, 1.454), (.020, .028, .038), "Skin", "Head", tilt=0.14 * d, n=12)
    head.oval((d * .128, -.024, 1.454), (.010, .012, .022), "SkinWarm", "Head", tilt=0.14 * d, n=10)

    def cheek(x, z, offset=0.0):
        return (d * x, -.148 + .35 * x * x / .126 + offset, z)

    def face_patch(points, mat, offset):
        head.patch([cheek(x, z, offset) for x, z in points], mat, "Head", .0025)

    # Stylized upper/lower lash frame, clean sclera, rich jade iris, twin catchlights
    face_patch([(.018, 1.466), (.084, 1.482), (.076, 1.444), (.038, 1.441)], "Ink", -.002)
    face_patch([(.024, 1.463), (.079, 1.474), (.073, 1.446), (.039, 1.444)], "Eye", -.005)
    head.oval(cheek(.052, 1.458, -.009), (.015, .008, .017), "EyeIris", "Head", n=12)
    head.oval(cheek(.051, 1.460, -.015), (.008, .005, .012), "Ink", "Head", n=10)
    head.oval(cheek(.047, 1.465, -.020), (.004, .003, .004), "EyeShine", "Head", n=8)
    head.oval(cheek(.056, 1.453, -.019), (.0025, .002, .0025), "EyeShine", "Head", n=8)
    # Expressive arched eyebrow
    head.cord([cheek(.018, 1.484, -.008), cheek(.054, 1.498, -.010), cheek(.088, 1.493, -.007)],
              [.003, .0055, .002], "Ink", "Head", n=8)
    # Upper eyelid crease
    head.cord([cheek(.022, 1.468, -.011), cheek(.058, 1.478, -.012), cheek(.086, 1.482, -.009)],
              [.0025, .0045, .0015], "Ink", "Head", n=8)

# Sculpted nose bridge + warm shadow tip + clean sculpted lips
head.patch([(-.008, -.144, 1.425), (0.0, -.165, 1.438), (.009, -.144, 1.425)], "SkinWarm", "Head", .004)
head.cord([(0.0, -.151, 1.462), (0.0, -.162, 1.438)], [.006, .008], "Skin", "Head", n=8)
head.cord([(-.024, -.145, 1.398), (0.0, -.150, 1.396), (.024, -.145, 1.398)], [.0015, .0035, .0015], "SkinLip", "Head", n=8)
parts_stats.append(head.finish())

# Shared Sculpted Laced Travel Boots (used by both Road & Courier outfits)
boots = Part("Ash.Boots")
for d, s in sides:
    lskin = leg_skin_fn(s)
    x = d * .104
    boots.rings([
        (.004, .076, .142, -.058),
        (.018, .084, .148, -.058),
        (.042, .083, .145, -.056),
        (.056, .078, .138, -.054),
        (.088, .074, .128, -.050),
        (.132, .066, .086, -.022),
        (.160, .067, .072, -.004),
        (.205, .068, .072, -.002),
        (.275, .077, .079, -.006),
        (.325, .079, .082, -.008),
    ], lambda j, _: "BootsSole" if j < 2 else "BootsLeather", lskin, x, n=20, uv_scale=(2.0, 2.0))
    # Boot straps, cuff turnover, and brass buckles
    for z, w, r_rad, mat in ((.142, .022, .076, "BootsStrap"), (.282, .045, .085, "BootsStrap"), (.328, .012, .087, "Brass")):
        boots.rings([(z, r_rad, r_rad), (z + w, r_rad + .003, r_rad + .003)], mat, lskin, x, -.008, n=18)
    boots.oval((x + d * .064, -.068, .302), (.015, .010, .020), "Brass", lskin, n=10)
parts_stats.append(boots.finish())

# =============================================================================
# 2. MODULAR HAIR STYLE 1: Layered Windswept Adventurer Hair
#    Split cleanly into front bangs (`Ash.Hair.Swept`) and back crown/nape volume
#    (`Ash.Hair.Back`) so the back volume hides cleanly under the Courier hood
#    with ZERO clipping while remaining full and lush when unhooded!
# =============================================================================
hair_swept = Part("Ash.Hair.Swept")

# Flowing multi-tier sculpted front curtain bangs & side/ear-framing locks:
front_locks = [
    # Center-left & center-right swept bangs
    ([(.025, -.055, 1.652), (-.010, -.126, 1.606), (-.046, -.152, 1.548), (-.072, -.150, 1.494), (-.088, -.142, 1.462)],
     [.022, .040, .038, .022, .003], "HairSwept"),
    ([(.042, -.068, 1.646), (.038, -.134, 1.596), (.012, -.156, 1.538), (-.016, -.156, 1.488), (-.036, -.148, 1.464)],
     [.020, .038, .034, .020, .003], "HairSwept"),
    ([(.055, -.062, 1.644), (.076, -.128, 1.594), (.084, -.148, 1.538), (.076, -.146, 1.492), (.062, -.138, 1.466)],
     [.020, .036, .032, .018, .003], "HairSwept"),
    ([(-.030, -.065, 1.648), (-.074, -.124, 1.598), (-.106, -.134, 1.534), (-.114, -.126, 1.472), (-.104, -.116, 1.430)],
     [.020, .035, .030, .018, .003], "HairSweptShade"),
    ([(.050, -.058, 1.644), (.100, -.112, 1.588), (.122, -.118, 1.524), (.126, -.108, 1.464), (.112, -.096, 1.422)],
     [.020, .034, .028, .017, .003], "HairSweptShade"),
]
for path, ws, mat in front_locks:
    hair_swept.lock(path, ws, mat, flat=0.45)

# Side & ear-framing locks (symmetric)
for d in (-1, 1):
    hair_swept.lock([
        (d * .095, -.045, 1.618), (d * .134, -.058, 1.564), (d * .142, -.056, 1.495), (d * .132, -.048, 1.430), (d * .114, -.036, 1.388)
    ], [.022, .034, .030, .018, .003], "HairSwept")
    hair_swept.lock([
        (d * .096, .012, 1.610), (d * .134, .020, 1.552), (d * .136, .022, 1.478), (d * .122, .024, 1.414), (d * .100, .026, 1.372)
    ], [.024, .034, .030, .018, .003], "HairSweptShade")

parts_stats.append(hair_swept.finish())

# Back crown & layered nape volume (hidden automatically when Hood is worn!)
hair_back = Part("Ash.Hair.Back")
def hair_cap_shape(x, y, z, t):
    back = max(0.0, cos(t))
    wave = 1.0 + 0.025 * sin(t * 6.0) + 0.018 * cos(t * 10.0)
    return (x * wave, y * wave + 0.016 * back * max(0.0, (1.56 - z) / 0.16), z)

hair_back.rings([
    (1.385, .078, .072, .042),
    (1.430, .114, .106, .026),
    (1.482, .134, .134, .006),
    (1.540, .142, .144, -.008),
    (1.594, .134, .138, -.010),
    (1.638, .106, .110, -.010),
    (1.668, .062, .066, -.008),
    (1.678, .020, .022, -.006),
], lambda r, j: "HairBackShade" if r < 2 else "HairBack", "Head", n=32, shape=hair_cap_shape, uv_scale=(3.0, 2.0))

# Layered back & nape locks (smooth flowing silhouette from behind)
back_angles = [-0.88, -0.56, -0.26, 0.04, 0.34, 0.64, 0.92]
for idx, ang in enumerate(back_angles):
    sx, sy = sin(ang), cos(ang)
    mat = "HairBack" if idx % 2 == 0 else "HairBackShade"
    drop = 1.362 - 0.018 * (1.0 - abs(sx))
    hair_back.lock([
        (sx * .060, sy * .062, 1.652),
        (sx * .118, sy * .122, 1.592),
        (sx * .136, sy * .146, 1.515),
        (sx * .124, sy * .136, 1.435),
        (sx * .096, sy * .112, drop),
    ], [.026, .042, .038, .024, .004], mat, flat=0.46)
    hair_back.lock([
        (sx * .045, sy * .045, 1.668),
        (sx * .108, sy * .108, 1.615),
        (sx * .140, sy * .144, 1.545),
        (sx * .144, sy * .152, 1.482),
    ], [.022, .036, .030, .004], "HairBack", flat=0.42)

parts_stats.append(hair_back.finish())

# =============================================================================
# 3. MODULAR HAIR STYLE 2: Cropped Adventurer Cut (Ash.Hair.Short — for Char Creator)
# =============================================================================
hair_short = Part("Ash.Hair.Short")
hair_short.rings([
    (1.435, .106, .102, .016),
    (1.490, .130, .130, .002),
    (1.550, .136, .138, -.008),
    (1.604, .126, .130, -.010),
    (1.644, .096, .100, -.010),
    (1.668, .046, .050, -.008),
], lambda r, _: "HairShortShade" if r < 2 else "HairShort", "Head", n=28, uv_scale=(2.5, 2.0))
for ang in (-0.65, -0.25, 0.15, 0.55):
    sx = sin(ang)
    hair_short.lock([
        (sx * .045, -.055, 1.655),
        (sx * .078, -.126, 1.595),
        (sx * .088, -.144, 1.542),
        (sx * .082, -.140, 1.505),
    ], [.018, .030, .024, .003], "HairShort")
parts_stats.append(hair_short.finish())

# =============================================================================
# 4. ROAD / WAYFARER OUTFIT (Ash.Road — Story Start, Minimal Fitted Clothes!)
# =============================================================================
road = Part("Ash.Road")

# Fitted weathered linen shirt torso: hugs shoulders & chest naturally, gently
# bloused at the waist above the belt, with an open V-notch collar.
def shirt_shape(x, y, z, t):
    # Subtle natural cloth fold ribs near waist tuck
    f = max(0.0, 1.0 - abs(z - .97) / .14)
    ripple = 1.0 + f * (0.022 * cos(t * 8.0) + 0.014 * sin(t * 5.0))
    return (x * ripple, y * ripple, z)


road.rings([
    (.830, .156, .118),
    (.915, .148, .110),
    (.975, .152, .112),
    (1.055, .162, .116),
    (1.140, .188, .128),
    (1.215, .200, .124),
    (1.268, .186, .106),
    (1.298, .108, .086),
], lambda r, j: "RoadShirtFold" if r in (1, 2) and j % 4 == 0 else "RoadShirt",
   trunk_skin, n=32, shape=shirt_shape, uv_scale=(3.0, 2.5))

# Turned-down open linen collar & front V-lacing placket
road.rings([
    (1.275, .116, .094, -.004),
    (1.300, .112, .090, -.005),
    (1.318, .094, .078, -.006),
], "RoadShirtFold", "Chest", n=24, shape=lambda x, y, z, t: (x, y, z - .022 * max(0.0, -cos(t)) ** 3))
# Open V-neck skin triangle + rustic crisscrossed lacing cords
road.patch([(-.036, -.104, 1.294), (0.0, -.126, 1.198), (.036, -.104, 1.294)], "Skin", "Chest", .005)
for zz in (1.276, 1.254, 1.232):
    w = 0.028 * (zz - 1.195) / 0.095
    road.cord([(-w, -.116, zz), (w, -.118, zz - .010)], .0035, "RoadLace", "Chest", n=6)
    road.cord([(w, -.116, zz), (-w, -.118, zz - .010)], .0035, "RoadLace", "Chest", n=6)

# Worn stitched leather belt & aged brass buckle cinching the linen shirt cleanly
road.rings([
    (.906, .162, .122),
    (.916, .160, .120),
    (.960, .158, .118),
    (.970, .160, .120),
], "RoadBelt", trunk_skin, n=28, shape=lambda x, y, z, t: (x, y, z + .014 * sin(t)), uv_scale=(4.0, 0.8))
road.oval((-.012, -.124, .938), (.036, .012, .030), "RoadBrass", trunk_skin, n=12)
road.oval((-.012, -.133, .938), (.020, .007, .016), "RoadBelt", trunk_skin, n=10)

# Tailored dark travel trousers connecting smoothly from hips right into the boots
for d, s in sides:
    lskin = leg_skin_fn(s)
    x = d * .104
    road.rings([
        (.255, .064, .068, -.004),
        (.360, .073, .076, -.016),
        (.445, .072, .078, -.022),
        (.500, .080, .086, -.018),
        (.620, .092, .096, -.008),
        (.770, .096, .104, 0.0),
        (.855, .090, .088, 0.0),
    ], "RoadTrousers", lskin, x, n=22, uv_scale=(2.0, 2.5))

    # Fitted rolled-up linen sleeves hugging the shoulder/bicep + smooth bare
    # athletic forearms + snug linen wrist wraps + sculpted bare hands!
    askin = arm_skin_fn(s)
    # 1. Fitted linen sleeve hugging shoulder & upper arm cleanly (zero tent flare!)
    road.tube_x(d, [
        (.125, .084, .076, 0.0, .004),
        (.175, .092, .088, 0.0, .002),
        (.230, .080, .078, 0.0, 0.0),
        (.305, .068, .068, 0.0, 0.0),
        (.365, .064, .064, 0.0, 0.0),
    ], "RoadShirt", askin, n=18, uv_scale=(2.0, 1.5))
    # 2. Crisp rolled-up sleeve cuff ring
    road.tube_x(d, [
        (.345, .068, .068),
        (.365, .072, .072),
        (.388, .070, .070),
        (.392, .058, .058),
    ], "RoadShirtFold", askin, n=18, uv_scale=(2.0, 0.6))
    # 3. Smooth sculpted bare lower bicep, elbow & forearm
    road.tube_x(d, [
        (.350, .054, .054),
        (.430, .052, .050),
        (.470, .055, .054),
        (.540, .052, .050),
        (.635, .042, .040),
        (.705, .037, .036),
    ], "Skin", askin, n=16, uv_scale=(1.5, 2.0))
    # 4. Snug linen cloth wrap around wrist (clean cuffed bands, zero jagged clipping)
    road.tube_x(d, [
        (.582, .048, .046),
        (.615, .047, .045),
        (.650, .045, .043),
        (.682, .042, .040),
    ], "RoadWrap", askin, n=16, uv_scale=(2.0, 1.0))
    # 5. Clean sculpted stylized hand & thumb (smooth silhouette, no overlapping ink loops!)
    road.tube_x(d, [
        (.688, .035, .034),
        (.724, .036, .042),
        (.768, .030, .044, -.004, -.003),
        (.804, .022, .036, -.008, -.006),
        (.830, .012, .022, -.010, -.008),
    ], "Skin", askin, n=14, uv_scale=(1.0, 1.0))
    road.tube_x(d, [
        (.720, .015, .015, -.022, .014),
        (.752, .014, .014, -.034, .016),
        (.780, .010, .011, -.038, .012),
    ], "Skin", s + "Hand", n=10, uv_scale=(1.0, 1.0))

parts_stats.append(road.finish())

# =============================================================================
# 5. FULL COURIER OUTFIT (Ash.Courier — Title Screen & Earned Ranger Gear)
# =============================================================================
courier = Part("Ash.Courier")
courier.rings([
    (.790, .158, .122),
    (.910, .147, .110),
    (.982, .147, .106),
    (1.054, .160, .114),
    (1.135, .190, .132),
    (1.210, .206, .128),
    (1.265, .196, .108),
    (1.304, .102, .084),
], "CourierCoat", trunk_skin, n=32, uv_scale=(3.0, 2.5))

for d, s in sides:
    lskin = leg_skin_fn(s)
    x = d * .104
    courier.rings([
        (.255, .064, .068), (.375, .074, .077, -.02), (.447, .074, .080, -.026),
        (.490, .082, .088, -.020), (.612, .096, .100, -.01), (.780, .098, .106), (.860, .090, .088),
    ], "CourierFold", lskin, x, n=20, uv_scale=(2.0, 2.5))

    askin = arm_skin_fn(s)
    # Tailored coat sleeves, shoulder cap, leather bracers, and gloved hands
    courier.tube_x(d, [
        (.125, .090, .080), (.175, .102, .096), (.230, .092, .092), (.295, .080, .080),
        (.400, .070, .066), (.455, .066, .070), (.490, .074, .075), (.530, .068, .068),
        (.565, .060, .062), (.685, .048, .048), (.730, .044, .043),
    ], "CourierCoat", askin, n=18, uv_scale=(2.5, 2.0))
    courier.tube_x(d, [
        (.148, .098, .088), (.205, .108, .106), (.265, .102, .100), (.290, .096, .095), (.298, .097, .096),
    ], lambda j, _: "CourierBrass" if j == 3 else "CourierNight", askin, n=18, uv_scale=(2.0, 1.0))
    courier.tube_x(d, [
        (.518, .078, .078), (.552, .076, .076), (.562, .074, .074),
        (.662, .054, .053), (.684, .058, .055), (.698, .054, .052),
    ], lambda j, _: ["CourierLeather", "CourierBrass", "CourierGlove", "CourierSaddle", "CourierBrass"][j], askin, n=18, uv_scale=(2.0, 1.5))
    courier.tube_x(d, [
        (.676, .047, .048), (.730, .049, .049), (.770, .052, .056), (.814, .046, .052), (.834, .034, .034),
    ], "CourierGlove", askin, n=16, uv_scale=(1.5, 1.5))
    for i in range(4):
        courier.oval((.795 * d, -.032, 1.206 + i * .026), (.036, .024, .016), "CourierLeather", s + "Hand", n=10)
    courier.oval((.765 * d, -.048, 1.274), (.042, .022, .020), "CourierSaddle", s + "Hand", -.42 * d, n=10)

# Flared split courier riding coat skirt
def pleat(x, y, z, t):
    f = min(1.0, max(0.0, (.91 - z) / .36))
    fold = 1.0 + f * (.030 * cos(t * 10.0) + .016 * sin(t * 6.0))
    return (x * fold, y * fold, z + f * (.045 * cos(t) + .125 * max(0.0, cos(t)) ** 14 + .010 * sin(5.0 * t)))


courier.rings([
    (.515, .268, .226), (.528, .266, .225), (.540, .262, .224), (.580, .250, .212),
    (.685, .220, .184), (.805, .182, .148), (.902, .154, .118),
], lambda j, i: ("CourierNight" if j == 0 else "CourierBrass" if j == 1 else "CourierFold" if i % 8 in (0, 1) else "CourierCoat"),
   skirt_skin, n=48, shape=pleat, uv_scale=(4.0, 2.0))

# Belt, buckle, cross-body baldric, dispatch satchel
courier.rings([(.874, .174, .144), (.884, .172, .141), (.948, .164, .130), (.960, .164, .131)],
              lambda j, _: "CourierLeather" if j == 1 else "CourierSaddle", trunk_skin,
              shape=lambda x, y, z, t: (x, y, z + .022 * sin(t)), uv_scale=(4.0, 0.8))
courier.oval((-.018, -.142, .914), (.050, .015, .041), "CourierBrass", trunk_skin)
courier.oval((-.018, -.154, .914), (.033, .009, .025), "CourierNight", trunk_skin)
courier.cord([(-.036, -.162, .914), (.016, -.162, .914)], .005, "CourierGold", trunk_skin)
courier.cord([(.146, -.080, 1.258), (.070, -.138, 1.165), (-.020, -.128, 1.084), (-.126, -.088, .958)],
             .024, "CourierLeather", trunk_skin, 10)
for x, y, z in [(.032, -.158, 1.128), (.066, -.155, 1.164)]:
    courier.oval((x, y, z), (.010, .008, .010), "CourierGold", trunk_skin)
courier.rings([(.748, .064, .048), (.759, .086, .054), (.889, .086, .060), (.916, .073, .050)], "CourierSaddle", "Hips", -.162, -.088, 12)
courier.rings([(.810, .088, .060), (.870, .092, .062), (.923, .080, .058)], "CourierLeather", "Hips", -.164, -.092, 12)
courier.oval((-.164, -.154, .830), (.018, .007, .022), "CourierGold", "Hips")

# Folded crimson courier scarf + twin spring-boned tails
for z, a, b, col, angle in [
    (1.248, .228, .158, "CourierLining", -.08),
    (1.272, .228, .162, "CourierScarf", .13),
    (1.300, .212, .172, "CourierScarlet", -.12),
    (1.318, .208, .170, "CourierScarf", -.10),
]:
    courier.rings([(z - .019, a * .94, b * .94), (z, a, b), (z + .031, a * .93, b * .93)],
                  col, "Chest", shape=lambda x, y, h, t: (x, y, h + angle * x - .018 * cos(t * 2)), uv_scale=(3.0, 1.0))
courier.oval((-.142, -.122, 1.257), (.040, .018, .042), "CourierBrass", "Chest")
courier.oval((-.142, -.140, 1.257), (.024, .009, .026), "CourierNight", "Chest")
courier.patch([(-.142, -.152, 1.278), (-.126, -.152, 1.257), (-.142, -.152, 1.236), (-.158, -.152, 1.257)], "CourierGold", "Chest")

for i, d in enumerate([-1, 1]):
    rows = []
    for t, w in [(0, .040), (.25, .056), (.54, .066), (.85, .051), (1, .004)]:
        x, y, z = scarf_point(i, d, t)
        rows.append([(x - w, y, z + .013), (x, y + .018, z), (x + w, y, z - .013), (x, y - .010, z)])

    def scarf_skin_fn(idx):
        def fn(x, y, z):
            u = min(1.0, max(0.0, (1.285 - z) / (.42 - .09 * idx)))
            edges = (0, .25, .54, .85, 1)
            for j, (ea, eb) in enumerate(zip(edges, edges[1:])):
                if u <= eb or j == 3:
                    parent = "Chest" if j == 0 else f"scarf_{idx}_{j-1}"
                    return mix(parent, f"scarf_{idx}_{j}", (u - ea) / (eb - ea))
        return fn

    courier.loft(rows, lambda j, k: "CourierLining" if k in (0, 3) else ("CourierScarlet" if j == 2 else "CourierScarf"),
                 scarf_skin_fn(i), uv_scale=(1.0, 3.0))

parts_stats.append(courier.finish())

# =============================================================================
# 6. OPTIONAL COURIER HOOD (Ash.Hood — separate modular node!)
# =============================================================================
hood_part = Part("Ash.Hood")
def hood_ring(a, b, y, z):
    row = []
    for i in range(36):
        t = tau * i / 36
        row.append((a * sin(t), y - .072 * cos(t) + .015 * abs(sin(t)),
                    z + b * cos(t) + .022 * max(0.0, cos(t)) ** 8))
    return row


hood_part.loft([hood_ring(*p) for p in [
    (.05, .07, .196, 1.430), (.158, .185, .148, 1.466),
    (.204, .214, .062, 1.474), (.208, .216, -.044, 1.478), (.200, .210, -.100, 1.484),
    (.193, .204, -.112, 1.485), (.183, .196, -.113, 1.485), (.180, .186, -.094, 1.485),
    (.166, .172, -.044, 1.485),
]], lambda j, _: ["HoodInner", "HoodOuter", "HoodOuter", "HoodOuter", "HoodTrim", "HoodBrass", "HoodInner", "HoodInner"][j],
   "Head", uv_scale=(3.0, 2.0))
parts_stats.append(hood_part.finish())

# =============================================================================
# 7. OPTIONAL FLOWING MANTLE CLOAK (Ash.Mantle — separate modular node!)
# =============================================================================
mantle_part = Part("Ash.Mantle")
m_rows = []
for t in [0, .12, .30, .56, .81, .94, .965, 1]:
    row = []
    for i in range(25):
        u = i / 12 - 1
        x = u * (.166 + .161 * t)
        y = .145 + .194 * t - (.08 + .05 * t) * u * u + .013 * cos(u * 5 * pi) * t
        z = 1.26 - .622 * t + .116 * u * u * t
        row.append((x, y, z))
    m_rows.append(row + [(x, y - .012, z) for x, y, z in reversed(row)])
mantle_part.loft(m_rows, lambda j, k: "MantleHem" if j == 5 or k in (1, 24, 26, 49)
                 else "MantleFold" if k % 5 in (1, 2) else "Mantle", trunk_skin, uv_scale=(3.0, 3.0))
parts_stats.append(mantle_part.finish())

# ---- Summary & Export -------------------------------------------------------
total_v = sum(s[1] for s in parts_stats)
total_t = sum(s[2] for s in parts_stats)
print(f"Ash modular PBR rig: {len(parts_stats)} parts, {total_v} vertices, {total_t} triangles, {len(arm.bones)} bones")
for obj, nv, nt in parts_stats:
    print(f"  {obj.name:18s}: {nv:5d} verts, {nt:5d} tris")

out = root / "game/build"
out.mkdir(exist_ok=True)
bpy.context.preferences.filepaths.save_version = 0
bpy.context.preferences.filepaths.file_preview_type = "NONE"
bpy.ops.wm.save_as_mainfile(filepath=str(out / "ash.blend"), compress=True)
bpy.ops.export_scene.gltf(
    filepath=str(root / "game/no_origin/assets/ash.glb"),
    export_format='GLB',
    export_skins=True,
    export_animations=False,
    export_yup=True,
    export_materials='EXPORT',
    export_texcoords=True,
    export_normals=True,
    export_tangents=True,
    export_influence_nb=4,
    export_image_format='AUTO',
)
