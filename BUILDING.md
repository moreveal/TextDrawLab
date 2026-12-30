# Build TextDrawLab on Windows x64

The [portable ZIP](https://github.com/moreveal/TextDrawLab/releases/download/v1.1.0/TextDrawLab-win64.zip) already includes the launcher, rasterizer and Python runtime. GitHub's automatic source archives contain the code and build scripts. They exclude the portable runtime, native binaries and all game files.

## Prerequisites

- CPython 3.14.2 x64 from the Windows installer with the standard library, DLLs and pip. Use the same interpreter for every command.
- Visual Studio Build Tools with the MSVC x64 tools, Windows SDK and Visual Studio Installer (including vswhere).
- A local GTA SA 1.0 US installation with SA-MP 0.3.7 R5-1 files for image tests. A separate SanLtd folder enables the Russian font tests. Neither is needed to compile the native code.

## Build from a clean checkout

Start PowerShell at the repository root. The following commands build both native components and assemble the private Python runtime. Only the pip step needs the package index.

```powershell
python -m venv .venv
$py = (Resolve-Path .venv/Scripts/python.exe).Path
& $py -m pip install --only-binary=:all: -r requirements.txt
.\native\build-cli.cmd
.\native\build-raster.cmd
& $py -B build/runtime.py
.\TextDrawLab.exe --version
```

The version should match `VERSION`. The native launcher forwards arguments, standard streams and exit codes to the bundled interpreter. Its `._pth` file isolates packages from other Python installations.

## Verify the build

```powershell
$env:TDLAB_GAME = Read-Host 'Path to your local GTA San Andreas folder'
# Optional for the Russian font checks
$env:TDLAB_SANLTD = Read-Host 'Folder with models/fonts.txd and data/fonts.dat'
& $py -B -X utf8 -m unittest discover -s tests -v
.\TextDrawLab.exe --font-profile game --fonts
.\TextDrawLab.exe examples/mirror.pwn --font-profile game --clear 0A1F28 --compare reports/mirror.png -o dist/check.png --strict
```

Tests that need unavailable local files are skipped. Inspect the skipped count. The renderer reads the game installation as data. Keep test output outside that folder.

For SDK coverage, point `$env:TDLAB_OMP_INCLUDE` at a directory containing omp_textdraw.inc before running the tests. The optional [native fixture](tests/api.pwn) is also a complete Pawn source file. Compile it with current open.mp headers. It uses no compatibility or warning-suppression defines. Do not load it as a gamemode.

## Make a release

Use a fresh checkout for packaging. Keep local renders, logs and local configuration out of the input directories. The build reads the version from `VERSION`.

```powershell
& $py -B build/package.py
Get-FileHash dist/TextDrawLab-win64.zip -Algorithm SHA256
```

The packager writes a portable ZIP, a SHA-256 sidecar and `dist/release.json`. Upload these exact files as assets on the matching GitHub release. Compare the published digest with the local digest before copying the JSON into the dependent skill's `scripts/release.json`. Keep published assets immutable. Use a new version for changed bytes. The ZIP includes a file inventory named `CONTENTS.sha256`. Its hash is pinned separately in the skill.

For dependency versions, license notices and source links see [Third-party components](THIRD_PARTY.md).
