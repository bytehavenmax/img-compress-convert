img-compress-convert

A small solo CLI to batch compress and convert images (JPEG/PNG/WebP) without needing to open an editor. Intended as a weekend utility project.

Features (MVP)
- Batch process files or folders
- Convert between jpeg/png/webp
- Set quality for lossy formats
- Resize by width/height or percentage
- Dry run to preview operations

Usage
- Install: requires Python 3.8+ and Pillow
- Example:
  - Convert all PNGs under `assets/` to WebP at quality 82:
    `python -m icc --input assets --to webp --quality 82`
  - Resize to width 1024 keeping aspect:
    `python -m icc -i photos --to jpeg --width 1024 --quality 85`
  - Dry run and verbose output:
    `python -m icc -i pics --to webp -q 80 --dry-run -v`

Roadmap
- Preserve EXIF selectively
- Parallel processing
- Lossless options for PNG/WebP
- Heuristic auto-quality target by size
