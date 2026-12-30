# Automating TextDrawLab

Use this guide to preview a Pawn change, inspect the result, and check it against a known frame. Keep the Pawn file as the source of truth. Render one concrete player state at a time, read the warnings and geometry, then open the PNG before editing again. The CLI works without a browser, a Pawn compiler, a running game, or a server.

[Download v1.1.0 for Windows x64](https://github.com/moreveal/TextDrawLab/releases/download/v1.1.0/TextDrawLab-win64.zip) · [Requirements and setup](README.md#render-your-first-frame) · [Building from source](BUILDING.md) · [Release notes](CHANGELOG.md)

## Render a file or read stdin

Run these PowerShell examples from the folder containing `TextDrawLab.exe`. Set `TDLAB_GAME` once per session, or use `--game` to override it for one command. Keep inputs, references, and outputs at distinct paths. Write outputs outside the game installation.

```powershell
$td = (Resolve-Path .\TextDrawLab.exe).Path
if (-not $env:TDLAB_GAME) {
    $env:TDLAB_GAME = Read-Host 'Folder containing gta_sa.exe and samp.dll'
}
$r = & $td .\examples\hud.pwn --size 1920x1080 --clear 263742 -o .\out\hud.png | ConvertFrom-Json
$r | Select-Object ok, png, report, counts, warnings
if (-not $r.ok) { throw ($r | ConvertTo-Json -Depth 6) }
$report = Get-Content -LiteralPath $r.report -Raw -Encoding utf8 | ConvertFrom-Json
$report.layers | Select-Object name, pos, rect, hit
```

Pass `-` to render a snippet from stdin. This example flips the label horizontally.

```powershell
@'
new Text:T[1];
T[0] = TextDrawCreate(410.0, 175.5, "RALLY");
TextDrawFont(T[0], TEXT_DRAW_FONT_3);
TextDrawLetterSize(T[0], -1.0, 4.5);
TextDrawSetProportional(T[0], true);
TextDrawColour(T[0], 0xFFE0A6FF);
TextDrawSetOutline(T[0], 1);
'@ | & $td - -o .\out\flip.png
```

Files ending in `.pwn`, `.pawn`, `.inc`, or `.txt` are Pawn in UTF-8 or Windows-1251. Other input files should contain a JSON object with a `layers` array. For a single stdin render, a leading `{` after whitespace selects JSON. Otherwise the input is Pawn. To preserve Cyrillic text in a PowerShell pipeline, set `$OutputEncoding = [System.Text.UTF8Encoding]::new($false)` or pass a file path.

Without `-o`, the PNG uses the input file's folder and stem. For stdin, the default is `frame.png` in the working directory. Every successful render writes a matching `.report.json` file.

## Read the result

Check `ok` before opening a file. An earlier PNG may still exist if the latest job failed. A strict warning or a failed comparison can also set `ok` to `false` after producing a new image. Check `warnings`, `error`, and `comparison` to tell these cases apart.

| Field | How to use it |
| --- | --- |
| `png`, `report` | Absolute paths to the rendered frame and full report |
| `pixelSHA256` | SHA-256 of the uncompressed RGB or RGBA pixels in row order |
| `counts` | Total and visible layers, global and player TextDraw counts, and occupied texture slots |
| `encoding`, `fontProfile` | The selected byte encoding and detected font profile |
| `comparison` | Reference path, equality, differing pixel count, maximum channel difference, and bounding box |

Open the JSON file at `report` to inspect the scene and individual layers.

| Report field | How to use it |
| --- | --- |
| `scene` | Normalized input, including invisible layers. Send just this object as the next request's `scene`. |
| `layers` | Visible elements in draw order. Each `id` indexes `scene.layers` and `name` identifies the Pawn handle. |
| `pos`, `lines` | Screen-space layout anchor and line starts. The third number in each line is the length of the text segment. |
| `rect` | Box or sprite rectangle in the original coordinate order. A negative width can put the first X coordinate to the right of the second. |
| `hit`, `selectable` | The client's integer selection rectangle and whether the layer accepts selection. The rectangle can extend beyond the glyphs. |
| `pawnLiteral` | A quoted Pawn literal that preserves the encoded bytes of a text layer. |

For individual triangles, add `--trace out/trace.json`. Each Im2D batch includes vertices, indices, the resolved texture name, blending, and filtering. Several labels may share one batch when the renderer flushes its font queue.

## Batch renders over JSON Lines

```powershell
& $td --stdio
```

Send one JSON object per line to stdin. Read one line from stdout after each request. TextDrawLab keeps the rendering context and resource cache alive. It resolves relative paths from the process working directory. Request options apply to one frame. The following lines form a complete session.

```jsonl
{"id":"fonts","op":"fonts"}
{"id":"phrase","op":"encode","text":"Шефролл","encoding":"sanltd"}
{"id":"a","file":"examples/hud.pwn","size":"1280x720","clear":"263742","out":"out/hud720.png"}
{"id":"b","file":"examples/hud.pwn","width":1920,"height":1080,"clear":"263742","out":"out/hud1080.png"}
{"id":"c","pawn":"new Text:T; T = TextDrawCreate(255.5,120.0,\"TEST\"); TextDrawLetterSize(T,0.7,3.2);","out":"out/test.png","strict":true}
{"id":"d","scene":{"layers":[{"font":4,"text":"LD_SPAC:white","x":400,"y":208,"size":[-160,32],"color":"5DDBCCFF"}]},"out":"out/bar.png","transparent":true}
{"id":"e","op":"sprites"}
{"id":"end","op":"quit"}
```

A render request takes exactly one of `file`, `pawn`, or `scene`. The default `op` is `render`. Optional fields are `id`, `size`, `width`, `height`, `out`, `clear`, `encoding`, `transparent`, `trace`, `strict`, `compare`, and `previewDir`. Use JSON booleans for `transparent` and `strict`.

Use `id` to match replies with requests. Invalid input returns `ok=false` and an `error` message. You can send the next request to the same process. Send `{"op":"quit"}` or close stdin to end the session. Check each reply's `ok` field even if the process exits successfully.

## Compare a change

```powershell
& $td --font-profile game .\examples\mirror.pwn --clear 0A1F28 --compare .\reports\mirror.png -o .\out\mirror.png --strict
& $td --font-profile game .\examples\boxes.pwn --clear 0A1F28 --compare .\reports\boxes.png -o .\out\boxes.png --strict
& $td --sprites | ConvertFrom-Json | Select-Object -ExpandProperty sprites
```

Use the same dimensions, background, font profile, and alpha mode as the reference. These examples use the default Pawn resolution of 1280×720. The stock English game files are required to reproduce the recorded 2D results.

| Exit code | Meaning for a single CLI invocation |
| ---: | --- |
| `0` | Success |
| `1` | Invalid input data, a file problem, or an environment error |
| `2` | A comparison or suite mismatch, a warning under `--strict`, or a command-line argument error |

On a mismatch, `--compare` saves a `.diff.png`. The `bbox` includes the left and top edges and excludes the right and bottom edges. For RGBA images, the difference PNG shows the largest absolute difference across all four channels at each pixel, so alpha-only changes remain visible.

Use `--transparent` for an RGBA export. Use an opaque background when judging how the design will look against a particular color. `--clear` sets the preview background without adding a Pawn layer.

The [recorded verification results](README.md#verification-and-limits) support pixel comparisons for Fonts 0–3 and sprites (Font 4) on the tested setup. For Font 5, inspect placement, click targets, and composition. Every render with a visible model carries an accuracy warning, so `--strict` returns `2` even if the images match.

## What the Pawn importer can read

The default Pawn API is open.mp. See [viewer replay and export](OPENMP.md) for legacy SA-MP output, getter results and the exact effect of a per-player string override. The output profile does not select a different client.

The importer follows direct creation, property, string, show, and hide calls in source order. It understands arrays, simple numeric expressions, and `#define` constants. One preview represents one player. Global TextDraws render first, followed by player TextDraws.

| Limit | Value |
| --- | ---: |
| Global TextDraws in Pawn | 2,048 |
| Player TextDraws in Pawn | 256 |
| Total scene layers | 2,304 |
| Visible sprites and models combined | 200 |
| Encoded bytes per text label | 799 |
| Frame width | 64–7,680 pixels |
| Frame height | 64–4,320 pixels |
| Total frame area | 16,777,216 pixels |

The importer reads one static call sequence. It supports the TextDraw natives, their alternate spellings, query outputs and common literal format arguments. It does not execute includes, callbacks, loops, game logic or arbitrary Pawn expressions. A conditional call may be counted once. Resolve warnings before treating the frame as final. Use explicit properties when a legacy gamemode depends on particular values.

For a dynamic HUD, render separate snapshots with final strings, numbers, and visibility. Include an empty state, the longest label, and the largest number. Check each state at 1024×768, 1366×768, and 1920×1080. Inspect the edges, line breaks, `hit` rectangles, and gaps between neighboring elements.

The 640×448 virtual grid scales independently on each axis. Integer Pawn coordinates can land on fractional screen positions. Text boxes also have their own padding and alignment rules. For a solid rectangle with specific edges, try a single `LD_SPAC:white` sprite with a color and alpha value.

## Cyrillic and Pawn byte literals

Follow the [SanLtd font setup](README.md#russian-text-with-sanltd) first. The following example creates a short UTF-8 include file, converts its Russian label to Pawn bytes, and compares the two renders.

```powershell
& $td --font-profile sanltd --fonts
& $td --encode-text 'Шефролл'
New-Item -ItemType Directory -Force -Path .\out | Out-Null
@'
new Text:Menu;
Menu = TextDrawCreate(120.0, 80.0, "Шефролл");
TextDrawFont(Menu, TEXT_DRAW_FONT_1);
TextDrawLetterSize(Menu, 0.6, 2.4);
'@ | Set-Content -LiteralPath .\out\menu.source.inc -Encoding utf8
& $td --bake-pawn .\out\menu.source.inc -o .\out\menu.inc
& $td --font-profile sanltd .\out\menu.source.inc --size 1280x720 -o .\out\before.png
& $td --font-profile sanltd .\out\menu.inc --size 1280x720 --compare .\out\before.png -o .\out\after.png
```

### Choose the encoding

For Pawn and JSON scenes without an `encoding` field, the CLI defaults to `sanltd`. A command-line `--encoding` overrides the scene. The request's `encoding` overrides both. The TXD/DAT pair stays fixed for the session.

`--encode-text "..."`, `--encode-text -` (stdin), and `--bake-pawn` work without starting the renderer. Pass an already converted constant directly to the game mode. Running `RusToGame` on it again can change its bytes. For variables, `format` calls, and macros, convert the completed string at runtime. Check that the project's mapping produces the intended bytes. Leave texture names unchanged.

### Convert a file

`--bake-pawn` converts direct quoted labels, format strings and string arguments in `TextDrawCreate`, `CreatePlayerTextDraw`, `TextDrawSetString`, `TextDrawSetStringForPlayer` and `PlayerTextDrawSetString`. It looks for Cyrillic characters and, in SanLtd mode, the special symbols `*` and `@`. It preserves comments and other strings and writes a separate `.pwn` or `.inc` file in the source encoding.

Check `lines` and `converted` in the result. Review conditional compilation directives manually. The converter assumes the standard Pawn backslash escape character. For Latin transliteration, use `--encoding translit`.

### Preserve exact bytes

SanLtd byte `0x98` represents the letter ф. Write `\x98;` or `\152;` in a Pawn string to preserve this byte across source encodings. To reuse a rendered label, copy the layer's `pawnLiteral` from the report.

In `scene.layers[].text`, the private-use range U+E080 through U+E0FF and the characters U+E02A and U+E040 preserve explicit bytes. Leave them unchanged when passing a scene back to the CLI. Some Latin and Russian glyphs share the same bytes, so the original spelling is ambiguous. For existing raw single-byte text, check the result with `--encoding cp1251`. Use explicit Pawn literals in new files.

## Font 5 model previews

For a single render, add `--preview-dir out/models`. In a `--stdio` session, pass `previewDir` with your request.

```jsonl
{"id":"shelf","file":"examples/garage.pwn","size":"1280x720","clear":"0A1F28","previewDir":"out/models","out":"out/garage.png"}
```

The reply lists exported files in `previews`. Each visible model has a `preview` object in the report's `layers` array. Rendering the same frame name again can replace matching PNGs. Use only the files listed in the latest reply.

| Preview field | Meaning |
| --- | --- |
| `model`, `kind` | Effective ID after client model substitutions and the model type. The original ID is in `scene.layers[id].model`. |
| `origin`, `sphere` | Camera-relative position and bounding sphere. If an object has no COL data, the renderer estimates the sphere from DFF vertices. |
| `resolution`, `bounds` | Tile side length and the foreground bounds. The left and top edges are inclusive, the right and bottom edges exclusive. An empty tile has `bounds=null`. |
| `changedPixels`, `touchesEdge` | Pixels that differ from the background and whether any reach the tile edge. Edge contact alone cannot establish clipping. |
| `colors` | Four vehicle paint indices. Pawn supplies the first two. For `-1`, the renderer uses the first combination in `carcols.dat` without randomization. |
| `materials`, `triangles`, `missing` | Geometry group count, triangle count, and missing texture names |
| `mipmaps`, `levels` | Whether mipmaps are enabled and the maximum number of loaded levels, including the base texture |
| `png` | Path to the raw preview when a preview directory was requested |

The 256×256 PNG captures the model before TextDraw scaling, mirroring, and tinting. `TextDrawBackgroundColor` sets the tile background. Use a zero-alpha background on the model layer for a transparent tile. `--transparent` controls the full frame.

The base texture level gave the closest match to the reference frame and is the default. `--model-mips` enables available TXD mip levels for the whole session, including the GUI. Texture dimensions and addressing come from the file. Textures without mipmaps use the base level. For custom texture dictionaries or missing materials, inspect `missing` and the exported tile.

TextDrawLab reads no live world state and runs no game scripts. If a usable animation clip or skeleton is missing, the model may use its original mesh pose. Vehicle paint, glass, wheel details, and reflections can vary with lighting, game settings, and model parts. See the [model comparison results](README.md#model-previews) for the measured differences.
