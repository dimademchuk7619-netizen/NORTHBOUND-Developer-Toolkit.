# Quick Start

## Install

```sh
python -m pip install .
nbtk --version
```

## Run the demo

```sh
nbtk advanced demo_project --profile MEDIUM
nbtk inventory demo_project
nbtk duplicates demo_project
nbtk advanced demo_project --profile HIGH --cache .northbound-cache
```

The demo project is placeholder data, not a real Unreal Engine project.

## Desktop GUI

```sh
nbtk-gui
```

Select a project folder, choose a profile, then run Advanced Analysis,
Dashboard or Benchmark. Dashboard writes `~/northbound-dashboard.html`.

## Safe backup

```sh
nbtk backup /path/to/Project /path/to/backups/project-1
nbtk verify /path/to/backups/project-1
nbtk restore /path/to/backups/project-1 /path/to/restored
```

Close the editor before backup. Restore only trusted backups.
