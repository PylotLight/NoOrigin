"""Offline GLB budget, texture, and hull-shape checks for Q1 shrine assets."""
from pathlib import Path
import json
import math
import struct
import zlib

ASSETS = Path(__file__).resolve().parents[1]/"game/no_origin/assets/shrine"
MODULES = {"floor", "threshold", "basin", "ward", "brazier", "ecology", "backdrop"}

def png_pixel(png, x, y):
    # Read a standard 8-bit RGB(A) PNG with standard scanline filters. No PIL
    # dependency; catch a double-sRGB-decode regression in packed Blender maps.
    w,h,depth,kind,_,_,interlace=struct.unpack_from(">IIBBBBB",png,16)
    assert depth==8 and kind in (2,6) and interlace==0
    channels=3 if kind==2 else 4
    i=8;pieces=[]
    while i<len(png):
        length,tag=struct.unpack_from(">I4s",png,i)
        if tag==b"IDAT":pieces.append(png[i+8:i+8+length])
        i+=length+12
    data=zlib.decompress(b"".join(pieces));stride=w*channels;prev=bytearray(stride)
    for row in range(y+1):
        off=row*(stride+1);flt=data[off]
        curr=bytearray(data[off+1:off+1+stride])
        for k in range(stride):
            a=curr[k-channels] if k>=channels else 0;b=prev[k];c=prev[k-channels] if k>=channels else 0
            if flt==1:p=a
            elif flt==2:p=b
            elif flt==3:p=(a+b)//2
            elif flt==4:
                q=a+b-c;pa,pb,pc=abs(q-a),abs(q-b),abs(q-c)
                p=a if pa<=pb and pa<=pc else b if pb<=pc else c
            else:
                assert flt==0;p=0
            curr[k]=(curr[k]+p)&255
        prev=curr
    return tuple(prev[x*channels:x*channels+3])

def validate(path):
    raw = path.read_bytes()
    assert struct.unpack_from("<4sII", raw) == (b"glTF", 2, len(raw))
    size, tag = struct.unpack_from("<I4s", raw, 12)
    assert tag == b"JSON"
    d = json.loads(raw[20:20+size])
    nbin, tag = struct.unpack_from("<I4s", raw, 20+size)
    assert tag == b"BIN\0" and nbin + 28 + size == len(raw)
    blob = raw[28+size:]
    assert not d.get("skins") and not d.get("animations")
    assert len(d["buffers"]) == 1 and "uri" not in d["buffers"][0]
    assert "KHR_draco_mesh_compression" not in d.get("extensionsUsed", [])
    for v in d["bufferViews"]:
        assert v.get("buffer",0) == 0 and v.get("byteOffset",0)+v["byteLength"] <= len(blob)
    for img in d["images"]:
        assert img["mimeType"] == "image/png"
        view=d["bufferViews"][img["bufferView"]];o=view.get("byteOffset",0)
        assert blob[o:o+8] == b"\x89PNG\r\n\x1a\n"
        assert struct.unpack_from(">II",blob,o+16) == (512,512)
        if img["name"]=="shrine_512_color":
            dry=png_pixel(blob[o:o+view["byteLength"]],128,400)
            # Intended authored slate color around RGB 80–110, not 24–35
            # (double gamma decode after packing linear pixel bytes).
            assert 70<=dry[0]<=115 and 75<=dry[1]<=130 and 80<=dry[2]<=140,dry
    assert len(d["images"]) == 3
    atlas_materials=0
    for m in d['materials']:
        if m['name'] not in ('slate','damp','brass','root'):
            continue
        pbr=m["pbrMetallicRoughness"]
        assert "baseColorTexture" in pbr and "metallicRoughnessTexture" in pbr and "normalTexture" in m
        atlas_materials+=1
    assert atlas_materials
    triangles=primitives=0
    bounds={}
    for node in d["nodes"]:
        assert "mesh" in node
        assert not node.get("rotation") and not node.get("translation") and not node.get("scale")
        lo=[float("inf")]*3;hi=[float("-inf")]*3
        for p in d["meshes"][node["mesh"]]["primitives"]:
            a=p["attributes"]
            assert {"POSITION","NORMAL","TEXCOORD_0"} <= a.keys()
            pos=d["accessors"][a["POSITION"]]
            idx=d["accessors"][p["indices"]]
            assert p.get("mode",4)==4 and idx["count"]%3==0
            assert idx.get("max",[pos["count"]-1])[0]<pos["count"]
            assert all(math.isfinite(v) for v in pos["min"]+pos["max"])
            lo=[min(lo[i],pos["min"][i]) for i in range(3)]
            hi=[max(hi[i],pos["max"][i]) for i in range(3)]
            triangles+=idx["count"]//3;primitives+=1
        bounds[node["name"]]=(lo,hi)
    # A collision-bearing imported GLB becomes per-mesh convex hulls. Validate
    # the mesh group bounds cannot bridge the actual pool or shaft opening.
    if path.stem=="basin":
        for name,(lo,hi) in bounds.items():
            assert (lo[0] > 1.09 or hi[0] < -1.09 or lo[2] > .82 or hi[2] < -.82),name
    if path.stem=="threshold":
        for name,(lo,hi) in bounds.items():
            assert (lo[0] >= .95 or hi[0] <= -.95 or lo[1] >= 1.74),name
    assert triangles<6500 and primitives<=12 and len(raw)<850000
    return {"module":path.stem,"triangles":triangles,"primitives":primitives,"bytes":len(raw),"atlas_maps":len(d["images"])}

if __name__=="__main__":
    found={p.stem for p in ASSETS.glob("*.glb")}
    assert found==MODULES,(found,MODULES)
    rows=[validate(ASSETS/(n+".glb")) for n in sorted(MODULES)]
    for row in rows:print(json.dumps(row))
    total=sum(r["triangles"] for r in rows)
    size=sum(r["bytes"] for r in rows)
    assert total<=18000 and size<=4_200_000
    print(f"Total {total} triangles, {size} bytes; all 7 modules validated.")
