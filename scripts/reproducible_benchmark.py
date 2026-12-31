"""Create a fixed benchmark fixture and run real local elapsed-time samples."""
import argparse
import json
import tempfile
from pathlib import Path

from nbtk.benchmark import benchmark


def fixture(root, files=64, bytes_per_file=4096):
    for index in range(files):
        path = root / f"fixture-{index:03d}.bin"
        path.write_bytes((bytes([index % 256]) * bytes_per_file))


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--files", type=int, default=64)
    parser.add_argument("--bytes-per-file", type=int, default=4096)
    parser.add_argument("--repeats", type=int, default=5)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args(argv)
    with tempfile.TemporaryDirectory(prefix="northbound-benchmark-") as temp:
        root = Path(temp)
        fixture(root, args.files, args.bytes_per_file)
        result = benchmark(root, repeats=args.repeats, workers=args.workers)
    result["fixture"] = {"files": args.files, "bytes_per_file": args.bytes_per_file,
                         "total_bytes": args.files * args.bytes_per_file}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
