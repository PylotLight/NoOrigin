"""Original No Origin sculpted flagstone pathway generator, Blender >=4.3.
Run: blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/wayside_path.py

Builds genuinely sculpted, high-variation, weathered ancient stone pathways
with irregular hand-split 5-to-8-sided flagstones, cracked split slabs,
wedged infill cobbles, 3D surface topography, beveled edges, and a dedicated
512x512 multi-swatch stone/slate/moss/gravel PBR atlas.
"""
from pathlib import Path
import math, random
import bpy
import bmesh
import numpy as np
from mathutils import Vector as V

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'game/no_origin/assets'

# 4 atlas quadrants (each 256x256): weathered slate, warm buff granite,
# damp mossy basalt, and dark gravelly mossy earth/infill.
SWATCHES = {
    'slate':   ((0, 0), (0.31, 0.34, 0.36), 0.84, (0.17, 0.21, 0.24), (0.19, 0.28, 0.18), 0.22),
    'granite': ((1, 0), (0.38, 0.36, 0.33), 0.86, (0.24, 0.21, 0.18), (0.21, 0.29, 0.19), 0.18),
    'basalt':  ((0, 1), (0.22, 0.26, 0.29), 0.72, (0.12, 0.16, 0.20), (0.17, 0.29, 0.17), 0.34),
    'infill':  ((1, 1), (0.25, 0.26, 0.22), 0.92, (0.14, 0.15, 0.12), (0.20, 0.32, 0.19), 0.45),
}


def pack_image(name, pixels, non_color=False):
    img = bpy.data.images.new(name, width=512, height=512, alpha=False)
    if non_color:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.ascontiguousarray(pixels.astype('float32')).reshape(-1))
    img.pack()
    return img


def make_atlas():
    base = np.ones((512, 512, 4), np.float32)
    normal = np.ones_like(base)
    orm = np.ones_like(base)
    x, y = np.meshgrid(np.arange(256) / 256.0, np.arange(256) / 256.0)
    tau = 2.0 * math.pi

    # Layered sedimentary rock waves, chiseled grain, micro-pitting, and fractures.
    broad = (
        np.sin(tau * (x * 1.0 + 0.22 * np.sin(tau * y * 1.0))) * 0.42
        + np.cos(tau * (y * 2.0 + x * 0.5)) * 0.28
        + np.sin(tau * (x * 3.0 - y * 2.0)) * 0.18
    )
    med = (
        np.sin(tau * (x * 6.0 + y * 4.0 + 0.3 * broad)) * 0.30
        + np.cos(tau * (x * 9.0 - y * 7.0)) * 0.22
        + np.sin(tau * (x * 13.0 + y * 11.0)) * 0.14
    )
    grit = (
        np.sin(tau * (x * 23.0 + y * 19.0)) * 0.12
        + np.cos(tau * (x * 37.0 - y * 29.0)) * 0.08
    )
    crack_a = np.exp(-((np.sin(tau * (x * 2.0 + y * 1.0 + 0.16 * broad))) * 6.5) ** 2)
    crack_b = np.exp(-((np.sin(tau * (x * 1.0 - y * 3.0 + 0.14 * med))) * 7.5) ** 2)
    cracks = np.maximum(crack_a, crack_b * 0.85)
    pit = np.clip((-med - 0.22) * 2.2, 0.0, 1.0) ** 2

    for k, ((i, j), rgb, rough, dark, moss, moss_w) in SWATCHES.items():
        # Varied height per stone family so normals carve real tactile depth.
        h = 0.22 * broad + 0.11 * med + 0.045 * grit - 0.13 * cracks - 0.07 * pit
        if k == 'granite':
            h = 0.17 * broad + 0.14 * med + 0.07 * grit - 0.09 * cracks - 0.05 * pit
        elif k == 'basalt':
            h = 0.25 * broad + 0.09 * med + 0.04 * grit - 0.15 * cracks
        elif k == 'infill':
            h = 0.12 * broad + 0.16 * med + 0.09 * grit - 0.08 * pit

        vein = np.clip((broad + 0.3) * 0.65 + 0.35 * cracks, 0.0, 1.0)
        m_mask = np.clip((np.sin(tau * (x * 2.0 - y * 2.0 + 0.35 * broad)) + 0.35) * 0.72, 0.0, 1.0) ** 1.6
        m_mask = np.clip(m_mask * moss_w + cracks * moss_w * 0.65, 0.0, 0.85)

        c = np.array(rgb)[None, None, :] * (1.0 - vein[..., None] * 0.45) + np.array(dark)[None, None, :] * (vein[..., None] * 0.45)
        c = c * (1.0 + 0.18 * broad[..., None] + 0.12 * med[..., None] + 0.08 * grit[..., None] - 0.24 * cracks[..., None] - 0.12 * pit[..., None])
        c = c * (1.0 - m_mask[..., None]) + np.array(moss)[None, None, :] * m_mask[..., None]
        c = np.round(np.clip(c, 0.015, 0.96) * 64.0) / 64.0

        ys = slice(j * 256, (j + 1) * 256)
        xs = slice(i * 256, (i + 1) * 256)
        base[ys, xs, :3] = c

        dy, dx = np.gradient(h)
        nx = -dx * 28.0
        ny = -dy * 28.0
        nz = np.ones_like(nx)
        nlen = np.sqrt(nx * nx + ny * ny + nz * nz)
        normal[ys, xs, :3] = np.round((np.stack([nx / nlen, ny / nlen, nz / nlen], axis=-1) * 0.5 + 0.5) * 48.0) / 48.0

        orm[ys, xs, 0] = 1.0
        orm[ys, xs, 1] = np.round(np.clip(rough - 0.14 * broad + 0.12 * cracks + 0.08 * m_mask, 0.35, 0.98) * 32.0) / 32.0
        orm[ys, xs, 2] = 0.02

    return (
        pack_image('path_512_color', base),
        pack_image('path_512_normal', normal, True),
        pack_image('path_512_orm', orm, True),
    )


def setup_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    imgs = make_atlas()
    mats = {}
    for k, (_, rgb, rough, _, _, _) in SWATCHES.items():
        m = bpy.data.materials.new(k)
        m.use_nodes = True
        m.use_backface_culling = True
        bsdf = m.node_tree.nodes.get('Principled BSDF')
        nt = m.node_tree
        ts = []
        for img in imgs:
            n = nt.nodes.new('ShaderNodeTexImage')
            n.image = img
            ts.append(n)
        nt.links.new(ts[0].outputs['Color'], bsdf.inputs['Base Color'])
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = 0.85
        nt.links.new(ts[1].outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
        sep = nt.nodes.new('ShaderNodeSeparateColor')
        nt.links.new(ts[2].outputs['Color'], sep.inputs['Color'])
        nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
        nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
        mats[k] = m
    return mats


def clip_poly(poly, nx, ny, limit):
    if not poly:
        return []
    out = []
    eps = 1e-8
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da = a[0] * nx + a[1] * ny - limit
        db = b[0] * nx + b[1] * ny - limit
        if da <= eps:
            out.append(a)
        if (da <= eps) != (db <= eps):
            t = da / (da - db)
            out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    clean = []
    for p in out:
        if not clean or math.hypot(p[0] - clean[-1][0], p[1] - clean[-1][1]) > 0.015:
            clean.append(p)
    if len(clean) > 1 and math.hypot(clean[0][0] - clean[-1][0], clean[0][1] - clean[-1][1]) < 0.015:
        clean.pop()
    return clean


def poly_area(poly):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1])) * 0.5)


def make_sculpted_stone(bm, poly, base_z, top_z, tilt_x, tilt_y, rng, mat_idx, uv_layer, swatch_xy):
    """Build a closed, chiseled 3D flagstone with a sculpted subdivided top,
    weathered beveled shoulder, organic rocky height variation, and grounded skirt."""
    n = len(poly)
    if n < 3:
        return
    cx = sum(p[0] for p in poly) / n
    cy = sum(p[1] for p in poly) / n

    def z_surf(x, y, edge_factor):
        # Chiseled rock relief + slight worn concave center + natural slab tilt.
        d = (x - cx) * tilt_x + (y - cy) * tilt_y
        ripple = (
            math.sin(x * 7.3 + y * 5.1) * 0.0045
            + math.cos(x * 13.1 - y * 9.7) * 0.0030
            + math.sin(x * 21.0 + y * 17.0) * 0.0018
        )
        # Worn slight crown on outer rim, subtle dip near foot-worn center.
        crown = -0.005 * (1.0 - edge_factor)
        return top_z + d + ripple + crown

    def inset_pt(p, frac):
        return (cx + (p[0] - cx) * frac, cy + (p[1] - cy) * frac)

    # Four concentric structures: grounded skirt (base_z), lower shoulder, beveled upper rim,
    # inner top ring, and sculpted center vertex.
    r_skirt = [bm.verts.new((p[0], p[1], base_z)) for p in poly]
    r_shld = []
    r_rim = []
    r_inner = []
    for p in poly:
        # Chipped irregular bevel amount per corner.
        chip = rng.uniform(0.86, 0.94)
        q_sh = inset_pt(p, rng.uniform(0.95, 1.00))
        q_rm = inset_pt(p, chip)
        q_in = inset_pt(p, chip * 0.54)
        tz = z_surf(q_rm[0], q_rm[1], 1.0)
        r_shld.append(bm.verts.new((q_sh[0], q_sh[1], tz - rng.uniform(0.012, 0.022))))
        r_rim.append(bm.verts.new((q_rm[0], q_rm[1], tz)))
        r_inner.append(bm.verts.new((q_in[0], q_in[1], z_surf(q_in[0], q_in[1], 0.45) + rng.uniform(-0.003, 0.003))))
    v_ctr = bm.verts.new((cx, cy, z_surf(cx, cy, 0.0) + rng.uniform(-0.003, 0.004)))

    created = []
    # Bottom cap
    try:
        created.append(bm.faces.new(list(reversed(r_skirt))))
    except ValueError:
        pass
    for i in range(n):
        j = (i + 1) % n
        for quad in (
            (r_skirt[i], r_skirt[j], r_shld[j], r_shld[i]),
            (r_shld[i], r_shld[j], r_rim[j], r_rim[i]),
            (r_rim[i], r_rim[j], r_inner[j], r_inner[i]),
        ):
            try:
                created.append(bm.faces.new(quad))
            except ValueError:
                pass
        try:
            created.append(bm.faces.new((r_inner[i], r_inner[j], v_ctr)))
        except ValueError:
            pass

    tx, ty = swatch_xy
    u_off = rng.uniform(0.0, 0.25)
    v_off = rng.uniform(0.0, 0.25)
    rot_a = rng.uniform(0.0, math.tau)
    ca, sa = math.cos(rot_a), math.sin(rot_a)
    for f in created:
        f.material_index = mat_idx
        f.smooth = False
        for loop in f.loops:
            co = loop.vert.co
            rx = (co.x - cx) * ca - (co.y - cy) * sa
            ry = (co.x - cx) * sa + (co.y - cy) * ca
            # Map local coordinates cleanly inside the 256x256 swatch quadrant with safe inset.
            u = (rx * 0.55 + 0.5 + u_off) % 1.0
            v = (ry * 0.55 + 0.5 + v_off) % 1.0
            loop[uv_layer].uv = ((tx + 0.04 + u * 0.90) * 0.5, (ty + 0.04 + v * 0.90) * 0.5)


def export_stones(filename, stones, mats):
    """Build one clean multi-material GLB mesh from a list of (poly, base_z, top_z, tx, ty, mat_name)."""
    mat_names = list(SWATCHES.keys())
    bm = bmesh.new()
    uv_layer = bm.loops.layers.uv.new('AtlasUV')
    rng = random.Random(hash(filename) & 0xFFFFFFFF)
    for poly, bz, tz, tx, ty, mname in stones:
        idx = mat_names.index(mname)
        make_sculpted_stone(bm, poly, bz, tz, tx, ty, rng, idx, uv_layer, SWATCHES[mname][0])
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    me = bpy.data.meshes.new(filename)
    bm.to_mesh(me)
    bm.free()
    me.update()
    for mname in mat_names:
        me.materials.append(mats[mname])
    obj = bpy.data.objects.new(filename, me)
    bpy.context.scene.collection.objects.link(obj)
    bpy.ops.object.select_all(action='DESELECT')
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj

    out_path = OUT / filename
    bpy.ops.export_scene.gltf(
        filepath=str(out_path),
        export_format='GLB',
        use_selection=True,
        export_animations=False,
        export_skins=False,
        export_yup=True,
        export_materials='EXPORT',
        export_texcoords=True,
        export_normals=True,
        export_tangents=True,
    )
    print(f"PATH GLB {filename}: {len(stones)} stones, {len(me.loop_triangles)} tris, {out_path.stat().st_size} bytes")


def road_center_x(game_z):
    # Matches wayside_title.scene old_road: (0.6,12)->(0.6,4.4)->(1.15,-0.2)->(1.45,-2.8)->(0.4,-11)
    pts = [(12.0, 0.6), (4.4, 0.6), (-0.2, 1.15), (-2.8, 1.45), (-11.0, 0.4)]
    for (z0, x0), (z1, x1) in zip(pts, pts[1:]):
        if z1 <= game_z <= z0:
            t = (game_z - z0) / (z1 - z0)
            return x0 + (x1 - x0) * t
    return 1.0


def build_wayside_path():
    mats = setup_scene()
    rng = random.Random(90421)

    # Generate organic Voronoi sites along the wayside approach (game Z from +5.5 to -6.5).
    # Note: Blender Y = -game_Z so export_yup=True maps Blender (x, y, z) -> Game (x, z, -y).
    sites = []
    # Broad central threshold slab directly beneath the arch (game_z=-2.8, x=1.45 -> Blender y=+2.8)
    for row in range(-11, 16):
        gz = -5.8 + row * 0.46
        cx = road_center_x(gz)
        # Wider near the arch and foreground, narrowing softly into the dark woods.
        half_w = 1.05 if -3.4 <= gz <= 3.8 else 0.78
        count = rng.choice([2, 3])
        for c in range(count):
            u = (c + 0.5) / count * 2.0 - 1.0
            x = cx + u * half_w * rng.uniform(0.65, 1.02) + rng.uniform(-0.18, 0.18)
            z = gz + rng.uniform(-0.16, 0.16)
            # Keep organic edge dropout on shoulders so dirt & grass weave between slabs.
            if abs(x - cx) > half_w * 0.78 and rng.random() < 0.32:
                continue
            sites.append((x, -z))  # Blender (x, y)

    stones = []
    # Clip each site into a true irregular Voronoi cell (5-8 sides), shrink slightly for mossy dirt joints,
    # and split ~30% of large slabs into cracked-in-two matching halves!
    for i, p in enumerate(sites):
        box = [(p[0] - 0.9, p[1] - 0.9), (p[0] + 0.9, p[1] - 0.9), (p[0] + 0.9, p[1] + 0.9), (p[0] - 0.9, p[1] + 0.9)]
        poly = box
        for k, q in enumerate(sites):
            if i == k or math.hypot(p[0] - q[0], p[1] - q[1]) > 2.2:
                continue
            nx, ny = q[0] - p[0], q[1] - p[1]
            lim = ((q[0] ** 2 + q[1] ** 2) - (p[0] ** 2 + p[1] ** 2)) * 0.5
            poly = clip_poly(poly, nx, ny, lim)
            if len(poly) < 3:
                break
        if len(poly) < 3:
            continue
        ar = poly_area(poly)
        if ar < 0.055 or ar > 1.25:
            continue

        # Shrink polygon for genuine varied dirt/moss joints (2.5 to 5.5 cm).
        cx = sum(v[0] for v in poly) / len(poly)
        cy = sum(v[1] for v in poly) / len(poly)
        gz = -cy
        if gz > 5.4 or gz < -6.0:
            continue
        dist_center = abs(cx - road_center_x(gz))
        if dist_center > 1.28:
            continue

        shrink = rng.uniform(0.84, 0.92)
        shrunk = [(cx + (v[0] - cx) * shrink, cy + (v[1] - cy) * shrink) for v in poly]

        # Split ~28% of broader stones along an oblique crack line into two weathered halves.
        pieces = [shrunk]
        if ar > 0.24 and rng.random() < 0.28:
            ang = rng.uniform(0.0, math.pi)
            nx, ny = math.cos(ang), math.sin(ang)
            off = cx * nx + cy * ny + rng.uniform(-0.06, 0.06)
            gap = rng.uniform(0.014, 0.026)
            a = clip_poly(shrunk, nx, ny, off - gap)
            b = clip_poly(shrunk, -nx, -ny, -(off + gap))
            if len(a) >= 3 and len(b) >= 3 and poly_area(a) > 0.04 and poly_area(b) > 0.04:
                pieces = [a, b]

        for pc in pieces:
            # Varied material family (edge stones lean darker/mossy, center slabs worn slate/granite).
            if dist_center > 0.72:
                mname = rng.choices(['basalt', 'slate', 'infill'], weights=[45, 35, 20])[0]
            else:
                mname = rng.choices(['slate', 'granite', 'basalt'], weights=[46, 32, 22])[0]
            top_z = rng.uniform(0.018, 0.044)
            # Threshold arch stones slightly prouder and broader.
            if -3.3 <= gz <= -2.2 and dist_center < 0.85:
                top_z = rng.uniform(0.032, 0.048)
            tx = rng.uniform(-0.045, 0.045)
            ty = rng.uniform(-0.045, 0.045)
            stones.append((pc, -0.045, top_z, tx, ty, mname))

    # Add 36 small wedged infill cobbles & broken corner chips tucked along edges & seams.
    for _ in range(36):
        gz = rng.uniform(-5.2, 4.8)
        side = rng.choice([-1, 1])
        x = road_center_x(gz) + side * rng.uniform(0.45, 1.25)
        y = -gz
        ns = rng.choice([5, 6, 7])
        rad = rng.uniform(0.07, 0.16)
        ang0 = rng.uniform(0.0, math.tau)
        poly = [
            (x + math.cos(ang0 + k * math.tau / ns) * rad * rng.uniform(0.75, 1.25),
             y + math.sin(ang0 + k * math.tau / ns) * rad * rng.uniform(0.70, 1.20))
            for k in range(ns)
        ]
        mname = rng.choice(['basalt', 'infill', 'slate'])
        stones.append((poly, -0.04, rng.uniform(0.014, 0.036), rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08), mname))

    export_stones('wayside_path.glb', stones, mats)


def build_orravel_crossroads():
    mats = setup_scene()
    rng = random.Random(51029)
    # Organic weathered crossroads & hearth-square flagstone cluster (~5.8m diameter)
    # with natural irregular drop-off into the surrounding trodden-earth streets.
    sites = []
    for gx in range(-6, 7):
        for gy in range(-6, 7):
            x = (gx + 0.5 * (gy % 2)) * 0.62 + rng.uniform(-0.20, 0.20)
            y = gy * 0.56 + rng.uniform(-0.18, 0.18)
            r = math.hypot(x, y)
            if r > 3.1:
                continue
            if r > 2.1 and rng.random() < (r - 2.0) * 0.55:
                continue
            sites.append((x, y))

    stones = []
    for i, p in enumerate(sites):
        poly = [(p[0] - 0.8, p[1] - 0.8), (p[0] + 0.8, p[1] - 0.8), (p[0] + 0.8, p[1] + 0.8), (p[0] - 0.8, p[1] + 0.8)]
        for k, q in enumerate(sites):
            if i == k or math.hypot(p[0] - q[0], p[1] - q[1]) > 2.0:
                continue
            nx, ny = q[0] - p[0], q[1] - p[1]
            lim = ((q[0] ** 2 + q[1] ** 2) - (p[0] ** 2 + p[1] ** 2)) * 0.5
            poly = clip_poly(poly, nx, ny, lim)
            if len(poly) < 3:
                break
        if len(poly) < 3 or poly_area(poly) < 0.06:
            continue
        cx = sum(v[0] for v in poly) / len(poly)
        cy = sum(v[1] for v in poly) / len(poly)
        shrink = rng.uniform(0.84, 0.92)
        shrunk = [(cx + (v[0] - cx) * shrink, cy + (v[1] - cy) * shrink) for v in poly]
        r = math.hypot(cx, cy)
        mname = rng.choices(['slate', 'granite', 'basalt', 'infill'], weights=[40, 28, 22, 10] if r < 2.0 else [25, 20, 35, 20])[0]
        top_z = rng.uniform(0.015, 0.038) * (1.0 - max(0.0, (r - 2.2) * 0.25))
        stones.append((shrunk, -0.04, max(0.012, top_z), rng.uniform(-0.04, 0.04), rng.uniform(-0.04, 0.04), mname))

    export_stones('orravel_flags.glb', stones, mats)


if __name__ == '__main__':
    build_wayside_path()
    build_orravel_crossroads()
