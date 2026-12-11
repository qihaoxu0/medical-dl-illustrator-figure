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

Generates **100% native, layered, grouped, editable Adobe Illustrator (`.ai`)** scientific figures (alongside vector `.pdf` and high-resolution `.png` previews) grounded in real experimental data/slices and top-venue visual grammar (*Pattern Recognition*, *Medical Image Analysis*, *IEEE TMI/TGRS*, *CMIG*, *CVPR*).

## Bundled References, Scripts & Templates

- **Visual Grammar Guide** (read BEFORE designing any framework diagram):
  - [visual-grammar-cfipt-ttl-medical.md](./references/visual-grammar-cfipt-ttl-medical.md): Complete visual blueprint distilled from dual-stage deep learning and 3D medical segmentation exemplars (`Stage I / Stage II` pastel partitioning, diverging zoom-cone internal circuit sub-panels, pure-vector operator circles `⊕ / ⊗ / ©`, 3D multi-scale feature pyramids or seamless text-free 3D studio modules, inline threshold density curves, prose-free unified bottom legend bars, and **strict prohibition of decorative cartoon `❄️` snowflake / `🔥` flame stickers**).
- **Crash & Glyph Prevention Rules** (read BEFORE writing any `.jsx` builder):
  - [illustrator-com-pitfalls.md](./references/illustrator-com-pitfalls.md): Mandatory rules preventing Windows WindowStation COM `0x80080005` locks, `RPC_E_SERVERFAULT` (`rotation=90` with `baselineShift`, rotated gradients inside groups, or nested `placed.embed()`), and Windows `ArialMT` `[X]` missing glyphs (`₀..₉`, `⁻`, `≅`, `⊆`).
- **Executable Engine** (`./scripts/`):
  - [ai_com_daemon.py](./scripts/ai_com_daemon.py): Persistent self-healing Windows COM bridge daemon holding `Illustrator.Application` across jobs.
  - [ai_submit.py](./scripts/ai_submit.py): Submits `.jsx` jobs to `ai_com_daemon.py` via `--queue-dir`.
  - [ai_jsx_lib.py](./scripts/ai_jsx_lib.py): `AISceneBuilder` providing `cuboid_3d` (crash-proof 3-face bevel), `trapezoid`, `op_node` (`⊕, ⊗, ©, S`), `block_arrow`, `zoom_cone`, `density_curve`, `placed_image`, `rich_text` (single-frame `baselineShift` math subscripts/superscripts), `arrow`, and `marker`.
  - [clean_radiology_crop.py](./scripts/clean_radiology_crop.py): Border-connected BFS background cleaner converting gray MRI/CT padding into crisp `1:1` deep-obsidian (`#0D131F`) radiology plates without altering interior tissue pixels.
  - [clean_studio_module.py](./scripts/clean_studio_module.py): Border-connected BFS studio background matcher & feather cropper converting text-free 3D studio renders (e.g., from Nano Banana / `image-generator`) to exact panel hex (`#FFFFFF`, `#FFFDF4`, `#F2F6FC`) for zero-seam Illustrator placement.
- **Starter Template**:
  - [build_dual_stage_framework_template.py](./examples/build_dual_stage_framework_template.py)

---

## Mandatory 6-Stage Workflow

### Stage 1: Real Asset & Numerical Data Extraction
1. **Never fabricate placeholder numbers or synthetic medical slices for quantitative/clinical panels.** Write a deterministic `extract_real_assets.py` script in `<workspace>/illustrator_figures/` that extracts:
   - Real multi-modality medical/natural/remote-sensing input slices, real segmentation mask overlays, and real voxel/pixel disagreement maps (`assets/*.png`). For medical MRI/CT panels, normalize exterior uniform padding to `#0D131F` with [clean_radiology_crop.py](./scripts/clean_radiology_crop.py).
   - Real learned operator matrices, training trajectories, and verified summary JSON statistics (`figure_data_bundle.json`).
   - Optional **Hybrid 3D Studio Modules** (for `Fig. 1` / `Graphical Abstract` conceptual modules ONLY): generate 100% text-free white-background 3D glass feature pyramids, 3D sliding-window stacks, or 3D anatomical cut-away organs, then match exterior pixels to the exact target Illustrator card hex with [clean_studio_module.py](./scripts/clean_studio_module.py) before overlaying 100% native vector formulas and circuits in Illustrator.
   - Assert zero raw patient identifiers and zero internal codebase jargon enter any figure label.
2. Visually inspect extracted image assets with `read_file` before embedding.

### Stage 2: Visual Grammar Planning (Eliminate "AI Flowchart" Prose & Cartoon Stickers)
Read [visual-grammar-cfipt-ttl-medical.md](./references/visual-grammar-cfipt-ttl-medical.md). Enforce:
- **Two-Stage Spatial Partition**: Split framework figures into `Stage I` (white/ivory dashed frame) and `Stage II` (soft ice-blue `#F2F6FC` frame) bridged by `sc.block_arrow(...)`.
- **Visual Primitives Over Sentences**: Replace explanatory sentences with multi-scale 3D pyramids (`sc.cuboid_3d` or seamless 3D glass renders), `sc.op_node` (`⊕, ⊗, ©`) circuit wires, `sc.zoom_cone` expanding key modules into warm-cream (`#FFFDF4`) / mint (`#F0FDF4`) sub-cards, pure-vector topological partitions, and `sc.density_curve` threshold calibration plots.
- **NO Decorative Cartoon Badges (`❄️` Snowflake or `🔥` Flame)**: Never draw snowflake or flame stickers on modules or legends. Distinguish frozen vs. trainable components via restrained typographic sub-labels, solid vs. dashed borders, or clean pastel accents.
- **Unified Bottom Legend Bar**: Dedicate a `24–27 pt` bottom dashed legend bar so every operator node, color swatch, and threshold line style is defined once on a single baseline.

### Stage 3: Launch Persistent Local Adobe Illustrator COM Daemon
Locate a Python interpreter with `pywin32` installed (`python -c "import win32com.client"`). Ensure no competing `Illustrator` / `illustrator 2025` processes are running, and start the persistent daemon **once** per session as a background daemon task:

```powershell
$qdir = "<workspace>\illustrator_figures\com_queue"
if (Test-Path "$qdir\daemon_status.json") { Remove-Item "$qdir\daemon_status.json" -Force }
<python_with_pywin32> "<SKILL_DIR>\scripts\ai_com_daemon.py" --queue-dir $qdir
```

Wait until the daemon logs `DAEMON READY: version=...`. Submit jobs **sequentially** (one `.jsx` at a time, unlinking stale target `.ai/.pdf/.png` files in Python prior to submission).

### Stage 4: Programmatic ExtendScript Scene Construction (`AISceneBuilder`)
Write one clean builder script per figure (`build_fig1_illustrator.py`, etc.) importing `AISceneBuilder` and `PALETTE` from `<SKILL_DIR>/scripts/ai_jsx_lib.py` and `submit_jsx_file` from `<SKILL_DIR>/scripts/ai_submit.py`.
Double-check every rule in [illustrator-com-pitfalls.md](./references/illustrator-com-pitfalls.md) before submitting:
- **No Unicode subscript/superscript digits (`₀..₉`, `⁻`) or `≅` / `⊆` / `⊂`** in `ArialMT` — always use `sc.rich_text(...)` for all subscripts/superscripts and pure-vector helpers for `⊆` / `∩`!
- **No `sc.rich_text(..., rotation=90)`** — use plain `sc.text(..., rotation=90)` without `runs` or raw underscores for rotated Y-axis labels!
- **No rotated gradients inside groups or nested `placed.embed()`** — `ai_jsx_lib.py` handles crash-proof 3-face solid bevel cuboids and PDF-compatible `PlacedItem` links automatically; always pass a valid hex string to `border_color` (matching the panel background hex when frameless placement is desired).
- **Match legend swatch layers** — if a legend box is on `layer="04_Arrows"`, pass `layer="04_Arrows"` to every `sc.marker` and swatch inside it!

### Stage 5: Mandatory Visual Critic Loop (`read_file` on Exported `.png`)
After each render (`OK|items=...|texts=...|layers=...|warn=`):
1. Call `read_file` on the exported high-resolution `.png` preview.
2. Audit every corner at pixel level for:
   - Missing glyph `[X]` boxes;
   - Any wire, zoom-cone dashed line, or curve crossing through text (fix by shifting text 6 pt clear or placing a `layer="04_Arrows"` white halo pill behind it);
   - Label-to-border or marker-to-stem collisions;
   - Legend completeness and exact numeric agreement with manuscript tables.
3. Edit coordinates and re-render (`~3–7 s` per cycle) until **zero** visual defects remain.

### Stage 6: Manuscript & Caption Synchronization
Verify that `.ai`, `.pdf`, and `.png` files are all non-empty in the target `figures/` directory, synchronize subpanel labels `(a), (b), (c)` with manuscript captions, and run manuscript lint checks if applicable.
