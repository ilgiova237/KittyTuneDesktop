import json, os, re, subprocess
from pathlib import Path
repo=Path(__file__).resolve().parents[2]
root=repo/'build/native-locale-probe';root.mkdir(parents=True,exist_ok=True)
source=root/'LocaleProbe.java'
source.write_text('import java.text.*; import java.util.*; public class LocaleProbe { public static void main(String[] args) { Locale locale=Locale.forLanguageTag(args[0]); System.out.println(DateFormatSymbols.getInstance(locale).getMonths()[0]+"|"+DecimalFormatSymbols.getInstance(locale).getDecimalSeparator()); } }',encoding='utf-8')
subprocess.run(['javac','-d',str(root),str(source)],check=True)
tags=['it-IT','ja-JP','ar-EG','zh-CN','en-US','fr-FR']
expected={tag:subprocess.check_output(['java','-cp',str(root),'LocaleProbe',tag],text=True,encoding='utf-8').strip() for tag in tags}
old=subprocess.check_output(['git','show','a7f7bd925d7d38fe9d1311edc7e72f680014279d:native/args/native.args.template'],cwd=repo,text=True)
new=(repo/'native/args/native.args.template').read_text()
listing=subprocess.check_output([str(Path(os.environ['JAVA_HOME'])/'bin/jimage.exe'),'list',str(Path(os.environ['JAVA_HOME'])/'lib/modules')],text=True)
classes=[line.strip()[:-6].replace('/','.') for line in listing.splitlines() if line.strip().startswith(('sun/text/resources/','sun/util/resources/')) and line.strip().endswith('.class')]
config=root/'locale-config';config.mkdir(exist_ok=True)
(config/'reachability-metadata.json').write_text(json.dumps({'reflection':[{'type':name,'allDeclaredConstructors':True} for name in sorted(set(classes))]}))
result={'expected':expected,'modes':{},'registered_locale_classes':len(classes)}
for mode,args in [('before',old),('after',new)]:
    option=next(line for line in args.splitlines() if line.startswith('-H:IncludeLocales='))
    command=['native-image.cmd','-J-Xmx3g','--parallelism=2',option,'-cp',str(root),'-o',str(root/mode)]
    if mode=='after': command+=['-H:ConfigurationFileDirectories='+config.as_posix()]
    subprocess.run([*command,'LocaleProbe'],check=True)
    actual={tag:subprocess.check_output([str(root/(mode+'.exe')),tag],text=True,encoding='utf-8').strip() for tag in tags}
    result['modes'][mode]={'option':option,'actual':actual,'mismatches':[tag for tag in tags if actual[tag]!=expected[tag]]}
(root/'result.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print(json.dumps(result,indent=2,ensure_ascii=False))
assert result['modes']['before']['mismatches']
assert not result['modes']['after']['mismatches']

