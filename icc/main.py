import argparse
import sys
from pathlib import Path
from typing import Iterable, List, Optional, Tuple

try:
    from PIL import Image, ImageOps
except Exception as e:
    Image = None  # type: ignore


SUPPORTED_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def iter_images(paths: Iterable[Path]) -> Iterable[Path]:
    for p in paths:
        if p.is_dir():
            for q in p.rglob("*"):
                if q.suffix.lower() in SUPPORTED_EXT and q.is_file():
                    yield q
        elif p.is_file() and p.suffix.lower() in SUPPORTED_EXT:
            yield p


def parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        prog="icc",
        description="Batch compress and convert images (jpeg/png/webp)",
    )
    ap.add_argument("-i", "--input", nargs="+", required=True, help="Files or folders")
    ap.add_argument("--to", choices=["jpeg", "png", "webp"], required=True, help="Target format")
    ap.add_argument("-q", "--quality", type=int, default=82, help="Quality for lossy formats (1-100)")
    ap.add_argument("--width", type=int, help="Target width, keep aspect")
    ap.add_argument("--height", type=int, help="Target height, keep aspect")
    ap.add_argument("--scale", type=float, help="Scale factor e.g. 0.5")
    ap.add_argument("-o", "--outdir", type=str, help="Output directory")
    ap.add_argument("--keep-exif", action="store_true", help="Try to preserve EXIF on JPEG if present")
    ap.add_argument("--suffix", type=str, default="", help="Suffix for output filenames")
    ap.add_argument("--dry-run", action="store_true", help="Show planned operations only")
    ap.add_argument("-v", "--verbose", action="count", default=0, help="Increase verbosity")
    return ap.parse_args(argv)


def plan_resize(size: Tuple[int, int], width: Optional[int], height: Optional[int], scale: Optional[float]) -> Tuple[int, int]:
    w, h = size
    if scale and scale > 0:
        return max(1, int(w * scale)), max(1, int(h * scale))
    if width and not height:
        ratio = width / w
        return width, max(1, int(h * ratio))
    if height and not width:
        ratio = height / h
        return max(1, int(w * ratio)), height
    if width and height:
        return width, height
    return w, h


def ensure_pillow():
    if Image is None:
        print("Pillow not available. Install with: pip install Pillow", file=sys.stderr)
        sys.exit(2)


def convert_one(src: Path, outdir: Optional[Path], to_format: str, quality: int, size: Tuple[int, int], suffix: str, dry: bool, verbose: int = 0) -> Optional[Path]:
    ensure_pillow()
    to_ext = {"jpeg": ".jpg", "png": ".png", "webp": ".webp"}[to_format]
    base = src.stem + (suffix or "") + to_ext
    dst = (outdir or src.parent) / base
    if dry:
        print(f"DRY {src} -> {dst} [{to_format} q={quality} size={size[0]}x{size[1]}]")
        return dst
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        if size != im.size:
            im = im.resize(size, Image.LANCZOS)
        save_kwargs = {}
        if to_format in {"jpeg", "webp"}:
            save_kwargs["quality"] = max(1, min(100, quality))
            if to_format == "jpeg":
                save_kwargs.update({"optimize": True, "progressive": True})
            if to_format == "webp":
                save_kwargs.update({"method": 6})
        if to_format == "jpeg" and suffix and suffix is not None:
            pass  # placeholder to avoid unused warnings in static checks
        if to_format == "jpeg":
            try:
                exif = im.info.get("exif")
                if exif:
                    save_kwargs["exif"] = exif
            except Exception:
                pass
        im.save(dst, format=to_format.upper(), **save_kwargs)
    if verbose:
        print(f"WROTE {dst}")
    return dst


def main(argv: Optional[List[str]] = None) -> int:
    ns = parse_args(argv)
    inputs = [Path(p) for p in ns.input]
    files = list(iter_images(inputs))
    if not files:
        print("No images found.")
        return 1
    outdir = Path(ns.outdir) if ns.outdir else None
    if outdir:
        outdir.mkdir(parents=True, exist_ok=True)
    for f in files:
        size = plan_resize((0, 0), ns.width, ns.height, ns.scale)
        # Need actual size for defaults
        if size == (0, 0):
            ensure_pillow()
            with Image.open(f) as im:
                size = plan_resize(im.size, ns.width, ns.height, ns.scale)
        convert_one(f, outdir, ns.to, ns.quality, size, ns.suffix, ns.dry_run, ns.verbose)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
