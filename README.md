# TextDrawLab

Preview open.mp and SA-MP TextDraws from Pawn or JSON on Windows x64. Each render produces a PNG and a JSON report with layer names, screen coordinates, line breaks, rectangles, and click targets. You can check a layout without starting GTA, a client, or a server.

**[Download TextDrawLab v1.1.0 for Windows x64](https://github.com/moreveal/TextDrawLab/releases/download/v1.1.0/TextDrawLab-win64.zip)** · [Release notes](CHANGELOG.md) · [Building from source](BUILDING.md) · [Automation guide](AI.md)

**[Pawn API guide](OPENMP.md)** · The default export uses open.mp. Choose the legacy SA-MP profile in the editor or pass `--api samp` to the CLI. Both profiles target a standard SA-MP rendering client.

## Render your first frame

You need Windows x64, Direct3D 9, and a local installation of **GTA San Andreas 1.0 US (Hoodlum) with SA-MP 0.3.7-R5-1**. The renderer checks the SHA-256 hashes of `gta_sa.exe` and `samp.dll` because the layout routines have build-specific addresses. This release supports the standard R5-1 DLL. The [R5 port notes](R5.md) list both hashes and explain the comparison suite.

Extract the whole ZIP to a writable folder outside the game installation. Keep the bundled Python runtime beside the executable. No separate Python or pip installation is required. Open PowerShell in the folder containing `TextDrawLab.exe` and run these commands.

```powershell
.\TextDrawLab.exe --version
$env:TDLAB_GAME = Read-Host 'Folder containing gta_sa.exe and samp.dll'
.\TextDrawLab.exe --font-profile game .\examples\mirror.pwn --size 1280x720 --clear 0A1F28 -o .\frame.png
```

Open `frame.png` to see how negative sizes affect text and sprites. In `frame.report.json`, look up each Pawn variable by name to inspect its geometry, source settings, and warnings. The CLI writes a one-line JSON summary to stdout with absolute paths to both files.

![The mirror example shows normal text and sprites beside horizontal, vertical, and two-axis flips.](reports/mirror.png)

The examples below reuse `TDLAB_GAME` in the same PowerShell session. Pass `--game` with a folder to override it for one command. If neither is set, TextDrawLab checks common Windows installation folders. Set the path explicitly if it cannot find your installation.

For stdin, repeated renders over JSON Lines, and image comparisons, see the [automation guide](AI.md). The optional editor and some diagnostic messages are in Russian.

## Examples

The four examples below use the original English game fonts, `--font-profile game`, and `--size 1280x720`. Use the background color in the last column to reproduce each frame.

| Pawn source | Render | What to check | `--clear` |
| --- | --- | --- | --- |
| [hud.pwn](examples/hud.pwn) | [HUD](reports/hud.png) | Four global and three player TextDraws, a negative-width bar, and both proportional spacing modes | `263742` |
| [mirror.pwn](examples/mirror.pwn) | [Mirror test](reports/mirror.png) | Signs of the X and Y components of `LetterSize` and `TextSize` for text and sprites | `0A1F28` |
| [boxes.pwn](examples/boxes.pwn) | [Boxes](reports/boxes.png) | Fractional positions, alignment, and negative dimensions | `0A1F28` |
| [garage.pwn](examples/garage.pwn) | [Garage](reports/garage.png) | Vehicle 411, skin 7, and object 1274 from your game archives | `0A1F28` |

The layout snippets belong after `#include <open.mp>` in a gamemode. Use the generated helper names in the header comments for creation, display and cleanup. The HUD captures one state. Change both the 76% label and the 0.76 fill fraction when trying other values. The [viewer example](examples/viewer.pwn) is a standalone entry point for per-viewer replay. See the [API guide](OPENMP.md) for export options and test commands.

## Russian text with SanLtd

Two settings determine which glyphs appear. `--encoding sanltd` maps text to bytes. `--font-profile sanltd` selects the font atlas and character widths. Both must match the player's client. TextDrawLab cannot detect a remote player's fonts. Players need a compatible Russian font pack to see the same glyphs.

1. If your game already has the verified SanLtd pair, TextDrawLab can use it directly. Otherwise, place a `SanLtd` folder alongside the `TextDrawLab` folder. It should contain `models/fonts.txd` and `data/fonts.dat` from the same version of the [SanLtd localization](https://gta.com.ua/files/gta-san-andreas/10919). The release includes neither file.
2. For a different location, set `$env:TDLAB_SANLTD` to the folder containing `models` and `data`, or supply both `--font-txd FILE` and `--font-dat FILE`.
3. Run `--fonts` to check the selected files. `sanltd=true` means both SHA-256 hashes match the verified pair. `stock=true` identifies the original English atlas. `unpaired=true` means only one file matches SanLtd. Inspect each glyph you plan to use with a custom font.
4. Write readable Russian text while designing. Export constant strings as Pawn byte literals, then render the exported file with the same settings. Include those literals in your game mode exactly once, without another encoding pass.

```powershell
.\TextDrawLab.exe --font-profile sanltd --fonts
.\TextDrawLab.exe --encode-text "Шефролл"
.\TextDrawLab.exe --font-profile sanltd .\examples\sanltd.json -o .\out\abc.png
.\TextDrawLab.exe --font-profile sanltd .\examples\sanltd.pwn --size 1600x900 --clear 0C1D25 --compare .\out\abc.png -o .\out\back.png
```

The [JSON scene](examples/sanltd.json) shows uppercase and lowercase Russian letters in all four text fonts. The [sample frame](reports/sanltd.png) comes from the [Pawn export](examples/sanltd.pwn). Expect warnings. SanLtd uses Е/е for Ё/ё, and uppercase Ъ, Ы, and Ь are blank in the tested Font 0. Start with Font 1 for Russian labels.

This comparison checks whether the export preserves the rendered text and layout. There is no separate set of client reference frames for SanLtd. The regression suite uses the original English game fonts.

| Font profile | Selection |
| --- | --- |
| `auto` | The normal default. Uses installed fonts unless it finds the original GTA US atlas and an external SanLtd pair. |
| `game` | Always uses the game files. This is the suite default. |
| `sanltd` | Requires both files to match the verified SanLtd hashes. Missing or mismatched files cause an error. |

See [Cyrillic and Pawn byte literals](AI.md#cyrillic-and-pawn-byte-literals) for dynamic strings, raw bytes, and converting a whole source file.

## Verification and limits

The [reference captures](reports/verification.json) were made under R4. Offline R5-1 rendering reproduced all 91 2D reference frames. Model comparisons below describe the historical R4 baseline. The suite checks SHA-256 hashes of uncompressed RGB pixels, Im2D vertex counts, and batch counts. PNG compression has no effect on the comparison.

| Scene type | Exact matches | Pixels compared |
| --- | ---: | ---: |
| Text (Fonts 0–3) and sprites (Font 4) | 91 of 91 | 166,527,234 |
| Scenes with models (Font 5) | 0 of 9 | 20,728,320 |

The 2D cases covered 2,966 layers at 25 resolutions. Vertex and batch counts matched in all 100 scenes. The pixel results apply to the tested inputs, builds, assets, and graphics driver. Transparent exports use separate alpha blending and fall outside this opaque RGB comparison.

[Full results in JSON](reports/verification.json) · [Results in CSV](reports/verification.csv) · [Garage pixel differences](reports/garage.diff.png)

```powershell
.\TextDrawLab.exe --suite --only-2d -o .\checks\2d
.\TextDrawLab.exe --suite -o .\checks\all
.\runtime\python.exe -B -X utf8 -m unittest discover -s tests -p "test_*.py" -v
```

A suite run exits with `0` only if every selected case matches. **Exit code `2` is expected for the full suite** because the nine model scenes differ. Check `verification.json` in the output folder for any additional mismatches or errors. The `differences` subfolder holds the local PNG and scene JSON for each mismatch.

### Model previews

Font 5 renders each model to a separate 256×256 surface. Direct3D 9 handles perspective, depth testing, and clipping. For characters, the renderer samples the `IDLE_stance` animation from `ped.ifp` at the R4 preview time step. Model 0 uses the default clothing from `player.img`. Vehicles use the R4 palette, material colors, highlights, and the first factory color combination for automatic paint selection. World lighting, reflections, optional parts, and random vehicle states are approximate.

In the [1280×720 garage frame](reports/garage.png), 19,238 of 921,600 pixels differed from R4 after tuning, down from 34,106. All differences fell within the three model areas. The mean absolute RGB error per channel across the union of the foreground masks fell from 5.432 to 0.988 on a 0–255 scale.

The garage frame was used for tuning. On a separate Infernus frame with a different angle and zoom, the error fell from 8.885 to 2.805. The [before-and-after report](reports/font5.json) includes mask sizes, metrics, hashes, and checks for additional models. Only reference hashes are available for the other eight model scenes in the main suite.

```powershell
.\TextDrawLab.exe .\examples\garage.pwn --font-profile game --size 1280x720 --clear 0A1F28 --preview-dir .\checks\tiles -o .\checks\garage.png
```

`--preview-dir` also saves each visible model before the TextDraw scales, flips, or tints it. Inspect the [vehicle](reports/tiles/garage.td0022.model411.png), [character](reports/tiles/garage.td0037.model7.png), and [object](reports/tiles/garage.td0052.model1274.png) or read the [model report field guide](AI.md#font-5-model-previews).

## Local editor

```powershell
.\TextDrawLab.exe --gui
```

The [browser editor](reports/editor.png) uses the same local renderer. Only `--gui` starts an HTTP server on `127.0.0.1`. Use `--port` to pick a port or `--no-browser` to start it without opening a browser. Press Ctrl+C in the terminal to stop it.

## How rendering works

TextDrawLab reads the installed game and client files without modifying them. Unicorn emulates the x86 routines that lay out text and generate geometry. Windows never starts GTA or loads `samp.dll` as a module. Rendering skips the EXE and DLL entry points, network code, plugins, player saves, and configuration.

The renderer reads character widths from `data/fonts.dat` and loads font atlases, sprites, and icons from local TXD files, including `models/txd` and `SAMP/samaps.txd`. Run `.\TextDrawLab.exe --sprites` to list sprite names. Model previews use IDE IDs, IMG entries, DFF meshes, COL bounds, TXD textures, `carcols.dat`, and `anim/ped.ifp`. No manual extraction is required. The release contains no game files.

The `~k~` key bindings come from [engine/controls.json](engine/controls.json). Different bindings or modified fonts can change the result.

## Source and credits

- [lab.py](lab.py) handles commands and reports. [engine/pawn.py](engine/pawn.py) imports static Pawn and generates include files. [engine/scene.py](engine/scene.py) defines the 63-byte parameter structure.
- [engine/core.py](engine/core.py) implements x86 emulation and Im2D capture. [engine/raster.py](engine/raster.py) and `native/raster.cpp` in the source tree handle textures and Direct3D 9. The [engine](engine/) modules `archive`, `dff`, `pose`, `player`, and `preview` build model previews.
- [engine/golden.json](engine/golden.json) holds the reference values. [tests/cases.py](tests/cases.py) defines test scenes and [engine/bench.py](engine/bench.py) runs comparisons. See [Building from source](BUILDING.md) for native builds and runtime setup.
- The v1.0.0 runtime includes CPython 3.14.2, Pillow 12.1.1, Unicorn 2.1.4, and NumPy 2.4.1. The ZIP includes Python's license in `runtime/LICENSE.txt` and package licenses under `runtime/site-packages`. See [Third-party components](THIRD_PARTY.md) for source links and license locations.
- The SanLtd character mapping comes from [ziggi/rustext](https://github.com/ziggi/rustext/tree/1a9b037bc704e6443d69ffdf883ca9bc5de44144). The upstream project credits Fro1sha for the SanLtd symbol codes. See the [MIT license and attribution](RUSTEXT-LICENSE.txt).

## Dependencies

See [third-party components](THIRD_PARTY.md) for runtime sources and license notices. Shipped example reports use paths relative to the project root and the placeholders `$TDLAB_GAME` and `$TDLAB_SANLTD`. Your own reports record the actual input and output paths. Check them before sharing.
