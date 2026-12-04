# PEMFC Paper Figure — 5-Round Visual Critique Log

## Round 1 (Macro Skeleton & Anti-Collision)
- **Scores**: `skeleton_balance=4.2`, `arrow_anti_collision=2.6`, `typography_clarity=3.7`, `depth_color_harmony=4.5` (`ready_for_pptx=false`)
- **Fixes Applied**:
  - `sub_inputs`: Standardized `bh=104, gap=14`; moved text up and isolated sparkline polylines inside dedicated white frames `[iy+58..iy+94]`.
  - `sub_physics`: Bumped STIX `render_expr` to `fontsize=28`, widened middle decomposition boxes `134 -> 148` (`15px`), closed right converging arrow gap to `x=504`.
  - `sub_tensor_attn`: Unified bottom label baseline (`y=254` / `y=274`) across all 4 columns and tightened arrow gaps (`106->144`, `222->266`, `->458`).
  - `sub_output`: Moved `"10% EOL 红线"` to non-colliding left side (`x=42, y=246`), added dashed window divider at `x=154`, bumped micro-labels to `13px`.
  - `slide_01`: Straightened input arrows (`y=199`, `y=476`), separated vertical bus channels (`x=936` vs `x=950`), redirected `"剔除"` stub downward (`y=540->574`) with label cleanly above at `y=528`.

## Round 2 (Arrow Routing, Typography & Depth Verification — Early Convergence)
- **Scores**: `skeleton_balance=4.9`, `arrow_anti_collision=4.9`, `typography_clarity=4.85`, `depth_color_harmony=4.9` (`ready_for_pptx=true`)
- **Verification**: All 4 independent sub-figures (`sub_inputs`, `sub_physics`, `sub_tensor_attn`, `sub_output`) and composed `slide_01.png` passed strict review (`>= 4.8/5` across all 4 dimensions).
- **Final Micro-Polish**: Unified vertical arrow tip contact in `sub_output` (`y2=150`, `y2=338`) prior to one-time native PPTX compilation and PowerPoint COM visual QA.
