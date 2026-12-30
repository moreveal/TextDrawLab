"""Static PC RenderWare clumps from user-supplied SA archives.

Each mesh is one material split. Vectors are rows, transforms are composed
child first. Skinned models are returned in their rest pose (+Y forward).
"""
from __future__ import annotations

from dataclasses import dataclass
from struct import unpack_from
import struct
import numpy as np

from .scene import SceneError


@dataclass(slots=True)
class Mesh:
    frame: str
    name: str
    color: tuple[int, int, int, int]
    vertices: np.ndarray
    normals: np.ndarray
    uv: np.ndarray
    triangles: np.ndarray
    sphere: tuple[float, float, float, float]
    prelit: np.ndarray | None = None
    ambient: float = 1.0
    diffuse: float = 1.0
    flags: int = 0x70
    specular: float = 0.0
    reflection: float = 0.0


def _chunks(data):
    pos = 0
    while pos + 12 <= len(data):
        code, size, version = unpack_from('<III', data, pos)
        pos += 12
        if code == 0:
            return
        if pos + size > len(data):
            raise SceneError('DFF · оборван блок RenderWare')
        yield code, data[pos:pos+size]
        pos += size


def _find(data, code):
    for typ, buf in _chunks(data):
        if code == typ:
            return buf
    raise SceneError(f'DFF · нет блока 0x{code:X}')


def _string(raw):
    return bytes(raw).split(b'\0', 1)[0].decode('latin1').strip().lower()


def _frames(raw):
    header = _find(raw, 1)
    count, = unpack_from('<I', header)
    if count > 32768 or len(header) < 4 + 56*count:
        raise SceneError('DFF · повреждена таблица кадров')
    ext = iter(data for code, data in _chunks(raw) if code == 3)
    matrices, names, parents = [], [], []
    for i in range(count):
        parent, = unpack_from('<i', header, 4 + 56*i + 48)
        if not -1 <= parent < i:
            raise SceneError('DFF · неверная иерархия кадров')
        mat = np.eye(4, dtype='f4')
        mat[:, :3] = np.frombuffer(header, '<f4', 12, 4 + 56*i).reshape(4, 3)
        if parent >= 0:
            mat = mat @ matrices[parent]
        matrices.append(mat)
        parents.append(parent)
        name = next((_string(d) for t,d in _chunks(next(ext, b'')) if t == 0x253f2fe), '')
        names.append(name)
    return matrices, names, parents


def _materials(data):
    header = _find(data, 1)
    count, = unpack_from('<I', header)
    indices = np.frombuffer(header, '<i4', count, 4)
    unique = iter(buf for code,buf in _chunks(data) if code == 7)
    mats = []
    for index in indices:
        if index >= 0:
            mats.append(mats[index])
            continue
        mat = next(unique)
        fields = _find(mat, 1)
        color = unpack_from('4B', fields, 4)
        ambient, _, diffuse = unpack_from('<3f', fields, 16) if len(fields) >= 28 else (1, 0, 1)
        name = next((_string(_find(buf, 2)) for code,buf in _chunks(mat) if code == 6), '')
        # Rockstar's vehicle pipeline stores these in two material plugins.
        # Neither the ordinary RW surface specular float nor the TXD alpha
        # channel represents either coefficient.
        specular = reflection = 0.0
        extensions = next((v for t,v in _chunks(mat) if t==3), b'')
        for plugin, buf in _chunks(extensions):
            if plugin == 0x253F2F6 and len(buf)>=4:
                specular, = unpack_from('<f',buf)
            elif plugin == 0x253F2FC and len(buf)>=20:
                reflection, = unpack_from('<f',buf,16)
        mats.append((name, color, ambient, diffuse, specular, reflection))
    return mats


def _unit(a):
    length = np.sqrt((a*a).sum(axis=1, keepdims=True))
    return a / np.maximum(length, np.float32(1e-12))


def _skin_root(skin, n):
    # The first inverse bind matrix takes a vertex to the model's root.
    # This differs between civilian and story character exports.
    bones, used, weights, _ = unpack_from('4B', skin)
    if not bones:
        raise SceneError('DFF · пустая иерархия костей')
    offset = 4 + used + 20*n + (4 if used == 0 else 0)
    root = np.eye(4, dtype='f4')
    root[:, :3] = np.frombuffer(skin, '<f4', 16, offset).reshape(4, 4)[:, :3]
    return root @ np.array([[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]], dtype='f4')


def _geometry(raw, name, matrix, pose=None):
    data = _find(raw, 1)
    flags, nt, nv, nm = unpack_from('<4I', data)
    if flags & 0x01000000:
        raise SceneError('DFF · требуется PC-геометрия')
    if not nt or not nv or not nm:
        return
    if nv > 65536 or nt > 1_000_000:
        raise SceneError('DFF · слишком большая геометрия')
    uv_sets = (flags >> 16) & 255 or (2 if flags & 0x80 else int(bool(flags & 4)))
    pos = 16
    prelit = None
    if flags & 8:
        prelit = np.frombuffer(data, 'u1', 4*nv, pos).reshape(nv, 4)
        pos += 4*nv
    if uv_sets:
        uv = np.frombuffer(data, '<f4', 2*nv, pos).reshape(nv, 2)
        # A few stock meshes (including Buccaneer) have unused invalid UVs.
        if not np.isfinite(uv).all():
            uv = np.nan_to_num(uv, nan=0.0, posinf=0.0, neginf=0.0)
        pos += 8*nv*uv_sets
    else:
        uv = np.zeros((nv, 2), dtype='f4')
    tris = np.frombuffer(data, '<u2', nt*4, pos).reshape(nt, 4)
    pos += 8*nt
    center = np.frombuffer(data, '<f4', 3, pos)
    radius, has_p, has_n = unpack_from('<fII', data, pos+12)
    pos += 24
    if not has_p:
        return
    vertices = np.frombuffer(data, '<f4', nv*3, pos).reshape(nv, 3)
    pos += 12*nv
    ext = next((d for t,d in _chunks(raw) if t == 3), b'')
    skin = next((d for t,d in _chunks(ext) if t == 0x116), None)
    if skin is not None:
        matrix = _skin_root(skin, nv)
    rot, translation = matrix[:3, :3], matrix[3, :3]
    normals = np.frombuffer(data, '<f4', nv*3, pos).reshape(nv, 3) if has_n else None
    posed = None
    if skin is not None and pose is not None:
        from .pose import deform
        posed = deform(skin, pose, vertices, normals)
    if posed is not None:
        vertices, normals = posed
    else:
        vertices = vertices @ rot + translation
        if normals is not None:
            normals = normals @ rot
    center = center @ rot + translation
    scale = np.sqrt((rot*rot).sum(axis=1)).max()
    sphere = (*center.tolist(), float(radius * scale))
    # File order is B A material C. Restore original winding.
    indices = np.ascontiguousarray(tris[:, [1,0,3]], dtype='i4')
    if indices.max() >= nv:
        raise SceneError('DFF · неверный индекс вершины')
    if normals is None:
        normals = np.zeros_like(vertices)
        a,b,c = indices.T
        faces = np.cross(vertices[b]-vertices[a], vertices[c]-vertices[a])
        for idx in (a,b,c):
            np.add.at(normals, idx, faces)
    normals = _unit(normals)
    mats = _materials(_find(raw, 8))
    if tris[:, 2].max() >= len(mats):
        raise SceneError('DFF · неверный индекс материала')
    for i,(texture, color, ambient, diffuse, specular, reflection) in enumerate(mats):
        selected = indices[tris[:, 2] == i]
        if len(selected):
            yield Mesh(name, texture, color, vertices, normals, uv, selected, sphere,
                       prelit, ambient, diffuse, flags & 0xFF, specular, reflection)


def _parts(clump, wheel_scale, ped_ifp):
    frame_table = _find(clump, 14)
    matrices, names, parents = _frames(frame_table)
    pose = None
    if ped_ifp is not None:
        from .pose import idle, animation
        pose = animation(frame_table, _chunks, parents, idle(ped_ifp))
    geos = [buf for code,buf in _chunks(_find(clump, 26)) if code == 15]
    atoms = [unpack_from('<III', _find(d, 1)) for t,d in _chunks(clump) if t == 20]
    wheels = [i for i,n in enumerate(names) if n.startswith('wheel_') and n.endswith('_dummy')]
    for frame, geo, flags in atoms:
        name = names[frame]
        if not flags & 4:
            continue
        # A stand-alone LOD is also a valid object model by its own ID.
        if len(atoms)>1 and (name.endswith(('_dam', '_vlo', '_lod', '_lo')) or
                             name.startswith('extra') or name == 'gunflash'):
            continue
        if name == 'wheel' and parents[frame] in wheels:
            # Standard cars store just the right front wheel. Left wheels are
            # rotated 180 degrees about the vertical axis, preserving winding.
            for target in wheels:
                slot = names[target]
                part = matrices[target].copy()
                if slot.startswith('wheel_l'):
                    part[:2] *= -1
                # The mesh already has the source axle's diameter. Only
                # apply the ratio when copying it to a different axle.
                diameter = wheel_scale[0 if slot[7:8] == 'f' else 1]
                original = wheel_scale[0 if names[parents[frame]][7:8] == 'f' else 1]
                if original > 0 and diameter > 0:
                    part[:3] *= diameter/original
                yield from _geometry(geos[geo], slot, part)
        else:
            yield from _geometry(geos[geo], name, matrices[frame], pose)


def parse(raw: bytes, wheel_scale=(1.0, 1.0), ped_ifp=None) -> list[Mesh]:
    """Read the first PC clump. Pass a path or bytes for the optional idle pose."""
    try:
        parts = list(_parts(_find(memoryview(raw), 16), wheel_scale, ped_ifp))
    except (IndexError, struct.error, ValueError, StopIteration, RuntimeError) as exc:
        if isinstance(exc, SceneError):
            raise
        raise SceneError(f'DFF · повреждена геометрия ({exc})') from exc
    if not parts:
        raise SceneError('DFF · нет видимой геометрии')
    return parts
