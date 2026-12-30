"""Sample IDLE_stance from a local ANP3 archive and skin the DFF mesh."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from struct import unpack_from
import struct
import numpy as np


# R4 +0x6C2F6 calls RpAnimBlendClumpUpdateAnimations with 100.0f.
_PREVIEW_STEP = np.float32(100)
_TICK = np.float32(1/60)


@lru_cache(maxsize=32)
def _advance(times):
    """Reproduce the sequence walk in GTA SA US 1.0 at 0x4D0570.

    The remaining interval is stored to float32 after every addition.
    Reducing 100 seconds modulo the clip length loses that rounding.
    """
    if len(times) == 1:
        return 0, 0, np.float32(0)
    if times[0] != 0 or times[-1] <= 0:
        raise ValueError('invalid ANP3 timeline')
    durations = np.diff(np.asarray(times, dtype='f4')) * _TICK
    if (durations < 0).any():
        raise ValueError('unordered ANP3 timeline')
    # Nonzero intervals have a minimum duration of one tick.
    intervals = [(i, seconds) for i, seconds in enumerate(durations) if seconds > 0]
    remaining = -_PREVIEW_STEP
    while True:
        for i, seconds in intervals:
            remaining += seconds
            if remaining > 0:
                return i, i+1, (seconds-remaining)/seconds


def _rotation(raw):
    q = np.asarray(raw, dtype='f4')
    norm = np.sqrt(q @ q)
    if norm == 0:
        raise ValueError('empty quaternion')
    x,y,z,w = q / norm
    return np.array([[1-2*(y*y+z*z), 2*(x*y+z*w), 2*(x*z-y*w)],
                     [2*(x*y-z*w), 1-2*(x*x+z*z), 2*(y*z+x*w)],
                     [2*(x*z+y*w), 2*(y*z-x*w), 1-2*(x*x+y*y)]], dtype='f4')


def _sample(buf, pos, kind, count):
    """Interpolate this bone on its own key timeline, in ANP3 1/60 s ticks."""
    width = 8 if kind == 4 else 5
    keys = np.frombuffer(buf, '<i2', count*width, pos).reshape(count, width)
    lower, upper, t = _advance(tuple(keys[:,4]))
    a, b = keys[lower].astype('f4'), keys[upper].astype('f4')
    offset = (a[5:] + t*(b[5:]-a[5:])) / 1024 if kind == 4 else None
    # The compressed quaternion dot product is evaluated before normalization.
    q0, q1 = a[:4]/4096, b[:4]/4096
    dot = q0 @ q1
    if dot < 0:
        q1, dot = -q1, -dot
    if dot >= 1 or lower == upper:
        return _rotation(q1), offset
    angle = np.arccos(dot)
    q = (np.sin((1-t)*angle)*q0 + np.sin(t*angle)*q1) / np.sin(angle)
    return _rotation(q), offset


def _read(buf):
    tag, size, _, count = unpack_from('<4sI24sI',buf)
    if tag != b'ANP3' or size + 8 > len(buf):
        return None
    pos = 36
    for _ in range(count):
        name, bones, size, _ = unpack_from('<24s3I', buf, pos)
        pos += 36
        if name.partition(b'\0')[0].lower() != b'idle_stance':
            pos += 36*bones + size
            continue
        tracks = {}
        for _ in range(bones):
            _, kind, keys, bone = unpack_from('<24s3I', buf, pos)
            pos += 36
            if kind not in (3,4) or keys == 0:
                return None
            tracks[bone] = _sample(buf, pos, kind, keys)
            pos += keys*(16 if kind == 4 else 10)
        return tracks
    return None


@lru_cache(maxsize=3)
def _load(path, mtime):
    return _read(path.read_bytes())


def idle(source):
    try:
        if isinstance(source, (bytes, bytearray, memoryview)):
            return _read(source)
        path = Path(source)
        return _load(path, path.stat().st_mtime_ns)
    except (OSError, ValueError, struct.error):
        return None


def animation(frame_table, chunks, parents, tracks):
    """Build bone-to-world matrices in skin index order using the HAnim map."""
    if not tracks:
        return None
    try:
        raw = next(d for t,d in chunks(frame_table) if t == 1)
        ids, transforms = {}, []
        order = None
        for i,ext in enumerate(d for t,d in chunks(frame_table) if t == 3):
            bone_data = next((d for t,d in chunks(ext) if t == 0x11e), None)
            matrix = np.eye(4, dtype='f4')
            matrix[:, :3] = np.frombuffer(raw, '<f4', 12, 4+i*56).reshape(4,3)
            if bone_data:
                _, bone, count = unpack_from('<III', bone_data)
                ids[bone] = i
                if count:
                    order = np.frombuffer(bone_data, '<u4', 3*count, 20).reshape(count,3)
                if bone in tracks:
                    rotation, offset = tracks[bone]
                    matrix[:3,:3] = rotation
                    if offset is not None:
                        matrix[3,:3] = offset
            parent = parents[i]
            transforms.append(matrix @ transforms[parent] if parent >= 0 else matrix)
        if order is None or not {0, 1, 2, 5, 41, 51}.issubset(ids):
            return None
        result = np.empty((len(order),4,4), dtype='f4')
        if sorted(order[:,1]) != list(range(len(order))):
            return None
        for bone,index,flags in order:
            result[index] = transforms[ids[bone]]
        return result
    except (ValueError, KeyError, IndexError, struct.error):
        return None


def deform(skin, bones, positions, normals):
    """Weighted row-vector vertices, inverse bind followed by posed bone."""
    count, used, _, _ = unpack_from('4B', skin)
    if len(bones) != count or not used:
        return None
    n = len(positions)
    base = 4+used
    indices = np.frombuffer(skin, 'u1', 4*n, base).reshape(n,4)
    weights = np.frombuffer(skin, '<f4', 4*n, base+4*n).reshape(n,4)
    if np.max(indices) >= count:
        return None
    inverse = np.frombuffer(skin, '<f4', 16*count, base+20*n).reshape(count,4,4).copy()
    # RW matrices have four flag/padding words in their last column.
    inverse[:,:,3] = (0,0,0,1)
    transforms = inverse @ bones
    blends = np.einsum('nk,nkij->nij', weights, transforms[indices])
    result = np.einsum('ni,nij->nj', positions, blends[:,:3,:3]) + blends[:,3,:3]
    rotations = blends[:,:3,:3]
    if normals is not None:
        normals = np.einsum('ni,nij->nj', normals, rotations)
    if not np.isfinite(result).all():
        return None
    return result, normals
