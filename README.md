# py-batch-tools

Small command-line helpers for repetitive file work. No dependencies beyond the
standard library, except `img-resize` which needs Pillow.

| Tool | What it does |
| --- | --- |
| `batch_rename.py` | Rename files with a regex, with a preview before anything is touched |
| `dedupe_files.py` | Find duplicate files by SHA-256 and move the extras into `duplicates/` |
| `img_resize.py` | Resize images to a bounding box, keeping the aspect ratio |
| `find_large.py` | List the biggest files under a directory, skipping build folders |

## Install

```bash
git clone https://github.com/gladeamber-upq/py-batch-tools.git
cd py-batch-tools
python -m pip install -r requirements.txt   # only needed for img_resize.py
```

## batch_rename.py

```bash
# preview only
python batch_rename.py ./photos --pattern '^IMG_(\d+)' --repl 'trip_\1'

# apply
python batch_rename.py ./photos --pattern '^IMG_(\d+)' --repl 'trip_\1' --apply
```

The dry run prints every planned rename as `old -> new`. Nothing is written
until `--apply` is passed, and collisions are reported instead of overwritten.

## dedupe_files.py

```bash
python dedupe_files.py ./downloads --apply
```

Hashes every regular file, groups by digest, keeps the first path in each group
(sorted), and moves the rest to `./downloads/duplicates`. Empty files are
skipped because they all share the same hash.

## img_resize.py

```bash
python img_resize.py ./raw --out ./web --max-size 1600 --quality 85
```

Files are written with the same base name as `.jpg`. EXIF orientation is applied
before resizing so portrait photos do not come out sideways.

## Notes

- Everything is path-based, so it works the same on Windows and Linux.
- `--apply` is required for any destructive step. There is no undo.
- Tested on Python 3.9+.

## License

MIT
