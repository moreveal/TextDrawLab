"""Offline SA-MP TextDraw CLI. The installation is treated as read-only data."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import tempfile
from time import perf_counter

from PIL import Image, ImageChops
from engine.bench import diagnostics, geometry, read_scene, test_suite
from engine.scene import GAME, SceneError, encoded, normalized, text_issues
from engine.raster import Renderer, Library
from engine.core import model_key
from engine import pawn
from engine.localize import ENCODINGS, game_bytes, pawn_literal, source_text
from engine.profiles import resolve_fonts, describe


def options():
    version = Path(__file__).with_name('VERSION').read_text(encoding='utf-8').strip()
    p = argparse.ArgumentParser(prog='TextDrawLab',
        description='Render SA-MP 0.3.7-R5-1 TextDraws to PNG with a JSON report. TextDrawLab '
                    'reads GTA San Andreas 1.0 US assets without launching the game.')
    p.add_argument('--version', action='version', version=f'%(prog)s {version}')
    commands = p.add_mutually_exclusive_group()
    commands.add_argument('file', nargs='?', help='a .pwn, .inc or .json file, a sample name, or - for stdin')
    commands.add_argument('--render', metavar='FILE', help='use FILE in place of the positional argument')
    commands.add_argument('--stdio', action='store_true', help='read one JSON request per line and write one JSON response per line')
    commands.add_argument('--sprites', action='store_true', help='list available sprites as JSON')
    commands.add_argument('--suite', action='store_true', help='run offline checks against recorded R4 hashes')
    commands.add_argument('--fonts', action='store_true', help='show the paths, hashes and profile of the selected TXD/DAT pair')
    commands.add_argument('--bake-pawn', type=Path, metavar='FILE', help='write a copy of a .pwn or .inc file with encoded text literals in direct calls')
    commands.add_argument('--encode-text', metavar='TEXT', help='encode text as a Pawn byte literal. Use - to read from stdin')
    commands.add_argument('--gui', action='store_true', help='start the browser editor')
    p.add_argument('--player-id', type=int, default=0, help='viewer for static Pawn calls, 0 to 999')
    p.add_argument('--pawn-mode', choices=['layout','replay'],default='layout',help='show creation layouts or replay explicit Show/Hide calls')
    p.add_argument('--hover-target', help='selectable Pawn handle under the cursor after SelectTextDraw')
    p.add_argument('--export-pawn', choices=['mixed','global','player'], help='write a Pawn include. Mixed preserves global and player scopes')
    p.add_argument('--api', choices=['openmp','samp'],default='openmp',help='API for Pawn export (default openmp)')
    p.add_argument('--game', type=Path, default=Path(os.environ.get('TDLAB_GAME') or GAME),
                   metavar='DIR', help='GTA San Andreas installation directory (can also be set with TDLAB_GAME)')
    p.add_argument('-o', '--out', metavar='PATH', help='output PNG, converted Pawn file or report directory for --suite')
    p.add_argument('--only-2d', action='store_true', help='skip tests that use 3D models in --suite')
    p.add_argument('--preview-dir', type=Path, metavar='DIR', help='save 256x256 model previews before TextDraw scaling and tinting')
    p.add_argument('--model-mips', action='store_true', help='enable TXD mipmaps for 3D model textures')
    p.add_argument('--font-profile', choices=['auto', 'game', 'sanltd'], help='choose font textures and metrics (defaults to game for --suite)')
    p.add_argument('--font-txd', type=Path, metavar='FILE', help='use an external fonts.txd without installing it in the game')
    p.add_argument('--font-dat', type=Path, metavar='FILE', help='use fonts.dat metrics for the selected font atlas')
    p.add_argument('--encoding', choices=ENCODINGS, help='set the text layer encoding (defaults to sanltd for Pawn)')
    p.add_argument('--size', metavar='WIDTHxHEIGHT', help='set the frame size, e.g. 1920x1080')
    p.add_argument('--clear', metavar='COLOR', help='set the background color in RRGGBB or RRGGBBAA format')
    p.add_argument('--transparent', action='store_true', help='use a transparent PNG background')
    p.add_argument('--strict', action='store_true', help='exit with code 2 if rendering produces warnings')
    p.add_argument('--compare', metavar='PNG', help='compare the frame to a reference PNG and save a .diff.png if pixels differ')
    p.add_argument('--trace', metavar='FILE', help='save Im2D vertices and indices to a separate JSON file')
    p.add_argument('--port', type=int, default=0, help='set the port for --gui')
    p.add_argument('--no-browser', action='store_true', help='start --gui without opening a browser')
    a = p.parse_args()
    if not any((a.file, a.render, a.stdio, a.suite, a.gui, a.sprites, a.fonts, a.bake_pawn, a.encode_text is not None)):
        p.print_help()
        return None
    if a.only_2d and not a.suite:
        p.error('--only-2d requires --suite')
    a.game = a.game.expanduser().resolve()
    return a


def emit(data):
    print(json.dumps(data, ensure_ascii=True, allow_nan=False, separators=(',', ':')), flush=True)


def decode(raw):
    return source_text(raw)


def stdin_request(raw):
    text = decode(raw)
    if text.lstrip().startswith('{'):
        return {'scene':json.loads(text)}
    return {'pawn':text}


def write_file(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as t:
        temp = Path(t.name)
        try:
            if isinstance(payload, bytes):
                t.write(payload)
            elif isinstance(payload, dict):
                t.write(json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2).encode('utf-8'))
            else:
                payload.save(t, format='PNG', compress_level=2)
            t.close()
            temp.replace(path)
        finally:
            t.close()
            temp.unlink(missing_ok=True)


def compare_image(image, path, output):
    with Image.open(path) as ref:
        if ref.size!=image.size:
            raise SceneError(f'The reference is {ref.width}x{ref.height} but the frame is {image.width}x{image.height}')
        diff=ImageChops.difference(image,ref.convert(image.mode))
    channels=diff.split()
    mask=channels[0]
    for plane in channels[1:]:
        mask=ImageChops.lighter(mask,plane)
    count=image.width*image.height-mask.histogram()[0]
    data=dict(reference=str(path),equal=not count,different=count,maximum=mask.getextrema()[1],
              bbox=mask.getbbox(),channels=image.mode)
    if count:
        # Keep alpha-only changes visible in the difference PNG as well.
        write_file(output,mask if image.mode=='RGBA' else diff)
        data['diff']=str(output)
    return data


def get_job(request, a):
    notes = []
    unknown = set(request) - {'op','id','file','scene','pawn','out','trace','size','width','height',
                              'clear','transparent','strict','encoding','compare','previewDir','playerId','pawnMode','hoverTarget'}
    if unknown:
        raise SceneError(f"Unknown request parameters ({', '.join(sorted(unknown))})")
    if request.get('op','render')!='render' or sum(k in request for k in ('pawn','scene','file'))!=1:
        raise SceneError('Specify exactly one of pawn, file or scene')
    source = None
    meta = {}
    opts = dict(player_id=request.get('playerId',a.player_id), mode=request.get('pawnMode',a.pawn_mode),
                hover_target=request.get('hoverTarget',a.hover_target),meta=meta)
    if 'pawn' in request:
        scene, notes = pawn.loads(request['pawn'],**opts)
    elif 'scene' in request:
        scene = request['scene']
    else:
        source = Path(request['file']).expanduser()
        scene = read_scene(source, notes, **opts)
    args = {}
    if a.encoding:
        args['encoding']=a.encoding
    elif 'pawn' in request or (source and source.suffix.lower() in ('.pwn','.inc','.pawn','.txt')):
        args['encoding']='sanltd'
    elif isinstance(scene,dict) and 'encoding' not in scene:
        args['encoding']='sanltd'
    size = request.get('size', a.size)
    if size:
        try:
            width, height = map(int, size.lower().replace('×','x').split('x'))
        except (ValueError, AttributeError):
            raise SceneError('Use WIDTHxHEIGHT for the frame size, e.g. 1920x1080') from None
        args.update(width=width, height=height)
    if a.clear:
        args['clear']=a.clear
    args.update({k:request[k] for k in ('width','height','clear','encoding') if k in request})
    scene = normalized({**scene, **args})
    flags = (request.get('transparent',a.transparent),request.get('strict',a.strict))
    if not all(isinstance(v,bool) for v in flags):
        raise SceneError('Set transparent and strict to true or false')
    out = Path(request.get('out') or a.out or (source.with_suffix('.png') if source else 'frame.png')).expanduser().resolve()
    report = out.with_suffix('.report.json')
    trace = request.get('trace',a.trace)
    trace = Path(trace).expanduser().resolve() if trace else None
    if out.suffix.lower()!='.png' or (trace and trace.suffix.lower()!='.json'):
        raise SceneError('Use a .png file for the frame and a .json file for the trace')
    paths = [out, report] + ([trace] if trace else [])
    compare=request.get('compare',a.compare)
    ref=Path(compare).expanduser().resolve() if compare else None
    diff=out.with_suffix('.diff.png')
    if ref:
        paths.append(diff)
    preview_dir=request.get('previewDir',a.preview_dir)
    exports={}
    if preview_dir is not None:
        directory=Path(preview_dir).expanduser().resolve()
        if directory.is_relative_to(a.game) or (directory.exists() and not directory.is_dir()):
            raise SceneError('Choose a preview directory outside the game installation')
        for idx, layer in enumerate(scene['layers']):
            if layer['font']!=5 or not layer['visible']:continue
            path=(directory/f"{out.stem}.td{idx:04d}.model{layer['model']}.png").resolve()
            if path.parent!=directory:
                raise SceneError('Invalid preview path')
            exports[idx]=path
            paths.append(path)
    if len(set(paths))!=len(paths) or source and source.resolve() in paths or ref in paths:
        raise SceneError('Use distinct paths for all input and output files')
    if any(p in (a.font_txd,a.font_dat) for p in paths):
        raise SceneError('Output files cannot overwrite the selected font files')
    if any(p.is_relative_to(a.game) for p in paths):
        raise SceneError('Choose output paths outside the game installation')
    return scene, notes, out, report, trace, flags, ref, diff, exports, meta


def job(r, request, a):
    start=perf_counter()
    scene, notes, out, report, trace, (alpha, strict), ref, diff, exports, meta = get_job(request,a)
    captures={} if exports else None
    image, info = r.render(scene,alpha,capture=captures)
    notes.extend(diagnostics(scene,info)['warnings'])
    layers=scene['layers']
    if any(d['font']==5 and d['visible'] for d in layers):
        notes.append('Font 5 models are rendered offline from DFF and TXD assets. The 3D preview may differ from the game.')
    for row in info['layers']:
        d=layers[row['id']]
        if row['id'] in exports:
            path=exports[row['id']]
            raw=captures[model_key(d)]
            tile=Image.frombytes('RGBA',(256,256),raw,'raw','BGRA')
            write_file(path,tile)
            row['preview']['png']=str(path)
        row.update(name=d['name'],scope=d.get('scope','global'),font=d['font'],
                   inputXY=[d['x'],d['y']],selectable=d['selectable'])
    counts = dict(total=len(layers),visible=len(info['layers']),
                  globalTD=sum(d.get('scope','global')=='global' for d in layers),
                  playerTD=sum(d.get('scope')=='player' for d in layers),
                  textures=sum(d['font']>=4 and d['visible'] for d in layers))
    summary=dict(ok=not (strict and notes), png=str(out), report=str(report), width=image.width,
                 height=image.height, channels=image.mode, counts=counts, warnings=notes,
                 pixelSHA256=sha256(image.tobytes()).hexdigest())
    summary.update(encoding=scene['encoding'],fontProfile='sanltd' if r.fonts['sanltd'] else 'gta-us' if r.fonts['stock'] else 'custom')
    if meta:
        summary['pawn']=meta
    if exports:
        summary['previews']=[str(p) for p in exports.values()]
    if ref:
        summary['comparison']=compare_image(image,ref,diff)
        summary['ok'] &= summary['comparison']['equal']
    if 'id' in request:
        summary['id']=request['id']
    if trace:
        write_file(trace,dict(layers=info['layers'],batches=geometry(r.batches)))
        summary['trace']=str(trace)
    write_file(out,image)
    summary['elapsedMs']=round((perf_counter()-start)*1000,1)
    write_file(report,dict(**{**info,**summary},game=str(r.game),mode='offline',scene=scene))
    return summary


def encode_text(value,encoding):
    if not isinstance(value,str):raise SceneError('Expected a text string')
    try:raw=game_bytes(value,encoding)
    except UnicodeEncodeError as e:raise SceneError(f'{encoding} cannot encode {e.object[e.start:e.end]!r}') from None
    if not 1<=len(raw)<=799:raise SceneError('Encoded text must be between 1 and 799 bytes')
    return dict(ok=True,encoding=encoding,bytes=len(raw),pawnLiteral=pawn_literal(raw))


def stream(r,a):
    for line in sys.stdin.buffer:
        req=None
        try:
            req=json.loads(decode(line))
            if not isinstance(req,dict):
                raise SceneError('Expected a JSON object')
            if req.get('op')=='quit':
                emit({'ok':True,'id':req.get('id'),'op':'quit'})
                break
            if req.get('op')=='encode':
                emit(dict(id=req.get('id'),**encode_text(req.get('text'),req.get('encoding',a.encoding or 'sanltd'))))
                continue
            if req.get('op')=='fonts':
                emit(dict(ok=True,id=req.get('id'),fonts=r.fonts))
                continue
            if req.get('op')=='sprites':
                emit({'ok':True,'id':req.get('id'),'sprites':r.gpu.library.catalog()})
                continue
            emit(job(r,req,a))
        except Exception as e:
            emit(dict(ok=False,error=str(e),id=req.get('id') if isinstance(req,dict) else None))
    return 0


def main():
    a=options()
    if not a:
        return 0
    if a.export_pawn:
        src=a.file or a.render
        if not src or not a.out:raise SceneError('Use --export-pawn with an input and -o target.inc')
        dst=Path(a.out).expanduser().resolve()
        if dst.suffix.lower() not in ('.inc','.pwn') or dst.is_relative_to(a.game) or Path(src).resolve()==dst:
            raise SceneError('Choose a separate .inc or .pwn output outside the game installation')
        notes=[]
        scene=read_scene(src,notes,player_id=a.player_id,mode=a.pawn_mode,hover_target=a.hover_target)
        if a.encoding:scene['encoding']=a.encoding
        elif Path(src).suffix.lower() in ('.inc','.pwn','.pawn','.txt'):scene['encoding']='sanltd'
        for index, layer in enumerate(scene['layers']):
            notes.extend(f'#{index} {issue}' for issue in text_issues(encoded(layer, scene['encoding'])))
        if a.strict and notes:
            emit(dict(ok=False,warnings=notes))
            return 2
        scope = None if a.export_pawn == 'mixed' else a.export_pawn == 'player'
        code = pawn.dumps(scene, player=scope, api=a.api)
        write_file(dst,code.encode('utf-8'))
        emit(dict(ok=True,file=str(dst),api=a.api,scope=a.export_pawn,layers=len(scene['layers']),warnings=notes))
        return 0
    if a.bake_pawn:
        src=a.bake_pawn.resolve(strict=True)
        dst=Path(a.out).expanduser().resolve() if a.out else src.with_name(src.stem+'.sanltd'+src.suffix)
        if src==dst or dst.suffix.lower() not in ('.pwn','.inc') or dst.is_relative_to(a.game):
            raise SceneError('Choose a separate .inc or .pwn output file outside the game installation')
        if a.encoding not in (None,'sanltd','translit'):
            raise SceneError('Use sanltd or translit encoding with --bake-pawn')
        raw=src.read_bytes()
        try:
            text=raw.decode('utf-8-sig')
            codec='utf-8-sig' if raw.startswith(b'\xef\xbb\xbf') else 'utf-8'
        except UnicodeDecodeError:
            text=source_text(raw)
            codec='cp1251'
        result,lines=pawn.bake(text,a.encoding or 'sanltd')
        if codec=='cp1251':
            result=result.replace(chr(0xe098),chr(0xdc98))
        write_file(dst,result.encode(codec,'surrogateescape'))
        emit(dict(ok=True,file=str(dst),sourceEncoding=codec,encoding=a.encoding or 'sanltd',converted=len(lines),lines=lines))
        return 0
    if a.encode_text is not None:
        value=decode(sys.stdin.buffer.read()).rstrip('\n\r') if a.encode_text=='-' else a.encode_text
        emit(encode_text(value,a.encoding or 'sanltd'))
        return 0
    if a.sprites:
        emit(dict(ok=True,sprites=Library(a.game).catalog()))
        return 0
    profile=a.font_profile or ('game' if a.suite and not (a.font_txd or a.font_dat) else 'auto')
    a.font_txd,a.font_dat=resolve_fonts(a.game,profile,a.font_txd,a.font_dat)
    if profile=='sanltd' or a.fonts:
        fonts=describe(a.font_txd,a.font_dat)
        if profile=='sanltd' and not fonts['sanltd']:
            raise SceneError('The selected fonts.txd and fonts.dat do not match the verified SanLtd pair. '
                             'Run --fonts --font-profile auto to inspect them. For custom fonts, '
                             'specify --font-txd and --font-dat without --font-profile sanltd.')
    if a.fonts:
        emit(dict(ok=True,fonts=fonts))
        return 0
    if a.gui:
        from engine.webapp import serve
        serve(a)
        return 0
    r=Renderer(a.game,font_txd=a.font_txd,font_dat=a.font_dat,model_mips=a.model_mips)
    try:
        if a.suite:
            dest=Path(a.out or 'reports').resolve()
            if dest.is_relative_to(a.game):
                raise SceneError('Choose a report directory outside the game installation')
            return 0 if test_suite(r,dest,a.only_2d) else 2
        if a.stdio:
            return stream(r,a)
        f=a.file or a.render
        req=stdin_request(sys.stdin.buffer.read()) if f=='-' else {'file':f}
        result=job(r,req,a)
        emit(result)
        return 0 if result['ok'] else 2
    finally:
        r.close()


if __name__=='__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
    except Exception as exc:
        emit(dict(ok=False,error=str(exc)))
        sys.exit(1)
