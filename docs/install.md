# Installation

NORTHBOUND supports Python 3.10, 3.11 and 3.12 on Linux and Windows.
The package has no paid runtime dependency.

## Recommended: virtual environment

Linux/macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install .
nbtk --version
```

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install .
nbtk --version
```

If PowerShell blocks activation, use `Set-ExecutionPolicy -Scope Process
Bypass` only for the current shell, or run the venv Python directly:

```powershell
.\.venv\Scripts\python.exe -m pip install .
.\.venv\Scripts\nbtk.exe --version
```

## Editable source install

For contributors:

```sh
python -m pip install -e .
python -m unittest discover -s tests -v
cd python && python -m unittest discover -s tests -v
```

## Source wrappers without installation

Linux:

```sh
./scripts/nbtk.sh --version
./scripts/nbtk.sh health demo_project
```

Windows PowerShell:

```powershell
.\scripts\nbtk.ps1 --version
.\scripts\nbtk.ps1 health demo_project
```

The wrappers use the repository Python modules and do not install a package.

## Portable Windows EXE

Portable Windows artifacts are built by the `Build Windows EXE` workflow.
Download the artifact from a trusted workflow run, verify its SHA-256 digest,
and extract the ZIP. Run `nbtk.exe --version` or `NORTHBOUND.exe --smoke`.

EXE artifacts are not a stable release by themselves. A real Windows runtime
smoke is required for each release.

## Troubleshooting

- `nbtk` not found: activate the virtual environment or use
  `python -m pip show northbound-toolkit`.
- `No module named nbtk`: install from the repository root with
  `python -m pip install .`; `pip install ./python` is no longer supported.
- PowerShell execution policy: use the venv Python directly, or apply a
  process-only execution policy.
- Permission errors: use a virtual environment instead of system Python.
- Unexpected old version: run `python -m pip show northbound-toolkit`,
  `where nbtk` (Windows) or `which nbtk` (Linux), and remove stale scripts.
- GUI cannot start: verify Tk/Tcl is installed and a graphical display is
  available. Headless systems need Xvfb or another display server.

## PyPI

NORTHBOUND is not published to PyPI without separate explicit permission.
Use the repository checkout or a trusted release artifact.
