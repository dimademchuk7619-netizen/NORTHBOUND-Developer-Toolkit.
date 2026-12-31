# Frequently Asked Questions

## Is NORTHBOUND a stable 1.0.0 release?

No. RC8 is a release candidate. Stable 1.0.0 must not be published until real
Unreal Engine and Blender runtime verification has been completed.

## Does NORTHBOUND parse `.uasset` or `.umap`?

No. Binary Unreal assets/maps are not parsed. Project structure and
placeholder asset-like files can be inventoried, while detailed editor
analysis requires reports produced by trusted editor scripts.

## Does the demo use a real Unreal project?

No. `demo_project` contains placeholder text files with asset-like suffixes.
It is safe to scan and must not be opened as a real game project.

## Are health scores performance measurements?

No. Health scores, texture estimates and recommendations are heuristics.
They are not GPU timings, draw-call measurements or guaranteed performance
results.

## Does the toolkit delete files?

Normal audit commands are read-only. Backup and restore create or copy files.
Duplicate detection reports byte-identical files; it does not delete them.
Plugins run only when explicitly confirmed.

## Is external AI required?

No. Core audit, inventory, dashboard, backup and restore workflows run
locally. External AI provider adapters are optional and require credentials
plus explicit UI confirmation.

## Are real provider/API tests performed?

No by default. Mock API tests verify adapter behavior. Real paid API tests
require explicit permission and credentials and have not been run.

## Is PyPI publishing supported?

No. NORTHBOUND is not published to PyPI without separate explicit permission.
Install from the repository checkout or trusted release artifact.

## Where do I report bugs or security issues?

Use the issue templates for reproducible bugs/features. For vulnerabilities,
use the private security report path when available. See
[feedback](feedback.md) and [SECURITY.md](../SECURITY.md).
