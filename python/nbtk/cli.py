import argparse
import json
import sys
from pathlib import Path

from . import __version__, clipboard
from .analyze import analyze_file, recommend
from .advanced import (PROFILES, analyze_assets, analyze_geometry, analyze_lighting,
                       analyze_materials, extended_compare)
from .assets import find_duplicates, inventory
from .backup import backup, verify
from .benchmark import benchmark
from .cache import JsonCache
from .compare import compare_files
from .dashboard import write
from .config import load_config
from .export import export_report
from .health import health
from .gui_arch import gui_architecture
from .jsonlog import emit
from .plugins import discover_plugins, load_plugins, run_plugins
from .performance import measure_scan
from .restore import restore
from .textures import analyze_textures


def _audit(args):
    from northbound_toolkit.audit import audit
    return audit(args.root)


def _duplicates(args):
    errors = []
    return {"duplicates": find_duplicates(args.root, errors), "errors": errors}


def _inventory(args):
    errors = []
    return dict(inventory(args.root, errors), errors=errors)


def _health(args):
    result = health(args.root)
    result["recommendations"] = recommend(result["findings"])
    return result


def _dashboard(args):
    report = json.loads(args.report.read_text(encoding="utf-8-sig"))
    return {"written": str(write(report, args.output))}


def _advanced(args):
    cache = JsonCache(args.cache) if args.cache else None
    return analyze_assets(args.root, args.profile, args.workers, cache, args.max_files,
                          args.memory_limit_mb)


def _geometry(args):
    report = json.loads(args.report.read_text(encoding="utf-8-sig"))
    return analyze_geometry(report, args.polygon_budget)


def _materials(args):
    report = json.loads(args.report.read_text(encoding="utf-8-sig"))
    return analyze_materials(report)


def _lighting(args):
    report = json.loads(args.report.read_text(encoding="utf-8-sig"))
    return analyze_lighting(report, args.max_shadow_lights)


def _extended_compare(args):
    before = json.loads(args.before.read_text(encoding="utf-8-sig"))
    after = json.loads(args.after.read_text(encoding="utf-8-sig"))
    return extended_compare(before, after)


def _plugins(args):
    if args.run:
        if args.report is None:
            raise ValueError("--report is required with --run")
        report = json.loads(args.report.read_text(encoding="utf-8-sig"))
        if not args.confirm:
            raise ValueError("--confirm is required to run third-party plugins")
        return run_plugins(args.directory, report, confirm=True)
    return {"plugins": discover_plugins(args.directory)}


def _performance(args):
    return measure_scan(args.root, args.workers, args.repeats)


def build_parser():
    parser = argparse.ArgumentParser(prog="nbtk", description="NORTHBOUND Developer Toolkit")
    parser.add_argument("--version", action="version", version=f"nbtk {__version__}")
    parser.add_argument("--copy", action="store_true", help="also copy the result or error to the clipboard")
    parser.add_argument("--config", type=Path, help="TOML configuration")
    parser.add_argument("--log-file", type=Path, help="JSON Lines log file")
    commands = parser.add_subparsers(dest="command", required=True)

    def add(name, help_text, func, *paths):
        sub = commands.add_parser(name, help=help_text)
        for item in paths:
            sub.add_argument(item, type=Path)
        sub.set_defaults(func=func)
        return sub

    add("health", "project health score", _health, "root")
    add("audit", "asset inventory", _audit, "root")
    add("duplicates", "find identical files", _duplicates, "root")
    add("inventory", "asset inventory", _inventory, "root")
    add("compare", "BEFORE/AFTER comparison", lambda a: compare_files(a.before, a.after), "before", "after")
    add("diff", "extended BEFORE/AFTER report", _extended_compare, "before", "after")
    a = add("advanced", "advanced asset analyzer", _advanced, "root")
    a.add_argument("--profile", choices=tuple(PROFILES), default="MEDIUM")
    a.add_argument("--workers", type=int, default=0)
    a.add_argument("--cache", type=Path)
    a.add_argument("--max-files", type=int, default=0)
    a.add_argument("--memory-limit-mb", type=int, default=0)
    g = add("geometry", "geometry/polygon budget", _geometry, "report")
    g.add_argument("--polygon-budget", type=int, default=1000000)
    add("materials", "material report", _materials, "report")
    l = add("lighting", "lighting report", _lighting, "report")
    l.add_argument("--max-shadow-lights", type=int, default=4)
    b = commands.add_parser("benchmark", help="real local benchmark")
    b.add_argument("root", type=Path)
    b.add_argument("--repeats", type=int, default=3)
    b.add_argument("--workers", type=int, default=0)
    b.set_defaults(func=lambda a: benchmark(a.root, a.repeats, a.workers))
    add("gui-architecture", "future desktop GUI contract", lambda a: gui_architecture())
    p = commands.add_parser("plugins", help="load explicit-directory plugins")
    p.add_argument("directory", type=Path)
    p.add_argument("--run", action="store_true")
    p.add_argument("--report", type=Path)
    p.add_argument("--confirm", action="store_true",
                   help="confirm execution of trusted third-party plugin code")
    p.set_defaults(func=_plugins)
    perf = commands.add_parser("performance", help="real sequential vs parallel scan")
    perf.add_argument("root", type=Path)
    perf.add_argument("--workers", type=int, default=4)
    perf.add_argument("--repeats", type=int, default=3)
    perf.set_defaults(func=_performance)
    add("analyze", "analyze a level or scene report",
        lambda a: analyze_file(a.report, a._config["max_shadow_lights"],
                               a._config["max_material_slots"]), "report")
    t = add("textures", "texture budget estimate",
            lambda a: analyze_textures(a.root, a.budget_mb or a._config["budget_mb"],
                                       a.max_size or a._config["max_texture_size"]), "root")
    t.add_argument("--budget-mb", type=int, default=0)
    t.add_argument("--max-size", type=int, default=0)
    add("backup", "back up into a new folder", lambda a: backup(a.source, a.destination), "source", "destination")
    add("verify", "check a backup", lambda a: verify(a.backup_dir), "backup_dir")
    add("restore", "restore into a new folder", lambda a: restore(a.backup_dir, a.destination),
        "backup_dir", "destination")
    d = add("dashboard", "render a report as HTML", _dashboard, "report")
    d.add_argument("-o", "--output", type=Path, required=True)
    e = add("export", "export a JSON report", lambda a: {"written": str(export_report(
        json.loads(a.report.read_text(encoding="utf-8-sig")), a.output, a.format))}, "report")
    e.add_argument("-o", "--output", type=Path, required=True)
    e.add_argument("--format", choices=("json", "csv"), default="json")
    return parser


def _emit(text, stream, wanted):
    print(text, file=stream)
    if wanted and not clipboard.copy(text):
        print("nbtk: clipboard is unavailable; nothing was copied", file=sys.stderr)


def main(argv=None):
    args = build_parser().parse_args(argv)
    log_file = args.log_file
    try:
        config = load_config(args.config)
        args._config = config
        log_file = args.log_file or config["log_file"]
        emit(log_file, "command_start", command=args.command)
        result = args.func(args)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError) as exc:
        _emit(f"nbtk: {type(exc).__name__}: {exc}", sys.stderr, args.copy)
        emit(log_file, "command_error", command=args.command, error=type(exc).__name__,
             message=str(exc))
        return 1
    except KeyboardInterrupt:
        print("nbtk: interrupted", file=sys.stderr)
        return 130
    _emit(json.dumps(result, indent=2, ensure_ascii=True), sys.stdout, args.copy)
    emit(log_file, "command_end", command=args.command)
    return 2 if args.command == "verify" and not result["ok"] else 0
