# NORTHBOUND Stage 11 Dependency Audit

Date: 2026-12-31
Tool: `python -m pip_audit`
Environment: current `/home/codespace/.python/current` Python 3.14.2

## Project Declared Dependencies

`pyproject.toml` declares:

- Runtime: `tomli>=2` only for Python < 3.11
- Optional: `keyring>=25` for secure storage

Audit command:

```bash
python -m pip_audit --requirement <(printf 'tomli>=2\nkeyring>=25\n')
```

Result: **No known vulnerabilities found**.

## Full Installed Environment

Full environment audit command:

```bash
python -m pip_audit
```

Result: **3 known vulnerabilities in 3 installed packages**:

| Package | Version | ID | Fix |
| --- | --- | --- | --- |
| bleach | 6.4.0 | GHSA-g75f-g53v-794x | No fix version reported |
| soupsieve | 3.0.4 | CVE-2026-126190 / GHSA-mmhr-3c5m-f64f | 4.0.0 |
| tornado | 6.6 | CVE-2026-126347 / GHSA-5cjw-f85j-cv6r | 6.6.1 |

The full environment includes Jupyter and other development tooling. These
packages are not project runtime dependencies in `pyproject.toml`.

`northbound-toolkit==1.0.0rc1` was skipped because it was not found on PyPI
and could not be audited. The current branch source is audited directly.

## Dependency Consistency

```bash
python -m pip check
```

Result: **No broken requirements found**.

## Limitations

- `pip-audit` database freshness is external and was queried at audit time.
- The full environment finding for `bleach` has no reported fix version.
- `soupsieve`/`tornado` fixes are not applied because they are unrelated
  development-environment packages and the task did not request an unrelated
  environment upgrade.
- Project source is not a PyPI package audit target; source review remains
  required.
- No paid API or external service was used for this audit.
