#!/usr/bin/env python3
"""Rename files in a directory using a regular expression.

The default is a dry run: nothing is renamed until --apply is given.
"""
import argparse
import re
import sys
from pathlib import Path


def collect(directory: Path, recursive: bool):
    it = directory.rglob("*") if recursive else directory.glob("*")
    return sorted(p for p in it if p.is_file())


def build_plan(files, pattern: str, repl: str):
    rx = re.compile(pattern)
    plan = []
    taken = {p.name.lower() for p in files}
    for src in files:
        new_name = rx.sub(repl, src.name)
        if new_name == src.name:
            continue
        dst = src.with_name(new_name)
        plan.append((src, dst, dst.exists() or new_name.lower() in taken))
    return plan


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("directory", type=Path)
    ap.add_argument("--pattern", required=True, help="regex applied to the file name")
    ap.add_argument("--repl", required=True, help="replacement, backrefs like \\1 are supported")
    ap.add_argument("--recursive", action="store_true")
    ap.add_argument("--apply", action="store_true", help="actually rename")
    args = ap.parse_args()

    directory = args.directory.expanduser()
    if not directory.is_dir():
        print(f"not a directory: {directory}", file=sys.stderr)
        return 2

    files = collect(directory, args.recursive)
    plan = build_plan(files, args.pattern, args.repl)

    if not plan:
        print("nothing to rename")
        return 0

    clashes = 0
    for src, dst, exists in plan:
        flag = "  [exists]" if exists else ""
        print(f"{src.name} -> {dst.name}{flag}")
        clashes += int(exists)

    if not args.apply:
        print(f"\n{len(plan)} file(s) planned, {clashes} would collide. Re-run with --apply.")
        return 0

    done = 0
    for src, dst, exists in plan:
        if exists:
            print(f"skip {src.name}: {dst.name} already exists", file=sys.stderr)
            continue
        src.rename(dst)
        done += 1
    print(f"renamed {done} file(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
