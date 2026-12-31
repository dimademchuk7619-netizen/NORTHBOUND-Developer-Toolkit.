import argparse
import json
import sys
from pathlib import Path

from . import __version__, clipboard
from .analyze import analyze_file, recommend
from .assets import find_duplicates, inventory
from .backup import backup, verify
from .compare import compare_files
from .dashboard import write
from .config import load_config
from .export import export_report
from .health import health
from .jsonlog import emit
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
