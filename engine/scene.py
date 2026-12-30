"""The editable scene uses server-side 0xRRGGBBAA, the client uses little-endian RGBA."""
from __future__ import annotations
from .localize import ENCODINGS, game_bytes
import math
import os
import re
import struct
from pathlib import Path


def game_directory():
    """Prefer an explicit game path, otherwise check common Windows install locations."""
    if os.getenv('TDLAB_GAME'):
        return Path(os.environ['TDLAB_GAME']).expanduser()
    drive = Path(os.environ.get('SystemDrive') or Path.home().drive or '/') / '/'
    games = drive / 'Games' / 'GTA San Andreas'
    candidates = [games]
    for key in ('ProgramFiles(x86)', 'ProgramFiles'):
        if os.getenv(key):
            candidates.append(Path(os.environ[key]) / 'Rockstar Games' / 'GTA San Andreas')
    return next((d for d in candidates if (d / 'gta_sa.exe').is_file() and (d / 'samp.dll').is_file()), games)


GAME = game_directory()
TRANSMIT = struct.Struct('<Bff4sff4sBB4sBBffHffffHH')
assert TRANSMIT.size == 63
DEFAULT = dict(text="San Andreas", x=320, y=210, font=1, letter=[.45, 1.8],
               size=[640, 90], align=1, prop=True, box=False, color="FFFFFFFF",
               boxColor="00000080", background="000000FF", shadow=1, outline=0,
               selectable=False, selected=False, hover="FFE081FF", model=411,
               rotation=[0, 0, 0], zoom=1, vehicle=[-1, -1], visible=True)
class SceneError(ValueError):
    pass

def rgba(c):
    try:
        if isinstance(c, int):
            return (c & 0xFFFFFFFF).to_bytes(4, 'big')
        s=str(c).strip().lower().removeprefix('0x').removeprefix('#')
        if len(s)==6: s+='ff'
        if len(s)!=8 or len(b:=bytes.fromhex(s))!=4: raise ValueError
        return b
    except (ValueError,TypeError):
        raise SceneError(f'Некорректный RRGGBBAA {c!r}') from None

def num(x,lo=-100000,hi=100000):
    try: v=float(x)
    except (TypeError,ValueError,OverflowError): raise SceneError(f'Ожидается число, получено {x!r}') from None
    if not math.isfinite(v) or not lo<=v<=hi: raise SceneError(f'{v} вне диапазона {lo} … {hi}')
    return v

def integer(x,lo,hi):
    v=num(x,lo,hi)
    if int(v)!=v: raise SceneError(f'{v} должно быть целым')
    return int(v)

def layer(d,idx=0):
    if not isinstance(d,dict): raise SceneError('Элемент должен быть объектом')
    r={**DEFAULT,**d}
    for k in ('x','y','zoom'): r[k]=num(r[k])
    for k,n in (('letter',2),('size',2),('rotation',3),('vehicle',2)):
        if not isinstance(r[k],(list,tuple)) or len(r[k])!=n: raise SceneError(f'{k} требует {n} значений')
        r[k]=[integer(x,-1,65535) if k=='vehicle' else num(x) for x in r[k]]
    for k,lo,hi in [('font',0,5),('shadow',0,255),('outline',0,255),('align',0,3),('model',0,65535)]:
        r[k]=integer(r[k],lo,hi)
    for k in ('color','boxColor','background','hover'): r[k]=rgba(r[k]).hex().upper()
    for k in ('prop','box','selectable','selected','visible'):
        if r[k] not in (0,1,False,True): raise SceneError(f'{k} должен быть 0 или 1')
        r[k]=bool(r[k])
    if not isinstance(r['text'],str) or '\0' in r['text'] or len(r['text'])>8192: raise SceneError('Нужна строка без NUL длиной до 8192 символов')
    r['name']=str(r.get('name',f'TextDraw {idx}'))[:128]
    return r

def normalized(scene):
    if not isinstance(scene,dict) or not isinstance(scene.get('layers'),list): raise SceneError('Нужен массив layers')
    if len(scene['layers'])>2304: raise SceneError('Лимит клиента 2304 TextDraw')
    w=integer(scene.get('width',1280),64,7680)
    h=integer(scene.get('height',720),64,4320)
    if w*h>16777216: raise SceneError('Кадр больше 16 мегапикселей')
    enc=scene.get('encoding','cp1251')
    if enc not in ENCODINGS: raise SceneError('Неподдерживаемая кодировка')
    layers=[]
    for i,d in enumerate(scene['layers']):
        try: layers.append(layer(d,i))
        except SceneError as e: raise SceneError(f'#{i} · {e}') from e
    if sum(d['font']>=4 and d['visible'] for d in layers)>200:raise SceneError('В одном кадре не более 200 спрайтов и моделей')
    return dict(name=str(scene.get('name','Scene'))[:128],width=w,height=h,clear=rgba(scene.get('clear','192332FF')).hex().upper(),
                encoding=enc,layers=layers)

def text_issues(raw: bytes) -> list[str]:
    """Check the wire bytes that the client reads, including formatted text."""
    issues = []
    if not raw:
        issues.append("empty TextDraw string")
    if len(raw) >= 800:
        issues.append("TextDraw string exceeds 799 bytes")
    if raw.count(b"~") % 2:
        issues.append("unpaired tilde in TextDraw string")
    if b"~" in raw[255:]:
        issues.append("TextDraw format tag at or after byte 255")
    if b"~k~" in raw.lower() and len(raw) > 255:
        issues.append("control key tag in a string longer than 255 bytes")
    if any(len(part) > 23 for part in re.findall(rb"~([^~]*)~", raw)):
        issues.append("TextDraw format tag exceeds 23 bytes")
    return issues


def encoded(d,encoding):
    # Texture names and previews are identifiers, never localized labels.
    return game_bytes(d['text'],encoding if d.get('font',1)<4 else 'cp1251','replace')

def transmit(d):
    flags=int(d['box']) | (0,2,8,4)[d['align']] | int(d['prop'])<<4
    return TRANSMIT.pack(flags,*d['letter'],rgba(d['color']),*d['size'],rgba(d['boxColor']),
                         d['shadow'],d['outline'],rgba(d['background']),d['font'],int(d['selectable']),
                         d['x'],d['y'],d['model'],*d['rotation'],d['zoom'],*(n&65535 for n in d['vehicle']))
