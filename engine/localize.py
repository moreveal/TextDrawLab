"""Separate source text, Pawn byte literals and the character slots in fonts.txd."""
from __future__ import annotations

import re

# SanLtd column of ziggi/rustext, revision 1a9b037bc704e6443d69ffdf883ca9bc5de44144.
# See RUSTEXT-LICENSE.txt. ASCII letters which share a glyph are deliberately ASCII.
LETTERS="АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
CODES=bytes.fromhex(
    "41 80 8B 82 83 45 45 84 88 85 86 4B 87 4D 48 4F 8C 50 43 8F 59 81 58 89 8D 8E 8A 90 91 92 93 94 95 "
    "61 97 A2 99 9A 65 65 9B 9F 9C 9D 6B 9E AF AE 6F A3 70 63 A6 79 98 78 A0 A4 A5 A1 A7 A8 A9 AA AB AC")
SANLTD=dict(zip(LETTERS+LETTERS.lower(),CODES,strict=True))
SPECIAL={'*':0x5D,'@':0x7C}
LATIN="A B V G D E Yo Zh Z I Y K L M N O P R S T U F Kh Ts Ch Sh Shch - Y - E Yu Ya".split()
TRANSLIT={k:('' if v=='-' else v) for k,v in zip(LETTERS,LATIN,strict=True)}
TRANSLIT.update({k.lower():v.lower() for k,v in TRANSLIT.items()})
MAPPED={v:k for k,v in SANLTD.items() if v>=128}
ENCODINGS=('sanltd','cp1251','latin1','cp1252','translit','utf-8')
MARKER=0xE000
LITERALS=re.compile('[\ue02a\ue040\ue080-\ue0ff]')
RU=re.compile('[А-Яа-яЁё]')
TAGS=re.compile(r'~[^~\r\n]*~')
STOCK_SHA256='5ca77cddb15f96de29b3786cb5620492dbc310d29af2d1374e644d74f1a61cbf'


def raw_char(value):
    """Transport a literal byte through JSON without passing through a legacy codec."""
    return chr(value if value<128 and value not in (42,64) else MARKER+value)


def source_text(raw):
    try:
        return raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        # Windows-1251 leaves slot 98 undefined. It is a valid SanLtd glyph.
        return raw.decode('cp1251','surrogateescape').replace('\udc98',raw_char(0x98))


def readable(text,encoding):
    """Display-only hint. Never infer that a Latin word was originally Cyrillic."""
    def show(m):
        code=ord(m[0])-MARKER
        if encoding=='sanltd':
            return MAPPED.get(code, f'\\x{code:02X};')
        try:
            return bytes([code]).decode(encoding if encoding!='translit' else 'ascii')
        except UnicodeDecodeError:
            return f'\\x{code:02X};'
    return LITERALS.sub(show,text)


def game_bytes(text,encoding,errors='strict'):
    """Escape bytes always win over the chosen text encoding. Keep GTA directives intact."""
    if encoding not in ENCODINGS:
        raise ValueError(f'Неизвестный профиль {encoding}')
    text=text.replace('\r\n','\n').replace('\r','\n').replace('\n','~n~')
    if encoding not in ('sanltd','translit') and not LITERALS.search(text):
        return text.encode(encoding,errors)
    out=bytearray()
    tag_end=-1
    for i,c in enumerate(text):
        k=ord(c)
        if MARKER+128<=k<=MARKER+255 or k-MARKER in (42,64):
            out.append(k-MARKER)
            continue
        if encoding=='sanltd':
            if c=='~' and i>=tag_end:
                tag=TAGS.match(text,i)
                if tag:tag_end=tag.end()
            if c in SANLTD:
                out.append(SANLTD[c])
            elif c in SPECIAL and i>=tag_end:
                out.append(SPECIAL[c])
            else:out.extend(c.encode('ascii',errors))
        elif encoding=='translit':
            t=TRANSLIT.get(c,c)
            if c.isupper() and ((i and text[i-1] in LETTERS) or
                                (i+1<len(text) and text[i+1] in LETTERS)):
                t=t.upper()
            out.extend(t.encode('ascii',errors))
        else:
            out.extend(c.encode(encoding,errors))
    return bytes(out)


def decode_output(raw,encoding):
    if encoding=='sanltd':
        return ''.join(chr(b) if b<128 else MAPPED.get(b,f'\\x{b:02X};') for b in raw)
    return raw.decode(encoding if encoding!='translit' else 'ascii','replace')


def pawn_literal(raw):
    """All non-ASCII slots use terminated Pawn hex escapes, including byte 0x98."""
    def esc(b):
        if b in (34,92):return '\\'+chr(b)
        if b<32 or b>=127 or b in (42,64):return f'\\x{b:02X};'
        return chr(b)
    if 0 in raw:raise ValueError('NUL в строке Pawn недопустим')
    return '"'+''.join(map(esc,raw))+'"'


def font_warnings(scene,info):
    warnings=[]
    encoding=scene['encoding']
    need_san=False
    fonts=info.get('fonts',{})
    for layer in info['layers']:
        d=scene['layers'][layer['id']]
        if d['font']>=4:continue
        txt=d['text']
        try:
            data=game_bytes(txt,encoding)
        except UnicodeEncodeError:
            chars=sorted({c for c in txt if _unsupported(c,encoding)})
            warnings.append(f"#{layer['id']} · {encoding} не кодирует «{''.join(chars[:12])}». В кадре будет замена.")
            data=game_bytes(txt,encoding,'replace')
        if any(0x80<=v<=0xaf for v in data):need_san=True
        if fonts.get('sanltd') and encoding=='sanltd':
            if d['font'] in (1,3) and b']' in data:
                warnings.append(f"#{layer['id']} · в Font {d['font']} SanLtd байт 0x5D даёт ] вместо звезды. Проверьте сноску.")
            if b'|' in data:
                warnings.append(f"#{layer['id']} · в SanLtd байт 0x7C даёт знак градуса. Проверьте символ @.")
        if fonts.get('sanltd') and d['font']==0:
            lost=''.join(x for x in 'ЪЫЬ' if SANLTD[x] in data)
            if lost:warnings.append(f"#{layer['id']} · в Font 0 SanLtd отсутствуют {lost}. Проверьте другой шрифт.")
        if encoding=='sanltd' and any(v>=0xb0 for v in data):
            warnings.append(f"#{layer['id']} · явные байты вне таблицы SanLtd. Проверьте исходную кодировку.")
        if encoding not in ('sanltd','translit') and RU.search(txt):
            warnings.append(f"#{layer['id']} · русские буквы отправлены в {encoding} без преобразования SanLtd.")
        if encoding=='sanltd' and ('ё' in txt or 'Ё' in txt):
            warnings.append(f"#{layer['id']} · в SanLtd Ё/ё используют глифы Е/е.")
    if fonts.get('unpaired'):
        warnings.insert(0,'Атлас и метрики взяты из разных профилей SanLtd. Проверьте пару TXD и DAT.')
    if need_san and fonts.get('stock'):
        warnings.insert(0,'Атлас GTA US не содержит кириллицы SanLtd. Укажите --font-txd с русификатором. Для латиницы есть --encoding translit.')
    return warnings


def _unsupported(char,encoding):
    try:
        game_bytes(char,encoding)
        return False
    except UnicodeEncodeError:return True
