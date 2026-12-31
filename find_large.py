#!/usr/bin/env python3
"""List the largest files under a directory, newest-first ties broken by size."""
import argparse
import os
import sys
from pathlib import Path

DEFAULT_SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path, nargs="?", default=Path("."))
    ap.add_argument("--min-mb", type=float, default=10.0, help="ignore files smaller than this")
    ap.add_argument("--top", type=int, default=20)
    ap.add_argument("--skip", action="append", default=[],
                    help="directory name, or a relative path like vendor/cache, to skip")
    args = ap.parse_args()

    root = args.directory.expanduser()
    if not root.is_dir():
        print(f"not a directory: {root}", file=sys.stderr)
        return 2

    skip = DEFAULT_SKIP | {s for s in args.skip if "/" not in s and "\\" not in s}
    skip_paths = {s.replace("\\", "/").strip("/") for s in args.skip if "/" in s or "\\" in s}
    floor = args.min_mb * 1024 * 1024
    hits = []

    for dirpath, dirnames, filenames in os.walk(root):
        rel_dir = Path(dirpath).relative_to(root).as_posix()
        if rel_dir != "." and any(
            rel_dir == sp or rel_dir.startswith(sp + "/") for sp in skip_paths
        ):
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in skip]
        for name in filenames:
            path = Path(dirpath) / name
            try:
                st = path.stat()
            except OSError:
                continue
            if st.st_size >= floor:
                hits.append((st.st_size, st.st_mtime, path))

    if not hits:
        print(f"no files larger than {args.min_mb:g} MB")
        return 0

    hits.sort(key=lambda x: (-x[0], -x[1]))
    for size, mtime, path in hits[: args.top]:
        rel = path.relative_to(root) if path.is_relative_to(root) else path
        print(f"{size / 1048576:8.1f} MB  {rel}")

    total = sum(h[0] for h in hits)
    print(f"\n{len(hits)} file(s), {total / 1073741824:.2f} GB total")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
