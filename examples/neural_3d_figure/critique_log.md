# Neural 3D/2.5D Architecture Figure — Critique Log

## Round 1 (Anti-Collision, Softmax Label-Bar Fit & Depth Polish)
- **Scores**: `skeleton_balance=3`, `arrow_anti_collision=3`, `typography_clarity=2`, `depth_color_harmony=4` (`ready_for_pptx=false`)
- **Fixes Applied**:
  - `figure_kit.py`: Upgraded `prob_bars(...)` to dynamically compute `label_w` via `estimate_width` so long bilingual class names never collide with bars; centered nested `MaxPool` inner cuboid (`+1.5` instead of `+4.0`).
  - `sub_3d_cuboids`: Shifted all 3D cuboids & arrows down (`y=137`) so `3 ch`, `MaxPool1`, `d=512` `top_label`s stay `>= 10px` clear below the swimlane title.
  - `sub_25d_pipeline`: Tightened FC dense-link gaps to `64px` and widened `prob_bars` (`x=740, w=444`) so `"Class 1 (正常工况)"` .. `"Class K (膜干告警)"` render with generous clearance before tracks.

## Round 2 (Full Convergence)
- **Scores**: `skeleton_balance=5`, `arrow_anti_collision=5`, `typography_clarity=5`, `depth_color_harmony=5` (`ready_for_pptx=true`)
- **Verification**: Panel A top labels, Panel B Softmax labels, nested MaxPool depth, and 2.5D stacked tensors all verified crisp (`0 fail, 0 warn`, harmony `97.8/100`). Approved for native PPTX compilation & COM visual QA.
