# Third-party components

TextDrawLab uses the following upstream projects. The linked source versions correspond to the runtime versions used in this build. The portable ZIP preserves upstream license texts.

| Component | Source | Notices in the ZIP |
| --- | --- | --- |
| CPython 3.14.2 | [CPython](https://github.com/python/cpython/tree/v3.14.2) | `runtime/LICENSE.txt` |
| Pillow 12.1.1 | [Pillow](https://github.com/python-pillow/Pillow/tree/12.1.1) | `runtime/site-packages/pillow-12.1.1.dist-info/licenses/` |
| NumPy 2.4.1 | [NumPy](https://github.com/numpy/numpy/tree/v2.4.1) | `runtime/site-packages/numpy-2.4.1.dist-info/licenses/` |
| Unicorn 2.1.4 and its QEMU components | [Unicorn](https://github.com/unicorn-engine/unicorn/tree/2.1.4) | `runtime/site-packages/unicorn-2.1.4.dist-info/licenses/` |
| SanLtd character mapping | [ziggi/rustext](https://github.com/ziggi/rustext) | [RUSTEXT-LICENSE.txt](RUSTEXT-LICENSE.txt) |

Additional runtime libraries come from the official Windows Python distribution and the Windows wheels listed above. The source checkout includes the upstream Unicorn and QEMU notices used by the runtime builder. For the original release archives and build instructions, see the corresponding upstream projects.

Game executables, client libraries, archives, fonts and other game data are external inputs. Sample screenshots and comparison reports illustrate the output of the renderer. TextDrawLab is an independent tool.
