#!/usr/bin/env python3
"""Render the FINAL .pptx directly through local WPS / PowerPoint COM (on a temp copy)
or LibreOffice, then run Color Harmony QA so there is ZERO blind spot between SVG and PPTX.

Usage:
    python verify_pptx_visual.py --pptx deck.pptx --theme tech-dark --out-dir rendered_pptx/ --report qa_pptx.json
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from palette_engine import audit_image_harmony, get_theme


def export_via_com(pptx_copy: Path, out_dir: Path) -> tuple[str, list[Path]]:
    import pythoncom
    import win32com.client

    pythoncom.CoInitialize()
    app = None
    pres = None
    backend_name = ""
    try:
        for prog_id, label in [
            ("PowerPoint.Application", "PowerPoint COM"),
            ("Kwpp.Application", "WPS Presentation COM"),
            ("KWPP.Application", "WPS Presentation COM"),
        ]:
            try:
                app = win32com.client.DispatchEx(prog_id)
                backend_name = label
                break
            except Exception:
                app = None
        if app is None:
            raise RuntimeError("Neither PowerPoint COM nor WPS COM could be instantiated.")

        try:
            app.Visible = 1
        except Exception:
            pass
        # Open read-only without stealing window if supported
        pres = app.Presentations.Open(str(pptx_copy.resolve()), True, False, False)
        out_dir.mkdir(parents=True, exist_ok=True)
        # Export each slide to 1920x1080 PNG
        exported: list[Path] = []
        for idx in range(1, pres.Slides.Count + 1):
            slide = pres.Slides.Item(idx)
            png_path = (out_dir / f"slide_{idx:02d}.png").resolve()
            slide.Export(str(png_path), "PNG", 1920, 1080)
            if png_path.exists():
                exported.append(png_path)
        return backend_name, exported
    finally:
        if pres is not None:
            try:
                pres.Close()
            except Exception:
                pass
        if app is not None:
            try:
                app.Quit()
            except Exception:
                pass
        pythoncom.CoUninitialize()


def export_via_libreoffice(pptx_copy: Path, out_dir: Path) -> tuple[str, list[Path]]:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise RuntimeError("LibreOffice not found.")
    import fitz  # PyMuPDF

    with tempfile.TemporaryDirectory(prefix="ppt_lo_") as td:
        cmd = [soffice, "--headless", "--convert-to", "pdf", "--outdir", td, str(pptx_copy)]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        pdfs = list(Path(td).glob("*.pdf"))
        if proc.returncode != 0 or not pdfs:
            raise RuntimeError(f"LibreOffice PDF conversion failed: {proc.stderr[:300]}")
        out_dir.mkdir(parents=True, exist_ok=True)
        doc = fitz.open(str(pdfs[0]))
        exported: list[Path] = []
        for idx, page in enumerate(doc, start=1):
            pix = page.get_pixmap(dpi=150)
            png_path = out_dir / f"slide_{idx:02d}.png"
            pix.save(str(png_path))
            exported.append(png_path)
        doc.close()
        return "LibreOffice+PyMuPDF", exported


def main() -> None:
    parser = argparse.ArgumentParser(description="Verify real PPTX visual rendering via WPS/PowerPoint COM")
    parser.add_argument("--pptx", type=Path, required=True)
    parser.add_argument("--theme", required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--report", type=Path, default=None)
    parser.add_argument("--themes", type=Path, default=None)
    args = parser.parse_args()

    if not args.pptx.exists():
        print(f"PPTX not found: {args.pptx}", file=sys.stderr)
        sys.exit(2)

    theme = get_theme(args.theme, args.themes)

    # Always operate on a temp copy so an open WPS/PowerPoint user file is never locked!
    with tempfile.TemporaryDirectory(prefix="ppt_agent_verify_") as tmpdir:
        pptx_copy = Path(tmpdir) / args.pptx.name
        shutil.copy2(args.pptx, pptx_copy)

        backend = ""
        exported: list[Path] = []
        errors: list[str] = []
        for fn in (export_via_com, export_via_libreoffice):
            try:
                backend, exported = fn(pptx_copy, args.out_dir)
                if exported:
                    break
            except Exception as exc:
                errors.append(f"{fn.__name__}: {exc}")

    if not exported:
        print("WARN: Could not export PPTX via COM or LibreOffice:")
        for e in errors:
            print(f"  - {e}")
        sys.exit(2)

    print(f"Exported {len(exported)} real PPTX slides via {backend} -> {args.out_dir}")
    audits: list[dict[str, Any]] = []
    for png in exported:
        res = audit_image_harmony(png, theme, slot_bg=theme["tokens"]["canvas_bg"])
        audits.append(res)
        print(
            f"  [PPTX-REAL] {png.name} | [{res['status']}] "
            f"harmony={res['harmony_score']}/100 (ΔE={res['weighted_delta_e']})"
        )

    failed = [a for a in audits if a["status"] == "FAIL"]
    overall = "FAIL" if failed else "PASS"
    report = {
        "pptx": str(args.pptx),
        "theme": args.theme,
        "backend": backend,
        "overall": overall,
        "slides": audits,
    }
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"\nReal PPTX Visual QA Overall: {overall}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
