"""AGY `run_workflow` script for multi-step editable paper main figures.

Designed for Neon Orchestrator + Opus Visual Critic:
  - Phase 1: Paper Architecture Blueprint (select archetype, split into sub-figures)
  - Phase 2: Parallel Sub-Figure SVG/PNG Generation (isolated check per sub-figure)
  - Phase 3: Master Composition + Static Audit & Telemetry
  - Phase 4: Up to 5-Round Visual Critique Loop (preview-stage iterative refinement)
  - Phase 5: Final One-Time Native PPTX Compilation + PowerPoint COM Visual QA

Run inside Antigravity via `run_workflow` (set active conversation model to Opus for
Opus visual critique with `critic_model="inherit"`, or pass Args overrides).
"""

import json
from pathlib import Path

paper_summary = args.get("paper_summary", "PEMFC voltage degradation prediction combining electrochemical polarization physics and multi-scale temporal attention.")
work_dir = Path(args.get("work_dir", str(Path.cwd() / "paper_figure_out")))
theme_id = args.get("theme", "academic-nature")
critic_model = args.get("critic_model", "inherit")  # Use "inherit" when conversation runs on Opus
max_rounds = min(int(args.get("max_rounds", 5)), 5)

repo_root = Path(WORKSPACES[0]) if WORKSPACES else Path.cwd()
scripts_dir = repo_root / "skills" / "ppt-agent" / "scripts"

phase("Phase 1 · Paper Figure Blueprint")
blueprint = await agent(
    f"""You are the Lead Scientific Figure Architect.
Analyze the following research description and design a 1280x720 publication-grade editable Figure 1 blueprint:
{paper_summary}

Choose the best combination from the 4 archetypes in skills/paper-figure/references/paper-figure-guide.md
(isometric layers, dashed swimlanes, 3D blocks, 2.5D tensor stacks + FC nodes).
Decompose the figure into 3-5 independent modular sub-figures so each sub-figure can be rendered and verified alone before composition.
Return structured JSON with theme='{theme_id}'.""",
    role="Figure Architect",
    model="inherit",
    schema={
        "type": "object",
        "properties": {
            "figure_title": {"type": "string"},
            "archetype": {"type": "string"},
            "sub_figures": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "purpose": {"type": "string"},
                        "w": {"type": "integer"},
                        "h": {"type": "integer"},
                        "x": {"type": "integer"},
                        "y": {"type": "integer"},
                    },
                    "required": ["name", "purpose", "w", "h", "x", "y"],
                },
            },
            "cross_connections": {"type": "array", "items": {"type": "string"}},
            "legend_items": {"type": "array", "items": {"type": "string"}},
        },
        "required": ["figure_title", "archetype", "sub_figures"],
    },
)
log("Blueprint:", json.dumps(blueprint, ensure_ascii=False))

phase("Phase 2 · Parallel Sub-Figure Build & Preview")
sub_jobs = await parallel(
    blueprint["sub_figures"],
    lambda sf: agent(
        f"""Build modular sub-figure '{sf['name']}' ({sf['w']}x{sf['h']}) for '{blueprint['figure_title']}' using FigureKit.
Purpose: {sf['purpose']}
Theme: {theme_id}
Output directory: {work_dir}
Write/update Python helper to emit sub_figures/sub_{sf['name']}.svg and render rendered/sub_{sf['name']}.png via FigureKit.save_subfigure.
Inspect rendered/sub_{sf['name']}.png with read_file to ensure zero text clipping inside the sub-figure.""",
        role=f"Build sub_{sf['name']}",
        model="inherit",
        schema={"type": "string"},
    ),
)
log("Sub-figures built:", len(sub_jobs))

phase("Phase 3 · Master Composition & Static/Render QA")
await agent(
    f"""Compose all sub-figures into {work_dir}/slides/slide_01.svg using FigureKit.compose_master with <g transform="translate(x, y)">,
add cross-module arrows ({blueprint.get('cross_connections', [])}) and legend ({blueprint.get('legend_items', [])}).
Then run:
1) python {scripts_dir}/audit_svg.py --slides {work_dir}/slides --theme {theme_id} --strict-audience --out {work_dir}/qa_static.json
2) python {scripts_dir}/render_and_qa.py --slides {work_dir}/slides --assets {work_dir}/assets --theme {theme_id} --out-dir {work_dir}/rendered --report {work_dir}/qa_report.json""",
    role="Compose Master SVG",
    model="inherit",
    schema={"type": "string"},
)

phase("Phase 4 · 5-Round Visual Critique Loop (Preview Stage)")
critic = agent(
    f"""You are the Opus Visual Critic for publication figures.
Evaluate rendered sub-figures ({work_dir}/rendered/sub_*.png) and master preview ({work_dir}/rendered/slide_01.png)
strictly against skills/paper-figure/references/paper-figure-guide.md.""",
    role="Opus Visual Critic",
    model=critic_model,
)

critique_schema = {
    "type": "object",
    "properties": {
        "round": {"type": "integer"},
        "focus": {"type": "string"},
        "scores": {
            "type": "object",
            "properties": {
                "skeleton_balance": {"type": "number"},
                "arrow_anti_collision": {"type": "number"},
                "typography_clarity": {"type": "number"},
                "depth_color_harmony": {"type": "number"},
            },
            "required": ["skeleton_balance", "arrow_anti_collision", "typography_clarity", "depth_color_harmony"],
        },
        "ready_for_pptx": {"type": "boolean"},
        "patches": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["round", "focus", "scores", "ready_for_pptx", "patches"],
}

round_focuses = [
    "Round 1: Macro skeleton, sub-figure proportions, and outer margins",
    "Round 2: Arrow routing, arrowhead attachment, and zero line-text collision",
    "Round 3: Font legibility, dimension labels, and zero truncation/orphans",
    "Round 4: 2.5D tensor depth, dashed swimlane hierarchy, and color weight",
    "Round 5: Final 1-2px alignment micro-polish and legend completeness",
]

for r_idx in range(1, max_rounds + 1):
    focus = round_focuses[r_idx - 1]
    review = await critic(
        f"""Conduct {focus}.
Use read_file on {work_dir}/rendered/slide_01.png, all {work_dir}/rendered/sub_*.png, {work_dir}/qa_static.json, and {work_dir}/qa_report.json.
Report exact scores (1-5) and concrete coordinate/font/arrow patches if any dimension < 4.8 or any defect remains.""",
        schema=critique_schema,
    )
    log(f"Critique {focus}:", json.dumps(review, ensure_ascii=False))
    min_score = min(review["scores"].values())
    if review["ready_for_pptx"] and min_score >= 4.8 and not review["patches"]:
        log(f"Converged at round {r_idx} with min_score={min_score}")
        break
    await agent(
        f"""Apply Round {r_idx} patches to the figure builder script and re-run sub-figure + master preview rendering, audit_svg.py, and render_and_qa.py:
Patches: {json.dumps(review['patches'], ensure_ascii=False)}""",
        role=f"Apply Round {r_idx} Patches",
        model="inherit",
        schema={"type": "string"},
    )

del critic

phase("Phase 5 · Final Native PPTX Export & PowerPoint COM QA")
final_report = await agent(
    f"""Run final one-time native PPTX compilation and PowerPoint COM visual verification:
1) python {scripts_dir}/build_pptx.py --slides {work_dir}/slides --tokens {work_dir}/05_design_tokens.json --out {work_dir}/figure1_editable.pptx
2) python {scripts_dir}/verify_pptx_visual.py --pptx {work_dir}/figure1_editable.pptx --theme {theme_id} --out-dir {work_dir}/rendered_pptx --report {work_dir}/qa_pptx.json
Inspect {work_dir}/rendered_pptx/slide_01.png with read_file to confirm full WYSIWYG parity.""",
    role="Final PPTX & COM Verify",
    model="inherit",
    schema={"type": "string"},
)
log("Final Output:", final_report)
