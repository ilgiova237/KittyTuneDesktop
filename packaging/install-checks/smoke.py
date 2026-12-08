#!/usr/bin/env python3
"""Install/upgrade/remove official packages on disposable GitHub-hosted runners only."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import signal
import subprocess
import tempfile
import time
import urllib.request

BASE='https://github.com/alan7383/KittyTuneDesktop'

def run(args,**kwargs):
    return subprocess.run(list(map(str,args)),check=True,text=True,**kwargs)

def download(tag,kind,root):
    if not re.fullmatch(r'v\d+\.\d+\.\d+',tag):raise ValueError('Invalid stable release tag')
    headers={'Accept':'application/vnd.github+json','User-Agent':'KittyTune-install-smoke'}
    token=os.environ.get('GITHUB_TOKEN')
    if token:headers['Authorization']='Bearer '+token
    # Authenticate metadata only; never send the token to release-download redirects.
    request=urllib.request.Request(f'https://api.github.com/repos/alan7383/KittyTuneDesktop/releases/tags/{tag}',headers=headers)
    print('Reading release metadata:',tag,flush=True)
    with urllib.request.urlopen(request,timeout=60) as response:r=json.load(response)
    if r.get('draft') or r.get('prerelease'):raise ValueError('A stable release is required')
    version=tag[1:]
    names={'msi':f'KittyTune-{version}-x64.msi','deb':f'kitty-tune_{version}_amd64.deb','dmg':f'KittyTune-{version}-arm64.dmg'}
    # Intel Mac runners must use the Intel artifact.
    if kind=='dmg' and platform.machine() not in ('arm64','aarch64'):names['dmg']=f'KittyTune-{version}-x64.dmg'
    matches=[a for a in r['assets'] if a['name']==names[kind]]
    if len(matches)!=1:raise ValueError('Missing or ambiguous installer asset')
    a=matches[0];url=f'{BASE}/releases/download/{tag}/{a["name"]}'
    if a.get('browser_download_url')!=url or a.get('state')!='uploaded' or not re.fullmatch('sha256:[0-9a-fA-F]{64}',a.get('digest','')):raise ValueError('Invalid asset metadata')
    dest=root/a['name'];h=hashlib.sha256();size=0
    if dest.is_file():
        # Each phase revalidates cached bytes against authenticated release metadata.
        with dest.open('rb') as cached:
            while data:=cached.read(1024*1024):h.update(data);size+=len(data)
        if h.hexdigest()!=a['digest'][7:].lower() or size!=a['size']:
            raise ValueError('Corrupt cached installer')
        print('Verified cached installer:',dest.name,flush=True)
        return dest
    print('Downloading:',a['name'],flush=True)
    started=time.monotonic()
    with urllib.request.urlopen(url,timeout=120) as response,dest.open('wb') as output:
        while data:=response.read(1024*1024):
            if time.monotonic()-started>600:raise TimeoutError('Installer download exceeded ten minutes')
            h.update(data);size+=len(data);output.write(data)
    if h.hexdigest()!=a['digest'][7:].lower() or size!=a['size']:raise ValueError('Corrupt installer')
    return dest

def launch(executable,root):
    # Run a fresh unsigned-in GUI profile, never a user's account or library.
    with (root/'launch.log').open('ab') as log:
        process=subprocess.Popen([str(executable)],stdout=log,stderr=subprocess.STDOUT,start_new_session=os.name!='nt')
        try:
            time.sleep(10)
            if process.poll() is not None:raise RuntimeError('Application exited during the 10-second launch check')
        finally:
            if os.name=='nt':
                if process.poll() is None:subprocess.run(['taskkill','/PID',str(process.pid),'/T','/F'],check=False,stdout=log,stderr=log,timeout=20)
            else:
                try:os.killpg(process.pid,signal.SIGTERM)
                except ProcessLookupError:pass
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                if os.name!='nt':
                    try:os.killpg(process.pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                else:process.kill()
                process.wait(timeout=10)

def msi_info(file):
    """Read the MSI database directly, closing every handle before installation."""
    import ctypes
    print('Reading MSI identity:',file.name,flush=True)
    api=ctypes.WinDLL('msi.dll')
    handle=ctypes.c_uint32
    pointer=ctypes.POINTER(handle)
    signatures={
        'MsiOpenDatabaseW':[ctypes.c_wchar_p,ctypes.c_wchar_p,pointer],
        'MsiDatabaseOpenViewW':[handle,ctypes.c_wchar_p,pointer],
        'MsiViewExecute':[handle,handle],
        'MsiViewFetch':[handle,pointer],
        'MsiRecordGetStringW':[handle,handle,ctypes.c_wchar_p,pointer],
        'MsiViewClose':[handle],
        'MsiCloseHandle':[handle],
    }
    for name,args in signatures.items():
        function=getattr(api,name);function.argtypes=args;function.restype=handle
    def check(code,operation):
        if code:raise OSError(code,'Windows Installer: '+operation)
    database=handle()
    # MSIDBOPEN_READONLY is zero; no database changes or commit are made.
    check(api.MsiOpenDatabaseW(str(file.resolve()),None,ctypes.byref(database)),'open database')
    properties={}
    try:
        for key in ('ProductCode','ProductVersion'):
            view=handle();record=handle()
            try:
                query="SELECT `Value` FROM `Property` WHERE `Property`='"+key+"'"
                check(api.MsiDatabaseOpenViewW(database,query,ctypes.byref(view)),'open '+key+' query')
                check(api.MsiViewExecute(view,0),'execute '+key+' query')
                check(api.MsiViewFetch(view,ctypes.byref(record)),'fetch '+key)
                length=handle(0);buffer=ctypes.create_unicode_buffer(1)
                result=api.MsiRecordGetStringW(record,1,buffer,ctypes.byref(length))
                if result==234:  # ERROR_MORE_DATA; length excludes the null terminator.
                    length.value+=1;buffer=ctypes.create_unicode_buffer(length.value)
                    result=api.MsiRecordGetStringW(record,1,buffer,ctypes.byref(length))
                check(result,'read '+key)
                properties[key]=buffer.value
            finally:
                if record.value:api.MsiCloseHandle(record)
                if view.value:
                    api.MsiViewClose(view);api.MsiCloseHandle(view)
    finally:api.MsiCloseHandle(database)
    print('MSI identity:',properties,flush=True)
    return properties

def msi(args,log):
    print('Running Windows Installer:',*map(str,args),'; log:',log.name,flush=True)
    # MSI service/worker processes must not inherit the runner's output pipe.
    # Full installer diagnostics are written by /L*v, including on failure.
    result=subprocess.run(['msiexec.exe',*map(str,args),'/qn','/norestart','/L*v',str(log)],timeout=180,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
    if result.returncode not in (0,1641,3010):raise RuntimeError(f'MSI failed ({result.returncode}); see {log}')

def smoke(kind,old,new,root,candidate_deb=False):
    old_file=download(old,kind,root);new_file=download(new,kind,root)
    if candidate_deb:
        if kind!='deb':raise ValueError('Candidate transition repair is Debian-only')
        from debian_transition import repair
        candidate=root/'candidate'/new_file.name
        repair(new_file,candidate)
        new_file=candidate
        print('Testing a locally rebuilt transition candidate; published release remains unchanged',flush=True)
    if kind=='msi':
        install=root/'installed-app';codes=[]
        try:
            for index,file in enumerate([old_file,new_file]):
                properties=msi_info(file);code=properties['ProductCode']
                if not re.fullmatch(r'\{[0-9A-Fa-f-]{36}\}',code):raise ValueError('Invalid MSI product code')
                # Record cleanup before installation so partially failed installs are removed too.
                codes.append(code)
                msi(['/i',file,f'APPLICATIONFOLDER={install}',f'INSTALLDIR={install}'],root/f'install-{index}.log')
                exe=install/'KittyTune.exe'
                if not exe.is_file():raise RuntimeError('MSI did not install at the requested test location')
                if (install/'version.txt').is_file():
                    if (install/'version.txt').read_text().strip() != [old,new][index][1:]:raise RuntimeError('Wrong installed version')
                launch(exe,root)
            msi(['/x',codes[-1]],root/'uninstall.log')
            if (install/'KittyTune.exe').exists():raise RuntimeError('MSI uninstall left the application executable')
        finally:
            for index,code in enumerate(reversed(codes)):
                # 1605/1614 are normal for a product removed by a major upgrade.
                try:
                    result=subprocess.run(['msiexec.exe','/x',code,'/qn','/norestart','/L*v',str(root/f'cleanup-{index}.log')],timeout=60,stdout=subprocess.DEVNULL,stderr=subprocess.STDOUT)
                    if result.returncode not in (0,1605,1614,1641,3010):print('Cleanup MSI exit:',result.returncode)
                except subprocess.TimeoutExpired:
                    print('MSI cleanup timed out; discard this disposable runner',flush=True)
    elif kind=='deb':
        installed=[]
        try:
            for file in [old_file,new_file]:
                name=subprocess.check_output(['dpkg-deb','-f',str(file),'Package'],text=True).strip()
                if name not in ('kitty-tune','kittytune'):raise ValueError('Unexpected Debian package name')
                if name not in installed:installed.append(name)
                run(['sudo','apt-get','install','-y',str(file)])
                paths=[Path('/opt/KittyTune/KittyTune'),Path('/opt/kitty-tune/KittyTune'),Path('/opt/kitty-tune/bin/KittyTune')]
                exe=next((p for p in paths if p.is_file()),None)
                if exe is None:raise RuntimeError('Missing installed Linux launcher')
                run(['xvfb-run','-a','python3',__file__,'--launch-only',str(exe),'--logs',str(root)])
            if len(installed)>1:
                result=subprocess.run(['dpkg-query','-W','-f=${db:Status-Status}',installed[0]],capture_output=True,text=True)
                if result.stdout.strip()=='installed':raise RuntimeError('Package rename left both old and new packages installed; migration needs maintainer review')
            run(['sudo','apt-get','remove','-y',installed[-1]])
            if any(path.is_file() for path in paths):raise RuntimeError('Package removal left a KittyTune launcher')
        finally:
            if installed:subprocess.run(['sudo','apt-get','remove','-y',*installed],check=False)
    else:
        app=root/'KittyTune.app'
        for index,file in enumerate([old_file,new_file]):
            mount=root/f'mount-{index}';mount.mkdir()
            run(['hdiutil','attach','-nobrowse','-readonly','-mountpoint',mount,file])
            try:
                if app.exists():shutil.rmtree(app)
                run(['ditto',mount/'KittyTune.app',app])
            finally:run(['hdiutil','detach',mount])
            launch(app/'Contents/MacOS/KittyTune',root)
        shutil.rmtree(app)
        if app.exists():raise RuntimeError('Application bundle was not removed')


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--kind',choices=['msi','deb','dmg']);p.add_argument('--from-tag');p.add_argument('--to-tag');p.add_argument('--launch-only',type=Path);p.add_argument('--logs',type=Path);p.add_argument('--candidate-deb',action='store_true');stages=p.add_mutually_exclusive_group();stages.add_argument('--prepare-only',action='store_true');stages.add_argument('--inspect-only',action='store_true');a=p.parse_args()
    if os.environ.get('GITHUB_ACTIONS')!='true' or os.environ.get('RUNNER_KIND')!='github-hosted' or not os.environ.get('RUNNER_TEMP'):
        p.error('Only run on a disposable GitHub-hosted runner; this script installs system packages')
    if a.launch_only:
        launch(a.launch_only,a.logs);return
    if not all([a.kind,a.from_tag,a.to_tag]):p.error('--kind, --from-tag and --to-tag are required')
    root=Path(os.environ['RUNNER_TEMP'])/'kittytune-install-smoke';root.mkdir(exist_ok=True)
    if a.prepare_only or a.inspect_only:
        if a.inspect_only and a.kind!='msi':p.error('--inspect-only requires --kind msi')
        results=[]
        for tag in (a.from_tag,a.to_tag):
            file=download(tag,a.kind,root)
            result={'tag':tag,'file':file.name}
            if a.inspect_only:result.update(msi_info(file))
            results.append(result)
        name='msi-identities.json' if a.inspect_only else 'downloaded-installers.json'
        (root/name).write_text(json.dumps(results,indent=2)+'\n')
        print('PASS: '+('MSI identity inspection' if a.inspect_only else 'verified installer downloads'),flush=True)
        return
    home=Path.home()
    data=Path(os.environ['APPDATA'])/'KittyTune' if os.name=='nt' else home/'.config/KittyTune'
    cache=Path(os.environ['LOCALAPPDATA'])/'KittyTuneCache' if os.name=='nt' else home/'.cache/KittyTuneCache'
    music=home/'Music/KittyTune'
    paths=[data,cache,music]
    if any(path.exists() for path in paths):raise RuntimeError('Refusing to use a runner with pre-existing KittyTune data')
    sentinels=[]
    for directory in paths:
        directory.mkdir(parents=True);file=directory/'smoke-preserve.txt';file.write_text('preserve user data\n');sentinels.append(file)
    smoke(a.kind,a.from_tag,a.to_tag,root,a.candidate_deb)
    if not all(file.read_text()=='preserve user data\n' for file in sentinels):raise RuntimeError('Installation lifecycle changed user data')
    print('PASS: install, upgrade, launch, removal and user-data preservation')

if __name__=='__main__':main()
