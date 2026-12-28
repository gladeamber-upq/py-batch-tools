#!/usr/bin/env python3
"""Resize images to fit a bounding box and write them as JPEG."""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    print("Pillow is required: python -m pip install Pillow", file=sys.stderr)
    raise SystemExit(2)

SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def resize_one(src: Path, out_dir: Path, box: int, quality: int) -> tuple[int, int]:
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode in ("RGBA", "LA", "P"):
            im = im.convert("RGB")
        before = im.size
        im.thumbnail((box, box), Image.LANCZOS)
        out_dir.mkdir(parents=True, exist_ok=True)
        dst = out_dir / (src.stem + ".jpg")
        im.save(dst, "JPEG", quality=quality, optimize=True, progressive=True)
        return before, im.size


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("source", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--max-size", type=int, default=1600)
    ap.add_argument("--quality", type=int, default=85)
    args = ap.parse_args()

    src = args.source.expanduser()
    if not src.is_dir():
        print(f"not a directory: {src}", file=sys.stderr)
        return 2

    files = [p for p in sorted(src.iterdir()) if p.is_file() and p.suffix.lower() in SUFFIXES]
    if not files:
        print("no images found")
        return 0

    for path in files:
        try:
            before, after = resize_one(path, args.out.expanduser(), args.max_size, args.quality)
            print(f"{path.name}: {before[0]}x{before[1]} -> {after[0]}x{after[1]}")
        except Exception as exc:  # noqa: BLE001 - keep going on a bad file
            print(f"{path.name}: skipped ({exc})", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
