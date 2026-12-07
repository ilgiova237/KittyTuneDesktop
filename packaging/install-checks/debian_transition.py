#!/usr/bin/env python3
"""Add the legacy-name transition to an unsigned KittyTune deb before publication."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


def add_relation(control, field, relation):
    pattern = re.compile(r'^' + re.escape(field) + r':([^\n]*(?:\n[ \t][^\n]*)*)', re.MULTILINE)
    match = pattern.search(control)
    if match is None:
        return control.rstrip('\n') + f'\n{field}: {relation}\n'
    current = ' '.join(line.strip() for line in match[1].splitlines()).strip()
    if relation in [item.strip() for item in current.split(',')]:
        return control
    return control[:match.start()] + f'{field}: {current}, {relation}' + control[match.end():]


def repair(source, destination):
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if source == destination or destination.exists():
        raise ValueError('Use a new output path; never replace the original release artifact')
    fields = subprocess.check_output(['dpkg-deb', '-f', str(source), 'Package', 'Version'], text=True)
    metadata = dict(line.split(': ', 1) for line in fields.splitlines())
    name, version = metadata['Package'], metadata['Version']
    if name not in ('kitty-tune', 'kittytune'):
        raise ValueError('Not a recognized KittyTune package')
    subprocess.run(['dpkg', '--validate-version', version], check=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    if name == 'kitty-tune':
        shutil.copyfile(source, destination)
        return
    with tempfile.TemporaryDirectory(prefix='kittytune-deb-') as temporary:
        stage = Path(temporary) / 'package'
        subprocess.run(['dpkg-deb', '--raw-extract', str(source), str(stage)], check=True)
        stage.chmod(0o755)
        control_file = stage / 'DEBIAN/control'
        timestamp = control_file.stat().st_mtime
        control = control_file.read_text()
        for field, relation in [('Provides', f'kitty-tune (= {version})'), ('Conflicts', 'kitty-tune'), ('Replaces', 'kitty-tune')]:
            control = add_relation(control, field, relation)
        control_file.write_text(control)
        os.utime(control_file, (timestamp, timestamp))
        subprocess.run(['dpkg-deb', '--root-owner-group', '--build', str(stage), str(destination)], check=True)
    digest = hashlib.sha256(destination.read_bytes()).hexdigest()
    print(f'Candidate {destination.name}: sha256:{digest}', flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('destination', type=Path)
    args = parser.parse_args()
    repair(args.source, args.destination)
