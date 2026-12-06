#!/usr/bin/env python3
"""Generate the self-contained AM catalog payloads from the shared installer."""
from pathlib import Path
root=Path(__file__).resolve().parent
helper=(root/'installer.py').read_text()
for arch in ['x86_64','aarch64']:
    path=root/'programs'/arch/'kittytune';path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('''#!/bin/sh
# AM INSTALL SCRIPT VERSION 3.5
set -eu
APP=kittytune
command -v python3 >/dev/null 2>&1 || { echo 'KittyTune installation requires Python 3' >&2; exit 1; }
ROOT="/opt/$APP"
mkdir -p "$ROOT"
cat > "$ROOT/installer.py" <<'KITTYTUNE_PYTHON'
'''+helper+'''KITTYTUNE_PYTHON
exec python3 "$ROOT/installer.py" --root "$ROOT" --bin-dir "/usr/local/bin" --desktop-dir "/usr/local/share/applications" --arch '''+arch+'\n')
    path.chmod(0o755)
