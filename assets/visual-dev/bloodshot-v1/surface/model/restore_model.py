#!/usr/bin/env python3
"""Restore exact archived village GLB from gzip parts, validating SHA-256."""
from pathlib import Path
import argparse
import gzip
import hashlib
import os
import shutil
import tempfile

def restore(out: Path) -> None:
    model = Path(__file__).resolve().parent
    parts = sorted(model.glob("village.glb.gz.part-*"))
    if not parts or [p.name for p in parts] != [
        f"village.glb.gz.part-{i:03d}" for i in range(len(parts))
    ]:
        raise ValueError("missing or nonconsecutive gzip parts")
    expected = (model / "village.glb.sha256").read_text().strip()
    out = out.resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as td:
        packed = Path(td) / "village.glb.gz"
        temp = Path(td) / "village.glb"
        with packed.open("wb") as dst:
            for p in parts:
                with p.open("rb") as src:
                    shutil.copyfileobj(src, dst)
        with gzip.open(packed, "rb") as src, temp.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        digest = hashlib.sha256()
        with temp.open("rb") as src:
            if src.read(4) != b"glTF":
                raise ValueError("restored file does not have a GLB header")
            src.seek(0)
            for chunk in iter(lambda: src.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != expected:
            raise ValueError("restored GLB SHA-256 does not match archive")
        os.replace(temp, out)
    print(f"{out}: {out.stat().st_size:,} bytes, SHA-256 {expected}")

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("output", type=Path, help="output GLB path")
    restore(p.parse_args().output)
