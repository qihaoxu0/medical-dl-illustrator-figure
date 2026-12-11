# Top-Venue Deep Learning & Medical Imaging Framework Visual Grammar

This reference distills the visual composition rules from canonical top-venue deep learning framework archetypes (dual-stage vision-language prompt adaptation `Stage I / Stage II` with zoom-cone sub-circuits, test-time adaptation / threshold calibration `Adaptation / Calibration` with inline density plots, and 3D multi-scale medical segmentation architectures in *Pattern Recognition*, *Medical Image Analysis*, *IEEE TMI/TGRS*, and *CVPR*).

---

## 1. Eliminating the "AI Flowchart Look"

| Anti-Pattern ("AI Flowchart Look") | Top-Venue Deep Learning Visual Grammar |
|---|---|
| Wall-to-wall rectangular text cards filled with prose sentences | **Visual primitives carry the meaning**: trapezoid encoders, 3D isometric feature cuboids, `8×8` or `3×3` matrix tiles, operator circles (`⊕, ⊗, ©`), and inline miniature density curves |
| Writing words like `"Learnable module"` or `"Frozen weights"` inside every block, OR plastering cartoon flame/snowflake stickers everywhere | **Structural Stage Partitioning & Line Styles**: separate training (`Stage I`) from frozen evaluation (`Stage II`) via distinct pastel zones and solid vs dashed pathways, keeping modules free of decorative cartoon badges |
| Flat single-level box soup with no hierarchy | **Two-Stage Macro Partitioning**: e.g., `Stage I` (white/warm-ivory dashed frame) $\to$ wide hollow/tinted `block_arrow` $\to$ `Stage II` (soft ice-blue `#F2F6FC` frame) |
| Explaining internal module equations in bullet text | **Diverging Dashed Zoom-Cone Callout (`zoom_cone`)**: compact module block in the main dataflow projects via two dashed frustum lines into a pastel warm-cream (`#FFFDF4`) or mint (`#F0FDF4`) internal circuit sub-panel |
| Text-only threshold / loss descriptions | **Inline Mechanism Mini-Plots (`density_curve`)**: smooth overlapping translucent Gaussian distributions with vertical dashed threshold lines ($\lambda, \tau_{\mathrm{sil}}, \tau_{\mathrm{act}}$) or colored token strips |
| Placeholder synthetic brain/natural icons | **Real Extracted Data Assets**: real multi-modality 3D MRI stacks (`T1, T1ce, T2, FLAIR`), real segmentation mask overlays extruded as 3D cubes (`placed_image(..., extrude_3d=True)`), and real matrix heatmaps |

---

## 2. Eight Compositional Building Blocks (Mapped to `AISceneBuilder`)

1. **Macro Stage Zones (`Stage I` / `Stage II` or `(a) Adaptation` / `(b) Calibration`)**:
   - Partition a `720 × 480..520 pt` double-column canvas into two asymmetric functional zones (e.g., `400 pt` left training/adaptation zone in `#FFFFFF` with dashed `#94A3B8` border + `296 pt` right inference/calibration zone in `#F2F6FC`).
   - Connect stages across the boundary with `sc.block_arrow(...)` (wide hollow or pastel-filled block arrows).

2. **Multi-Scale 3D Feature Pyramids Inside Trapezoid Envelopes**:
   - Draw a subtle pastel `sc.trapezoid(...)` envelope behind a 4- or 5-stage `sc.cuboid_3d(...)` pyramid (`h` decreasing `54 -> 19 pt` while `w` increases `10 -> 18 pt` for encoders; mirrored `22 -> 46 pt` for decoders).
   - Route multi-scale skip connections as orthogonal dashed polylines (`dash=[2.0, 1.5]`, `#94A3B8`) in dedicated horizontal lanes above/below the encoder so they never cross cuboids or text.

3. **Academic Restraint (Zero Decorative Cartoon Stamps)**:
   - Avoid decorative cartoon stamps/stickers (such as flames, snowflakes, dark circular number badges, or redundant concatenation circles). Convey trainable vs frozen phases through `Stage I` vs `Stage II` spatial grouping and crisp line-style conventions (solid active vs dashed bypass vs dotted withheld test).

4. **Diverging Zoom-Cone Callouts**:
   - Keep the main dataflow uncluttered by representing complex bottleneck/fusion modules as a compact `65 × 42 pt` highlighted card, then call `sc.zoom_cone(p_src1, p_src2, p_dst1, p_dst2)` to expand into a lower or upper dashed sub-panel containing pastel inner sub-cards (`#FFFDF4` warm cream, `#F0FDF4` soft mint).

5. **Pure-Vector Circuit Operator Nodes (`⊕`, `⊗`, `©`, `S`)**:
   - Use `sc.op_node(cx, cy, kind="plus"|"xor"|"times"|"concat"|"sigmoid")` for element-wise addition, voxel XOR disagreement, matrix/cosine multiplication, channel concatenation, and gating.

6. **Inline Distribution & Threshold Calibration Plots**:
   - When a method separates regimes via a threshold, loss margin ($\mu_a - \mu_b$), or decision gate, draw an inline mini-axes card with 2–3 overlapping `sc.density_curve(...)` Gaussians and vertical dashed threshold lines.

7. **Real Data Grounding**:
   - Always extract real MRI/CT/endoscopy/remote-sensing slices (cleaning exterior uniform padding to `#0D131F` via `clean_radiology_crop.py` for medical plates) and real numerical matrices/curves from verified project outputs before building `.jsx`.

8. **Unified Bottom Dashed Legend Bar**:
   - Reserve a `24–26 pt` full-width dashed strip along the bottom (`y ≈ H - 32`) listing every icon (`🔥 Learnable`, `❄️ Frozen`, `⊗`, `⊕`, `©`, arrow styles) on a single baseline so the main canvas stays prose-free.
