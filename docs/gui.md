# Desktop GUI

The desktop GUI provides a simple project-folder workflow:

```sh
nbtk-gui
```

Select a trusted project folder, choose a profile, then run Advanced Analysis,
Dashboard or Benchmark. Dashboard writes `~/northbound-dashboard.html`.

The GUI is Tk-based and requires a graphical display. On Linux headless
systems, use Xvfb or another display server. On Windows, verify Tk/Tcl
support in the selected Python installation.

## GUI versus IDE

- `nbtk-gui`: simple project analysis and dashboard workflow.
- `nbtk ide`: full developer workspace with editor, Git, terminal, AI Studio,
  project memory and indexing.

## Safety

- Scan trusted folders only.
- Review JSON output and dashboard recommendations.
- Close the editor before backup.
- Restore only trusted backups.
- GUI actions are local; external AI is not enabled by the basic GUI.

## Verification status

Current CI tests Python 3.10/3.11/3.12 on Linux and Windows. Graphical
smoke requires a display. Historical Xvfb smoke is documented in
`docs/STAGE10_3_VALIDATION.md`; current GUI smoke remains a separate task.
