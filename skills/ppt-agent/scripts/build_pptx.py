#!/usr/bin/env python3
"""Build a 16:9 editable .pptx embedding native OOXML svgBlip vectors, PNG fallbacks,
and native PowerPoint Picture shapes extracted from SVG <image> nodes.

Why extract <image> nodes into native PPTX Picture shapes?
- WPS Office & Microsoft Office SVG parsers implement SVG 1.1 and frequently drop
  <image data:image/png;base64,...> (especially with SVG 2.0 bare href or clip-path)
  inside <asvg:svgBlip>, leaving blank cards.
- Extracting embedded <image> nodes into native slide Picture shapes at exact
  1280x720 -> 13.333"x7.5" coordinates guarantees 100% display across WPS 365,
  PowerPoint 2016/2019/365, Keynote, and LibreOffice, while making charts and
  hero visuals independently selectable/resizable inside PowerPoint!

Usage:
    python build_pptx.py --slides slides/ --rendered rendered/ --outline 02_outline.json --out deck.pptx
"""

from __future__ import annotations

import argparse
import base64
import copy
import io
import json
import re
import sys
import zipfile
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.util import Inches

NS_SVG = "http://www.w3.org/2000/svg"
NS_XLINK = "http://www.w3.org/1999/xlink"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_ASVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"

DATA_URI_RE = re.compile(r"^data:image/([a-zA-Z0-9.+-]+);base64,(.+)$", re.S)
CLIP_URL_RE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")

SLIDE_W_PX = 1280.0
SLIDE_H_PX = 720.0
SLIDE_W_IN = 13.333333
SLIDE_H_IN = 7.5


def parse_float(val: str | None, default: float = 0.0) -> float:
    if not val:
        return default
    m = re.match(r"^\s*([-+]?\d*\.?\d+)", val)
    return float(m.group(1)) if m else default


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


def resolve_clip_radius(root: etree._Element, clip_attr: str | None) -> float:
    if not clip_attr:
        return 0.0
    m = CLIP_URL_RE.search(clip_attr)
    if not m:
        return 0.0
    cid = m.group(1)
    for elem in root.iter():
        if isinstance(elem.tag, str) and elem.tag.split("}")[-1] == "clipPath" and elem.attrib.get("id") == cid:
            for child in elem:
                if isinstance(child.tag, str) and child.tag.split("}")[-1] == "rect":
                    return parse_float(child.attrib.get("rx") or child.attrib.get("ry"), 0.0)
    return 0.0


def apply_rounded_mask(img: Image.Image, radius_px: float) -> Image.Image:
    if radius_px <= 0.5:
        return img
    rgba = img.convert("RGBA")
    w, h = rgba.size
    # Supersample mask 4x for crisp antialiased rounded corners
    ss = 4
    mask_hi = Image.new("L", (w * ss, h * ss), 0)
    draw = ImageDraw.Draw(mask_hi)
    r = max(1, int(round(radius_px * ss)))
    draw.rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=r, fill=255)
    mask = mask_hi.resize((w, h), Image.Resampling.LANCZOS)
    existing_alpha = rgba.getchannel("A")
    combined = Image.composite(existing_alpha, Image.new("L", (w, h), 0), mask)
    rgba.putalpha(combined)
    return rgba


def fit_and_prepare_image(
    raw_bytes: bytes,
    box_x: float,
    box_y: float,
    box_w: float,
    box_h: float,
    preserve_aspect: str,
    clip_rx_svg: float,
) -> tuple[bytes, float, float, float, float]:
    """Prepare a raster image matching SVG xMidYMid meet/slice and optional rounded clipPath."""
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    iw, ih = img.size
    if iw <= 0 or ih <= 0 or box_w <= 0 or box_h <= 0:
        return raw_bytes, box_x, box_y, box_w, box_h

    mode = "slice" if "slice" in preserve_aspect.lower() else ("none" if "none" in preserve_aspect.lower() else "meet")
    img_ratio = iw / ih
    box_ratio = box_w / box_h

    if mode == "slice":
        # Center-crop source image to exact box_ratio so native Picture matches SVG slice 1:1
        if img_ratio > box_ratio:
            new_w = int(round(ih * box_ratio))
            left = max(0, (iw - new_w) // 2)
            cropped = img.crop((left, 0, left + new_w, ih))
        else:
            new_h = int(round(iw / box_ratio))
            top = max(0, (ih - new_h) // 2)
            cropped = img.crop((0, top, iw, top + new_h))
        # Inset by 1.5px so outer SVG card border remains crisp around the image
        inset = 1.5
        out_x, out_y = box_x + inset, box_y + inset
        out_w, out_h = max(1.0, box_w - 2 * inset), max(1.0, box_h - 2 * inset)
        scale_px = cropped.size[0] / out_w
        if clip_rx_svg > 0:
            cropped = apply_rounded_mask(cropped, max(0.0, clip_rx_svg - inset) * scale_px)
        buf = io.BytesIO()
        cropped.save(buf, format="PNG")
        return buf.getvalue(), out_x, out_y, out_w, out_h

    if mode == "meet":
        # Compute centered non-distorted bounding box inside (box_x, box_y, box_w, box_h)
        if img_ratio > box_ratio:
            fit_w = box_w
            fit_h = box_w / img_ratio
            fit_x = box_x
            fit_y = box_y + (box_h - fit_h) / 2.0
        else:
            fit_h = box_h
            fit_w = box_h * img_ratio
            fit_y = box_y
            fit_x = box_x + (box_w - fit_w) / 2.0
        out_img = img
        if clip_rx_svg > 0 and abs(fit_w - box_w) < 2 and abs(fit_h - box_h) < 2:
            scale_px = out_img.size[0] / fit_w
            out_img = apply_rounded_mask(out_img, clip_rx_svg * scale_px)
        buf = io.BytesIO()
        out_img.save(buf, format="PNG")
        return buf.getvalue(), fit_x, fit_y, fit_w, fit_h

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue(), box_x, box_y, box_w, box_h


def split_svg_and_embedded_images(svg_path: Path) -> tuple[bytes, list[dict[str, Any]]]:
    """Strip <image data:image/...> from SVG for WPS/Office svgBlip compatibility and return them
    as native PPTX picture descriptors with exact coordinates."""
    raw = svg_path.read_bytes()
    root = etree.fromstring(raw)
    clean_root = copy.deepcopy(root)
    extracted: list[dict[str, Any]] = []

    image_nodes = [
        el for el in clean_root.iter()
        if isinstance(el.tag, str) and el.tag.split("}")[-1] == "image"
    ]
    for el in image_nodes:
        href = el.attrib.get(f"{{{NS_XLINK}}}href") or el.attrib.get("href") or ""
        m = DATA_URI_RE.match(href.strip())
        if not m:
            continue
        raw_img = base64.b64decode(m.group(2))
        bx = parse_float(el.attrib.get("x"), 0.0)
        by = parse_float(el.attrib.get("y"), 0.0)
        bw = parse_float(el.attrib.get("width"), 0.0)
        bh = parse_float(el.attrib.get("height"), 0.0)
        par = el.attrib.get("preserveAspectRatio", "xMidYMid meet")
        clip_rx = resolve_clip_radius(clean_root, el.attrib.get("clip-path"))

        png_bytes, fx, fy, fw, fh = fit_and_prepare_image(raw_img, bx, by, bw, bh, par, clip_rx)
        extracted.append(
            {
                "png_bytes": png_bytes,
                "x_in": fx / SLIDE_W_PX * SLIDE_W_IN,
                "y_in": fy / SLIDE_H_PX * SLIDE_H_IN,
                "w_in": fw / SLIDE_W_PX * SLIDE_W_IN,
                "h_in": fh / SLIDE_H_PX * SLIDE_H_IN,
            }
        )
        parent = el.getparent()
        if parent is not None:
            parent.remove(el)

    clean_bytes = etree.tostring(clean_root, encoding="utf-8", xml_declaration=False)
    return clean_bytes, extracted


def attach_svg_blip(slide: Any, pic: Any, svg_bytes: bytes, idx: int) -> None:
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


def verify_pptx_package(pptx_path: Path, expected_slides: int, expected_extracted: int) -> dict[str, Any]:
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
        and len(png_media) == expected_slides + expected_extracted
        and has_svg_ct
    )
    return {
        "ok": ok,
        "slides": len(slide_xmls),
        "svg_parts": len(svg_media),
        "png_parts": len(png_media),
        "extracted_native_images": expected_extracted,
        "has_svg_content_type": has_svg_ct,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build editable 16:9 PPTX with native SVG + extracted native Pictures")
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
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank_layout = prs.slide_layouts[6]

    total_extracted = 0
    for idx, svg_file in enumerate(svg_files, start=1):
        png_file = args.rendered / f"{svg_file.stem}.png"
        if not png_file.exists():
            raise FileNotFoundError(
                f"Missing rendered PNG fallback for {svg_file.name}: expected {png_file}. Run render_and_qa.py first."
            )
        slide = prs.slides.add_slide(blank_layout)
        clean_svg_bytes, embedded_imgs = split_svg_and_embedded_images(svg_file)

        # Base layer: native vector svgBlip + 2x PNG fallback
        base_pic = slide.shapes.add_picture(
            str(png_file), 0, 0, width=prs.slide_width, height=prs.slide_height
        )
        attach_svg_blip(slide, base_pic, clean_svg_bytes, idx)

        # Overlay layer: native PowerPoint Picture shapes for every embedded <image>
        for img_spec in embedded_imgs:
            slide.shapes.add_picture(
                io.BytesIO(img_spec["png_bytes"]),
                Inches(img_spec["x_in"]),
                Inches(img_spec["y_in"]),
                width=Inches(img_spec["w_in"]),
                height=Inches(img_spec["h_in"]),
            )
            total_extracted += 1

        if idx - 1 < len(notes) and notes[idx - 1]:
            slide.notes_slide.notes_text_frame.text = notes[idx - 1]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.out))

    check = verify_pptx_package(args.out, len(svg_files), total_extracted)
    print(
        f"Built PPTX -> {args.out} | slides={check['slides']} | "
        f"svg_vectors={check['svg_parts']} | native_pictures={check['extracted_native_images']} | "
        f"total_pngs={check['png_parts']} | svg_content_type={check['has_svg_content_type']}"
    )
    if not check["ok"]:
        print("ERROR: PPTX package verification failed!", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
