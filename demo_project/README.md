# NORTHBOUND Demo Project

This is a safe demonstration tree for new users. It contains placeholder text
files with `.png`, `.fbx`, `.mtl`, `.json`, and `.uproject` suffixes. It is
not a real Unreal Engine project and must not be opened as a real game project.

This is placeholder data, not a real Unreal Engine project. It must not be
opened in Unreal Editor.

Run the reproducible demo from the repository root:

```sh
python demo_project/run_demo.py
```

The runner uses `python -m nbtk` from the checkout, writes normalized JSON
files under `demo_project/expected`, and avoids machine-specific absolute
paths. Use `--check` to compare the current output with committed expected
output:

```sh
python demo_project/run_demo.py --check
```

Commands covered:

```sh
nbtk health demo_project
nbtk audit demo_project
nbtk duplicates demo_project
nbtk advanced demo_project --profile MEDIUM
```

`advanced` includes category, extension and byte inventory data. `audit`
reports count and bytes. `health` reports the heuristic score/findings.
`duplicates` reports byte-identical files; it never deletes them.

For a dashboard:

```sh
nbtk health demo_project > demo_report.json
nbtk dashboard demo_report.json -o demo.html
```

The demo's placeholder `.png`, `.fbx`, `.mtl`, `.json` and `.uproject`
suffixes are text files. They are not real binary engine assets.
