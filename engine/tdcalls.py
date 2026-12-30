"""Static TextDraw call interpreter for one viewer. No Pawn VM or server required."""

from __future__ import annotations

from collections import Counter
from decimal import Decimal, ROUND_DOWN, localcontext
import heapq
import re

from . import pawn
from .scene import SceneError, layer, normalized, encoded, rgba


# One canonical operation per native, including conditional long-name aliases.
READ = {
    "GetString": "text",
    "GetLetterSize": "letter",
    "GetTextSize": "size",
    "GetPos": ("x", "y"),
    "GetColor": "color",
    "GetBoxColor": "boxColor",
    "GetBackgroundColor": "background",
    "GetShadow": "shadow",
    "GetOutline": "outline",
    "GetFont": "font",
    "IsBox": "box",
    "IsProportional": "prop",
    "IsSelectable": "selectable",
    "GetAlignment": "align",
    "GetPreviewModel": "model",
    "GetPreviewRot": ("rotation", "zoom"),
    "GetPreviewVehCol": "vehicle",
}
COMMON = set(pawn._SETTERS) | set(READ) | {"SetPos", "SetString", "Destroy"}
NATIVES = {
    "TextDrawCreate": ("global", "Create"),
    "CreatePlayerTextDraw": ("player", "Create"),
    "TextDrawSetStringForPlayer": ("global", "SetStringForPlayer"),
    "IsTextDrawVisibleForPlayer": ("global", "Visible"),
    "IsPlayerTextDrawVisible": ("player", "Visible"),
    "IsValidTextDraw": ("global", "Valid"),
    "IsValidPlayerTextDraw": ("player", "Valid"),
    "SelectTextDraw": ("selection", "Select"),
    "CancelSelectTextDraw": ("selection", "Cancel"),
    "PlayerTextDrawGetBackgroundCol": ("player", "GetBackgroundColor"),
}
for _scope, _prefix in [("global", "TextDraw"), ("player", "PlayerTextDraw")]:
    for _op in COMMON:
        _alias = _op.replace("VehCol", "VehicleColors")
        for _spelling in {_op, _alias, _alias.replace("Color", "Colour")}:
            NATIVES[_prefix + _spelling] = (_scope, _op)
    for _op in ("Show", "Hide"):
        for _ending in ("ForPlayer", "ForAll") if _scope == "global" else ("",):
            NATIVES[_prefix + _op + _ending] = (_scope, _op)

# Unformatted text is passed through verbatim by open.mp when there are no varargs.
_FORMAT = re.compile(r"%([-0]*)(\*|\d{0,4})(?:\.(\*|\d{0,3}))?([diufoxXhHcbsq%])")


def format_text(values):
    if not values or not isinstance(values[0], str):
        raise ValueError("expected a string or a format string")
    fmt, *values = values
    if not values:
        return fmt
    args = iter(values)

    def take():
        try:
            return next(args)
        except StopIteration:
            raise ValueError("missing format argument") from None

    def number(token, default):
        n = take() if token == "*" else (int(token) if token else default)
        if not isinstance(n, int) or not 0 <= n <= 1024:
            raise ValueError("invalid format width or precision")
        return n

    result = []
    pos = length = 0
    while (start := fmt.find("%", pos)) >= 0:
        spec = _FORMAT.match(fmt, start)
        if not spec:
            raise ValueError("unsupported format near " + repr(fmt[start : start + 12]))
        flags, width, precision, kind = spec.groups()
        width = number(width, 0)
        precision = number(precision, 6 if kind == "f" else 1024)
        if kind == "%":
            chunk = "%"
        else:
            value = take()
            if kind in "sq":
                if not isinstance(value, str):
                    raise ValueError("expected a string format argument")
                chunk = value[:precision]
                if kind == "q":
                    chunk = chunk.replace("'", "''")
            elif kind == "f":
                if not isinstance(value, (int, float)):
                    raise ValueError("expected a Float")
                # The open.mp formatter truncates and limits the significant digits.
                with localcontext() as ctx:
                    ctx.rounding = ROUND_DOWN
                    ctx.prec = 16
                    real = +Decimal.from_float(float(value))
                    chunk = format(real, f".{min(precision, 16)}f")
                    if precision > 16:
                        chunk += "0" * (precision - 16)
            else:
                if not isinstance(value, int):
                    raise ValueError("expected an integer format argument")
                if kind == "c":
                    chunk = chr(value & 255)
                elif kind in "di":
                    chunk = str(pawn._cell(value))
                else:
                    chunk = format(
                        value & 0xFFFFFFFF,
                        {"x": "X", "X": "X", "H": "X", "h": "x", "u": "d"}.get(kind, kind),
                    )
            if "-" in flags:
                chunk = chunk.ljust(width)
            elif "0" in flags:
                chunk = chunk.zfill(width)
            else:
                chunk = chunk.rjust(width)
        length += start - pos + len(chunk)
        if length > 8192:
            raise ValueError("formatted string is too long")
        result.extend((fmt[pos:start], chunk))
        pos = spec.end()
    if next(args, None) is not None:
        raise ValueError("unused format arguments")
    return "".join(result) + fmt[pos:]


def require(args, count):
    if len(args) != count:
        raise ValueError(f"expected {count} arguments, got {len(args)}")


class PoolFull(SceneError):
    """Client pool limits are fatal, even outside strict mode."""


class State:
    """Track server properties separately from a viewer's displayed copy."""

    def __init__(self, viewer, mode, hover, strings, arrays):
        if type(viewer) is not int or not 0 <= viewer < 1000:
            raise SceneError("playerId must be an integer from 0 to 999")
        if mode not in ("layout", "replay"):
            raise SceneError("pawnMode must be layout or replay")
        if hover is not None and not isinstance(hover, str):
            raise SceneError("hoverTarget must be a TD name")
        self.viewer, self.mode, self.hover = viewer, mode, hover
        self.selection = None
        self.pools = {"global": {}, "player": {}}
        self.slots = {"global": list(range(2048)), "player": list(range(256))}
        self.strings, self.arrays = strings, arrays
        self.variables = {"playerid": viewer}
        self.reads = []
        self.calls = Counter()
        self.warnings = []
        self.created = False
        self.constants = {}

    def handle(self, token, actor):
        if re.search(r"\[\s*playerid\s*\]", token):
            actor = "playerid"
        return pawn._handle(token, actor, self.constants)

    def number_or_text(self, s, depth=0):
        s = s.strip()
        if depth > 8:
            raise ValueError("nested TextDraw getter limit")
        if s in self.variables:
            return self.variables[s]
        # An inline scalar getter is legal as the value of another native.
        nested = re.fullmatch(r"(\w+)\s*\((.*)\)", s, re.S)
        if nested and nested[1] in NATIVES:
            name = nested[1]
            if NATIVES[name][1] not in (*READ, "Visible", "Valid"):
                raise ValueError("expected a read-only TextDraw call")
            tokens = [v.strip() for v in nested[2].split(",")]
            result = self.apply(name, "", tokens, depth + 1)
            if result is None:
                raise ValueError("getter belongs to a different player")
            return result
        # Expand numeric variables from previous getter outputs in arithmetic expressions.
        env = self.constants
        if self.variables:
            env = {
                **env,
                **{
                    k: "(" + str(int(v) if type(v) is bool else v) + ")"
                    for k, v in self.variables.items()
                    if isinstance(v, (int, float))
                },
            }
        return pawn._literal(s, env, self.strings)

    def matches(self, actor):
        if actor == "playerid":
            return True
        if actor.isidentifier() and actor not in self.constants and actor not in self.variables:
            if self.mode == "layout":
                return True
            raise ValueError("use playerid or an explicit player ID in replay mode")
        value = self.number_or_text(actor)
        if type(value) is not int or not 0 <= value < 1000:
            raise ValueError("invalid player ID")
        return value == self.viewer

    def query(self, name, op, record, args, lhs):
        outputs = {}
        if op in ("Valid", "Visible"):
            require(args, 0)
            result = record is not None and (op == "Valid" or record["shown"])
        else:
            if record is None:
                raise ValueError("getter on a missing TD")
            d = record["server"]
            attrs = READ[op]
            data = []
            for field in attrs if isinstance(attrs, tuple) else (attrs,):
                value = d[field]
                if field in pawn._COLORS:
                    value = pawn._cell(int(value, 16))
                data.extend(value if isinstance(value, list) else [value])
            if op == "GetString":
                if len(args) not in (1, 2):
                    raise ValueError("expected an output string and optional size")
                size = self.arrays.get(args[0], 800)
                if len(args) == 2 and not re.fullmatch(
                    r"sizeof\s*(?:\(\s*)?" + re.escape(args[0]) + r"\s*\)?|_", args[1]
                ):
                    size = self.number_or_text(args[1])
                if type(size) is not int or size < 1:
                    raise ValueError("invalid string size")
                data[0] = data[0][: size - 1]
                args = args[:1]
            if len(data) > 1 or op == "GetString":
                require(args, len(data))
                if any(not re.fullmatch(pawn._REF, a) for a in args):
                    raise ValueError("invalid output variable")
                outputs = dict(zip(args, data))
                result = True
            else:
                require(args, 0)
                result = data[0]
        self.variables.update(outputs)
        if lhs:
            self.variables[lhs] = result
        self.reads.append(
            dict(line=self.line, call=name, result=result, outputs=outputs, assigned=lhs or None)
        )
        return result

    def apply(self, name, lhs, args, depth=0):
        if name not in NATIVES:
            raise ValueError("unknown TextDraw native")
        scope, op = NATIVES[name]
        self.calls[name] += 1
        args = list(args)
        actor = None
        if scope in ("player", "selection") or name in (
            "TextDrawShowForPlayer",
            "TextDrawHideForPlayer",
            "IsTextDrawVisibleForPlayer",
            "TextDrawSetStringForPlayer",
        ):
            index = 1 if op == "SetStringForPlayer" else 0
            if len(args) <= index:
                raise ValueError("missing player ID")
            actor = args.pop(index)
            if not self.matches(actor):
                if op == "Create":
                    self.created = True
                return None
        if scope == "selection":
            require(args, 1 if op == "Select" else 0)
            self.selection = rgba(self.number_or_text(args[0])).hex().upper() if args else None
            return True

        pool = self.pools[scope]
        if op == "Create":
            if not lhs or len(args) < 3:
                raise ValueError("expected an assignment, x, y and text")
            display = self.handle(lhs, actor)
            x, y, *labels = [self.number_or_text(a) for a in args]
            label = format_text(labels)
            if isinstance(x, str) or isinstance(y, str):
                raise ValueError("expected numeric x and y")
            item = layer(dict(pawn._DEFAULTS, x=x, y=y, text=label, name=display, scope=scope))
            key = self.key(display)
            if key in pool:
                self.warnings.append(
                    f"Line {self.line} · duplicate handle {display}, using the last creation"
                )
                heapq.heappush(self.slots[scope], pool.pop(key)["slot"])
            if not self.slots[scope]:
                raise PoolFull(f"TextDraw limit exceeded: {256 if scope == 'player' else 2048}")
            self.created = True
            pool[key] = dict(
                server=item,
                client=None,
                slot=heapq.heappop(self.slots[scope]),
                shown=False,
                visible=self.mode == "layout",
                override=None,
            )
            return True

        if not args:
            raise ValueError("missing TextDraw handle")
        raw = args.pop(0)
        if op == "Destroy" and self.mode == "layout" and self.control:
            # Generated includes declare cleanup helpers before the create block.
            return None
        key = self.key(self.handle(raw, actor))
        record = pool.get(key)
        if op in READ or op in ("Valid", "Visible"):
            return self.query(name, op, record, args, lhs)
        if not record:
            raise ValueError(f"unknown TextDraw {key}")
        if op == "Destroy":
            require(args, 0)
            heapq.heappush(self.slots[scope], pool.pop(key)["slot"])
        elif op in ("Show", "Hide"):
            require(args, 0)
            record["shown"] = record["visible"] = op == "Show"
            record["client"] = record["server"] if record["shown"] else None
            record["override"] = None
        elif op in ("SetString", "SetStringForPlayer"):
            text = format_text([self.number_or_text(a) for a in args])
            item = layer({**record["server"], "text": text})
            if op == "SetString":
                record["server"] = item
                record["override"] = None
                if record["shown"]:
                    record["client"] = {**record["client"], "text": text}
            elif record["visible"]:
                record["override"] = text
        else:
            if op == "SetPreviewRot" and len(args) == 4:
                if args[-1] == "_":
                    args.pop()
                else:
                    args[-1] = re.sub(r"^\.zoom\s*=\s*", "", args[-1])
            values = [self.number_or_text(a) for a in args]
            change = pawn._setter(op, values)
            record["server"] = layer({**record["server"], **change})
        return True

    def key(self, name):
        return name.replace("[playerid]", f"[{self.viewer}]")

    def scene(self, meta):
        layers = []
        for pool in self.pools.values():
            for record in sorted(pool.values(), key=lambda d: d["slot"]):
                d = (
                    record["client"]
                    if self.mode == "replay" and record["shown"]
                    else record["server"]
                )
                d = dict(d, visible=record["visible"])
                if record["override"] is not None:
                    d["text"] = record["override"]
                if self.selection and d["selectable"]:
                    d["hover"] = self.selection
                    d["selected"] = d["visible"] and self.hover in (d["name"], self.key(d["name"]))
                layers.append(d)
                if len(encoded(d, "cp1251")) >= 800:
                    self.warnings.append(f"{d['name']} · text exceeds 799 bytes")
        if (
            not layers
            and not self.created
            and not self.reads
            and not self.calls.get("SelectTextDraw")
            and not self.calls.get("CancelSelectTextDraw")
        ):
            raise SceneError(
                self.warnings[0]
                if self.warnings
                else "No TextDrawCreate or CreatePlayerTextDraw in the input"
            )
        if meta is not None:
            meta.update(
                playerId=self.viewer,
                mode=self.mode,
                selection=self.selection,
                calls=dict(self.calls),
                queries=self.reads,
            )
        return normalized(dict(name="Pawn", layers=layers)), self.warnings


def parse(text, viewer, mode, hover, meta):
    arrays = {
        name: int(n)
        for name, n in re.findall(r"\b(?:new|static)\s+(\w+)\s*\[\s*(\d{1,8})\s*\]", text)
    }
    state = State(viewer, mode, hover, [], arrays)
    for line, name, lhs, args, constants, control in pawn._commands(text, state.strings):
        state.line, state.control, state.constants = line, control, constants
        try:
            if args is None:
                raise ValueError("missing closing parenthesis")
            result = state.apply(name, lhs, args)
            if (
                result is not None
                and control
                and NATIVES[name][1] not in (*READ, "Valid", "Visible")
            ):
                state.warnings.append(
                    f"Строка {line} · {name} внутри {control} учтён один раз без проверки условия"
                )
        except PoolFull:
            raise
        except ValueError as exc:
            state.warnings.append(f"Строка {line} · {name} пропущен · {exc}")
    return state.scene(meta)
