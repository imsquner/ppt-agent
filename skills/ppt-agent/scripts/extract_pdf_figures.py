#!/usr/bin/env python3
"""Extract real embedded figures and candidate captions from PDF papers/reports.

Used by PPT Agent in Document-Grounded Mode (Mode A) so authentic simulation plots,
hardware photos, and experimental snapshots are reused directly instead of being
fabricated with AI image generation.

Usage:
    python extract_pdf_figures.py --pdf paper.pdf --out-dir assets/pdf_figs/
    python extract_pdf_figures.py --pdf paper.pdf --out-dir assets/pdf_figs/ --min-width 240 --min-height 160 --max-images 30
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Any

CAPTION_RE = re.compile(r"^(?:图\s*\d|Fig(?:ure)?\.?\s*\d)", re.IGNORECASE)


def _extract_page_captions(text: str) -> list[str]:
    captions: list[str] = []
    for raw_line in text.splitlines():
        line = " ".join(raw_line.split())
        if line and CAPTION_RE.match(line):
            captions.append(line[:180])
    return captions


def extract_pdf_figures(
    pdf_path: Path,
    out_dir: Path,
    min_width: int = 240,
    min_height: int = 160,
    max_images: int = 30,
) -> dict[str, Any]:
    """Extract deduplicated raster figures + page captions into `out_dir` and write `manifest.json`."""
    try:
        import fitz  # PyMuPDF
    except ImportError as exc:
        raise RuntimeError(
            "PyMuPDF (`fitz`) is required to extract PDF figures. Install with: pip install pymupdf"
        ) from exc

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    out_dir.mkdir(parents=True, exist_ok=True)
    doc = fitz.open(str(pdf_path))
    total_pages = len(doc)

    seen_xrefs: set[int] = set()
    seen_hashes: set[str] = set()
    figures: list[dict[str, Any]] = []

    try:
        for page_idx in range(total_pages):
            if len(figures) >= max_images:
                break
            page = doc[page_idx]
            page_num = page_idx + 1
            captions = _extract_page_captions(page.get_text("text") or "")
            img_entries = page.get_images(full=True)
            page_img_counter = 0

            for img_info in img_entries:
                if len(figures) >= max_images:
                    break
                xref = int(img_info[0])
                if xref in seen_xrefs:
                    continue
                seen_xrefs.add(xref)

                pix = None
                rgb_pix = None
                try:
                    pix = fitz.Pixmap(doc, xref)
                    w, h = int(pix.width), int(pix.height)
                    if w < min_width or h < min_height:
                        continue
                    aspect = w / float(max(h, 1))
                    if max(aspect, 1.0 / max(aspect, 1e-6)) > 6.0:
                        continue

                    if pix.colorspace is not None and pix.colorspace.n >= 4:
                        rgb_pix = fitz.Pixmap(fitz.csRGB, pix)
                        out_pix = rgb_pix
                    elif pix.colorspace is None or pix.n not in (1, 3, 4):
                        rgb_pix = fitz.Pixmap(fitz.csRGB, pix)
                        out_pix = rgb_pix
                    else:
                        out_pix = pix

                    png_bytes = out_pix.tobytes("png")
                    digest = hashlib.sha1(png_bytes).hexdigest()
                    if digest in seen_hashes:
                        continue
                    seen_hashes.add(digest)

                    page_img_counter += 1
                    fname = f"p{page_num:02d}_img{page_img_counter:02d}.png"
                    fpath = out_dir / fname
                    fpath.write_bytes(png_bytes)

                    figures.append(
                        {
                            "file": fname,
                            "path": str(fpath.resolve()),
                            "page": page_num,
                            "width": w,
                            "height": h,
                            "aspect": round(aspect, 3),
                            "captions": captions,
                        }
                    )
                finally:
                    if rgb_pix is not None:
                        rgb_pix = None
                    if pix is not None:
                        pix = None
    finally:
        doc.close()

    manifest: dict[str, Any] = {
        "pdf": str(pdf_path.resolve()),
        "total_pages": total_pages,
        "extracted_count": len(figures),
        "filters": {
            "min_width": min_width,
            "min_height": min_height,
            "max_images": max_images,
            "max_aspect_ratio": 6.0,
        },
        "figures": figures,
    }
    manifest_path = out_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract embedded figures and captions from PDF into PNG + manifest.json")
    parser.add_argument("--pdf", type=Path, required=True, help="Source PDF path")
    parser.add_argument("--out-dir", type=Path, required=True, help="Output directory for PNGs and manifest.json")
    parser.add_argument("--min-width", type=int, default=240, help="Minimum image width in px (default: 240)")
    parser.add_argument("--min-height", type=int, default=160, help="Minimum image height in px (default: 160)")
    parser.add_argument("--max-images", type=int, default=30, help="Maximum images to extract (default: 30)")
    args = parser.parse_args()

    manifest = extract_pdf_figures(
        pdf_path=args.pdf,
        out_dir=args.out_dir,
        min_width=args.min_width,
        min_height=args.min_height,
        max_images=args.max_images,
    )
    print(
        f"Extracted {manifest['extracted_count']} figures from {manifest['total_pages']} pages "
        f"-> {args.out_dir / 'manifest.json'}"
    )
    for fig in manifest["figures"]:
        cap_preview = fig["captions"][0][:60] if fig["captions"] else "(no page caption matched)"
        print(f"  - {fig['file']} (p.{fig['page']}, {fig['width']}x{fig['height']}, aspect={fig['aspect']}): {cap_preview}")


if __name__ == "__main__":
    main()
