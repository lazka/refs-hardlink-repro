# ReFS hard-link name reproduction

Tests the filesystem behavior in [MSYS2 MINGW-packages #34098](https://github.com/msys2/MINGW-packages/pull/34098) without installing Clang. The bug is reproduced if opening a hard link such as `clang.exe` returns a different name such as `c++.exe` when Windows normalizes the path.

The [GitHub Actions workflow](.github/workflows/repro.yml) creates a separate ReFS volume on every standard Windows runner label, logs its ReFS version, and runs 108 lookups across every creation and query order. It uses native Dev Drive support where available and a regular ReFS virtual disk otherwise. Some runner labels can select the same image.

A mismatch fails the corresponding job and is printed in its log. A drive setup error fails before the probe and is not a reproduction.

In the [first CI run](https://github.com/lazka/refs-hardlink-repro/actions/runs/46944664091), Windows Server 2022 (ReFS 3.7) reported 72 mismatches out of 108: both C aliases resolved to `c++.exe` regardless of creation or lookup order. The other five jobs (ReFS 3.14) each reported 0 mismatches.

To run locally, change to a writable directory on the target volume and run `python path\to\refs_hardlink.py` with native Windows Python.
