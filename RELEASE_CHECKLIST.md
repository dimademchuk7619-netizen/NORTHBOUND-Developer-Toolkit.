# Release Checklist

## Before release

- [ ] main updated and clean.
- [ ] Version matches pyproject and `nbtk.__version__`.
- [ ] 450 meaningful tests pass.
- [ ] Python 3.10–3.12 CI 6/6.
- [ ] Windows CI uses RUNNER_TEMP.
- [ ] Security and architecture audit reviewed.
- [ ] SPDX MIT metadata build warning absent.
- [ ] Wheel and sdist built.
- [ ] Clean Wheel and sdist installs passed.
- [ ] SHA256SUMS generated and verified.
- [ ] Real Unreal/Blender testing status stated.
- [ ] Release Notes are English and explicitly pre-release.
- [ ] RC1/RC2/RC3 tags remain intact.
- [ ] No PyPI publication without explicit approval.

## Release

- [ ] Tag annotated on merge commit.
- [ ] Tag pushed.
- [ ] GitHub Pre-release created.
- [ ] Wheel, sdist and SHA256SUMS uploaded.
- [ ] Windows EXE artifact status stated.
- [ ] RC6 GitHub Pre-release created.
- [ ] Release URL recorded.
