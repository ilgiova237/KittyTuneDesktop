#!/usr/bin/env python3
"""List prepared application-repository PRs; --submit explicitly opens drafts via gh."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess

ROOT=Path(__file__).resolve().parent

def run(args):
    return subprocess.check_output(args,text=True).strip()

def main():
    data=json.loads((ROOT/'prs.json').read_text())
    entries=data['pull_requests']
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--submit',action='store_true',help='Open draft PRs in the original application repository')
    parser.add_argument('--only',nargs='+',choices=[p['id'] for p in entries],help='Limit to these packaging changes')
    args=parser.parse_args()
    if args.only:entries=[p for p in entries if p['id'] in args.only]
    for entry in entries:
        body=(ROOT/entry['body_file']).resolve()
        if ROOT not in body.parents or not body.is_file():raise SystemExit('Missing or unsafe PR description: '+str(body))
        print(entry['id']+' ['+entry['readiness']+'] '+entry['compare_url'])
    if not args.submit:
        print('Preview only. No PRs created. Use --submit to open drafts after review.')
        return
    if not shutil.which('gh'):raise SystemExit('Install the GitHub CLI and sign in before submitting.')
    account=run(['gh','api','user','--jq','.login'])
    if account.lower()!=data['head_owner'].lower():raise SystemExit('Sign in as '+data['head_owner']+' to submit these fork branches.')
    for entry in entries:
        head=data['head_owner']+':'+entry['branch']
        existing=json.loads(run(['gh','api','--method','GET','repos/'+data['target']+'/pulls','-f','state=all','-f','head='+head]))
        if existing:
            print('Already exists:',entry['id'],existing[0]['html_url'])
            continue
        print(run(['gh','pr','create','--repo',data['target'],'--base',data['base'],'--head',head,'--title',entry['title'],'--body-file',str(ROOT/entry['body_file']),'--draft']))

if __name__=='__main__':main()
