# Changelog

## 1.0.0rc2 (unreleased)

### Added
- Professional branding assets and English/Ukrainian README.
- TOML configuration, structured JSON Lines logging, JSON/CSV report export.
- Asset inventory command.
- Responsive autonomous dashboard with themes, filters, category labels, statistics chart, and mobile layout.
- Open-source Code of Conduct and Roadmap.

### Fixed
- Hardened manifest SHA-256, size, path, directory and duplicate validation.
- Config errors are reported without traceback.
- Setuptools license metadata uses SPDX string and license-files.

### Changed
- Target version is 1.0.0rc2.
- Python 3.10 TOML support uses conditional tomli dependency.
- CLI configuration can control texture budget, texture size, shadow and material limits.

## 1.0.0rc1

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
