# Changelog

## 1.0.0rc1 (unreleased)

### Added
- CLI: audit, duplicates, textures, analyze, backup, verify, restore, dashboard, --copy.
- Texture budget estimate; material, lighting and geometry analysis with recommendations.
- Launchers, clipboard support, Python 3.11 CI, install smoke tests.

### Fixed
- Backup could succeed for names that restore then rejected.
- Backup could silently skip folders it was not allowed to read.
- Interrupted backup or restore could leave a partial destination.
- Empty folders were lost.
- Compare ignored lists and added or removed keys.
- Malformed `.uproject` module entries caused a traceback.

### Changed
- Packaging moved from `python/pyproject.toml` to the repository root: use `pip install .`.
- Manifest stays at version 1 with optional new keys.
