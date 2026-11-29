import hashlib, json, os, shutil, subprocess, sys, zipfile
from pathlib import Path
repo = Path(__file__).resolve().parents[2]
if '--isolate' in sys.argv:
    p = repo / 'src/main/kotlin/com/alananasss/kittytune/Main.kt'
    text = p.read_text(encoding='utf-8')
    old = 'if (trainStartupCache) {\n                            println'
    assert text.count(old) == 1
    text=text.replace(old, 'if (trainStartupCache && System.getProperty("kittytune.benchmark") != "true") {\n                            println')
    marker='com.alananasss.kittytune.core.NativeRuntime.configure()'
    extra='\n    if (java.lang.Boolean.getBoolean("kittytune.dumpBenchmarkThreads")) {\n        Thread({\n            Thread.sleep(35_000L)\n            Thread.getAllStackTraces().forEach { (thread, stack) ->\n                System.err.println("BENCH_THREAD " + thread.name + " " + thread.state)\n                stack.forEach { System.err.println("  " + it) }\n            }\n        }, "benchmark-thread-dump").apply { isDaemon = true; start() }\n    }\n'
    assert text.count(marker)==1
    p.write_text(text.replace(marker, marker+extra),encoding='utf-8')
    sys.exit(0)
work = repo / 'build/native-review'
out = work / 'out'
out.mkdir(parents=True, exist_ok=True)
cp = [Path(p) for p in (repo / 'build/native/classpath.txt').read_text().splitlines() if p]
generators = repo / 'native/generators'
def run(script, *args):
    subprocess.run([sys.executable, str(generators / script), *map(str, args)], cwd=work, check=True)
run('strip_jar.py', cp[0], work / 'app-no-font.jar', 'fonts/kittytune_flex.ttf')
native_cp = [work / 'app-no-font.jar', *cp[1:]]
(work / 'classpath.txt').write_text('\n'.join(map(str, native_cp)))
run('trim_native_resources.py', work / 'classpath.txt', repo / 'native/config/trace-windows', work / 'config-trim', out)
run('gen_app_reflect.py', work / 'app-no-font.jar', work / 'config-app')
run('gen_lib_reflect.py', work / 'classpath.txt', work / 'config-libs')
run('gen_jna.py', work / 'classpath.txt', work / 'config-jna')
graal = Path(os.environ['JAVA_HOME'])
listing = subprocess.check_output([str(graal / 'bin/jimage.exe'), 'list', str(graal / 'lib/modules')], text=True)
in_desktop = False
classes = []
for line in listing.splitlines():
    if line.startswith('Module:'):
        in_desktop = line.strip() == 'Module: java.desktop'
    elif in_desktop and line.strip().endswith('.class'):
        classes.append(line.strip())
(work / 'desktop-classes.txt').write_text('\n'.join(classes))
run('gen_awt_jni.py')
for name in ('config-net', 'config-gson'):
    shutil.copytree(repo / 'native/config/static' / name, work / name, dirs_exist_ok=True)
for jar in cp:
    with zipfile.ZipFile(jar) as z:
        for item in z.infolist():
            n = item.filename
            win = any(v in n for v in ('windows-x86_64/', '/win-x64/', '/win32-x86-64/'))
            if (win and n.endswith(('.dll', '.exe'))) or n in ('skiko-windows-x64.dll', 'icudtl.dat'):
                with z.open(item) as src, (out / Path(n).name).open('wb') as dst:
                    shutil.copyfileobj(src, dst)
(out / 'resources/fonts').mkdir(parents=True, exist_ok=True)
shutil.copy2(repo / 'src/main/resources/fonts/kittytune_flex.ttf', out / 'resources/fonts/kittytune_flex.ttf')
for relative in ('lib/fontconfig.bfc', 'lib/fontconfig.properties.src', 'lib/psfontj2d.properties', 'lib/tzdb.dat', 'lib/tzmappings', 'bin/jawt.dll'):
    src = graal / relative
    if src.exists():
        dst = out / relative
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
args = (repo / 'native/args/native.args.template').read_text().replace('@CLASSPATH@', ';'.join(p.as_posix() for p in native_cp))
args = args.replace('-J-Xmx14g', '-J-Xmx10g\n--parallelism=3\n-march=compatibility')

(work / 'native.args').write_text(args)
jvm = work / 'jvm'
jvm.mkdir(exist_ok=True)
manifest = []
for i, jar in enumerate(cp):
    name = f'{i:03}-{jar.name}'
    shutil.copy2(jar, jvm / name)
    with jar.open('rb') as src:
        digest = hashlib.file_digest(src, 'sha256').hexdigest()
    manifest.append({'file': name, 'sha256': digest})
(jvm / 'classpath.json').write_text(json.dumps(manifest, indent=2))
(work / 'provenance.json').write_text(json.dumps({
    'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip(),
    'graal': subprocess.check_output([str(graal / 'bin/java.exe'), '-version'], stderr=subprocess.STDOUT, text=True),
    'args': args,
    'isolation': 'identical trainStartupCache guards; benchmark property prevents automatic exit in both builds'
}, indent=2))


