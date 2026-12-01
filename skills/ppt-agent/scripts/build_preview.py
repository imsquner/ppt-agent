#!/usr/bin/env python3
"""Build a self-contained interactive HTML deck viewer with Design Token swatch inspector.

Usage:
    python build_preview.py --slides slides/ --tokens 05_design_tokens.json --out preview.html
"""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build interactive offline HTML presentation preview")
    parser.add_argument("--slides", type=Path, required=True)
    parser.add_argument("--tokens", type=Path, required=True, help="05_design_tokens.json")
    parser.add_argument("--wireframe", type=Path, default=None, help="Optional 04_storyboard_wireframe.html link")
    parser.add_argument("--title", default=None)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    svg_files = sorted(args.slides.glob("*.svg"))
    if not svg_files:
        print(f"No SVG slides found in {args.slides}", file=sys.stderr)
        sys.exit(2)

    tokens_data = json.loads(args.tokens.read_text(encoding="utf-8"))
    tok = tokens_data["tokens"]
    cycle = tokens_data.get("chart_cycle", [])
    deck_title = args.title or f"PPT Agent Preview — {tokens_data.get('name', tokens_data.get('id', 'Deck'))}"

    slides_html = []
    thumbs_html = []
    for i, sf in enumerate(svg_files):
        raw_svg = sf.read_text(encoding="utf-8")
        slides_html.append(
            f'<div class="slide-frame{" active" if i == 0 else ""}" data-idx="{i}">{raw_svg}</div>'
        )
        thumbs_html.append(
            f'<button class="thumb{" active" if i == 0 else ""}" data-idx="{i}" onclick="go({i})">'
            f'<div class="thumb-svg">{raw_svg}</div>'
            f'<div class="thumb-label">{i+1:02d} · {html.escape(sf.stem)}</div></button>'
        )

    swatch_items = []
    for k, v in tok.items():
        swatch_items.append(
            f'<div class="swatch"><span class="dot" style="background:{v}"></span>'
            f'<code>{html.escape(k)}</code><span class="hex">{html.escape(v)}</span></div>'
        )
    cycle_items = [
        f'<div class="swatch"><span class="dot" style="background:{c}"></span>'
        f'<code>chart[{i}]</code><span class="hex">{html.escape(c)}</span></div>'
        for i, c in enumerate(cycle)
    ]

    wf_btn = ""
    if args.wireframe and args.wireframe.exists():
        rel_wf = args.wireframe.name
        wf_btn = f'<a class="btn" href="{html.escape(rel_wf)}" target="_blank">线框策划稿</a>'

    doc = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(deck_title)}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: 'Microsoft YaHei', 'Noto Sans SC', 'Segoe UI', sans-serif;
    background: #090c14; color: #e2e8f0;
    height: 100vh; display: flex; flex-direction: column; overflow: hidden;
  }}
  header {{
    height: 50px; padding: 0 20px; background: #111827; border-bottom: 1px solid #1f2937;
    display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-shrink: 0;
  }}
  .brand {{ font-size: 14px; font-weight: 600; display: flex; align-items: center; gap: 10px; }}
  .pill {{
    font-size: 11px; padding: 3px 9px; border-radius: 999px;
    background: {tok['accent_primary']}22; color: {tok['accent_primary']};
    border: 1px solid {tok['accent_primary']}55;
  }}
  .controls {{ display: flex; align-items: center; gap: 8px; }}
  .btn {{
    background: #1f2937; color: #e2e8f0; border: 1px solid #374151;
    border-radius: 7px; padding: 5px 11px; font-size: 12px; cursor: pointer;
    text-decoration: none; transition: background .15s;
  }}
  .btn:hover {{ background: #374151; }}
  .counter {{ font-size: 12px; color: #94a3b8; min-width: 56px; text-align: center; font-variant-numeric: tabular-nums; }}
  main {{ flex: 1; position: relative; display: flex; align-items: center; justify-content: center; padding: 18px; overflow: hidden; }}
  .stage {{
    width: min(100%, calc((100vh - 96px) * 16 / 9));
    aspect-ratio: 16 / 9; position: relative;
    box-shadow: 0 24px 64px rgba(0,0,0,.55); border-radius: 10px; overflow: hidden;
  }}
  .slide-frame {{ position: absolute; inset: 0; display: none; }}
  .slide-frame.active {{ display: block; }}
  .slide-frame svg {{ width: 100%; height: 100%; display: block; }}
  .grid-overlay {{
    position: absolute; inset: 0; background: #090c14f5; padding: 28px;
    display: none; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 18px; overflow-y: auto; z-index: 20;
  }}
  .grid-overlay.open {{ display: grid; }}
  .thumb {{
    background: #111827; border: 2px solid #1f2937; border-radius: 10px;
    padding: 8px; cursor: pointer; text-align: left; color: #cbd5e1;
  }}
  .thumb.active {{ border-color: {tok['accent_primary']}; }}
  .thumb-svg {{ width: 100%; aspect-ratio: 16/9; overflow: hidden; border-radius: 6px; }}
  .thumb-svg svg {{ width: 100%; height: 100%; display: block; }}
  .thumb-label {{ font-size: 12px; margin-top: 6px; }}
  .drawer {{
    position: fixed; top: 50px; right: 0; bottom: 0; width: 320px;
    background: #111827; border-left: 1px solid #1f2937; padding: 16px;
    overflow-y: auto; transform: translateX(100%); transition: transform .2s ease; z-index: 30;
  }}
  .drawer.open {{ transform: translateX(0); }}
  .drawer h3 {{ font-size: 13px; color: #94a3b8; margin: 12px 0 8px; text-transform: uppercase; letter-spacing: .04em; }}
  .swatch {{ display: flex; align-items: center; gap: 8px; padding: 4px 0; font-size: 12px; }}
  .swatch .dot {{ width: 16px; height: 16px; border-radius: 4px; border: 1px solid #ffffff33; flex-shrink: 0; }}
  .swatch code {{ flex: 1; color: #e2e8f0; font-family: Consolas, monospace; }}
  .swatch .hex {{ color: #94a3b8; font-family: Consolas, monospace; }}
</style>
</head>
<body>
<header>
  <div class="brand">
    <span>{html.escape(deck_title)}</span>
    <span class="pill">{html.escape(tokens_data.get('id', ''))} · SciencePlots:{html.escape(tokens_data.get('scienceplots_cycle', ''))}</span>
  </div>
  <div class="controls">
    <button class="btn" onclick="prev()">← 上一页</button>
    <span class="counter" id="counter">1 / {len(svg_files)}</span>
    <button class="btn" onclick="next()">下一页 →</button>
    <button class="btn" onclick="toggleGrid()">总览 (G)</button>
    <button class="btn" onclick="togglePalette()">色板 (P)</button>
    {wf_btn}
    <button class="btn" onclick="toggleFS()">全屏 (F)</button>
  </div>
</header>
<main>
  <div class="stage" id="stage">{''.join(slides_html)}</div>
  <div class="grid-overlay" id="grid">{''.join(thumbs_html)}</div>
</main>
<aside class="drawer" id="drawer">
  <h3>Theme Tokens ({html.escape(tokens_data.get('name', ''))})</h3>
  {''.join(swatch_items)}
  <h3>SciencePlots Chart Cycle</h3>
  {''.join(cycle_items)}
</aside>
<script>
  const frames = [...document.querySelectorAll('.slide-frame')];
  const thumbs = [...document.querySelectorAll('.thumb')];
  const counter = document.getElementById('counter');
  const grid = document.getElementById('grid');
  const drawer = document.getElementById('drawer');
  let cur = 0;
  function go(i) {{
    cur = (i + frames.length) % frames.length;
    frames.forEach((f, idx) => f.classList.toggle('active', idx === cur));
    thumbs.forEach((t, idx) => t.classList.toggle('active', idx === cur));
    counter.textContent = (cur + 1) + ' / ' + frames.length;
    grid.classList.remove('open');
  }}
  function next() {{ go(cur + 1); }}
  function prev() {{ go(cur - 1); }}
  function toggleGrid() {{ grid.classList.toggle('open'); }}
  function togglePalette() {{ drawer.classList.toggle('open'); }}
  function toggleFS() {{
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  }}
  document.addEventListener('keydown', e => {{
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown') {{ e.preventDefault(); next(); }}
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{ e.preventDefault(); prev(); }}
    else if (e.key.toLowerCase() === 'g') toggleGrid();
    else if (e.key.toLowerCase() === 'p') togglePalette();
    else if (e.key.toLowerCase() === 'f') toggleFS();
    else if (e.key === 'Escape') {{ grid.classList.remove('open'); drawer.classList.remove('open'); }}
  }});
</script>
</body>
</html>
"""
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(doc, encoding="utf-8")
    print(f"Built interactive HTML preview -> {args.out} ({len(svg_files)} slides)")


if __name__ == "__main__":
    main()
