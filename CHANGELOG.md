# Changelog

## 1.1.0

- `img_resize.py`: apply EXIF orientation before resizing so portrait photos
  are not rotated.
- `dedupe_files.py`: skip empty files, they all share one digest.
- `batch_rename.py`: report name collisions instead of overwriting.

## 1.0.0

- First release: `batch_rename.py`, `dedupe_files.py`, `img_resize.py`.
