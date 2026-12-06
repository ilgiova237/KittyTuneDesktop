#!/usr/bin/env python3
"""Read ELF metadata from extracted release files without running them."""
import argparse
import json
from pathlib import Path
import re
import subprocess

def audit(root):
    root = root.resolve(strict=True)
    files = []
    for path in sorted(root.rglob('*')):
        if path.is_symlink() or not path.is_file():
            continue
        with path.open('rb') as stream:
            if stream.read(4) != b'\x7fELF': continue
        headers = subprocess.check_output(['readelf', '-h', str(path)], text=True)
        dynamic = subprocess.check_output(['readelf', '-d', str(path)], text=True)
        machine = re.search(r'^\s*Machine:\s*(.+)$', headers, re.MULTILINE)
        files.append(dict(path=str(path.relative_to(root)), machine=machine[1] if machine else None,
                          needed=re.findall(r'\(NEEDED\).*?\[([^]]+)\]', dynamic),
                          runtime_paths=re.findall(r'\((?:RUNPATH|RPATH)\).*?\[([^]]*)\]', dynamic)))
    if not files: raise ValueError('No ELF files found in extracted application')
    return dict(files=files, needed_libraries=sorted({n for f in files for n in f['needed']}))

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('root',type=Path);args=parser.parse_args()
    print(json.dumps(audit(args.root),indent=2))
