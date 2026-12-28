#!/usr/bin/env python3
"""Move duplicate files into a sub-directory, keeping one copy of each digest."""
import argparse
import hashlib
import shutil
import sys
from collections import defaultdict
from pathlib import Path

CHUNK = 1 << 20


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        while True:
            block = fh.read(CHUNK)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    ap.add_argument("--apply", action="store_true", help="move instead of listing")
    ap.add_argument("--keep", choices=["first", "newest"], default="first")
    args = ap.parse_args()

    root = args.directory.expanduser()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    groups = defaultdict(list)
    for path in sorted(p for p in root.rglob("*") if p.is_file()):
        if path.is_symlink() or path.stat().st_size == 0:
            continue
        groups[digest(path)].append(path)

    dupes = {k: v for k, v in groups.items() if len(v) > 1}
    if not dupes:
        print("no duplicates found")
        return 0

    out_dir = root / "duplicates"
    total = 0
    for paths in dupes.values():
        if args.keep == "newest":
            paths.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        keep, rest = paths[0], paths[1:]
        print(f"keep  {keep}")
        for dup in rest:
            print(f"  dup {dup}")
            total += 1
            if args.apply:
                out_dir.mkdir(exist_ok=True)
                target = out_dir / dup.name
                if target.exists():
                    target = out_dir / f"{dup.stem}-{dup.stat().st_size}{dup.suffix}"
                shutil.move(str(dup), str(target))

    verb = "moved" if args.apply else "found"
    print(f"\n{verb} {total} duplicate file(s) in {len(dupes)} group(s)")
    if not args.apply:
        print("re-run with --apply to move them into duplicates/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
