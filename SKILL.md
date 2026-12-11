---
name: medical-dl-illustrator-figure
description: >-
  Design, draw, and visually audit publication-ready deep learning, medical image analysis,
  vision-language, and remote-sensing model framework diagrams and quantitative multi-panel figures
  directly inside local desktop Adobe Illustrator (.ai + vector .pdf + high-res .png) via Python,
  Windows COM, and ExtendScript. Activate whenever the user asks to draw paper framework figures,
  neural network architecture diagrams, or scientific figures using local Adobe Illustrator, or
  complains that an existing figure looks text-heavy or AI-generated.
---

# Medical & Deep Learning Paper Figures via Local Adobe Illustrator

Generates **100% native, layered, grouped, editable Adobe Illustrator (`.ai`)** scientific figures (alongside vector `.pdf` and high-resolution `.png` previews) grounded in real experimental data/slices and top-venue visual grammar (*Pattern Recognition*, *Medical Image Analysis*, *IEEE TMI/TGRS*, *CVPR*).

## Bundled References, Scripts & Templates

- **Visual Grammar Guide** (read BEFORE designing any framework diagram):
  - [visual-grammar-cfipt-ttl-medical.md](./references/visual-grammar-cfipt-ttl-medical.md): Complete visual blueprint distilled from dual-stage vision-language / prompt-adaptation and 3D medical segmentation exemplars (`Stage I / Stage II` pastel partitioning, diverging zoom-cone internal circuit sub-panels, trapezoid + 3D isometric pyramids, inline threshold density curves, and prose-free unified bottom pathway legend bars — **without decorative cartoon stamps such as flames, snowflakes, or sticker badges**).
- **Crash & Glyph Prevention Rules** (read BEFORE writing any `.jsx` builder):
  - [illustrator-com-pitfalls.md](./references/illustrator-com-pitfalls.md): Mandatory rules preventing Windows WindowStation COM `0x80080005` locks, `RPC_E_SERVERFAULT` (`rotation=90` with `baselineShift` or >2-stop polygon gradients), and Windows `ArialMT` `[X]` missing glyphs (`₀..₉`, `⁻`, `≅`).
- **Executable Engine** (`./scripts/`):
  - [ai_com_daemon.py](./scripts/ai_com_daemon.py): Persistent self-healing Windows COM bridge daemon holding `Illustrator.Application` across jobs.
  - [ai_submit.py](./scripts/ai_submit.py): Submits `.jsx` jobs to `ai_com_daemon.py` via `--queue-dir`.
  - [ai_jsx_lib.py](./scripts/ai_jsx_lib.py): `AISceneBuilder` providing `cuboid_3d`, `trapezoid`, `op_node` (`⊕, ⊗`), `block_arrow`, `zoom_cone`, `density_curve`, `placed_image` (with optional 3D extrusion & rounded vector clipping), `rich_text` (single-frame `baselineShift` math subscripts/superscripts), `arrow`, and `marker`.
  - [clean_radiology_crop.py](./scripts/clean_radiology_crop.py): Border-connected BFS background cleaner converting gray MRI/CT padding into crisp `1:1` deep-obsidian (`#0D131F`) radiology plates without altering interior tissue pixels.
  - [clean_3d_icon_asset.py](./scripts/clean_3d_icon_asset.py): Border-seeded 4-connected BFS + Gaussian edge-feathering processor that strips white backgrounds from generated 3D scientific icons (preserving interior glass highlights) and composites them seamlessly onto the exact target Illustrator card hex fill.
- **Starter Template**:
  - [build_dual_stage_framework_template.py](./examples/build_dual_stage_framework_template.py)

---

## Mandatory 6-Stage Workflow

### Stage 1: Real Asset & Numerical Data Extraction
1. **Never fabricate placeholder numbers or synthetic medical cartoons.** Write a deterministic `extract_real_assets.py` script in `<workspace>/illustrator_figures/` that extracts:
   - Real multi-modality medical/natural/remote-sensing input slices, real segmentation mask overlays, and real voxel/pixel disagreement maps (`assets/*.png`). For medical MRI/CT panels, normalize exterior uniform padding to `#0D131F` with [clean_radiology_crop.py](./scripts/clean_radiology_crop.py).
   - Real learned operator matrices (e.g., $8 \times 8$ or $C \times C$ heatmaps), training replay trajectories, and verified summary JSON statistics (`figure_data_bundle.json`).
   - Assert zero raw patient identifiers and zero internal codebase jargon enter any figure label.
2. Visually inspect extracted image assets with `read_file` before embedding.

### Stage 2: Visual Grammar Planning (Eliminate "AI Flowchart" Prose)
Read [visual-grammar-cfipt-ttl-medical.md](./references/visual-grammar-cfipt-ttl-medical.md). Enforce:
- **Two-Stage Spatial Partition**: Split framework figures into `Stage I` (white/ivory dashed frame) and `Stage II` (soft ice-blue `#F2F6FC` frame) bridged by `sc.block_arrow(...)`.
- **Visual Primitives Over Sentences (Zero Decorative Cartoon Stamps)**: Replace explanatory sentences with `sc.cuboid_3d` multi-scale pyramids inside `sc.trapezoid` envelopes, mathematical brackets/arrows, `sc.zoom_cone` expanding key modules into warm-cream (`#FFFDF4`) / mint (`#F0FDF4`) sub-cards, real matrix heatmaps, and `sc.density_curve` threshold calibration plots. **Do NOT add decorative cartoon stamps/badges (no flame icons, no snowflake icons, no circular number stickers, no redundant concatenation stamps)** unless explicitly requested by the user; convey training vs frozen stages cleanly through `Stage I / Stage II` structural partitioning and line styles (solid vs dashed).
- **Unified Bottom Legend Bar**: Dedicate a `24–26 pt` bottom dashed legend bar so every icon/arrow style is defined once on a single baseline.
- **Optional Hybrid 3D Visual Asset Mode (for non-Elsevier venues / Nature-style teasers)**:
  - Never let an image generator draw the whole diagram, equations, or real data plots.
  - Instead, generate **only 2–3 text-free, isolated 3D local visual icons** on pure `#FFFFFF` backgrounds (e.g., a 3D frosted-glass anatomical organ volume, a 3D sapphire-glass quantum Bloch sphere, or a 3D optical beam-splitter switch) with strict `ZERO text, ZERO symbols, ZERO numbers` prompts.
  - Run [clean_3d_icon_asset.py](./scripts/clean_3d_icon_asset.py) matching `--bg` to the exact Illustrator card fill hex (`#FAFCFF`, `#F4F8FF`, `#FFFFFF`) and embed borderlessly via `sc.placed_image(..., border_color=None, border_sw=0.0, radius=0.0)`, while keeping 100% of arrows, matrices, real slices, and math formulas in native Illustrator vector layers.

### Stage 3: Launch Persistent Local Adobe Illustrator COM Daemon
Locate a Python interpreter with `pywin32` installed (`python -c "import win32com.client"`). Resolve `<SKILL_DIR>` to the directory containing this `SKILL.md`, and start the persistent daemon **once** per session as a background daemon task:

```powershell
$qdir = "<workspace>\illustrator_figures\com_queue"
if (Test-Path "$qdir\daemon_status.json") { Remove-Item "$qdir\daemon_status.json" -Force }
<python_with_pywin32> "<SKILL_DIR>\scripts\ai_com_daemon.py" --queue-dir $qdir
```

Wait until the daemon logs `DAEMON READY: version=...`. Keep this daemon alive across all figure renders; do not spawn competing `Illustrator.Application` processes.

### Stage 4: Programmatic ExtendScript Scene Construction (`AISceneBuilder`)
Write one clean builder script per figure (`build_fig1_illustrator.py`, etc.) importing `AISceneBuilder` and `PALETTE` from `<SKILL_DIR>/scripts/ai_jsx_lib.py` and `submit_jsx_file` from `<SKILL_DIR>/scripts/ai_submit.py`.
Double-check every rule in [illustrator-com-pitfalls.md](./references/illustrator-com-pitfalls.md) before submitting:
- **No Unicode subscript/superscript digits (`₀..₉`, `⁻`) or `≅`** in `ArialMT` — always use `sc.rich_text(...)` for all subscripts/superscripts!
- **No `sc.rich_text(..., rotation=90)`** — use plain `sc.text(..., rotation=90)` for rotated Y-axis labels and place multipliers like `×10⁻³` horizontally above the axis top!
- **No >2-stop rotated gradients on `poly`** — use 2-stop gradients only on `rect`.
- **Match legend swatch layers** — if a legend box is on `layer="04_Arrows"`, pass `layer="04_Arrows"` to every `sc.marker` and swatch inside it!

### Stage 5: Mandatory Visual Critic Loop (`read_file` on Exported `.png`)
After each render (`OK|items=...|texts=...|layers=...|warn=`):
1. Call `read_file` on the exported high-resolution `.png` preview.
2. Audit every corner at pixel level for:
   - Missing glyph `[X]` boxes;
   - Any wire, zoom-cone dashed line, or curve crossing through text (fix by shifting text 6 pt clear or placing a `layer="04_Arrows"` white halo pill behind it);
   - Label-to-border or marker-to-stem collisions;
   - Legend completeness and exact numeric agreement with manuscript tables.
3. Edit coordinates and re-render (`~3–6 s` per cycle) until **zero** visual defects remain.

### Stage 6: Manuscript & Caption Synchronization
Verify that `.ai`, `.pdf`, and `.png` files are all non-empty in the target `figures/` directory, synchronize subpanel labels `(a), (b), (c)` and visual icon references (e.g. flame/snowflake badges, contour colors) with manuscript captions, and run manuscript lint checks if applicable.
