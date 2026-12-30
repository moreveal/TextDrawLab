# Release notes

## 1.1.0

- Preview with the SA-MP 0.3.7 R5-1 client routines. Requires an exact match for the supported client and GTA SA 1.0 US executables.
- Export mixed global and player TextDraws from the CLI or editor. Each pool keeps its own handles and lifecycle helpers.
- Report TextDraw string and format tag constraints using the encoded bytes.

The R5-1 port matched all 91 saved 2D reference cases. See [R5.md](R5.md) for what the comparison measures.

## 1.0.0

First portable Windows x64 release of the offline open.mp and SA-MP TextDraw renderer.

- Export typed open.mp Pawn code by default. Choose legacy SA-MP explicitly.
- Replay [player-specific updates](OPENMP.md) and inspect getters, selection and visibility in the report.
- Render Pawn fragments and JSON scenes to PNG and machine-readable reports. Use JSON Lines for batches.
- Inspect glyphs, sizes, order, selectable regions, textures and model previews. Open the optional local editor with `--gui`.
- Read fonts and sprites from a user-supplied game directory. Support the separate SanLtd font profile and Pawn string conversion.
- Run the pinned CLI from a path containing spaces or Unicode characters. Check the version with `--version`.

### Scope

The reference profile is GTA San Andreas 1.0 US with SA-MP 0.3.7 R4. Model preview lighting, glass, wheel materials and reflections are approximate. See [verification](README.md) for the comparison data. The Pawn reader processes TextDraw calls and does not execute a gamemode. The editor and some diagnostics are in Russian.

The portable ZIP contains the runtime, reference renders and test fixtures. The game, SA-MP client files and SanLtd fonts must come from the user's own installation.
