"""Assemble the five standard model-0 clothing slots from the local player.img."""
from pathlib import Path
import struct
import numpy as np

from .dff import parse, _chunks, _find, _frames
from .raster import Texture, txd
from .scene import SceneError


_SLOTS = (
    ('head', 'head'),
    ('vest', 'vest'),
    ('hands', 'hands'),
    ('jeans', 'jeansdenim'),
    ('sneaker', 'sneakerbincblk'),
)


def _read_parts(path):
    needed = {name+'.dff' for name,_ in _SLOTS} | {name+'.txd' for _,name in _SLOTS} | {'torso.txd'}
    parts = {}
    with path.open('rb') as f:
        total = path.stat().st_size
        version, count = struct.unpack('<4sI', f.read(8))
        if version != b'VER2' or 8 + count*32 > total:
            raise SceneError('Модель 0 · требуется player.img для PC')
        for sector, length, packed, raw in struct.iter_unpack('<IHH24s', f.read(count*32)):
            key = raw.partition(b'\0')[0].decode('latin1').lower()
            if key not in needed:
                continue
            offset, size = 2048*sector, 2048*(packed or length)
            if not size or offset + size > total:
                raise SceneError(f'Модель 0 · неполная запись {key}')
            f.seek(offset)
            parts[key] = f.read(size)
    if missing := needed.difference(parts):
        raise SceneError('Модель 0 · в player.img не хватает ' + ', '.join(sorted(missing)))
    return parts


def _normal(raw):
    # The first clump is generally "ripped". Choose normal by frame name.
    for typ, data in _chunks(memoryview(raw)):
        if typ == 16:
            _, names, _ = _frames(_find(data,14))
            if 'normal' in names:
                return struct.pack('<III',16,len(data),0) + data
    raise SceneError('Модель 0 · нет стандартной геометрии одежды')


def _combine(vest, skin):
    if (vest.w,vest.h) != (skin.w,skin.h) or vest.fmt != 21 or skin.fmt not in (21,22):
        raise SceneError('Модель 0 · несовместимые текстуры майки и тела')
    fg = np.frombuffer(vest.bits, 'u1').reshape(-1,4).astype('u2')
    bg = np.frombuffer(skin.bits, 'u1').reshape(-1,4).astype('u2')
    alpha = fg[:,3:]
    pixels = ((fg*alpha + bg*(255-alpha) + 127)//255).astype('u1')
    pixels[:,3] = 255
    return Texture('vest',vest.w,vest.h,22,pixels.tobytes(),False)


def load_player(game):
    """Return idle meshes and textures for a normal build in the default outfit."""
    root = Path(game)
    try:
        parts = _read_parts(root/'models'/'player.img')
        textures = {}
        meshes = []
        for slot, bank in _SLOTS:
            tex = next(txd(parts[bank+'.txd']))
            if slot == 'vest':
                tex = _combine(tex, next(txd(parts['torso.txd'])))
            textures[slot] = tex
            for mesh in parse(_normal(parts[slot+'.dff']), ped_ifp=root/'anim'/'ped.ifp'):
                mesh.name = slot
                mesh.frame = slot
                meshes.append(mesh)
        return meshes, textures
    except SceneError:
        raise
    except (OSError,ValueError,IndexError,struct.error,StopIteration) as error:
        raise SceneError(f'Модель 0 · не удалось собрать одежду из player.img ({error})') from error
