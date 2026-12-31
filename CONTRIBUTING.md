# Contributing to NORTHBOUND

Thank you for contributing. Keep changes focused, testable, and compatible with Python 3.10–3.12.

## Workflow

1. Branch from current `main`.
2. Add a focused test for behavior changes.
3. Run both unittest discovery commands from README.
4. Run `python -m build` for packaging changes.
5. Open a pull request using the template.

## Standards

- Audit and inventory tools remain read-only toward user projects.
- Backup/restore changes must preserve atomic publication and integrity checks.
- Never add paid runtime dependencies.
- Avoid external CDN or internet dependencies in the dashboard.
- HTML output must escape hostile report values.
- State clearly when tests use stand-in objects instead of real Unreal Engine or Blender.
- Do not commit generated build artifacts or credentials.

## Security

Do not include exploit details in public issues. Follow [SECURITY.md](SECURITY.md).
