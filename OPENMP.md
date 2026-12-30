# TextDraws in open.mp and SA-MP

The default Pawn export targets `#include <open.mp>`. The renderer reads GTA SA and SA-MP assets from your local installation regardless of which server API you use.

## Export a layout

Run from the portable directory. The default export uses typed font and alignment constants, the British colour spellings and the long vehicle colour native supported by current open.mp headers. Select **SA-MP 0.3.7** in the editor or pass `--api samp` for the older API.

```powershell
.\TextDrawLab.exe examples/garage.pwn --export-pawn global -o out/garage.inc --strict
.\TextDrawLab.exe examples/hud.pwn --export-pawn player --api samp -o out/hud-legacy.inc --strict
```

Use `--export-pawn mixed` to keep global and per-player layers in separate arrays and preserve the order within each pool. Choose `global` or `player` only when you want to move every layer into that pool. Include the output after the matching SDK header. Call the generated helpers listed at the top. Do not combine two exports with the same helper names without renaming them. Model previews and sprites keep their usual client limits.

## Check the same global label for three viewers

The [viewer example](examples/viewer.pwn) shows one global label and sends different text to players 7 and 8. The global string remains `NO FARE`. The two ID-specific updates consume no additional TD handles.

```powershell
.\TextDrawLab.exe examples/viewer.pwn --pawn-mode replay --player-id 7 --hover-target Fare -o out/driver7.png --strict
.\TextDrawLab.exe examples/viewer.pwn --pawn-mode replay --player-id 8 -o out/driver8.png --strict
.\TextDrawLab.exe examples/viewer.pwn --pawn-mode replay --player-id 9 -o out/fallback.png --strict
```

| Viewer | Visible text | Selection |
| --- | --- | --- |
| 7 | `FARE 07   $1280` | Hovered Fare label |
| 8 | `FARE 08   $3888` | Off |
| 9 | `NO FARE` | Off |

The same options work in a batch with the keys `playerId`, `pawnMode` and `hoverTarget`. Each request gets fresh state.

```json
{"id":"driver","file":"examples/viewer.pwn","playerId":7,"pawnMode":"replay","hoverTarget":"Fare","out":"out/driver.png"}
```

## How calls are interpreted

- `layout` is the default for editing. A newly created object is drawn immediately. Changes to static properties appear without a show. This makes creation helpers usable in isolation. Visibility queries still describe actual show calls.
- `replay` tracks server properties separately from a viewer's displayed copy. New handles are hidden. Show calls copy current properties to the viewer. Changing size, position, style or selectability affects the next show. A string update can change the displayed text immediately.
- `TextDrawSetStringForPlayer(textid, playerid, ...)` changes one viewer's displayed label. A shared `TextDrawSetString` or another show replaces the override. `TextDrawGetString` always returns the shared value. A destroy releases the slot. New objects reuse free slots in pool order.
- Use `playerid` or a numeric actor in a static call sequence. `--player-id` defaults to 0. Other numeric actors are filtered out. Query results cover the selected viewer. Selectable handles can be highlighted with `--hover-target` after `SelectTextDraw`. Cancellation clears the selection. The renderer does not dispatch the two click callbacks.
- The report's `pawn` section contains the viewer, mode, selection colour, call counts and getter results. A query records its source line, result, destination variables and any output arguments. You can reuse scalar getters, output variables, string buffers and simple numeric expressions in later calls.

## Coverage and limits

The [native fixture](tests/api.pwn) exercises the 85 canonical operations in the [tested open.mp SDK](https://github.com/openmultiplayer/omp-stdlib/blob/716125e/omp_textdraw.inc). The [parser tests](tests/test_openmp.py) also cover 21 alternative and conditional spellings, including both `Colour` and `Color`. Some aliases are deprecated for new code. The optional header check reads `TDLAB_OMP_INCLUDE/omp_textdraw.inc` and compares its declarations against the registry.

The importer handles static native arguments, basic numeric and string formats, tagged constants, array handles, output parameters and known literal text. It never executes a Pawn VM or the game's scripts. Prepare concrete snapshots for data tables, unresolved variables, custom functions, pointer-backed formats, macros with arguments and branching gameplay. Warnings describe skipped or conditional calls. Use `--strict` to fail a batch on warnings. Static replay cannot certify runtime timing, click routing or parity of the 3D materials.
