#!/usr/bin/env python3
"""Build a 16:9 editable .pptx embedding BOTH native OOXML svgBlip vectors and 2x PNG fallbacks.

Why both?
- Office 2016/2019/365 & WPS read <asvg:svgBlip> so slides stay infinitely sharp AND support
  right-click -> "Convert to Shape" (转换为形状) for native editing.
- Older viewers & slide thumbnails seamlessly display the crisp high-res PNG fallback.

Usage:
    python build_pptx.py --slides slides/ --rendered rendered/ --outline 02_outline.json --out deck.pptx
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Any

from lxml import etree
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.util import Inches

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_ASVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"


def load_speaker_notes(outline_path: Path | None) -> list[str]:
    if not outline_path or not outline_path.exists():
        return []
    data = json.loads(outline_path.read_text(encoding="utf-8"))
    notes: list[str] = []
    cover = data.get("cover", {})
    if cover:
        notes.append(f"封面：{cover.get('title', '')} — {cover.get('sub_title', '')}")
    toc = data.get("table_of_contents", {})
    if toc and toc.get("items"):
        notes.append("目录概览：" + " / ".join(toc["items"]))
    for part in data.get("parts", []):
        for pg in part.get("pages", []):
            pts = "；".join(pg.get("key_points", []))
            notes.append(f"{pg.get('title', '')}\n核心结论：{pg.get('takeaway', '')}\n要点：{pts}")
    end = data.get("end_page", {})
    if end:
        notes.append(f"总结：{end.get('title', '')} — {end.get('takeaway', '')}")
    return notes


def attach_svg_blip(slide: Any, pic: Any, svg_path: Path, idx: int) -> None:
    svg_bytes = svg_path.read_bytes()
    svg_part = Part(
        PackURI(f"/ppt/media/slide_vector_{idx:02d}.svg"),
        "image/svg+xml",
        slide.part.package,
        svg_bytes,
    )
    r_id = slide.part.relate_to(svg_part, RT.IMAGE)

    blip = pic._element.blipFill.blip
    ext_lst = blip.find(f"{{{NS_A}}}extLst")
    if ext_lst is None:
        ext_lst = etree.SubElement(blip, f"{{{NS_A}}}extLst")

    ext = etree.SubElement(ext_lst, f"{{{NS_A}}}ext", uri=SVG_EXT_URI)
    etree.SubElement(
        ext,
        f"{{{NS_ASVG}}}svgBlip",
        {f"{{{NS_R}}}embed": r_id},
        nsmap={"asvg": NS_ASVG, "r": NS_R},
    )


def verify_pptx_package(pptx_path: Path, expected_slides: int) -> dict[str, Any]:
    with zipfile.ZipFile(pptx_path, "r") as zf:
        names = zf.namelist()
        svg_media = [n for n in names if n.startswith("ppt/media/") and n.endswith(".svg")]
        png_media = [n for n in names if n.startswith("ppt/media/") and n.endswith(".png")]
        slide_xmls = [n for n in names if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        ct_xml = zf.read("[Content_Types].xml").decode("utf-8", errors="ignore")
        has_svg_ct = "image/svg+xml" in ct_xml
    ok = (
        len(slide_xmls) == expected_slides
        and len(svg_media) == expected_slides
        and len(png_media) == expected_slides
        and has_svg_ct
    )
    return {
        "ok": ok,
        "slides": len(slide_xmls),
        "svg_parts": len(svg_media),
        "png_parts": len(png_media),
        "has_svg_content_type": has_svg_ct,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build editable 16:9 PPTX with native SVG + PNG fallback")
    parser.add_argument("--slides", type=Path, required=True, help="Directory with slide_*.svg")
    parser.add_argument("--rendered", type=Path, required=True, help="Directory with matching slide_*.png")
    parser.add_argument("--outline", type=Path, default=None, help="Optional 02_outline.json for speaker notes")
    parser.add_argument("--out", type=Path, required=True, help="Output .pptx file")
    args = parser.parse_args()

    svg_files = sorted(args.slides.glob("*.svg"))
    if not svg_files:
        print(f"No SVG slides found in {args.slides}", file=sys.stderr)
        sys.exit(2)

    notes = load_speaker_notes(args.outline)
    prs = Presentation()
    prs.slide_width = Inches(13.333333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for idx, svg_file in enumerate(svg_files, start=1):
        png_file = args.rendered / f"{svg_file.stem}.png"
        if not png_file.exists():
            raise FileNotFoundError(
                f"Missing rendered PNG fallback for {svg_file.name}: expected {png_file}. Run render_and_qa.py first."
            )
        slide = prs.slides.add_slide(blank_layout)
        pic = slide.shapes.add_picture(
            str(png_file), 0, 0, width=prs.slide_width, height=prs.slide_height
        )
        attach_svg_blip(slide, pic, svg_file, idx)
        if idx - 1 < len(notes) and notes[idx - 1]:
            slide.notes_slide.notes_text_frame.text = notes[idx - 1]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.out))

    check = verify_pptx_package(args.out, len(svg_files))
    print(
        f"Built PPTX -> {args.out} | slides={check['slides']} | "
        f"svg_vectors={check['svg_parts']} | png_fallbacks={check['png_parts']} | "
        f"svg_content_type={check['has_svg_content_type']}"
    )
    if not check["ok"]:
        print("ERROR: PPTX package verification failed!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
