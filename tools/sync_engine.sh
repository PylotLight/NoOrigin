#!/usr/bin/env bash
# Mirror the repository's game/ packages into the pinned Bones engine
# workspace as hard links, and register them as workspace members.
#
# The engine checkout is machine-local state (a pinned Bones 0.11.0 fetch);
# repo game/ packages live beside it as games/<name>. Hard links keep one
# source of truth: edit in the repo, build in the engine. Re-run this after
# adding packages or files, or after the engine checkout is re-fetched.
#
#   tools/sync_engine.sh
#   BONES_ENGINE=/path/to/engine tools/sync_engine.sh
set -euo pipefail

ENGINE="${BONES_ENGINE:-$HOME/.cache/bones/place/engine-afeb953e55956a96}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -d "$ENGINE/games" ]; then
    echo "sync_engine: no engine checkout at $ENGINE (set BONES_ENGINE)" >&2
    exit 1
fi

for pkg in motion no_origin content sim; do
    [ -d "$REPO/game/$pkg" ] || continue
    mkdir -p "$ENGINE/games/$pkg"
    # Hard-link every file (repo wins); subdirectories included.
    (cd "$REPO/game/$pkg" && find . -type f -print0) | while IFS= read -r -d '' f; do
        mkdir -p "$ENGINE/games/$pkg/$(dirname "$f")"
        ln -f "$REPO/game/$pkg/$f" "$ENGINE/games/$pkg/$f"
    done
    echo "synced game/$pkg -> games/$pkg"
done

python3 - "$ENGINE/workspace.blood" <<'PY'
import sys
from pathlib import Path
p = Path(sys.argv[1])
s = p.read_text()
changed = False
for pkg in ("content", "motion", "no_origin", "sim"):
    member = f'"games/{pkg}"'
    if member not in s:
        # Insert alphabetically among the games/* members.
        marker = '"games/motion"' if '"games/motion"' in s else '"games/'
        if marker == '"games/':
            idx = s.index(marker)
            s = s[:idx] + member + ", " + s[idx:]
        else:
            s = s.replace(marker, member + ", " + marker)
        changed = True
        print(f"registered member games/{pkg}")
if changed:
    p.write_text(s)
else:
    print("workspace members already registered")
PY

echo "sync_engine: ok (check with: cd \"$ENGINE\" && BLOOD_TOOLCHAIN=0.0.28 blood check games/content games/motion games/no_origin)"
