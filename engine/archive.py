"""Read local PC San Andreas model definitions, IMG v2, COL and texture dictionaries."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import math
from pathlib import Path
import re
import struct

from .scene import SceneError


@dataclass(slots=True)
class Model:
    name: str
    kind: str
    dff: bytes
    txds: list[bytes]
    sphere: tuple[float, float, float, float] | None
    wheel_scale: tuple[float, float] = (1.0, 1.0)


# The client reuses mission character slots absent from the ordinary peds.ide.
_SPECIAL = {
    0: 'player', 1: 'truth', 2: 'maccer', 3: 'andre', 4: 'bbthin', 5: 'bb',
    6: 'emmet', 8: 'janitor', 42: 'jethro', 65: 'kendl', 86: 'ryder3',
    119: 'sindaco', 149: 'smokev', 208: 'suzie', 265: 'tenpen', 266: 'pulaski',
    267: 'hern', 268: 'dwayne', 269: 'smoke', 270: 'sweet', 271: 'ryder',
    272: 'forelli', 273: 'tbone', 289: 'zero', 290: 'rose', 291: 'paul',
    292: 'cesar', 293: 'ogloc', 294: 'wuzimu', 295: 'torino', 296: 'jizzy',
    297: 'maddogg', 298: 'cat', 299: 'claude',
}
_KINDS = {'peds': 'ped', 'cars': 'vehicle', **dict.fromkeys(
    ('objs', 'tobj', 'weap', 'hier', 'anim', 'tanm', 'clump'), 'object')}
_IMG = struct.Struct('<IHH24s')
_COL = (b'COLL', b'COL2', b'COL3', b'COL4')
_CLIENT_COLORS = '01f499dc3b9984f98021996539591e80c86bb85773791629e3cc14c08dd30b37'


def _lines(path):
    if path.is_file():
        for row in path.read_text('latin1').splitlines():
            row = row.partition('#')[0].strip().lower()
            if row:
                yield row


def _collisions(buf, pos=0):
    while pos + 72 <= len(buf):
        magic = buf[pos:pos+4]
        if magic not in _COL:
            break
        size = 8 + struct.unpack_from('<I', buf, pos+4)[0]
        if size < 72 or size > len(buf) - pos:
            break
        name = buf[pos+8:pos+30].split(b'\0')[0].decode('latin1').lower()
        if magic == b'COLL':
            r, x, y, z = struct.unpack_from('<4f', buf, pos+32)
        else:
            x, y, z, r = struct.unpack_from('<4f', buf, pos+56)
        if name and 0 < r < 100000 and all(math.isfinite(v) for v in (x, y, z)):
            yield name, (x, y, z, r)
        pos += size


def _chunks(data, start, end):
    """Iterate direct RenderWare children without scanning vertex or texture bytes."""
    while start + 12 <= end:
        kind, size = struct.unpack_from('<II', data, start)
        stop = start + 12 + size
        if stop > end:
            return
        yield kind, start + 12, stop
        start = stop


def _vehicle_bounds(dff):
    """Read the collision plugin of the clump, including the old RCCAM layout."""
    for kind, begin, end in _chunks(dff, 12, len(dff)):
        if kind != 3:  # rwID_EXTENSION
            continue
        for plugin, start, stop in _chunks(dff, begin, end):
            if plugin != 0x253F2FA or stop - start < 40:
                continue
            magic = dff[start:start+4]
            if magic in _COL:
                size = struct.unpack_from('<I', dff, start + 4)[0] + 8
                if size < 72 or size > stop - start:
                    continue
                start += 32
            if magic in (b'COL2', b'COL3', b'COL4'):
                *box, x, y, z, radius = struct.unpack_from('<10f', dff, start)
            else:
                # Model 594 stores the COL1 payload without its file header.
                radius, x, y, z, *box = struct.unpack_from('<10f', dff, start)
            if (not all(math.isfinite(v) for v in (x, y, z, radius, *box))
                    or radius <= 0 or any(lo > hi for lo, hi in zip(box[:3], box[3:]))):
                continue
            # Use both extreme corners relative to the vehicle origin.
            return x, y, z, max(radius, math.hypot(*box[:3]), math.hypot(*box[3:]))
    return None


class Archive:
    """Index the installation once, read only the required geometry and textures."""

    def __init__(self, root: Path):
        self.root = Path(root).resolve()
        self._files = {}
        self._duplicates = {}
        self._models = {}
        self._parents = {}
        self._spheres = None
        self._colors = []
        self._combinations = {}
        self._cols = []
        for bank in ('models/gta3.img', 'models/gta_int.img'):
            self._index(self.root / bank)
        for dat in ('data/default.dat', 'data/gta.dat'):
            for row in _lines(self.root / dat):
                parts = row.split(None, 1)
                if len(parts) != 2 or parts[0] not in ('ide', 'colfile', 'img'):
                    continue
                name = parts[1].split(None, 1)[-1] if parts[0] == 'colfile' else parts[1]
                path = (self.root / name.replace('\\', '/')).resolve()
                if not path.is_relative_to(self.root):
                    continue
                if parts[0] == 'ide':
                    self._ide(path)
                elif parts[0] == 'img':
                    # Several SA-MP objects reuse TXDs in models/cutscene.img.
                    if path.is_relative_to(self.root / 'models'):
                        self._index(path)
                elif path.is_file():
                    self._cols.append(path)
        for bank in ('SAMP/SAMP.img', 'SAMP/custom.img', 'SAMP/SAMPCOL.img'):
            self._index(self.root / bank)
        for file in [*(self.root / 'models/generic').glob('*'), self.root / 'models/particle.txd']:
            if file.suffix.lower() in ('.txd', '.dff') and file.is_file():
                self._files.setdefault(file.name.lower(), (file, 0, file.stat().st_size))
        for ide in ('SAMP/SAMP.ide', 'SAMP/CUSTOM.ide'):
            self._ide(self.root / ide)
        # A TXD inherits the common vehicle bank even when the displayed model
        # is a tuning component, e.g. exhaust 1028 uses the Sultan dictionary.
        for _, bank, kind, _ in self._models.values():
            if kind == 'vehicle' and bank != 'vehicle':
                self._parents.setdefault(bank, 'vehicle')
        for i, name in _SPECIAL.items():
            previous = self._models.get(i)
            if previous is None or previous[2] != 'ped' or previous[0] == 'null' or previous[0].startswith('special'):
                self._models[i] = (name, name, 'ped', (1., 1.))
        self._carcols()

    def _carcols(self):
        section = ''
        for row in _lines(self.root / 'data/carcols.dat'):
            if row in ('col', 'car', 'car4', 'end'):
                section = row
            elif section == 'col':
                # The stock row at index 98 contains "77.93,96".
                values = re.findall(r'\d+', row)
                if len(values) >= 3:
                    self._colors.append(tuple(map(int, values[:3])))
            elif section in ('car', 'car4'):
                name, _, data = row.partition(',')
                values = tuple(map(int, re.findall(r'\d+', data)))
                count = 4 if section == 'car4' else 2
                if len(values) >= count:
                    self._combinations[name.strip()] = values[:count]

        # The client supplies a 256-entry RGBA table, including paint indices 127–255
        # absent from carcols.dat. Read it strictly as data, without loading a DLL.
        path = self.root / 'samp.dll'
        if path.is_file():
            contents = path.read_bytes()
            start = contents.find(bytes((0, 0, 0, 255, 245, 245, 245, 255, 42, 119, 161, 255)))
            if start != -1:
                table = contents[start:start + 256 * 4]
                if sha256(table).hexdigest() == _CLIENT_COLORS:
                    self._colors = list(struct.iter_unpack('3Bx', table))

    def vehicle_colors(self, model_id: int, colors) -> tuple[int, int, int, int]:
        """Resolve automatic slots deterministically from the first carcols combination."""
        definition = self._models.get(model_id)
        defaults = self._combinations.get(definition[0], ()) if definition else ()
        selected = list(defaults) + [0] * (4 - len(defaults))
        for index, value in enumerate(colors[:4]):
            if value not in (-1, 65535):
                selected[index] = value
        return tuple(selected)

    def _index(self, path):
        if not path.is_file():
            return
        total = path.stat().st_size
        with path.open('rb') as f:
            if total < 8:
                raise SceneError(f'Пустой архив {path}')
            magic, n = struct.unpack('<4sI', f.read(8))
            if magic != b'VER2' or 8 + n * _IMG.size > total:
                raise SceneError(f'Нужен IMG v2 для PC · {path}')
            for sector, length, packed, raw in _IMG.iter_unpack(f.read(n * _IMG.size)):
                key = raw.split(b'\0')[0].decode('latin1').lower()
                offset, size = 2048 * sector, 2048 * (packed or length)
                if key.endswith(('.dff', '.txd', '.col')) and size and offset + size <= total:
                    if key.endswith('.txd') and key in self._files:
                        self._duplicates.setdefault(key, []).append(self._files[key])
                    self._files[key] = (path, offset, size)

    def _ide(self, path):
        section = ''
        for row in _lines(path):
            fields = re.split(r'[,\s]+', row)
            if len(fields) == 1:
                section = fields[0]
            elif section == 'txdp':
                self._parents[fields[0]] = fields[1]
            elif section in _KINDS and len(fields) >= 3 and fields[0].isdigit():
                wheels = (1., 1.)
                if section == 'cars' and len(fields) >= 14:
                    try:
                        pair = (float(fields[12]), float(fields[13]))
                        if all(math.isfinite(v) and v > 0 for v in pair):
                            wheels = pair
                    except ValueError:
                        pass
                self._models[int(fields[0])] = (fields[1], fields[2], _KINDS[section], wheels)

    def _read(self, key, source=None):
        path, offset, size = source or self._files[key]
        with path.open('rb') as f:
            f.seek(offset)
            data = f.read(size)
        if len(data) != size:
            raise SceneError(f'Неполная запись {key} в {path.name}')
        return data

    @lru_cache(maxsize=24)
    def _rw(self, key, source=None):
        data = self._read(key, source)
        expected = 16 if key.endswith('.dff') else 22
        # Animated materials may put a UV animation dictionary before the clump.
        pos = 0
        while pos + 12 <= len(data):
            kind, length = struct.unpack_from('<II', data, pos)
            end = pos + 12 + length
            if end > len(data) or not kind:
                break
            if kind == expected:
                return data[pos:end]
            pos = end
        raise SceneError(f'Неизвестный формат RenderWare · {key}')

    def _sphere(self, name, dff, vehicle=False):
        if vehicle:
            bounds = _vehicle_bounds(dff)
            if bounds:
                return bounds
        if self._spheres is None:
            self._spheres = {}
            for file in self._cols:
                self._spheres.update(_collisions(file.read_bytes()))
            for key in self._files:
                if key.endswith('.col'):
                    self._spheres.update(_collisions(self._read(key)))
        return self._spheres.get(name)

    def color(self, id: int) -> tuple[int, int, int]:
        return self._colors[id] if 0 <= id < len(self._colors) else (255, 255, 255)

    def _dictionaries(self, bank, source):
        """Prefer SA-MP overrides, then local TXDs, then matching names in other IMGs."""
        key = bank + '.txd'
        if key not in self._files:
            return
        if key not in self._duplicates:
            yield self._rw(key)
            return
        # E.g. barrier.txd in gta3.img and gta_int.img holds different textures.
        candidates = [self._files[key], *reversed(self._duplicates[key])]
        candidates.sort(key=lambda t: (t[0].parent.name.lower() == 'samp', t[0] == source),
                        reverse=True)
        for candidate in candidates:
            yield self._rw(key, candidate)

    def model(self, id: int) -> Model:
        if id not in self._models:
            raise SceneError(f'Модель {id} не найдена в IDE')
        name, txd, kind, wheels = self._models[id]
        key = name + '.dff'
        if key not in self._files:
            raise SceneError(f'Нет {key} для модели {id} в IMG')
        dff = self._rw(key)
        banks = []
        while txd and txd not in banks:
            banks.append(txd)
            txd = self._parents.get(txd)
        if kind == 'vehicle' and 'vehicle' not in banks:
            banks.append('vehicle')
        textures = [buf for bank in banks for buf in self._dictionaries(bank, self._files[key][0])]
        sphere = None if kind == 'ped' else self._sphere(name, dff, kind == 'vehicle')
        return Model(name, kind, dff, textures, sphere, wheels)
