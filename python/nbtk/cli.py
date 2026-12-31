import argparse
import json
from pathlib import Path
from .health import health
from .compare import compare_files

def main():
    parser = argparse.ArgumentParser(prog="nbtk")
    commands = parser.add_subparsers(dest="command", required=True)
    h = commands.add_parser("health")
    h.add_argument("root", type=Path)
    c = commands.add_parser("compare")
    c.add_argument("before", type=Path)
    c.add_argument("after", type=Path)
    args = parser.parse_args()
    try:
        result = health(args.root) if args.command == "health" else compare_files(args.before, args.after)
        print(json.dumps(result, indent=2, ensure_ascii=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"nbtk: {exc}\n")
