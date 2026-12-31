"""Read-only Unreal project audit, usable without Unreal Editor."""
import argparse
import json
from pathlib import Path

def audit(root):
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError('Project directory does not exist')
    projects = sorted(p.name for p in root.glob('*.uproject'))
    content = root / 'Content'
    assets = [p for p in content.rglob('*') if p.is_file() and p.suffix.lower() in {'.uasset', '.umap'}] if content.is_dir() else []
    return {'projects': projects, 'asset_count': len(assets), 'asset_bytes': sum(p.stat().st_size for p in assets), 'directories': {n: (root/n).is_dir() for n in ('Content','Config','Source','Plugins')}, 'warnings': [] if projects else ['No .uproject file found']}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project')
    args = parser.parse_args()
    print(json.dumps(audit(args.project), indent=2))

if __name__ == '__main__':
    main()
