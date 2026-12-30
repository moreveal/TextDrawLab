"""Static Pawn snippets. Never run the script, its preprocessor or its includes."""
from __future__ import annotations

from decimal import Decimal
import math
import re
import struct

from .scene import SceneError, encoded, layer, normalized
from .localize import raw_char, game_bytes, pawn_literal, LITERALS


# TextDrawBase in open.mp's Server/Components/TextDraws/textdraw.hpp.
_DEFAULTS = dict(letter=[.48, 1.12], size=[1280, 1280], align=0, font=1,
                 color="E1E1E1FF", box=False, prop=True, selectable=False,
                 boxColor="80808080", background="000000FF", shadow=2, outline=0,
                 model=0, rotation=[0, 0, 0], vehicle=[-1, -1], zoom=1)
_SETTERS = {
    "LetterSize": "letter", "TextSize": "size", "Alignment": "align",
    "Color": "color", "UseBox": "box", "BoxColor": "boxColor",
    "SetShadow": "shadow", "SetOutline": "outline", "BackgroundColor": "background",
    "Font": "font", "SetProportional": "prop", "SetSelectable": "selectable",
    "SetPreviewModel": "model", "SetPreviewRot": "rotation", "SetPreviewVehCol": "vehicle",
}
_COLORS = ("color", "boxColor", "background")
_CONSTANTS = {"true": "1", "false": "0"}
for _prefix, _groups in [
    ("TEXT_DRAW_ALIGN_", ["", "LEFT", "CENTER CENTRE", "RIGHT"]),
    ("TEXT_DRAW_FONT_", ["0 BANK BECKETT_REGULAR", "1 STANDARD AHARONI_BOLD",
                         "2 SPACEAGE BANK_GOTHIC", "3 HEADING PRICEDOWN",
                         "SPRITE_DRAW SPRITE", "MODEL_PREVIEW PREVIEW"]),
]:
    for _i, _group in enumerate(_groups):
        _CONSTANTS.update({_prefix + name: str(_i) for name in _group.split()})


# Shield quoted punctuation before locating calls, keeping source line numbers.
_LITERAL = re.compile(r'''//[^\n]*|/\*.*?(?:\*/|\Z)|"(?:[^"\\\n]|\\[^\n])*(?:"|(?=\n|\Z))|'(?:[^'\\\n]|\\[^\n])*' ''',
                      re.S | re.X)
_CALL = re.compile(r"^[ \t]*#[^\n]*|\b(CreatePlayerTextDraw|(?:Player)?TextDraw\w+|IsValid(?:Player)?TextDraw|IsTextDrawVisibleForPlayer|IsPlayerTextDrawVisible|(?:Cancel)?SelectTextDraw)\s*\("
                   r"|\b(?:if|else|while|for|foreach|do|switch)\b|[;{}()]", re.M)
_REF = r"[a-zA-Z_@]\w*(?:\s*\[[^][;{}]+\])*"
_TARGET = re.compile(rf"\b({_REF})\s*=\s*$")
_ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "a": "\a", "b": "\b",
            "f": "\f", "v": "\v", "\\": "\\", '"': '"', "'": "'", "%": "%"}


def _unescape(match):
    seq = match[1]
    if seq in _ESCAPES:
        return _ESCAPES[seq]
    if (seq.startswith("x") and len(seq) > 1) or seq[0].isdigit():
        code = int(seq.rstrip(";").removeprefix("x"), 16 if seq.startswith("x") else 10)
        if 0 < code < 256:
            return raw_char(code)
    raise ValueError(f"неподдерживаемая escape-последовательность \\{seq}")


def _commands(text, strings):
    def mask(match):
        raw = match[0]
        if raw.startswith("/"):
            return " " + "\n" * raw.count("\n")
        if raw.startswith("'"):
            return "'?'"
        strings.append(raw)
        return f'"{len(strings)-1}"'

    source = _LITERAL.sub(mask, text.replace("\r\n", "\n").replace("\r", "\n"))
    constants = _CONSTANTS.copy()
    # Resolve simple enum indices used in static TD arrays. Complex enums stay unknown.
    for block in re.finditer(r'\benum(?:\s+\w+)?\s*\{([^{}]*)\}', source):
        index=0
        for item in block[1].split(','):
            m=re.fullmatch(r'\s*(?:\w+:)?(\w+)(?:\s*=\s*(\d+))?\s*',item)
            if not m:break
            if m[2]:index=int(m[2])
            constants[m[1]]=str(index)
            index+=1
    offset, line, parens, conditional = 0, 1, 0, 0
    blocks, pending = [], ""
    while match := _CALL.search(source, offset):
        line += source.count("\n", offset, match.start())
        name = match[1]
        if not name:
            offset = match.end()
            token = match[0].strip()
            if token.startswith("#"):
                if definition := re.fullmatch(r"#\s*define\s+(\w+)\s+(.+)", token):
                    constants[definition[1]] = definition[2].strip()
                elif undef := re.fullmatch(r"#\s*undef\s+(\w+)", token):
                    constants.pop(undef[1], None)
                elif re.match(r"#\s*if(?:n?def)?\b", token):
                    conditional += 1
                elif re.match(r"#\s*endif\b", token):
                    conditional = max(0, conditional - 1)
            elif token == "(":
                parens += 1
            elif token == ")":
                parens = max(0, parens - 1)
            elif token == "{":
                blocks.append(pending or (blocks[-1] if blocks else ""))
                pending = ""
            elif token == "}":
                if blocks:
                    blocks.pop()
                pending = ""
            elif token == ";":
                if not parens:
                    pending = ""
            else:
                pending = token
            continue
        target = _TARGET.search(source, max(0, match.start() - 512), match.start())
        lhs = target[1] if target else ""
        start = match.end()
        args, depth = [], 1
        for i in range(start, len(source)):
            c = source[i]
            if c == "(":
                depth += 1
            elif c == ")":
                depth -= 1
            if depth == 0 or (c == "," and depth == 1):
                args.append(source[start:i].strip())
                start = i + 1
            if depth == 0 or c == ";":
                break
        control = pending or (blocks[-1] if blocks else "") or ("#if" if conditional else "")
        yield line, name, lhs, args if depth == 0 else None, constants, control
        line += source.count("\n", match.start(), start)
        offset = start


_TOKEN = re.compile(r'0[xX][0-9a-fA-F_]+|0[bB][01_]+|'
                    r'(?:\d[\d_]*(?:\.[\d_]*)?|\.\d+)(?:[eE][+-]?\d+)?|'
                    r'!?"\d+"|\.\.\.|\+\+|--|[a-zA-Z_@]\w*|\S')
_PRECEDENCE = {"+": 1, "-": 1, "*": 2, "/": 2}


def _tokens(source, constants):
    """Expand object-like defines as tokens, without adding implicit parentheses."""
    budget = 256
    result = []

    def expand(s, stack):
        nonlocal budget
        if len(s) > 4096 or len(stack) > 16:
            raise ValueError("слишком длинное выражение или цепочка #define")
        for match in _TOKEN.finditer(s):
            budget -= 1
            if budget < 0:
                raise ValueError("выражение превышает 256 лексем")
            token = match[0]
            if token in stack:
                raise ValueError(f"циклический #define {token}")
            if token in constants:
                expand(constants[token], stack + (token,))
            else:
                result.append(token)

    expand(source, ())
    return result


def _cell(value):
    if isinstance(value, int):
        return (value + 0x80000000) % 0x100000000 - 0x80000000
    # Pawn rounds the literals, both operands of mixed operations and each result.
    try:
        if math.isfinite(value):
            return struct.unpack("<f", struct.pack("<f", value))[0]
    except OverflowError:
        pass
    raise ValueError("переполнение Float")


def _binary(left, op, right):
    if isinstance(left, float) or isinstance(right, float):
        left, right = _cell(float(left)), _cell(float(right))
    if op == "+":
        return _cell(left + right)
    if op == "-":
        return _cell(left - right)
    if op == "*":
        return _cell(left * right)
    if not right:
        raise ValueError("деление на ноль")
    # Both Pawn's constant folder and AMX SDIV round signed division down.
    return _cell(left // right if isinstance(left, int) else left / right)


def _arithmetic(tokens):
    """Precedence climbing over a small, bounded grammar. No calls or variable lookup."""
    pos = 0
    tokens.append("")

    def expression(minimum, depth):
        nonlocal pos
        if depth > 32:
            raise ValueError("слишком глубокая вложенность выражения")
        token = tokens[pos]
        if not token:
            raise ValueError("неполное выражение")
        pos += 1
        if token == "(":
            value = expression(1, depth + 1)
            if tokens[pos] != ")":
                raise ValueError("ожидается закрывающая скобка")
            pos += 1
        elif token in ("+", "-"):
            operand = expression(3, depth + 1)
            value = _cell(-operand) if token == "-" else operand
        elif token in ("Float", "bool", "TEXT_DRAW_FONT", "TEXT_DRAW_ALIGN", "_") and tokens[pos] == ":":
            pos += 1
            value = expression(3, depth + 1)
            # A tag override reinterprets a cell. It isn't a numeric conversion.
            if token == "Float" and isinstance(value, int):
                value = _cell(struct.unpack("<f", struct.pack("<i", value))[0])
            elif token != "Float" and isinstance(value, float):
                value = struct.unpack("<i", struct.pack("<f", value))[0]
        elif token[0].isdigit() or token.startswith(".") and token[1:2].isdigit():
            if token[:2].lower() in ("0x", "0b"):
                value = int(token, 0)
            elif re.search("[eE.]", token):
                value = float(token)
            else:
                value = int(token)
            if isinstance(value, int) and value > 0xFFFFFFFF:
                raise ValueError("число не помещается в 32-битную ячейку")
            value = _cell(value)
        else:
            raise ValueError(f"неподдерживаемая операция или динамическое значение «{token[:60]}»")
        while (precedence := _PRECEDENCE.get(tokens[pos], 0)) >= minimum:
            op = tokens[pos]
            pos += 1
            value = _binary(value, op, expression(precedence + 1, depth + 1))
        return value

    result = expression(1, 0)
    if tokens[pos]:
        raise ValueError(f"неподдерживаемая часть выражения «{tokens[pos][:60]}»")
    return result


def _literal(token, constants, strings):
    # Numeric wrappers used by static includes, not an arbitrary macro evaluator.
    wrapped=re.fullmatch(r'\s*_TD_BOOL\(\s*([01])\s*\)\s*', token)
    if wrapped:return int(wrapped[1])
    tokens = _tokens(token, constants)
    if any('"' in t for t in tokens):
        while tokens and tokens[0] == "(" and tokens[-1] == ")":
            tokens = tokens[1:-1]
        token = "".join(tokens)
        if not re.fullmatch(r'!?"\d+"(?:\.\.\."\d+")*', token):
            raise ValueError("ожидается строка без динамических выражений")
        parts = []
        for idx in re.findall(r'"(\d+)"', token):
            raw = strings[int(idx)]
            if len(raw) < 2 or not raw.endswith('"'):
                raise ValueError("незакрытые кавычки")
            parts.append(re.sub(r"\\(x[0-9a-fA-F]+;?|\d+;?|.)", _unescape, raw[1:-1]))
        return "".join(parts)
    return _arithmetic(tokens)


def _handle(raw, actor, constants):
    raw = re.sub(r"^(?:PlayerText|Text):\s*", "", raw)
    if not re.fullmatch(_REF, raw):
        raise ValueError(f"неподдерживаемая ссылка «{raw[:60]}»")

    def index(match):
        arg = match[1].strip()
        if arg == actor and arg.isidentifier():
            return f"[{arg}]"
        value = _arithmetic(_tokens(arg, constants))
        if not isinstance(value, int) or value < 0:
            raise ValueError(f"неверный индекс массива «{arg[:60]}»")
        return f"[{value}]"

    return re.sub(r"\s*\[([^][]+)\]", index, raw)


def _setter(op, values):
    if any(isinstance(v, str) for v in values):
        raise ValueError("ожидаются числовые параметры без форматирования")
    if op == "SetPos" and len(values) == 2:
        return dict(x=values[0], y=values[1])
    key = _SETTERS.get(op)
    if key == "rotation" and len(values) in (3, 4):
        return dict(rotation=values[:3], zoom=values[3] if len(values) == 4 else 1)
    if key in ("letter", "size", "vehicle") and len(values) == 2:
        return {key: values}
    if key and not isinstance(_DEFAULTS[key], list) and len(values) == 1:
        if key in _COLORS and (not isinstance(values[0], int) or not -(2**31) <= values[0] < 2**32):
            raise ValueError("цвет должен быть 32-битным целым RRGGBBAA")
        return {key: values[0]}
    raise ValueError("неподдерживаемый вызов или неверное число аргументов")


def loads(text: str, *, player_id=0, mode="layout", hover_target=None, meta=None) -> tuple[dict, list[str]]:
    """Read static calls in source order for a single viewer. Includes are never run."""
    from .tdcalls import parse
    return parse(text, player_id, mode, hover_target, meta)


def _format(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float):
        return format(Decimal(str(value)), "f")
    return str(value)


def _quote(label, encoding, index):
    label = label.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "~n~")
    try:
        raw = game_bytes(label,encoding)
        length = len(raw)
    except UnicodeEncodeError as exc:
        raise SceneError(f"#{index} · текст не представим в {encoding}") from exc
    if length > 799:
        raise SceneError(f"#{index} · {length} байт при лимите 799")
    if encoding in ("sanltd","translit") or LITERALS.search(label):return pawn_literal(raw)
    escaped = "".join("\\" + c if c in '\\"' else f"\\{ord(c)};" if ord(c) < 32 else c
                      for c in label)
    return '"' + escaped + '"'


def dumps(scene: dict, player: bool = False, *, api="openmp") -> str:
    """Emit a Pawn include fragment after a_samp or open.mp. None preserves scope."""
    if player is None:
        return dumps_mixed(scene, api=api)
    if api not in ("openmp", "samp"):
        raise SceneError("api must be openmp or samp")
    omp = api == "openmp"
    s = normalized(scene)
    n = len(s["layers"])
    limit = 256 if player else 2048
    if not 1 <= n <= limit:
        raise SceneError(f"Для экспорта требуется от 1 до {limit} TextDraw")
    suffix, tag, args, param = ("Player", "PlayerText", "playerid, ", "playerid") if player else ("", "Text", "", "")
    array = "TDL_PlayerText" if player else "TDL_Text"
    base = array + ("[playerid]" if player else "")
    dims = "[MAX_PLAYERS]" if player else ""
    count = "TDL_PlayerCount[playerid]" if player else "TDL_Count"
    destroy = f"TDL_Destroy{suffix}({param})"
    create = f"TDL_Create{suffix}({param})"
    show = f"TDL_Show{suffix}(playerid)"
    native = "PlayerTextDraw" if player else "TextDraw"
    factory = "CreatePlayerTextDraw" if player else "TextDrawCreate"
    invalid = "INVALID_PLAYER_TEXT_DRAW" if player else "INVALID_TEXT_DRAW"
    lines = [
        "// TextDrawLab | open.mp | #include <open.mp>" if omp else "// TextDrawLab | SA-MP | #include <a_samp>",
        f"// {create} -> {show} -> {destroy}",
        f"new {tag}:{array}{dims}[{n}];", f"new {count.replace('[playerid]', dims)};", "",
        f"stock {destroy}", "{", f"    while ({count} > 0)", "    {",
        f"        --{count};", f"        {native}Destroy({args}{base}[{count}]);",
        "    }", "    return 1;", "}", "", f"stock {create}", "{", f"    {destroy};",
    ]
    display = ["", f"stock {show}", "{", f"    if ({count} != {n}) return 0;"]
    for i, d in enumerate(s["layers"]):
        ref = f"{base}[{i}]"
        label = _quote(d["text"], s["encoding"], i)
        lines += ["", f"    {ref} = {factory}({args}{_format(d['x'])}, {_format(d['y'])}, {label});",
                  f"    if ({ref} == {invalid}) {{ {destroy}; return 0; }}",
                  f"    ++{count};"]
        for op, key in _SETTERS.items():
            value = d[key]
            if key in _COLORS:
                value = "0x" + value
            if key == "rotation":
                value = value + [d["zoom"]]
            params = ", ".join(map(_format, value if isinstance(value, list) else [value]))
            if omp:
                op = op.replace("Color","Colour").replace("SetPreviewVehCol","SetPreviewVehicleColours")
                if key == "font":
                    params = "TEXT_DRAW_FONT_" + ("0","1","2","3","SPRITE_DRAW","MODEL_PREVIEW")[value]
                elif key == "align":
                    params = ("TEXT_DRAW_ALIGN:0","TEXT_DRAW_ALIGN_LEFT","TEXT_DRAW_ALIGN_CENTRE","TEXT_DRAW_ALIGN_RIGHT")[value]
            lines.append(f"    {native}{op}({args}{ref}, {params});")
        op = "Show" if d["visible"] else "Hide"
        display.append(f"    {native}{op}{'' if player else 'ForPlayer'}(playerid, {ref});")
    end = ["    return 1;", "}"]
    return "\n".join(lines + end + display + end) + "\n"


def dumps_mixed(scene: dict, *, api="openmp") -> str:
    """Keep global and per-player IDs in separate arrays and preserve each pool's order."""
    scene = normalized(scene)
    if any(layer.get("scope", "global") not in ("global", "player") for layer in scene["layers"]):
        raise SceneError("Each layer scope must be global or player")
    groups = {
        scope: dict(scene, layers=[layer for layer in scene["layers"] if layer.get("scope", "global") == scope])
        for scope in ("global", "player")
    }
    parts = [
        dumps(group, player=scope == "player", api=api)
        for scope, group in groups.items()
        if group["layers"]
    ]
    if not parts:
        raise SceneError("The scene contains no TextDraws")
    return "\n".join(parts)


def bake(text: str, encoding="sanltd"):
    """Replace literal text arguments only. Preserve formatting, comments and other strings."""
    from .localize import RU
    # Mask all comments and literals preserving offsets. Search only for complete text arguments.
    masked=list(text)
    literals={}
    for m in _LITERAL.finditer(text):
        start,end=m.span()
        masked[start:end]=' '*(end-start)
        if m[0].startswith('"'):
            literals[start]=m[0]
            masked[start]='\x01'
        elif m[0].startswith("'"):
            masked[start]='\x02'
    source=''.join(masked)
    updates=[]
    calls=re.compile(r'\b(TextDrawCreate|CreatePlayerTextDraw|TextDrawSetStringForPlayer|TextDrawSetString|PlayerTextDrawSetString)\s*\(')
    for call in calls.finditer(source):
        depth=0
        parts=[]
        start=call.end()
        for i in range(start,len(source)):
            c=source[i]
            if c in '([':
                depth+=1
            elif c in ')]' and depth:
                depth-=1
            elif not depth and c in ',);':
                parts.append((start,i))
                if c!=',':break
                start=i+1
        arg={'TextDrawCreate':2,'CreatePlayerTextDraw':3,'TextDrawSetString':1,
             'PlayerTextDrawSetString':2,'TextDrawSetStringForPlayer':2}[call[1]]
        for start,end in parts[arg:]:
            if source[start:end].strip()!='\x01':continue
            j=source.index('\x01',start,end)
            raw=literals[j]
            if not RU.search(raw) and not (encoding=='sanltd' and ('*' in raw or '@' in raw)):continue
            line=text.count('\n',0,j)+1
            try:
                label=_literal('"0"',{},[raw])
                if not label:raise SceneError('Пустая строка')
                baked=_quote(label,encoding,line)
                updates.append((j,j+len(raw),baked,line))
            except ValueError as e:
                raise SceneError(f'Строка {line} · {e}') from e
    result=[]
    prev=0
    for start,end,replacement,_ in sorted(updates):
        result.extend((text[prev:start],replacement))
        prev=end
    result.append(text[prev:])
    return ''.join(result),[line for _,_,_,line in updates]
