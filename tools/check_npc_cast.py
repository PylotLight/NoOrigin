"""Check No Origin's NPC GLBs without Blender or an external validator."""
from pathlib import Path
import argparse
import json
import math
import struct
from check_shrine_kit import png_pixel

# Authored base-color anchors; do not confuse PNG bytes with linear RGB.
COLOR_ANCHORS = {"maren": ("Apron", (180,130,80)), "pell": ("Coat", (107,135,84)), "cantor": ("Coat", (56,88,101))}

JOINTS = {"Hips", "Spine", "Chest", "Neck", "Head"} | {
    side + name for side in ("Left", "Right") for name in
    ("Shoulder", "UpperArm", "LowerArm", "Hand", "UpperLeg", "LowerLeg", "Foot", "Toes")
}
PARTS = {
    "maren": {"HearthApron", "WoolSkirt", "WoolShoulderWrap"},
    "pell": {"ShortTravelHood", "ApprenticeOvertunic", "LedgerSatchel"},
    "cantor": {"HighDrownedHood", "TidalVestment", "CeremonialStole", "ShoulderCope"},
}
TYPES = {5121: "B", 5123: "H", 5125: "I", 5126: "f"}

def validate(path, kind):
    raw = path.read_bytes()
    magic, version, total = struct.unpack_from("<4sII", raw)
    assert (magic, version, total) == (b"glTF", 2, len(raw))
    size, tag = struct.unpack_from("<I4s", raw, 12)
    assert tag == b"JSON"
    d = json.loads(raw[20:20+size])
    binary_size, tag = struct.unpack_from("<I4s", raw, 20+size)
    assert tag == b"BIN\0"
    data = raw[28+size:28+size+binary_size]
    assert len(data) == binary_size
    assert not any("draco" in x.lower() or "meshopt" in x.lower() for x in d.get("extensionsUsed", []))
    assert len(d["buffers"]) == len(d["skins"]) == 1
    assert not d.get("animations")
    assert "uri" not in d["buffers"][0]
    for view in d["bufferViews"]:
        assert view.get("buffer", 0) == 0
        assert view.get("byteOffset", 0) + view["byteLength"] <= len(data)
    skin = d["skins"][0]
    assert len(skin["joints"]) == len(JOINTS)
    assert {d["nodes"][i]["name"] for i in skin["joints"]} == JOINTS

    def values(i):
        a = d["accessors"][i]
        assert not a.get("sparse")
        view = d["bufferViews"][a["bufferView"]]
        dims = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}[a["type"]]
        fmt = "<" + TYPES[a["componentType"]] * dims
        size = struct.calcsize(fmt)
        stride = view.get("byteStride", size)
        offset = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        assert a.get("byteOffset", 0) + max(a["count"] - 1, 0)*stride + size <= view["byteLength"]
        return [struct.unpack_from(fmt, data, offset+j*stride) for j in range(a["count"])]

    ibm = values(skin["inverseBindMatrices"])
    assert len(ibm) == 21 and all(math.isfinite(x) for row in ibm for x in row)
    nodes = [n for n in d["nodes"] if "mesh" in n]
    assert all(n.get("skin") == 0 for n in nodes)
    assert len(nodes) == 11
    parts = {n["name"].rsplit(".", 1)[-1] for n in nodes}
    assert PARTS[kind] <= parts
    triangles = verts = primitives = 0
    for m in d["meshes"]:
        for p in m["primitives"]:
            a = p["attributes"]
            assert {"POSITION", "NORMAL", "TEXCOORD_0", "JOINTS_0", "WEIGHTS_0"} <= a.keys()
            assert "JOINTS_1" not in a and p.get("mode", 4) == 4
            pos = values(a["POSITION"])
            normals = values(a["NORMAL"])
            uv = values(a["TEXCOORD_0"])
            joints, weights = values(a["JOINTS_0"]), values(a["WEIGHTS_0"])
            assert len(pos) == len(normals) == len(uv) == len(joints) == len(weights)
            assert all(math.isfinite(x) for row in pos + normals + uv for x in row)
            assert all(0 <= j < len(JOINTS) for row in joints for j in row)
            assert all(abs(sum(row)-1.0) < 1e-4 and all(0 <= w <= 1 for w in row) for row in weights)
            indexes = values(p["indices"])
            assert len(indexes) % 3 == 0 and all(0 <= x[0] < len(pos) for x in indexes)
            triangles += len(indexes)//3
            verts += len(pos)
            primitives += 1
    assert triangles < 12000 and len(raw) < 600000
    assert all("bufferView" in i and i["mimeType"] in ("image/png", "image/jpeg") for i in d["images"])
    label, expected = COLOR_ANCHORS[kind]
    material = next(m for m in d["materials"] if m["name"] == kind+"."+label)
    texture = d["textures"][material["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
    image = d["images"][texture["source"]]
    view = d["bufferViews"][image["bufferView"]]
    offset = view.get("byteOffset", 0)
    png = data[offset:offset+view["byteLength"]]
    actual = png_pixel(png, 32, 32)
    assert all(.76*a <= b <= 1.08*a for a,b in zip(expected,actual)), (kind,label,actual,expected)
    return dict(asset=kind, color_anchor=actual, bytes=len(raw), triangles=triangles, vertices=verts, primitives=primitives,
                mesh_nodes=len(nodes), joints=len(JOINTS), materials=len(d["materials"]), images=len(d["images"]))

if __name__ == "__main__":
    root = Path(__file__).resolve().parents[1]
    parser = argparse.ArgumentParser()
    parser.add_argument("--directory", type=Path, default=root/"game/no_origin/assets/characters")
    parser.add_argument("--suffix", default="")
    args = parser.parse_args()
    for kind in PARTS:
        print(json.dumps(validate(args.directory/(kind+args.suffix+".glb"), kind)))
