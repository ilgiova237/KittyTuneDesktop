#!/usr/bin/env python3
"""Verified AppImage installer/update helper embedded into the AM catalog scripts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shlex
import tempfile
import urllib.request

BASE='https://github.com/alan7383/KittyTuneDesktop'
ICON_URL='https://raw.githubusercontent.com/alan7383/KittyTuneDesktop/v2.0.0/src/main/resources/icons/kittytune_linux.png'
ICON_SHA256='757119b03110297e61052f0955a2a39bdc9f839bf3d367f61ceee4fb2667415b'

def json_url(url):
    with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'KittyTune-AM'}),timeout=60) as response:
        return json.load(response)

def select_asset(releases,arch):
    stable=[r for r in releases if re.fullmatch(r'v\d+\.\d+\.\d+',r.get('tag_name','')) and not r.get('draft') and not r.get('prerelease')]
    if not stable: raise ValueError('No stable release found')
    release=max(stable,key=lambda r:tuple(map(int,r['tag_name'][1:].split('.'))))
    name=f"KittyTune-{release['tag_name'][1:]}-{arch}.AppImage"
    matches=[a for a in release['assets'] if a.get('name')==name]
    if len(matches)!=1: raise ValueError('Missing or ambiguous architecture asset')
    a=matches[0]
    if a.get('state')!='uploaded' or a.get('browser_download_url')!=f"{BASE}/releases/download/{release['tag_name']}/{name}" or not re.fullmatch('sha256:[0-9a-fA-F]{64}',a.get('digest','')):
        raise ValueError('Invalid release asset metadata')
    return release,a

def atomic_download(url,digest,path,size=None):
    path.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent,delete=False) as handle:
        temporary=Path(handle.name)
        try:
            h=hashlib.sha256();count=0
            with urllib.request.urlopen(url,timeout=120) as response:
                while chunk:=response.read(1024*1024):
                    h.update(chunk);count+=len(chunk);handle.write(chunk)
            handle.close()
            if h.hexdigest()!=digest.lower() or (size is not None and count!=size):
                raise ValueError('Downloaded file failed SHA-256 or size verification')
            temporary.chmod(0o755)
            os.replace(temporary,path)
        finally: temporary.unlink(missing_ok=True)

def desktop_quote(path):
    return '"'+str(path).replace('\\','\\\\').replace('"','\\"').replace('`','\\`').replace('$','\\$')+'"'

def install(root,bin_dir,desktop_dir,arch,release,asset):
    root.mkdir(parents=True,exist_ok=True)
    previous=root/'release.json'
    if previous.is_file():
        tag=json.loads(previous.read_text())['tag_name']
        if tuple(map(int,tag[1:].split('.')))>tuple(map(int,release['tag_name'][1:].split('.'))):
            raise ValueError('Refusing to downgrade the installed AppImage')
    image=root/'kittytune'
    launcher=root/'launch'
    link=bin_dir/'kittytune'
    if link.is_symlink():
        if link.resolve()!=launcher: raise ValueError('Refusing to replace another application launcher')
    elif link.exists(): raise ValueError('Refusing to overwrite an existing executable')
    icon=root/'icons/kittytune.png'
    # Stage all downloads first so a bad icon or failed transfer cannot replace the old app.
    with tempfile.TemporaryDirectory(dir=root) as temporary:
        staged=Path(temporary)
        atomic_download(asset['browser_download_url'],asset['digest'][7:],staged/'app',asset['size'])
        replace_icon=not icon.is_file() or hashlib.sha256(icon.read_bytes()).hexdigest()!=ICON_SHA256
        if replace_icon: atomic_download(ICON_URL,ICON_SHA256,staged/'icon')
        if replace_icon:
            icon.parent.mkdir(parents=True,exist_ok=True)
            (staged/'icon').chmod(0o644)
            os.replace(staged/'icon',icon)
        os.replace(staged/'app',image)
    launcher=root/'launch'
    launcher.write_text('#!/bin/sh\nexport KITTYTUNE_PACKAGE_MANAGER=am\nexec '+shlex.quote(str(image))+' "$@"\n');launcher.chmod(0o755)
    bin_dir.mkdir(parents=True,exist_ok=True);desktop_dir.mkdir(parents=True,exist_ok=True)
    link=bin_dir/'kittytune'
    if link.is_symlink():
        if link.resolve()!=launcher: raise ValueError('Refusing to replace another application launcher')
    elif link.exists(): raise ValueError('Refusing to overwrite an existing executable')
    else:link.symlink_to(launcher)
    desktop=desktop_dir/'kittytune-AM.desktop'
    desktop.write_text('[Desktop Entry]\nType=Application\nName=KittyTune\nExec='+desktop_quote(launcher)+' %U\nIcon='+str(icon)+'\nTerminal=false\nCategories=AudioVideo;Audio;Music;Player;\nStartupWMClass=kittytune\nMimeType=x-scheme-handler/kittytune;x-scheme-handler/sc;audio/mpeg;audio/flac;audio/ogg;audio/opus;audio/wav;\n')
    # AM updates call this file; paths also work after AppMan rewrites the catalog installer.
    helper=root/'installer.py'
    if Path(__file__).resolve()!=helper.resolve():helper.write_text(Path(__file__).read_text())
    updater=root/'AM-updater'
    updater.write_text('#!/bin/sh\nset -eu\nexec python3 '+shlex.quote(str(helper))+' --root '+shlex.quote(str(root))+' --bin-dir '+shlex.quote(str(bin_dir))+' --desktop-dir '+shlex.quote(str(desktop_dir))+' --arch '+shlex.quote(arch)+'\n');updater.chmod(0o755)
    remover=root/'remove'
    remover.write_text('#!/bin/sh\nset -eu\nrm -f -- '+shlex.quote(str(link))+' '+shlex.quote(str(desktop))+'\nrm -rf -- '+shlex.quote(str(root))+'\n');remover.chmod(0o755)
    (root/'version').write_text(asset['browser_download_url']+'\n')
    previous.write_text(json.dumps({'tag_name':release['tag_name'],'asset':asset['name'],'sha256':asset['digest'][7:]},indent=2)+'\n')
    print('Installed',release['tag_name'],arch,'in',root)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--root',type=Path,required=True);p.add_argument('--bin-dir',type=Path,required=True);p.add_argument('--desktop-dir',type=Path,required=True);p.add_argument('--arch',choices=['x86_64','aarch64'],required=True);a=p.parse_args()
    root=a.root.resolve();bin_dir=a.bin_dir.resolve();desktop_dir=a.desktop_dir.resolve()
    if root==Path('/') or root==Path.home() or any('\n' in str(x) for x in [root,bin_dir,desktop_dir]):p.error('Unsafe installation path')
    release,asset=select_asset(json_url('https://api.github.com/repos/alan7383/KittyTuneDesktop/releases?per_page=100'),a.arch)
    install(root,bin_dir,desktop_dir,a.arch,release,asset)

if __name__=='__main__':main()
