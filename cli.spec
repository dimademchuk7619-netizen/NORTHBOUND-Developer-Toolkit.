# PyInstaller spec for Windows CLI EXE build.
from PyInstaller.utils.hooks import collect_submodules
hiddenimports = collect_submodules("nbtk")
a = Analysis(["northbound_cli.py"], pathex=["."], binaries=[], datas=[],
             hiddenimports=hiddenimports, hookspath=[], runtime_hooks=[],
             excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="nbtk",
          debug=False, bootloader_ignore_signals=False, strip=False, upx=False,
          console=True)
