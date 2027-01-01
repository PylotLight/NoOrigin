#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
BLOOD="${BLOOD:-blood}"
"$BLOOD" --version
"$BLOOD" check --all-errors
"$BLOOD" build ember.step -o web/game.wasm --emit cdylib --target wasm32-unknown-unknown --opt z --lto full
python3 - <<'PY'
from pathlib import Path
import base64
p=Path('web')
s=(p/'index.template.html').read_text()
for token,file in [('__WASM__',p/'game.wasm'),('__HERO__',Path('assets/hero.png'))]:
    s=s.replace(token,base64.b64encode(file.read_bytes()).decode())
s=s.replace('__WGSL__',(p/'present.wgsl').read_text())
(p/'index.html').write_text(s)
PY
node tests/core.mjs
