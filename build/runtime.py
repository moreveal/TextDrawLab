"""Bundle the installed 64-bit Windows Python and the three runtime packages.

Run with the installed python.exe -B -X utf8 build/runtime.py.
The installed Unicorn wheel has no COPYING file. Keep the pinned
upstream license notices under build/notices. No downloads during packaging.
"""
from hashlib import sha256
from importlib.metadata import distribution
from pathlib import Path
import shutil
import sys
import sysconfig
import zipfile


ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / 'runtime'
PYTHON = Path(sys.base_prefix)
LIB = PYTHON / 'Lib'
PACKAGES = {'pillow': '12.1.1', 'unicorn': '2.1.4', 'numpy': '2.4.1'}
NOTICES = {
    'COPYING': '6f04ae8364d0079a192b14635f4b1da294ce18724c034c39a6a41d1b09df6100',
    'AUTHORS.TXT': '6dff517f42f12f2c64d0864cc06a7d2a1cc10c7435a1167a49c625e60813f51c',
    'qemu/LICENSE': '139c64b7a9ae62858ff969aae622ecfcf4f1519655bd92d2e70a1a2fb615690e',
    'qemu/COPYING.LIB': 'dc626520dcd53a22f727af3ee42c770e56c97a64fe3adb063799d8ab032fe551',
    'qemu/COPYING': '6f04ae8364d0079a192b14635f4b1da294ce18724c034c39a6a41d1b09df6100',
}
# https://github.com/unicorn-engine/unicorn/tree/2.1.4


def copy(src, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dest)


def notices():
    dest = TARGET / 'site-packages/unicorn-2.1.4.dist-info/licenses'
    for name, digest in NOTICES.items():
        src = ROOT / 'build' / 'notices' / name
        if sha256(src.read_bytes()).hexdigest() != digest:
            raise RuntimeError(f'Unexpected upstream notice: {name}')
        copy(src, dest / name)


def standard_library():
    for name in ('python.exe', 'python314.dll', 'python3.dll', 'LICENSE.txt',
                 'vcruntime140.dll', 'vcruntime140_1.dll'):
        copy(PYTHON / name, TARGET / name)
    for name in (
        'libcrypto-3.dll', 'libffi-8.dll', 'libssl-3.dll', 'zlib1.dll',
        'pyexpat.pyd', 'select.pyd', 'unicodedata.pyd', 'winsound.pyd',
        '_asyncio.pyd', '_bz2.pyd', '_ctypes.pyd', '_decimal.pyd', '_elementtree.pyd',
        '_hashlib.pyd', '_lzma.pyd', '_multiprocessing.pyd', '_overlapped.pyd',
        '_queue.pyd', '_socket.pyd', '_ssl.pyd', '_uuid.pyd', '_wmi.pyd',
        '_zoneinfo.pyd', '_zstd.pyd',
    ):
        copy(PYTHON / 'DLLs' / name, TARGET / name)

    omit = {'site-packages', 'test', 'tests', 'ensurepip', 'idlelib', 'tkinter',
            'turtledemo', 'turtle.py', 'venv', 'sqlite3', 'curses', '__phello__',
            '__hello__.py', '__pycache__', 'antigravity.py'}
    with zipfile.ZipFile(TARGET / 'python314.zip', 'w', zipfile.ZIP_DEFLATED) as z:
        for folder, dirs, files in LIB.walk():
            dirs[:] = sorted(set(dirs) - omit)
            for name in sorted(files):
                if name.endswith('.py') and name not in omit:
                    src = folder / name
                    entry = zipfile.ZipInfo(src.relative_to(LIB).as_posix())
                    z.writestr(entry, src.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)


def wheel(dist, name):
    """Use only owned runtime files and original metadata from this distribution."""
    roots = {'pillow': {'PIL'}, 'numpy': {'numpy', 'numpy.libs'}, 'unicorn': {'unicorn'}}
    info = f'{name}-{dist.version}.dist-info'
    for item in dist.files:
        first = item.parts[0]
        if first == info:
            if item.parts[1] not in ('licenses', 'METADATA', 'WHEEL', 'top_level.txt'):
                continue
        elif first in roots[name]:
            if {'tests', 'include', 'f2py', '_pyinstaller', '__pycache__'} & set(item.parts):
                continue
            if item.suffix not in ('.py', '.dll', '.pyd') and not item.name.startswith('LICENSE'):
                continue
            if '_tests.' in item.name or item.name.startswith('_imagingtk.'):
                continue
        else:
            continue
        copy(dist.locate_file(item), TARGET / 'site-packages' / item)


def main():
    if sys.version_info[:3] != (3, 14, 2) or sysconfig.get_platform() != 'win-amd64':
        raise RuntimeError('Use CPython 3.14.2 for win-amd64')
    packages = {name: distribution(name) for name in PACKAGES}
    for name, dist in packages.items():
        if dist.version != PACKAGES[name]:
            raise RuntimeError(f'{name} {dist.version} installed, expected {PACKAGES[name]}')
    notices()
    standard_library()
    for name, dist in packages.items():
        wheel(dist, name)
    # No import site, user Python paths, registry paths or current directory.
    (TARGET / 'python314._pth').write_text('python314.zip\n.\nsite-packages\n..\n', 'ascii')
    sizes = [f.stat().st_size for f in TARGET.rglob('*') if f.is_file()]
    print(f'{len(sizes)} files, {sum(sizes):,} bytes ({sum(sizes)/2**20:.2f} MiB)')


if __name__ == '__main__':
    main()
