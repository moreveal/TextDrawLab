"""Package a clean, built source checkout with a per-file integrity inventory."""
from __future__ import annotations

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ASSET = 'TextDrawLab-win64.zip'
VERSION = (ROOT / 'VERSION').read_text('utf-8').strip()
DIRS = ('engine', 'examples', 'reports', 'runtime', 'scenes', 'tests', 'ui')
FILES = ('AI.md', 'OPENMP.md', 'R5.md', 'README.md', 'CHANGELOG.md', 'BUILDING.md', 'THIRD_PARTY.md',
         'RUSTEXT-LICENSE.txt', 'VERSION', 'lab.py', 'TextDrawLab.exe', 'native/raster.dll')
EXCLUDED = {'.dff', '.asi', '.img', '.gxt', '.ipl', '.txd', '.ifp', '.amx', '.saa', '.dat',
            '.obj', '.pdb', '.log', '.tmp', '.bak', '.pem', '.key', '.env'}


def inputs():
    for name in FILES:
        yield ROOT / name
    for name in DIRS:
        for path in (ROOT / name).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                yield path


def validate(path: Path, data: bytes):
    if (path.resolve() != path or path.suffix.lower() in EXCLUDED or
            path.name.lower() in ('gta_sa.exe', 'samp.dll', 'paths.local.json')):
        raise ValueError(f'Unexpected file in package: {path.name}')
    if path.is_relative_to(ROOT / 'runtime'):
        return
    if path.suffix.lower() in ('.md', '.json', '.py', '.txt', '.csv', '.pwn', '.js', '.html'):
        if re.search(rb'(?i)\b[a-z]:[\\/]+(?:users|documents and settings|games)[\\/]', data):
            raise ValueError(f'Local path in {path.name}')
        if path.suffix == '.json':
            json.loads(data)


def add(archive, name, data):
    entry = zipfile.ZipInfo('TextDrawLab/' + name)
    entry.create_system = 3
    entry.external_attr = 0o100644 << 16
    archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)


def build(out: Path):
    if not re.fullmatch(r'\d+\.\d+\.\d+', VERSION):
        raise ValueError('Expected a stable version in VERSION')
    if any(out.resolve().is_relative_to(ROOT / name) for name in DIRS):
        raise ValueError('Use a separate output directory')
    out.mkdir(parents=True, exist_ok=True)
    file = out / ASSET
    index = {}
    with zipfile.ZipFile(file.with_suffix('.tmp'), 'w') as archive:
        for path in sorted(inputs(), key=lambda p:p.relative_to(ROOT).as_posix()):
            name = path.relative_to(ROOT).as_posix()
            data = path.read_bytes()
            validate(path, data)
            index[name] = sha256(data).hexdigest()
            add(archive, name, data)
        for name in ('runtime/python.exe', 'runtime/python314.zip', 'engine/core.py',
                     'ui/index.html', 'tests/cases.py', 'runtime/LICENSE.txt'):
            if name not in index:
                raise ValueError('Incomplete installation, missing ' + name)
        inventory = ''.join(f'{h}  {name}\n' for name,h in index.items()).encode('utf-8')
        add(archive, 'CONTENTS.sha256', inventory)
    with zipfile.ZipFile(file.with_suffix('.tmp')) as check:
        if check.testzip() is not None:
            raise ValueError('ZIP verification failed')
    file.with_suffix('.tmp').replace(file)
    checksum = sha256(file.read_bytes()).hexdigest()
    pin = dict(version=VERSION, url=f'https://github.com/moreveal/TextDrawLab/releases/download/v{VERSION}/{ASSET}',
               sha256=checksum, bytes=file.stat().st_size, inventory=sha256(inventory).hexdigest(), files=len(index))
    (out / (ASSET + '.sha256')).write_text(f'{checksum}  {ASSET}\n', 'ascii', newline='\n')
    (out / 'release.json').write_text(json.dumps(pin,indent=2)+'\n', 'ascii', newline='\n')
    print(f'{ASSET}  {len(index)} files  {checksum}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--out',type=Path, default=ROOT/'dist')
    build(ap.parse_args().out)
