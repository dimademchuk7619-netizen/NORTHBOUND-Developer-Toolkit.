# Dependency License Audit

This audit covers current project dependencies and build tools. It is not legal advice.

## Runtime

- `tomli>=2` on Python 3.10: MIT License.
- Python 3.11+ standard library `tomllib`: Python Software Foundation License.
- Tkinter desktop GUI: Python standard library/Tk licensing; no third-party runtime dependency.

## Build

- `setuptools>=77`: MIT License.
- `build`: MIT License.
- `packaging`: Apache-2.0 or BSD-2-Clause (packaging metadata uses dual license).
- `pyproject_hooks`: MIT License.

## Optional Windows EXE build

- PyInstaller: GPL-2.0-or-later with PyInstaller exception.
- PyInstaller output may include Python runtime and Tk/Tcl libraries; inspect
  generated bundle and third-party notices before distribution.

## Project

- NORTHBOUND source: MIT License (`LICENSE`).

Re-run a license scanner in a clean environment before final distribution.
