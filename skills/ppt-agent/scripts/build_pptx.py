#!/usr/bin/env python3
"""Compile 1280x720 PPT-compatible Bento Grid SVGs into native editable 16:9 .pptx decks.

Native Editing Capabilities (--mode native, DEFAULT):
  1. Unified Pill / Badge Shapes (框字合一):
     Centered single-line <text> inside a small <rect> (h <= 58px) or marked data-role="pill"
     is written directly into the shape's own text_frame — dragging moves box + text together.
  2. Reflowable Paragraphs (无硬回车自动重排):
     <text data-flow="paragraph" data-box-w="..."> joins SVG <tspan> wraps back into ONE
     continuous paragraph with word_wrap=True and real card inner width.
  3. Inline Multi-Run Rich Text (关键词加粗高亮 & 混合字号 KPI):
     Supports sibling and nested inline <tspan> runs (colored keywords, bold spans, mixed-size
     KPI prefix/value/unit) compiled into native multi-run PPTX paragraphs.
  4. Native Dashed Borders & SciencePlots PPTX Charts:
     Supports SVG stroke-dasharray borders and compiles <image data-chart-spec="..."> into
     native PowerPoint/WPS Charts styled with the active theme's SciencePlots tokens.
  5. East Asian Font Lock:
     Sets BOTH <a:latin> and <a:ea typeface="Microsoft YaHei"/> so WPS never falls back to 宋体.

Usage:
    python build_pptx.py --slides slides/ --tokens 05_design_tokens.json --outline 02_outline.json --out deck.pptx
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
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from pptx.opc.package import Part
from pptx.opc.packuri import PackURI
from pptx.util import Inches, Pt

NS_SVG = "http://www.w3.org/2000/svg"
NS_XLINK = "http://www.w3.org/1999/xlink"
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_C = "http://schemas.openxmlformats.org/drawingml/2006/chart"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_ASVG = "http://schemas.microsoft.com/office/drawing/2016/SVG/main"
SVG_EXT_URI = "{96DAC541-7B7A-43D3-8B79-37D633B846F1}"

DATA_URI_RE = re.compile(r"^data:image/([a-zA-Z0-9.+-]+);base64,(.+)$", re.S)
URL_REF_RE = re.compile(r"url\(\s*#([^)\s]+)\s*\)")

SLIDE_W_PX = 1280.0
SLIDE_H_PX = 720.0
SLIDE_W_IN = 13.333333
SLIDE_H_IN = 7.5
PX_TO_IN = SLIDE_W_IN / SLIDE_W_PX
PX_TO_PT = 0.75


def px_in(v: float) -> Any:
    return Inches(v * PX_TO_IN)


def parse_float(val: str | None, default: float = 0.0) -> float:
    if not val:
        return default
    m = re.match(r"^\s*([-+]?\d*\.?\d+)", val)
    return float(m.group(1)) if m else default


def parse_hex_rgb(val: str | None) -> RGBColor | None:
    if not val:
        return None
    s = val.strip()
    if s.lower() in ("none", "transparent"):
        return None
    if s.startswith("#"):
        h = s[1:]
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        if len(h) == 6:
            return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    return None


def is_bold_weight(val: str | None) -> bool:
    return (val or "400").strip() in ("bold", "600", "700", "800", "900")


def primary_font_name(font_family: str | None) -> tuple[str, str]:
    if not font_family:
        return "Microsoft YaHei", "Microsoft YaHei"
    parts = [p.strip().strip("'\"") for p in font_family.split(",") if p.strip()]
    first = parts[0] if parts else "Microsoft YaHei"
    if first.lower() in ("consolas", "source code pro", "courier new", "monospace"):
        return first, "Microsoft YaHei"
    return first, "Microsoft YaHei"


def estimate_text_width_px(text: str, font_size: float) -> float:
    width = 0.0
    for ch in text:
        code = ord(ch)
        if (
            0x4E00 <= code <= 0x9FFF
            or 0x3000 <= code <= 0x303F
            or 0xFF00 <= code <= 0xFFEF
            or 0x3400 <= code <= 0x4DBF
        ):
            width += 1.04 * font_size
        elif ch.isspace():
            width += 0.34 * font_size
        elif ch.isupper():
            width += 0.66 * font_size
        else:
            width += 0.56 * font_size
    return width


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


def parse_defs(root: etree._Element) -> tuple[dict[str, float], dict[str, dict[str, Any]]]:
    clips: dict[str, float] = {}
    grads: dict[str, dict[str, Any]] = {}
    for elem in root.iter():
        if not isinstance(elem.tag, str):
            continue
        tag = elem.tag.split("}")[-1]
        eid = elem.attrib.get("id")
        if not eid:
            continue
        if tag == "clipPath":
            for child in elem:
                if isinstance(child.tag, str) and child.tag.split("}")[-1] == "rect":
                    clips[eid] = parse_float(child.attrib.get("rx") or child.attrib.get("ry"), 0.0)
        elif tag == "linearGradient":
            x1 = parse_float(elem.attrib.get("x1"), 0.0)
            y1 = parse_float(elem.attrib.get("y1"), 0.0)
            x2 = parse_float(elem.attrib.get("x2"), 1.0)
            y2 = parse_float(elem.attrib.get("y2"), 0.0)
            stops: list[tuple[float, str]] = []
            for child in elem:
                if isinstance(child.tag, str) and child.tag.split("}")[-1] == "stop":
                    off_str = (child.attrib.get("offset") or "0").strip()
                    off = parse_float(off_str, 0.0)
                    if off_str.endswith("%"):
                        off /= 100.0
                    col = child.attrib.get("stop-color", "#FFFFFF").strip()
                    stops.append((max(0.0, min(1.0, off)), col))
            if stops:
                angle = 0.0 if abs(x2 - x1) >= abs(y2 - y1) else 90.0
                grads[eid] = {"angle": angle, "stops": stops}
    return clips, grads


def apply_rounded_mask(img: Image.Image, radius_px: float) -> Image.Image:
    if radius_px <= 0.5:
        return img
    rgba = img.convert("RGBA")
    w, h = rgba.size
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
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
    iw, ih = img.size
    if iw <= 0 or ih <= 0 or box_w <= 0 or box_h <= 0:
        return raw_bytes, box_x, box_y, box_w, box_h

    mode = "slice" if "slice" in preserve_aspect.lower() else ("none" if "none" in preserve_aspect.lower() else "meet")
    img_ratio = iw / ih
    box_ratio = box_w / box_h

    if mode == "slice":
        if img_ratio > box_ratio:
            new_w = int(round(ih * box_ratio))
            left = max(0, (iw - new_w) // 2)
            cropped = img.crop((left, 0, left + new_w, ih))
        else:
            new_h = int(round(iw / box_ratio))
            top = max(0, (ih - new_h) // 2)
            cropped = img.crop((0, top, iw, top + new_h))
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


def set_xml_alpha(color_elem: etree._Element | None, opacity: float) -> None:
    if color_elem is None or opacity >= 0.999:
        return
    val = str(int(round(max(0.0, min(1.0, opacity)) * 100000)))
    alpha = color_elem.find(f"{{{NS_A}}}alpha")
    if alpha is None:
        alpha = etree.SubElement(color_elem, f"{{{NS_A}}}alpha")
    alpha.set("val", val)


def apply_linear_gradient(shape: Any, grad_def: dict[str, Any]) -> None:
    sp_pr = shape._element.spPr
    for tag in ("solidFill", "noFill", "gradFill"):
        old = sp_pr.find(f"{{{NS_A}}}{tag}")
        if old is not None:
            sp_pr.remove(old)
    grad_fill = etree.Element(f"{{{NS_A}}}gradFill")
    gs_lst = etree.SubElement(grad_fill, f"{{{NS_A}}}gsLst")
    for pos, hx in grad_def["stops"]:
        gs = etree.SubElement(gs_lst, f"{{{NS_A}}}gs", pos=str(int(round(pos * 100000))))
        rgb = parse_hex_rgb(hx) or RGBColor(255, 255, 255)
        etree.SubElement(gs, f"{{{NS_A}}}srgbClr", val=f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")
    ang = int(round(grad_def.get("angle", 0.0) * 60000))
    etree.SubElement(grad_fill, f"{{{NS_A}}}lin", ang=str(ang), scaled="1")
    ln = sp_pr.find(f"{{{NS_A}}}ln")
    if ln is not None:
        sp_pr.insert(list(sp_pr).index(ln), grad_fill)
    else:
        sp_pr.append(grad_fill)


def apply_stroke_dasharray(ln_elem: etree._Element | None, dasharray: str | None) -> None:
    if ln_elem is None or not dasharray:
        return
    da = dasharray.strip().lower()
    if not da or da == "none":
        return
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", da)]
    if not nums:
        return
    preset = "sysDot" if nums[0] <= 2.5 else ("lgDash" if nums[0] >= 10.0 else "dash")
    old = ln_elem.find(f"{{{NS_A}}}prstDash")
    if old is not None:
        ln_elem.remove(old)
    etree.SubElement(ln_elem, f"{{{NS_A}}}prstDash", val=preset)


def parse_translate(transform_str: str | None) -> tuple[float, float]:
    if not transform_str:
        return 0.0, 0.0
    m = re.search(r"translate\(\s*([-+]?\d*\.?\d+)(?:[\s,]+([-+]?\d*\.?\d+))?\s*\)", transform_str)
    if not m:
        return 0.0, 0.0
    dx = float(m.group(1))
    dy = float(m.group(2)) if m.group(2) is not None else 0.0
    return dx, dy


def resolve_arrow_flags(elem: etree._Element) -> tuple[bool, bool]:
    da = (elem.attrib.get("data-arrow") or "").strip().lower()
    has_start = da in ("start", "both") or bool((elem.attrib.get("marker-start") or "").strip() not in ("", "none"))
    has_end = da in ("end", "both") or bool((elem.attrib.get("marker-end") or "").strip() not in ("", "none"))
    return has_start, has_end


def apply_line_arrows(ln_elem: etree._Element | None, has_start: bool, has_end: bool) -> None:
    if ln_elem is None:
        return
    for tag in ("headEnd", "tailEnd"):
        old = ln_elem.find(f"{{{NS_A}}}{tag}")
        if old is not None:
            ln_elem.remove(old)
    if has_start:
        etree.SubElement(ln_elem, f"{{{NS_A}}}headEnd", type="triangle", w="med", len="med")
    if has_end:
        etree.SubElement(ln_elem, f"{{{NS_A}}}tailEnd", type="triangle", w="med", len="med")


def add_connector_segment(
    target_shapes: Any,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    elem: etree._Element,
    has_start: bool = False,
    has_end: bool = False,
) -> None:
    conn = target_shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT, px_in(x1), px_in(y1), px_in(x2), px_in(y2)
    )
    conn.shadow.inherit = False
    stroke_rgb = parse_hex_rgb(elem.attrib.get("stroke"))
    stroke_w = parse_float(elem.attrib.get("stroke-width"), 1.0)
    stroke_opacity = parse_float(elem.attrib.get("stroke-opacity") or elem.attrib.get("opacity"), 1.0)
    if stroke_rgb is not None and stroke_w > 0:
        conn.line.color.rgb = stroke_rgb
        conn.line.width = Pt(stroke_w * PX_TO_PT)
        ln_elem = conn._element.spPr.find(f"{{{NS_A}}}ln")
        if stroke_opacity < 0.999 and ln_elem is not None:
            srgb = ln_elem.find(f"{{{NS_A}}}solidFill/{{{NS_A}}}srgbClr")
            set_xml_alpha(srgb, stroke_opacity)
        apply_stroke_dasharray(ln_elem, elem.attrib.get("stroke-dasharray"))
        apply_line_arrows(ln_elem, has_start, has_end)
    else:
        conn.line.fill.background()


def parse_simple_svg_path(d_str: str, ox: float, oy: float) -> tuple[list[tuple[float, float]], bool]:
    """Parse absolute M/L/H/V/Z SVG path commands into polygon/polyline points."""
    tokens = re.findall(r"[MLHVZmlhvz]|[-+]?\d*\.?\d+", d_str or "")
    pts: list[tuple[float, float]] = []
    closed = False
    cx, cy = 0.0, 0.0
    cmd = ""
    i = 0
    while i < len(tokens):
        tk = tokens[i]
        if re.match(r"^[MLHVZmlhvz]$", tk):
            cmd = tk
            i += 1
            if cmd in ("Z", "z"):
                closed = True
            continue
        if cmd in ("M", "L"):
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            pts.append((cx + ox, cy + oy))
            i += 2
            if cmd == "M":
                cmd = "L"
        elif cmd == "H":
            cx = float(tokens[i])
            pts.append((cx + ox, cy + oy))
            i += 1
        elif cmd == "V":
            cy = float(tokens[i])
            pts.append((cx + ox, cy + oy))
            i += 1
        else:
            i += 1
    return pts, closed


def apply_fill_and_stroke(shape: Any, elem: etree._Element, grads: dict[str, dict[str, Any]]) -> None:
    shape.shadow.inherit = False
    fill_attr = (elem.attrib.get("fill") or "").strip()
    fill_opacity = parse_float(elem.attrib.get("fill-opacity") or elem.attrib.get("opacity"), 1.0)

    grad_match = URL_REF_RE.search(fill_attr) if fill_attr else None
    if grad_match and grad_match.group(1) in grads:
        apply_linear_gradient(shape, grads[grad_match.group(1)])
    else:
        fill_rgb = parse_hex_rgb(fill_attr)
        if fill_rgb is not None:
            shape.fill.solid()
            shape.fill.fore_color.rgb = fill_rgb
            if fill_opacity < 0.999:
                srgb = shape._element.spPr.find(f"{{{NS_A}}}solidFill/{{{NS_A}}}srgbClr")
                set_xml_alpha(srgb, fill_opacity)
        else:
            shape.fill.background()

    stroke_attr = (elem.attrib.get("stroke") or "").strip()
    stroke_rgb = parse_hex_rgb(stroke_attr)
    stroke_w = parse_float(elem.attrib.get("stroke-width"), 1.0)
    stroke_opacity = parse_float(elem.attrib.get("stroke-opacity"), 1.0)

    if stroke_rgb is not None and stroke_w > 0:
        shape.line.color.rgb = stroke_rgb
        shape.line.width = Pt(stroke_w * PX_TO_PT)
        ln_elem = shape._element.spPr.find(f"{{{NS_A}}}ln")
        if stroke_opacity < 0.999 and ln_elem is not None:
            srgb = ln_elem.find(f"{{{NS_A}}}solidFill/{{{NS_A}}}srgbClr")
            set_xml_alpha(srgb, stroke_opacity)
        apply_stroke_dasharray(ln_elem, elem.attrib.get("stroke-dasharray"))
    else:
        shape.line.fill.background()


def set_run_fonts(run: Any, latin: str, ea: str) -> None:
    run.font.name = latin
    r_pr = run._r.get_or_add_rPr()
    for tag in ("latin", "ea", "cs"):
        old = r_pr.find(f"{{{NS_A}}}{tag}")
        if old is not None:
            r_pr.remove(old)
    etree.SubElement(r_pr, f"{{{NS_A}}}latin", typeface=latin)
    etree.SubElement(r_pr, f"{{{NS_A}}}ea", typeface=ea)
    etree.SubElement(r_pr, f"{{{NS_A}}}cs", typeface=latin)


def set_chart_txpr_font(parent_elem: etree._Element, rgb: RGBColor, size_pt: float, bold: bool = False) -> None:
    old = parent_elem.find(f"{{{NS_C}}}txPr")
    if old is not None:
        parent_elem.remove(old)
    tx_pr = etree.Element(f"{{{NS_C}}}txPr")
    etree.SubElement(tx_pr, f"{{{NS_A}}}bodyPr")
    etree.SubElement(tx_pr, f"{{{NS_A}}}lstStyle")
    p = etree.SubElement(tx_pr, f"{{{NS_A}}}p")
    p_pr = etree.SubElement(p, f"{{{NS_A}}}pPr")
    def_rpr = etree.SubElement(
        p_pr,
        f"{{{NS_A}}}defRPr",
        sz=str(int(round(size_pt * 100))),
        b="1" if bold else "0",
    )
    sf = etree.SubElement(def_rpr, f"{{{NS_A}}}solidFill")
    etree.SubElement(sf, f"{{{NS_A}}}srgbClr", val=f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}")
    etree.SubElement(def_rpr, f"{{{NS_A}}}latin", typeface="Microsoft YaHei")
    etree.SubElement(def_rpr, f"{{{NS_A}}}ea", typeface="Microsoft YaHei")
    etree.SubElement(p, f"{{{NS_A}}}endParaRPr", lang="zh-CN")

    # Respect ECMA-376 OOXML child ordering so Office/WPS never ignores <c:txPr>
    after_tags = {
        f"{{{NS_C}}}dLblPos",
        f"{{{NS_C}}}showLegendKey",
        f"{{{NS_C}}}showVal",
        f"{{{NS_C}}}showCatName",
        f"{{{NS_C}}}showSerName",
        f"{{{NS_C}}}showPercent",
        f"{{{NS_C}}}showBubbleSize",
        f"{{{NS_C}}}separator",
        f"{{{NS_C}}}showLeaderLines",
        f"{{{NS_C}}}crossAx",
        f"{{{NS_C}}}crosses",
        f"{{{NS_C}}}auto",
        f"{{{NS_C}}}lblAlgn",
        f"{{{NS_C}}}lblOffset",
        f"{{{NS_C}}}extLst",
    }
    insert_idx = len(parent_elem)
    for i, ch in enumerate(parent_elem):
        if ch.tag in after_tags:
            insert_idx = i
            break
    parent_elem.insert(insert_idx, tx_pr)


def add_native_scienceplots_chart(
    slide: Any,
    spec_path: Path,
    tokens: dict[str, Any] | None,
    x: float,
    y: float,
    w: float,
    h: float,
) -> bool:
    """Insert a true native editable PowerPoint/WPS Chart styled with active SciencePlots theme tokens."""
    if not spec_path.exists():
        return False
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    tok = (tokens or {}).get("tokens", {})
    chart_cycle = (tokens or {}).get("chart_cycle", ["#33BBEE", "#EE7733", "#009988", "#EE3377"])

    txt_pri = parse_hex_rgb(tok.get("text_primary", "#F1F5F9")) or RGBColor(241, 245, 249)
    txt_sec = parse_hex_rgb(tok.get("text_secondary", "#A8B8D0")) or RGBColor(168, 184, 208)
    border_c = parse_hex_rgb(tok.get("border", "#263554")) or RGBColor(38, 53, 84)

    ctype = spec.get("type", "grouped_bar")
    chart_data = CategoryChartData()
    chart_data.categories = spec.get("categories") or spec.get("x", [])

    series_defs: list[dict[str, Any]] = []
    if ctype == "barh":
        series_defs = [{"label": spec.get("ylabel", "数值"), "values": spec["values"]}]
        xl_type = XL_CHART_TYPE.BAR_CLUSTERED
    elif ctype == "line":
        series_defs = spec["series"]
        xl_type = XL_CHART_TYPE.LINE_MARKERS
    else:
        series_defs = spec["series"]
        xl_type = XL_CHART_TYPE.COLUMN_CLUSTERED

    for s in series_defs:
        chart_data.add_series(s["label"], s["values"])

    chart_shape = slide.shapes.add_chart(xl_type, px_in(x), px_in(y), px_in(w), px_in(h), chart_data)
    chart = chart_shape.chart

    # Make chart area & plot area transparent so card background blends seamlessly
    cs = chart._chartSpace
    sp_pr = cs.find(f"{{{NS_C}}}spPr")
    if sp_pr is None:
        sp_pr = etree.SubElement(cs, f"{{{NS_C}}}spPr")
    else:
        for ch in list(sp_pr):
            sp_pr.remove(ch)
    etree.SubElement(sp_pr, f"{{{NS_A}}}noFill")
    ln = etree.SubElement(sp_pr, f"{{{NS_A}}}ln")
    etree.SubElement(ln, f"{{{NS_A}}}noFill")

    plot_area = cs.find(f"{{{NS_C}}}chart/{{{NS_C}}}plotArea")
    if plot_area is not None:
        pa_sp = plot_area.find(f"{{{NS_C}}}spPr")
        if pa_sp is None:
            pa_sp = etree.SubElement(plot_area, f"{{{NS_C}}}spPr")
        else:
            for ch in list(pa_sp):
                pa_sp.remove(ch)
        etree.SubElement(pa_sp, f"{{{NS_A}}}noFill")
        pa_ln = etree.SubElement(pa_sp, f"{{{NS_A}}}ln")
        etree.SubElement(pa_ln, f"{{{NS_A}}}noFill")

    # Title (optional — omit inside native chart when spec sets native_show_title: false to avoid double card titles)
    title_str = spec.get("title", "") if spec.get("native_show_title", False) else ""
    if title_str:
        chart.has_title = True
        tf = chart.chart_title.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = title_str
        run.font.size = Pt(13.5)
        run.font.bold = True
        run.font.color.rgb = txt_pri
        set_run_fonts(run, "Microsoft YaHei", "Microsoft YaHei")
    else:
        chart.has_title = False

    # Legend
    if len(series_defs) > 1:
        chart.has_legend = True
        chart.legend.position = XL_LEGEND_POSITION.TOP
        chart.legend.include_in_layout = False
        set_chart_txpr_font(chart.legend._element, txt_sec, size_pt=10.5, bold=False)
    else:
        chart.has_legend = False

    # Plot & series colors
    plot = chart.plots[0]
    if hasattr(plot, "gap_width"):
        plot.gap_width = 95
    if hasattr(plot, "overlap"):
        plot.overlap = -14

    for idx_s, (ser, sdef) in enumerate(zip(plot.series, series_defs)):
        c_hex = sdef.get("color") or chart_cycle[idx_s % len(chart_cycle)]
        rgb = parse_hex_rgb(c_hex) or RGBColor(51, 187, 238)
        if ctype == "line":
            ser.format.line.color.rgb = rgb
            ser.format.line.width = Pt(2.4)
        else:
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = rgb
            ser.format.line.fill.background()

    if spec.get("annotate", True):
        plot.has_data_labels = False
        for ser in plot.series:
            ser.has_data_labels = True
            dl = ser.data_labels
            dl.show_value = True
            if ctype != "line":
                dl.position = XL_LABEL_POSITION.OUTSIDE_END
            dl.font.size = Pt(10.5)
            dl.font.bold = True
            dl.font.color.rgb = txt_pri
            dl.font.name = "Microsoft YaHei"
            set_chart_txpr_font(dl._element, txt_pri, size_pt=10.5, bold=True)

    # Axes styling
    cat_axis = chart.category_axis
    cat_axis.has_major_gridlines = False
    cat_axis.format.line.color.rgb = border_c
    cat_axis.format.line.width = Pt(0.9)
    set_chart_txpr_font(cat_axis._element, txt_sec, size_pt=10.5, bold=False)

    val_axis = chart.value_axis
    val_axis.has_major_gridlines = True
    val_axis.format.line.fill.background()
    if spec.get("ylim"):
        val_axis.minimum_scale = float(spec["ylim"][0])
        val_axis.maximum_scale = float(spec["ylim"][1])
    mg = val_axis.major_gridlines
    mg.format.line.color.rgb = border_c
    mg.format.line.width = Pt(0.6)
    gl_srgb = mg._element.find(f"{{{NS_C}}}spPr/{{{NS_A}}}ln/{{{NS_A}}}solidFill/{{{NS_A}}}srgbClr")
    set_xml_alpha(gl_srgb, 0.45)
    set_chart_txpr_font(val_axis._element, txt_sec, size_pt=10.0, bold=False)

    return True


def _clean_svg_run_text(raw: str | None) -> str:
    """Preserve meaningful inline spaces while ignoring XML pretty-print newlines/indentation."""
    if not raw:
        return ""
    if "\n" not in raw and "\r" not in raw:
        return raw if raw.strip() or raw == " " else ""
    collapsed = re.sub(r"[\r\n]+\s*", "", raw)
    return collapsed


def extract_text_lines(elem: etree._Element) -> list[list[dict[str, Any]]]:
    """Extract logical lines, each containing one or more inline styled runs.
    Supports both sibling and nested inline <tspan> runs (colored keywords, bold spans, mixed-size KPIs)."""
    base_style = {
        "fs": parse_float(elem.attrib.get("font-size"), 14.0),
        "bold": is_bold_weight(elem.attrib.get("font-weight")),
        "rgb": parse_hex_rgb(elem.attrib.get("fill")) or RGBColor(255, 255, 255),
        "latin": primary_font_name(elem.attrib.get("font-family"))[0],
        "ea": primary_font_name(elem.attrib.get("font-family"))[1],
    }

    lines: list[list[dict[str, Any]]] = []
    pending_dy: list[float] = [0.0]

    def append_run(txt: str, style: dict[str, Any], new_line: bool = False) -> None:
        cleaned = _clean_svg_run_text(txt)
        if not cleaned:
            return
        if not lines or new_line:
            lines.append([])
        run_dy = pending_dy[0] if not lines[-1] else 0.0
        if not lines[-1]:
            pending_dy[0] = 0.0
        run_obj = {
            "text": cleaned,
            "fs": style["fs"],
            "bold": style["bold"],
            "rgb": style["rgb"],
            "latin": style["latin"],
            "ea": style["ea"],
            "dy": run_dy,
        }
        lines[-1].append(run_obj)

    def walk(node: etree._Element, parent_style: dict[str, Any], is_root: bool = False) -> None:
        if is_root:
            style = parent_style
            starts_new_line = False
        else:
            dy_val = parse_float(node.attrib.get("dy"), 0.0)
            style = {
                "fs": parse_float(node.attrib.get("font-size"), parent_style["fs"]),
                "bold": is_bold_weight(node.attrib.get("font-weight")) if "font-weight" in node.attrib else parent_style["bold"],
                "rgb": parse_hex_rgb(node.attrib.get("fill")) or parent_style["rgb"],
                "latin": primary_font_name(node.attrib.get("font-family"))[0] if "font-family" in node.attrib else parent_style["latin"],
                "ea": primary_font_name(node.attrib.get("font-family"))[1] if "font-family" in node.attrib else parent_style["ea"],
            }
            starts_new_line = (
                ("dy" in node.attrib and dy_val != 0.0)
                or ("x" in node.attrib and "dy" in node.attrib and len(lines) > 0)
            )
            if starts_new_line:
                lines.append([])
                pending_dy[0] = dy_val

        if node.text:
            append_run(node.text, style, new_line=False)

        for child in node:
            if not (isinstance(child.tag, str) and child.tag.split("}")[-1] == "tspan"):
                continue
            walk(child, style, is_root=False)
            if child.tail:
                append_run(child.tail, style, new_line=False)

        if not is_root and starts_new_line and lines and not lines[-1]:
            lines.pop()
            pending_dy[0] = 0.0

    walk(elem, base_style, is_root=True)
    return [ln for ln in lines if ln]


def detect_pill_pairs(elements: list[tuple[etree._Element, float, float]]) -> dict[int, int]:
    """Pair small badge/pill <rect> elements with their immediately following centered <text> so
    box + text compile into ONE unified native PowerPoint shape."""
    pairs: dict[int, int] = {}
    for i in range(len(elements) - 1):
        r_el, rox, roy = elements[i]
        t_el, tox, toy = elements[i + 1]
        if not (isinstance(r_el.tag, str) and isinstance(t_el.tag, str)):
            continue
        if r_el.tag.split("}")[-1] != "rect" or t_el.tag.split("}")[-1] != "text":
            continue
        rw = parse_float(r_el.attrib.get("width"), 0.0)
        rh = parse_float(r_el.attrib.get("height"), 0.0)
        rx = parse_float(r_el.attrib.get("x"), 0.0) + rox
        ry = parse_float(r_el.attrib.get("y"), 0.0) + roy
        if rh <= 0 or rh > 58 or rw < 24 or rw > 520:
            continue
        anchor = (t_el.attrib.get("text-anchor") or "start").strip()
        if anchor != "middle":
            continue
        tx = parse_float(t_el.attrib.get("x"), -999.0) + tox
        ty = parse_float(t_el.attrib.get("y"), -999.0) + toy
        if abs(tx - (rx + rw / 2.0)) <= 4.0 and (ry <= ty <= ry + rh + 4.0):
            pairs[i] = i + 1
    return pairs


def render_elements_into_container(
    target_shapes: Any,
    elements: list[tuple[etree._Element, float, float]],
    slide: Any,
    svg_path: Path,
    tokens: dict[str, Any] | None,
    clips: dict[str, float],
    grads: dict[str, dict[str, Any]],
    stats: dict[str, int],
    is_root_slide: bool = True,
) -> bool:
    """Compile a flat list of (elem, ox, oy) items into either slide.shapes or grp.shapes."""
    bg_set = False
    pill_pairs = detect_pill_pairs(elements)
    consumed_text_indices = set(pill_pairs.values())

    for idx_el, (elem, ox, oy) in enumerate(elements):
        if idx_el in consumed_text_indices:
            continue
        tag = elem.tag.split("}")[-1]

        if tag == "rect":
            x = parse_float(elem.attrib.get("x"), 0.0) + ox
            y = parse_float(elem.attrib.get("y"), 0.0) + oy
            w = parse_float(elem.attrib.get("width"), 0.0)
            h = parse_float(elem.attrib.get("height"), 0.0)
            if w <= 0 or h <= 0:
                continue
            if is_root_slide and not bg_set and abs(x) < 1 and abs(y) < 1 and w >= 1278 and h >= 718:
                bg_rgb = parse_hex_rgb(elem.attrib.get("fill"))
                if bg_rgb is not None:
                    slide.background.fill.solid()
                    slide.background.fill.fore_color.rgb = bg_rgb
                    bg_set = True
                    continue

            rx = parse_float(elem.attrib.get("rx") or elem.attrib.get("ry"), 0.0)
            stype = MSO_SHAPE.ROUNDED_RECTANGLE if rx > 0.5 else MSO_SHAPE.RECTANGLE
            shp = target_shapes.add_shape(stype, px_in(x), px_in(y), px_in(w), px_in(h))
            if rx > 0.5:
                shp.adjustments[0] = min(0.5, rx / max(min(w, h), 1.0))
            apply_fill_and_stroke(shp, elem, grads)

            if idx_el in pill_pairs:
                t_el, _, _ = elements[pill_pairs[idx_el]]
                lines = extract_text_lines(t_el)
                if lines:
                    tf = shp.text_frame
                    tf.clear()
                    tf.word_wrap = False
                    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
                    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = tf.paragraphs[0]
                    p.alignment = PP_ALIGN.CENTER
                    for r_obj in lines[0]:
                        run = p.add_run()
                        run.text = r_obj["text"]
                        run.font.size = Pt(r_obj["fs"] * PX_TO_PT)
                        run.font.bold = r_obj["bold"]
                        run.font.color.rgb = r_obj["rgb"]
                        set_run_fonts(run, r_obj["latin"], r_obj["ea"])
                    stats["unified_pills"] += 1
            else:
                stats["shapes"] += 1

        elif tag == "circle":
            cx = parse_float(elem.attrib.get("cx"), 0.0) + ox
            cy = parse_float(elem.attrib.get("cy"), 0.0) + oy
            r = parse_float(elem.attrib.get("r"), 0.0)
            if r > 0:
                shp = target_shapes.add_shape(
                    MSO_SHAPE.OVAL, px_in(cx - r), px_in(cy - r), px_in(2 * r), px_in(2 * r)
                )
                apply_fill_and_stroke(shp, elem, grads)
                stats["shapes"] += 1

        elif tag == "ellipse":
            cx = parse_float(elem.attrib.get("cx"), 0.0) + ox
            cy = parse_float(elem.attrib.get("cy"), 0.0) + oy
            rx = parse_float(elem.attrib.get("rx"), 0.0)
            ry = parse_float(elem.attrib.get("ry"), 0.0)
            if rx > 0 and ry > 0:
                shp = target_shapes.add_shape(
                    MSO_SHAPE.OVAL, px_in(cx - rx), px_in(cy - ry), px_in(2 * rx), px_in(2 * ry)
                )
                apply_fill_and_stroke(shp, elem, grads)
                stats["shapes"] += 1

        elif tag == "line":
            x1 = parse_float(elem.attrib.get("x1"), 0.0) + ox
            y1 = parse_float(elem.attrib.get("y1"), 0.0) + oy
            x2 = parse_float(elem.attrib.get("x2"), 0.0) + ox
            y2 = parse_float(elem.attrib.get("y2"), 0.0) + oy
            has_start, has_end = resolve_arrow_flags(elem)
            add_connector_segment(target_shapes, x1, y1, x2, y2, elem, has_start=has_start, has_end=has_end)
            stats["shapes"] += 1

        elif tag == "polyline":
            pts_raw = (elem.attrib.get("points") or "").strip()
            pairs = re.findall(r"([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)", pts_raw)
            pts = [(float(a) + ox, float(b) + oy) for a, b in pairs]
            if len(pts) >= 2:
                fill_rgb = parse_hex_rgb(elem.attrib.get("fill"))
                if fill_rgb is not None and len(pts) >= 3:
                    fb = target_shapes.build_freeform(px_in(pts[0][0]), px_in(pts[0][1]))
                    fb.add_line_segments([(px_in(px), px_in(py)) for px, py in pts[1:]], close=False)
                    shp = fb.convert_to_shape()
                    apply_fill_and_stroke(shp, elem, grads)
                    stats["shapes"] += 1
                else:
                    has_start, has_end = resolve_arrow_flags(elem)
                    for seg_idx in range(len(pts) - 1):
                        seg_start = has_start and (seg_idx == 0)
                        seg_end = has_end and (seg_idx == len(pts) - 2)
                        add_connector_segment(
                            target_shapes,
                            pts[seg_idx][0],
                            pts[seg_idx][1],
                            pts[seg_idx + 1][0],
                            pts[seg_idx + 1][1],
                            elem,
                            has_start=seg_start,
                            has_end=seg_end,
                        )
                        stats["shapes"] += 1

        elif tag == "path":
            pts, is_closed = parse_simple_svg_path(elem.attrib.get("d") or "", ox, oy)
            if len(pts) >= 2:
                fill_rgb = parse_hex_rgb(elem.attrib.get("fill"))
                if (is_closed or fill_rgb is not None) and len(pts) >= 3:
                    fb = target_shapes.build_freeform(px_in(pts[0][0]), px_in(pts[0][1]))
                    fb.add_line_segments([(px_in(px), px_in(py)) for px, py in pts[1:]], close=is_closed)
                    shp = fb.convert_to_shape()
                    apply_fill_and_stroke(shp, elem, grads)
                    stats["shapes"] += 1
                else:
                    has_start, has_end = resolve_arrow_flags(elem)
                    for seg_idx in range(len(pts) - 1):
                        seg_start = has_start and (seg_idx == 0)
                        seg_end = has_end and (seg_idx == len(pts) - 2)
                        add_connector_segment(
                            target_shapes,
                            pts[seg_idx][0],
                            pts[seg_idx][1],
                            pts[seg_idx + 1][0],
                            pts[seg_idx + 1][1],
                            elem,
                            has_start=seg_start,
                            has_end=seg_end,
                        )
                        stats["shapes"] += 1

        elif tag == "polygon":
            if (elem.attrib.get("data-pptx-shape") or "").strip().lower() == "parallelogram":
                px = parse_float(elem.attrib.get("data-x"), 0.0) + ox
                py = parse_float(elem.attrib.get("data-y"), 0.0) + oy
                pw = parse_float(elem.attrib.get("data-w"), 0.0)
                ph = parse_float(elem.attrib.get("data-h"), 0.0)
                pskew = parse_float(elem.attrib.get("data-skew"), 0.0)
                if pw > 0 and ph > 0:
                    shp = target_shapes.add_shape(
                        MSO_SHAPE.PARALLELOGRAM, px_in(px), px_in(py), px_in(pw), px_in(ph)
                    )
                    shp.adjustments[0] = max(0.0, min(1.0, pskew / max(min(pw, ph), 1.0)))
                    apply_fill_and_stroke(shp, elem, grads)
                    stats["shapes"] += 1
                    continue
            pts_raw = (elem.attrib.get("points") or "").strip()
            pairs = re.findall(r"([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)", pts_raw)
            pts = [(float(a) + ox, float(b) + oy) for a, b in pairs]
            if len(pts) >= 3:
                fb = target_shapes.build_freeform(px_in(pts[0][0]), px_in(pts[0][1]))
                fb.add_line_segments([(px_in(px), px_in(py)) for px, py in pts[1:]], close=True)
                shp = fb.convert_to_shape()
                apply_fill_and_stroke(shp, elem, grads)
                stats["shapes"] += 1

        elif tag == "image":
            bx = parse_float(elem.attrib.get("x"), 0.0) + ox
            by = parse_float(elem.attrib.get("y"), 0.0) + oy
            bw = parse_float(elem.attrib.get("width"), 0.0)
            bh = parse_float(elem.attrib.get("height"), 0.0)

            chart_spec_rel = elem.attrib.get("data-chart-spec")
            if chart_spec_rel and is_root_slide:
                spec_path = (svg_path.parent.parent / chart_spec_rel).resolve()
                if not spec_path.exists():
                    spec_path = (svg_path.parent / chart_spec_rel).resolve()
                if add_native_scienceplots_chart(slide, spec_path, tokens, bx, by, bw, bh):
                    stats["native_charts"] += 1
                    continue

            href = elem.attrib.get(f"{{{NS_XLINK}}}href") or elem.attrib.get("href") or ""
            m = DATA_URI_RE.match(href.strip())
            if not m:
                continue
            raw_img = base64.b64decode(m.group(2))
            par = elem.attrib.get("preserveAspectRatio", "xMidYMid meet")
            cm = URL_REF_RE.search(elem.attrib.get("clip-path", ""))
            clip_rx = clips.get(cm.group(1), 0.0) if cm else 0.0
            png_bytes, fx, fy, fw, fh = fit_and_prepare_image(raw_img, bx, by, bw, bh, par, clip_rx)
            target_shapes.add_picture(
                io.BytesIO(png_bytes), px_in(fx), px_in(fy), width=px_in(fw), height=px_in(fh)
            )
            stats["pictures"] += 1

        elif tag == "text":
            tx = parse_float(elem.attrib.get("x"), 0.0) + ox
            ty = parse_float(elem.attrib.get("y"), 0.0) + oy
            fs = parse_float(elem.attrib.get("font-size"), 14.0)
            anchor = (elem.attrib.get("text-anchor") or "start").strip()
            flow = (elem.attrib.get("data-flow") or "").strip().lower()
            explicit_w = parse_float(elem.attrib.get("data-box-w"), 0.0)

            lines = extract_text_lines(elem)
            if not lines:
                continue

            line_widths = [
                sum(estimate_text_width_px(r["text"], r["fs"]) for r in ln)
                for ln in lines
            ]
            max_w = max(line_widths) if line_widths else 60.0
            first_line_fs = max((r["fs"] for r in lines[0]), default=fs)
            last_line_fs = max((r["fs"] for r in lines[-1]), default=fs)
            line_step = lines[1][0]["dy"] if len(lines) > 1 and lines[1][0]["dy"] > 0 else first_line_fs * 1.45
            box_h = max(first_line_fs * 1.45, (len(lines) - 1) * line_step + last_line_fs * 1.5)
            box_w = explicit_w if explicit_w > 0 else min(SLIDE_W_PX - 16.0, max(max_w + 28.0, 56.0))

            if anchor == "middle":
                left = max(4.0, tx - box_w / 2.0)
                align = PP_ALIGN.CENTER
            elif anchor == "end":
                left = max(4.0, tx - box_w)
                align = PP_ALIGN.RIGHT
            else:
                left = max(4.0, tx)
                align = PP_ALIGN.LEFT
            if left + box_w > SLIDE_W_PX - 4.0:
                box_w = max(24.0, SLIDE_W_PX - 4.0 - left)

            top = max(2.0, ty - first_line_fs * 0.96)
            tb = target_shapes.add_textbox(px_in(left), px_in(top), px_in(box_w), px_in(box_h))
            tf = tb.text_frame
            tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
            tf.vertical_anchor = MSO_ANCHOR.TOP

            if flow == "paragraph" and len(lines) > 1:
                tf.word_wrap = True
                p = tf.paragraphs[0]
                p.alignment = align
                p.space_before = Pt(0)
                p.space_after = Pt(0)
                if line_step > 0:
                    p.line_spacing = Pt(line_step * PX_TO_PT)
                for ln in lines:
                    for r_obj in ln:
                        run = p.add_run()
                        run.text = r_obj["text"]
                        run.font.size = Pt(r_obj["fs"] * PX_TO_PT)
                        run.font.bold = r_obj["bold"]
                        run.font.color.rgb = r_obj["rgb"]
                        set_run_fonts(run, r_obj["latin"], r_obj["ea"])
            else:
                tf.word_wrap = explicit_w > 0 or len(lines) > 1
                for idx_l, ln in enumerate(lines):
                    p = tf.paragraphs[0] if idx_l == 0 else tf.add_paragraph()
                    p.alignment = align
                    p.space_before = Pt(0)
                    p.space_after = Pt(0)
                    if len(lines) > 1 and line_step > 0:
                        p.line_spacing = Pt(line_step * PX_TO_PT)
                    for r_obj in ln:
                        run = p.add_run()
                        run.text = r_obj["text"]
                        run.font.size = Pt(r_obj["fs"] * PX_TO_PT)
                        run.font.bold = r_obj["bold"]
                        run.font.color.rgb = r_obj["rgb"]
                        set_run_fonts(run, r_obj["latin"], r_obj["ea"])

            stats["textboxes"] += 1

    return bg_set


def sync_group_bounds(grp: Any) -> None:
    """Ensure <p:grpSpPr><a:xfrm> covers all child shapes (python-pptx build_freeform skips updating group xfrm)."""
    children = list(grp.shapes)
    if not children:
        return
    min_x = min(s.left for s in children)
    min_y = min(s.top for s in children)
    max_x = max(s.left + s.width for s in children)
    max_y = max(s.top + s.height for s in children)
    w = max(1, max_x - min_x)
    h = max(1, max_y - min_y)
    xfrm = grp._element.grpSpPr.find(f"{{{NS_A}}}xfrm")
    if xfrm is None:
        return
    for tag, xval, yval, wval, hval in (
        ("off", min_x, min_y, None, None),
        ("ext", None, None, w, h),
        ("chOff", min_x, min_y, None, None),
        ("chExt", None, None, w, h),
    ):
        el = xfrm.find(f"{{{NS_A}}}{tag}")
        if el is None:
            el = etree.SubElement(xfrm, f"{{{NS_A}}}{tag}")
        if xval is not None:
            el.set("x", str(int(xval)))
            el.set("y", str(int(yval)))
        if wval is not None:
            el.set("cx", str(int(wval)))
            el.set("cy", str(int(hval)))


def build_native_slide_from_svg(
    slide: Any,
    svg_path: Path,
    tokens: dict[str, Any] | None = None,
) -> dict[str, int]:
    root = etree.fromstring(svg_path.read_bytes())
    clips, grads = parse_defs(root)
    stats = {"shapes": 0, "groups": 0, "unified_pills": 0, "textboxes": 0, "pictures": 0, "native_charts": 0}

    # Build paint-order blocks: either ("elem", (el, ox, oy)) or ("group", group_id, [(el, ox, oy), ...])
    # Adjacent non-grouped elements are batched so detect_pill_pairs works seamlessly across top-level layers.
    commands: list[tuple[Any, ...]] = []

    def collect_group_leaves(parent: etree._Element, ox: float, oy: float, out: list[tuple[etree._Element, float, float]]) -> None:
        for elem in parent:
            if not isinstance(elem.tag, str):
                continue
            tag = elem.tag.split("}")[-1]
            if tag in ("defs", "title", "desc", "metadata"):
                continue
            dx, dy = parse_translate(elem.attrib.get("transform"))
            if tag == "g":
                collect_group_leaves(elem, ox + dx, oy + dy, out)
            else:
                out.append((elem, ox + dx, oy + dy))

    def collect_top(parent: etree._Element, ox: float = 0.0, oy: float = 0.0) -> None:
        for elem in parent:
            if not isinstance(elem.tag, str):
                continue
            tag = elem.tag.split("}")[-1]
            if tag in ("defs", "title", "desc", "metadata"):
                continue
            dx, dy = parse_translate(elem.attrib.get("transform"))
            nox, noy = ox + dx, oy + dy
            if tag == "g":
                if (elem.attrib.get("data-pptx-group") or "").strip().lower() == "true":
                    leaves: list[tuple[etree._Element, float, float]] = []
                    collect_group_leaves(elem, nox, noy, leaves)
                    if leaves:
                        commands.append(("group", elem.attrib.get("id") or "", leaves))
                else:
                    collect_top(elem, nox, noy)
            else:
                if commands and commands[-1][0] == "batch":
                    commands[-1][1].append((elem, nox, noy))
                else:
                    commands.append(("batch", [(elem, nox, noy)]))

    collect_top(root)
    bg_done = False
    for cmd in commands:
        if cmd[0] == "batch":
            used_bg = render_elements_into_container(
                slide.shapes, cmd[1], slide, svg_path, tokens, clips, grads, stats, is_root_slide=(not bg_done)
            )
            if used_bg:
                bg_done = True
        else:
            _, gid, leaves = cmd
            grp = slide.shapes.add_group_shape()
            if gid:
                grp.name = gid
            render_elements_into_container(
                grp.shapes, leaves, slide, svg_path, tokens, clips, grads, stats, is_root_slide=False
            )
            sync_group_bounds(grp)
            stats["groups"] += 1

    return stats


def split_svg_and_embedded_images(svg_path: Path) -> tuple[bytes, list[dict[str, Any]]]:
    raw = svg_path.read_bytes()
    root = etree.fromstring(raw)
    clean_root = copy.deepcopy(root)
    clips, _ = parse_defs(clean_root)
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
        cm = URL_REF_RE.search(el.attrib.get("clip-path", ""))
        clip_rx = clips.get(cm.group(1), 0.0) if cm else 0.0

        png_bytes, fx, fy, fw, fh = fit_and_prepare_image(raw_img, bx, by, bw, bh, par, clip_rx)
        extracted.append(
            {
                "png_bytes": png_bytes,
                "x_in": fx * PX_TO_IN,
                "y_in": fy * PX_TO_IN,
                "w_in": fw * PX_TO_IN,
                "h_in": fh * PX_TO_IN,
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


def main() -> None:
    parser = argparse.ArgumentParser(description="Build 16:9 editable PPTX from 1280x720 slide SVGs")
    parser.add_argument("--slides", type=Path, required=True)
    parser.add_argument("--tokens", type=Path, default=None, help="05_design_tokens.json for native chart styling")
    parser.add_argument("--rendered", type=Path, default=None, help="Rendered PNG dir (required only for --mode svg)")
    parser.add_argument("--outline", type=Path, default=None, help="Optional 02_outline.json for speaker notes")
    parser.add_argument("--mode", choices=["native", "svg"], default="native")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    svg_files = sorted(args.slides.glob("*.svg"))
    if not svg_files:
        print(f"No SVG slides found in {args.slides}", file=sys.stderr)
        sys.exit(2)

    tokens = json.loads(args.tokens.read_text(encoding="utf-8")) if (args.tokens and args.tokens.exists()) else None
    notes = load_speaker_notes(args.outline)
    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W_IN)
    prs.slide_height = Inches(SLIDE_H_IN)
    blank_layout = prs.slide_layouts[6]

    totals = {"shapes": 0, "groups": 0, "unified_pills": 0, "textboxes": 0, "pictures": 0, "native_charts": 0}
    for idx, svg_file in enumerate(svg_files, start=1):
        slide = prs.slides.add_slide(blank_layout)
        if args.mode == "native":
            st = build_native_slide_from_svg(slide, svg_file, tokens=tokens)
            for k in totals:
                totals[k] += st[k]
        else:
            if not args.rendered:
                raise ValueError("--rendered is required when using --mode svg")
            png_file = args.rendered / f"{svg_file.stem}.png"
            clean_svg_bytes, embedded_imgs = split_svg_and_embedded_images(svg_file)
            base_pic = slide.shapes.add_picture(
                str(png_file), 0, 0, width=prs.slide_width, height=prs.slide_height
            )
            attach_svg_blip(slide, base_pic, clean_svg_bytes, idx)
            for img_spec in embedded_imgs:
                slide.shapes.add_picture(
                    io.BytesIO(img_spec["png_bytes"]),
                    Inches(img_spec["x_in"]),
                    Inches(img_spec["y_in"]),
                    width=Inches(img_spec["w_in"]),
                    height=Inches(img_spec["h_in"]),
                )
                totals["pictures"] += 1

        if idx - 1 < len(notes) and notes[idx - 1]:
            slide.notes_slide.notes_text_frame.text = notes[idx - 1]

    args.out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(args.out))

    with zipfile.ZipFile(args.out, "r") as zf:
        slide_count = len([n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")])

    if args.mode == "native":
        print(
            f"Built NATIVE EDITABLE PPTX -> {args.out} | slides={slide_count} | "
            f"shapes={totals['shapes']} | groups={totals['groups']} | unified_pills={totals['unified_pills']} | "
            f"textboxes={totals['textboxes']} | native_charts={totals['native_charts']} | "
            f"pictures={totals['pictures']}"
        )
    else:
        print(f"Built SVG-BLIP PPTX -> {args.out} | slides={slide_count} | extracted_pictures={totals['pictures']}")


if __name__ == "__main__":
    main()
