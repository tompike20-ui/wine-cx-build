# wine-cx-build

GitHub Actions build of the Wine tree that CodeWeavers publishes with CrossOver
26.3.0 (Wine 11.0 base), for macOS on x86_64 (runs under Rosetta on Apple Silicon).

- **Source:** `crossover-sources-26.3.0.tar.gz` from
  https://www.codeweavers.com/crossover/source, checked against a pinned SHA-256.
  One build define (`SONAME_LIBVULKAN`) is added to `config.h` because a CrossOver change
  assumes Vulkan is present.
- **Patches:** nine Wine patches from [Recall](https://github.com/AsherJN/recall)
  (Apache-2.0), fetched at a pinned commit and checked against `patches/recall-wine.sha256`:
  fewer in-game freezes, an msync file-handle crash fix, raw mouse input, macOS Game Mode
  support and Battle.net fixes. Recall's graphics layer (DXMT) is not included.
- **Not included:** the CrossOver app, its closed-source parts (such as
  `cxcompatdb.so`), and Apple's D3DMetal. None of those are built or shipped here.
- **Lean build:** no GStreamer, FFmpeg or Vulkan/MoltenVK.
- **Compiler:** Windows side built with MinGW-w64 GCC (as CrossOver is). An llvm-mingw
  build had 32-bit DLLs flagged by Sophos as `Mal/EncPk-NS`, a packed-file heuristic.
- **Run it:** set `DYLD_FALLBACK_LIBRARY_PATH=<install>/lib:/usr/lib` so Wine
  finds the bundled Homebrew libraries.

Run the workflow by hand (Actions > Build CrossOver Wine > Run workflow).
The result is a workflow artifact, `wine-cx-26.3.0-x86_64`.

## Licence

Wine is LGPL-2.1-or-later; the built artifact carries that licence. Recall's patches are
Apache-2.0 (Recall's licence and notices: https://github.com/AsherJN/recall). The build
scripts in this repo are MIT.
