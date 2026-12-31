"""Report byte-identical files without modifying them."""
import argparse
import json

try:
    from nbtk.assets import find_duplicates
except ImportError:  # source checkout without installation
    import sys
    from pathlib import Path
    sys.path.append(str(Path(__file__).resolve().parents[1] / "python"))
    from nbtk.assets import find_duplicates


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory")
    args = parser.parse_args()
    print(json.dumps(find_duplicates(args.directory), indent=2))


if __name__ == "__main__":
    main()
