"""Original No Origin 3D carved basalt-and-gold title monument generator, Blender >=4.3.
Run: /opt/homebrew/bin/blender -b --factory-startup -t 4 --python-exit-code 1 --python tools/title_monument.py

Builds `game/no_origin/assets/title_monument.glb`:
Real 3D extruded, beveled Cinzel Decorative ('starry.ttf') typography for "NO ORIGIN"
forged from hammered burnished gold & carved dark basalt backing with a suspended
carved rune-diamond crest bar underneath, catching real dynamic brazier firelight
and casting physical shadows in wayside_title.scene.
"""
from pathlib import Path
import math
import bpy
import bmesh
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FONT_PATH = ROOT / 'game/no_origin/assets/fonts/starry.ttf'
OUT_PATH = ROOT / 'game/no_origin/assets/title_monument.glb'


def pack_image(name, pixels, non_color=False):
    img = bpy.data.images.new(name, width=256, height=256, alpha=False)
    if non_color:
        img.colorspace_settings.name = 'Non-Color'
    img.pixels.foreach_set(np.ascontiguousarray(pixels.astype('float32')).reshape(-1))
    img.pack()
    return img


def make_pbr_maps():
    x, y = np.meshgrid(np.arange(256) / 256.0, np.arange(256) / 256.0)
    tau = 2.0 * math.pi
    broad = (
        np.sin(tau * (x * 2.0 + 0.3 * np.sin(tau * y * 2.0))) * 0.45
        + np.cos(tau * (y * 3.0 - x * 2.0)) * 0.30
    )
    fine = (
        np.sin(tau * (x * 11.0 + y * 9.0)) * 0.16
        + np.cos(tau * (x * 19.0 - y * 17.0)) * 0.10
    )
    crack = np.exp(-((np.sin(tau * (x * 3.0 + y * 2.0 + 0.2 * broad))) * 7.0) ** 2)

    # Hammered antique burnished gold face material
    g_col = np.ones((256, 256, 4), np.float32)
    g_nrm = np.ones_like(g_col)
    g_orm = np.ones_like(g_col)
    gh = 0.14 * broad + 0.08 * fine - 0.05 * crack
    patina = np.clip((broad + 0.2) * 0.55 + crack * 0.5, 0.0, 1.0)
    base_gold = np.array([0.86, 0.64, 0.28])[None, None, :]
    dark_bronze = np.array([0.36, 0.24, 0.11])[None, None, :]
    gc = base_gold * (1.0 - patina[..., None] * 0.38) + dark_bronze * (patina[..., None] * 0.38)
    gc = np.clip(gc * (1.0 + 0.10 * fine[..., None]), 0.04, 0.98)
    g_col[..., :3] = gc
    dy, dx = np.gradient(gh)
    nx, ny, nz = -dx * 22.0, -dy * 22.0, np.ones_like(dx)
    nl = np.sqrt(nx * nx + ny * ny + nz * nz)
    g_nrm[..., :3] = np.stack([nx / nl, ny / nl, nz / nl], axis=-1) * 0.5 + 0.5
    g_orm[..., 0] = 1.0
    g_orm[..., 1] = np.clip(0.32 + 0.18 * patina - 0.06 * fine, 0.18, 0.62)
    g_orm[..., 2] = 0.84

    # Carved weathered basalt/iron bevel & backing
    s_col = np.ones((256, 256, 4), np.float32)
    s_nrm = np.ones_like(s_col)
    s_orm = np.ones_like(s_col)
    sh = 0.22 * broad + 0.12 * fine - 0.14 * crack
    sc = np.array([0.16, 0.17, 0.21])[None, None, :] * (1.0 + 0.22 * broad[..., None] + 0.14 * fine[..., None] - 0.30 * crack[..., None])
    s_col[..., :3] = np.clip(sc, 0.02, 0.5)
    dy, dx = np.gradient(sh)
    nx, ny, nz = -dx * 30.0, -dy * 30.0, np.ones_like(dx)
    nl = np.sqrt(nx * nx + ny * ny + nz * nz)
    s_nrm[..., :3] = np.stack([nx / nl, ny / nl, nz / nl], axis=-1) * 0.5 + 0.5
    s_orm[..., 0] = 1.0
    s_orm[..., 1] = np.clip(0.76 + 0.12 * crack, 0.55, 0.96)
    s_orm[..., 2] = 0.14

    return (
        (pack_image('gold_col', g_col), pack_image('gold_nrm', g_nrm, True), pack_image('gold_orm', g_orm, True)),
        (pack_image('stone_col', s_col), pack_image('stone_nrm', s_nrm, True), pack_image('stone_orm', s_orm, True)),
    )


def make_mat(name, imgs, emissive_rgb=None, emissive_str=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True
    nt = m.node_tree
    bsdf = nt.nodes.get('Principled BSDF')

    t_col = nt.nodes.new('ShaderNodeTexImage')
    t_col.image = imgs[0]
    t_nrm = nt.nodes.new('ShaderNodeTexImage')
    t_nrm.image = imgs[1]
    t_orm = nt.nodes.new('ShaderNodeTexImage')
    t_orm.image = imgs[2]

    sep = nt.nodes.new('ShaderNodeSeparateColor')
    nrm_map = nt.nodes.new('ShaderNodeNormalMap')
    nrm_map.inputs['Strength'].default_value = 0.85

    nt.links.new(t_col.outputs['Color'], bsdf.inputs['Base Color'])
    nt.links.new(t_orm.outputs['Color'], sep.inputs['Color'])
    nt.links.new(sep.outputs['Green'], bsdf.inputs['Roughness'])
    nt.links.new(sep.outputs['Blue'], bsdf.inputs['Metallic'])
    nt.links.new(t_nrm.outputs['Color'], nrm_map.inputs['Color'])
    nt.links.new(nrm_map.outputs['Normal'], bsdf.inputs['Normal'])
    if emissive_rgb is not None and emissive_str > 0.0:
        bsdf.inputs['Emission Color'].default_value = (*emissive_rgb, 1.0)
        bsdf.inputs['Emission Strength'].default_value = emissive_str
    return m


def make_ember_mat():
    m = bpy.data.materials.new('ember_core')
    m.use_nodes = True
    m.use_backface_culling = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = (1.0, 0.72, 0.30, 1.0)
    bsdf.inputs['Roughness'].default_value = 0.25
    bsdf.inputs['Metallic'].default_value = 0.1
    bsdf.inputs['Emission Color'].default_value = (1.0, 0.62, 0.22, 1.0)
    bsdf.inputs['Emission Strength'].default_value = 2.6
    return m


def box_uv_project(obj, scale=0.75):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv].uv = (co.x * scale, co.y * scale)
            elif ax >= ay:
                loop[uv].uv = (co.y * scale, co.z * scale)
            else:
                loop[uv].uv = (co.x * scale, co.z * scale)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def build_monument():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    gold_imgs, stone_imgs = make_pbr_maps()
    mat_gold = make_mat('burnished_gold', gold_imgs, emissive_rgb=(0.95, 0.62, 0.22), emissive_str=0.22)
    mat_stone = make_mat('carved_basalt', stone_imgs)
    mat_ember = make_ember_mat()

    font = bpy.data.fonts.load(str(FONT_PATH))

    # 1. Front burnished-gold 3D sculpted letters ("NO ORIGIN")
    bpy.ops.object.text_add(location=(0.0, 0.0, 0.0))
    txt_gold = bpy.context.active_object
    txt_gold.name = 'title_gold'
    txt_gold.data.body = 'NO ORIGIN'
    txt_gold.data.font = font
    txt_gold.data.align_x = 'CENTER'
    txt_gold.data.align_y = 'CENTER'
    txt_gold.data.size = 0.56
    txt_gold.data.space_character = 1.08
    txt_gold.data.resolution_u = 6
    txt_gold.data.extrude = 0.042
    txt_gold.data.bevel_depth = 0.011
    txt_gold.data.bevel_resolution = 2
    txt_gold.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    txt_gold.data.materials.append(mat_gold)
    box_uv_project(txt_gold, 0.85)

    # 2. Deeper carved basalt shadow backing letters seated slightly behind gold inlay
    bpy.ops.object.text_add(location=(0.0, 0.055, -0.008))
    txt_stone = bpy.context.active_object
    txt_stone.name = 'title_basalt'
    txt_stone.data.body = 'NO ORIGIN'
    txt_stone.data.font = font
    txt_stone.data.align_x = 'CENTER'
    txt_stone.data.align_y = 'CENTER'
    txt_stone.data.size = 0.565
    txt_stone.data.space_character = 1.08
    txt_stone.data.resolution_u = 5
    txt_stone.data.extrude = 0.068
    txt_stone.data.bevel_depth = 0.015
    txt_stone.data.bevel_resolution = 1
    txt_stone.rotation_euler = (math.pi * 0.5, 0.0, 0.0)
    bpy.ops.object.convert(target='MESH')
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    txt_stone.data.materials.append(mat_stone)
    box_uv_project(txt_stone, 0.75)

    # 3. Carved 3D forged-iron & gold filigree rule + glowing ember diamond crest below text
    parts = [txt_gold, txt_stone]
    # Tapered forged bar
    bm = bmesh.new()
    # Bar spans x = -1.35 .. +1.35, z = -0.34
    bar_pts = [
        (-1.42, 0.0, -0.34), (-0.16, 0.0, -0.34),
        (0.16, 0.0, -0.34), (1.42, 0.0, -0.34),
    ]
    for (x0, x1) in [(-1.42, -0.14), (0.14, 1.42)]:
        # Left/right tapered forged spear-bars
        r_inner = 0.014
        r_outer = 0.004
        c0 = [
            bm.verts.new((x0, -r_outer, -0.34 - r_outer)),
            bm.verts.new((x0,  r_outer, -0.34 - r_outer)),
            bm.verts.new((x0,  r_outer, -0.34 + r_outer)),
            bm.verts.new((x0, -r_outer, -0.34 + r_outer)),
        ] if x0 < 0 else [
            bm.verts.new((x0, -r_inner, -0.34 - r_inner)),
            bm.verts.new((x0,  r_inner, -0.34 - r_inner)),
            bm.verts.new((x0,  r_inner, -0.34 + r_inner)),
            bm.verts.new((x0, -r_inner, -0.34 + r_inner)),
        ]
        c1 = [
            bm.verts.new((x1, -r_inner, -0.34 - r_inner)),
            bm.verts.new((x1,  r_inner, -0.34 - r_inner)),
            bm.verts.new((x1,  r_inner, -0.34 + r_inner)),
            bm.verts.new((x1, -r_inner, -0.34 + r_inner)),
        ] if x0 < 0 else [
            bm.verts.new((x1, -r_outer, -0.34 - r_outer)),
            bm.verts.new((x1,  r_outer, -0.34 - r_outer)),
            bm.verts.new((x1,  r_outer, -0.34 + r_outer)),
            bm.verts.new((x1, -r_outer, -0.34 + r_outer)),
        ]
        bm.faces.new(list(reversed(c0)))
        bm.faces.new(c1)
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((c0[i], c1[i], c1[j], c0[j]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me_bar = bpy.data.meshes.new('crest_bar')
    bm.to_mesh(me_bar)
    bm.free()
    obj_bar = bpy.data.objects.new('crest_bar', me_bar)
    bpy.context.scene.collection.objects.link(obj_bar)
    obj_bar.data.materials.append(mat_gold)
    box_uv_project(obj_bar, 1.0)
    parts.append(obj_bar)

    # Central faceted glowing ember-crystal diamond at (0, 0, -0.34)
    bm = bmesh.new()
    v_top = bm.verts.new((0.0, 0.0, -0.34 + 0.088))
    v_bot = bm.verts.new((0.0, 0.0, -0.34 - 0.088))
    v_l   = bm.verts.new((-0.105, 0.0, -0.34))
    v_r   = bm.verts.new(( 0.105, 0.0, -0.34))
    v_f   = bm.verts.new((0.0, -0.055, -0.34))
    v_b   = bm.verts.new((0.0,  0.055, -0.34))
    for tri in (
        (v_top, v_f, v_r), (v_top, v_r, v_b), (v_top, v_b, v_l), (v_top, v_l, v_f),
        (v_bot, v_r, v_f), (v_bot, v_b, v_r), (v_bot, v_l, v_b), (v_bot, v_f, v_l),
    ):
        bm.faces.new(tri)
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    me_gem = bpy.data.meshes.new('ember_diamond')
    bm.to_mesh(me_gem)
    bm.free()
    obj_gem = bpy.data.objects.new('ember_diamond', me_gem)
    bpy.context.scene.collection.objects.link(obj_gem)
    obj_gem.data.materials.append(mat_ember)
    parts.append(obj_gem)

    # Join all parts cleanly into one multi-material GLB facing +Z (so Bones' gltf.turn makes it face -Z -> +Z camera cleanly)
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
    bpy.context.view_layer.objects.active = txt_gold
    bpy.ops.object.join()
    joined = bpy.context.active_object
    joined.name = 'title_monument'
    # Rotate 180° around Z in Blender so after gltf.turn in Bones, gold face points toward +Z (toward camera)!
    joined.rotation_euler = (0.0, 0.0, math.pi)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

    bpy.ops.export_scene.gltf(
        filepath=str(OUT_PATH),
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
    print(f"TITLE MONUMENT GLB: {len(joined.data.polygons)} polys, {OUT_PATH.stat().st_size} bytes")


if __name__ == '__main__':
    build_monument()
