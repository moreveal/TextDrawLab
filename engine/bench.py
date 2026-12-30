"""Scene loading, diagnostics and offline regression against recorded R4 frames."""
from __future__ import annotations

import csv
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

from .localize import source_text, font_warnings
from .raster import BASE
from .scene import encoded, normalized, SceneError, text_issues


def presets():
    return [(f.stem, normalized(json.loads(f.read_text('utf-8-sig'))))
            for f in sorted((BASE / 'scenes').glob('*.json'))]


def read_scene(path, notes=None, **pawn_options):
    path = Path(path)
    if path.is_file():
        text = source_text(path.read_bytes())
        if path.suffix.lower() in ('.inc', '.pwn', '.pawn', '.txt'):
            from .pawn import loads
            scene, warnings = loads(text, **pawn_options)
            if notes is None:
                for note in warnings:
                    print(note, file=sys.stderr)
            else:
                notes.extend(warnings)
            return normalized(scene)
        value = json.loads(text)
        if isinstance(value,dict):value.setdefault('encoding','sanltd')
        return normalized(value)
    for key, scene in presets():
        if key == str(path):
            return scene
    raise SceneError(f'Нет файла сцены {path}')


def diagnostics(s, info):
    warnings = font_warnings(s,info)
    for row in info['layers']:
        i = row['id']
        layer = s['layers'][i]
        warnings.extend(f"#{i} {message}" for message in text_issues(encoded(layer, s['encoding'])))
        if row['text'].startswith('Error:'):
            warnings.append('#%d %s' % (i, row['text']))

    if info.get('missing'):
        warnings.append('Нет текстуры в R5-1 · ' + ', '.join(info['missing'][:8]))
    warnings.extend(info.get('previewWarnings',[]))
    info['warnings'] = warnings
    return info


def image_hash(image):
    """Hash decoded RGB, excluding PNG metadata, compression and alpha."""
    return sha256(image.convert('RGB').tobytes()).hexdigest()


def geometry(batches):
    return [dict(kind=b.kind, texture=b.texture, vertexAlpha=b.blend, filter=b.filtering,
                 vertices=b.points(), indices=[i[0] for i in struct.iter_unpack('<H', b.indices)])
            for b in batches]


def _scenes(renderer):
    from tests.cases import cases
    yield from cases()
    for name, scene in presets():
        for w, h in [(1280, 720), (1366, 768), (1920, 1080), (1024, 768), (2560, 1440), (3840, 2160)]:
            yield f'{name}-{w}x{h}', dict(scene, width=w, height=h)
    names = renderer.gpu.library.catalog()
    for j in range(0, len(names), 100):
        yield f'catalog-{j:03d}', dict(width=960, height=640, clear='172435FF',
            layers=[dict(x=i%10*64, y=i//10*44.8, font=4, text=key, size=[64, 44.8], color='FFEBD9C0')
                    for i, key in enumerate(names[j:j+100])])


def _totals(rows):
    counts = {k: sum(row.get(k, 0) for row in rows) for k in ('layers', 'pixels', 'vertices', 'batches')}
    return dict(tests=len(rows), passed=sum(r['status'] == 'pass' for r in rows),
                mismatches=sum(r['status'] == 'mismatch' for r in rows),
                errors=sum(r['status'] == 'error' for r in rows), **counts)


def test_suite(renderer, dest, only_2d=False):
    """Only local renders. RGB digests and primitive counts are the recorded evidence."""
    golden = json.loads(Path(__file__).with_name('golden.json').read_text('utf-8'))
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    records = []
    pending = {key:v for key,v in golden.items() if not (only_2d and v.get('models'))}
    for name, scene in _scenes(renderer):
        if only_2d and golden.get(name,{}).get('models'):
            continue
        expected = pending.pop(name, None)
        row = dict(case=name, group='3d' if (expected or {}).get('models') else '2d',
                   status='error', fullMatch=False)
        records.append(row)
        try:
            if expected is None:
                raise SceneError('Повтор сцены или нет эталона RGB')
            s = normalized(scene)
            row.update(width=s['width'], height=s['height'], layers=len(s['layers']),
                       gameRGB=expected['gameRGB'], expectedVertices=expected['vertices'],
                       expectedBatches=expected['batches'])
            models = any(d['font'] == 5 and d['visible'] for d in s['layers'])
            if models != bool(expected.get('models')) or any(
                    row[k] != expected[k] for k in ('width', 'height', 'layers')):
                raise SceneError('Изменились размеры сцены, количество слоёв или наличие моделей')
            image, info = renderer.render(s)
            if image.size != (s['width'], s['height']):
                raise SceneError('Размер кадра отличается от эталона')
            batches = renderer.batches
            if any(len(b.vertices) % 28 for b in batches):
                raise SceneError('Неполная вершина Im2D')
            row.update(localRGB=image_hash(image), pixels=image.width * image.height,
                       vertices=sum(len(b.vertices) // 28 for b in batches), batches=len(batches),
                       missing=info.get('missing', []))
            row.update(rgbEqual=row['localRGB'] == expected['gameRGB'],
                       verticesEqual=row['vertices'] == expected['vertices'],
                       batchesEqual=row['batches'] == expected['batches'])
            match = row['rgbEqual'] and row['verticesEqual'] and row['batchesEqual']
            if not match:
                failed = dest / 'differences'
                failed.mkdir(exist_ok=True)
                image.save(failed / (name + '-local.png'))
                (failed / (name + '.json')).write_text(json.dumps(s, ensure_ascii=False, indent=2), 'utf-8')
            row.update(status='pass' if match else 'mismatch', fullMatch=match)
        except Exception as exc:
            row['error'] = str(exc)
    for name, expected in pending.items():
        records.append(dict(case=name, group='3d' if expected.get('models') else '2d',
                            status='error', fullMatch=False, error='Нет входной сцены для эталона'))
    summary = _totals(records)
    for group in ('2d', '3d'):
        summary[group] = _totals([r for r in records if r['group'] == group])
    summary['fullMatch'] = bool(records) and summary['tests']==summary['passed']
    summary['ok'] = summary['fullMatch']
    summary['only2D'] = only_2d
    summary['resolutions'] = sorted({f"{r['width']}×{r['height']}" for r in records if 'pixels' in r})
    from .core import EXPECTED
    inputs = {**EXPECTED,**{path:sha256((renderer.game/path).read_bytes()).hexdigest()
                            for path in ('models/fonts.txd','data/fonts.dat','models/pcbtns.txd')}}
    inputs['models/fonts.txd']=renderer.fonts['txdSHA256']
    inputs['data/fonts.dat']=renderer.fonts['datSHA256']
    result = dict(mode='offline', modelMips=getattr(renderer,'model_mips',False), fonts=renderer.fonts, files=inputs, checks=['sha256(rgb)', 'vertexCount', 'batchCount'],
                  adapter=renderer.gpu.name, summary=summary, results=records)
    (dest / 'verification.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), 'utf-8')
    with (dest / 'verification.csv').open('w', encoding='utf-8-sig', newline='') as f:
        csvout = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for row in records for k in row)), delimiter=';')
        csvout.writeheader()
        csvout.writerows(records)
    print(json.dumps(summary, separators=(',', ':')), flush=True)
    return summary['ok']
