"""Minimal starter template demonstrating the CF-IPT + TTL + 3D Medical DL visual grammar
with local Adobe Illustrator 2025 via AISceneBuilder + ai_submit.
"""
from __future__ import annotations

import sys
from pathlib import Path

SKILL_SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SKILL_SCRIPTS))

from ai_jsx_lib import AISceneBuilder, PALETTE  # noqa: E402
from ai_submit import submit_jsx_file  # noqa: E402


def build_demo(out_dir: Path, queue_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    sc = AISceneBuilder(720.0, 420.0, "Demo_Dual_Stage_DL_Framework")
    sc.rect(0, 0, 720, 420, fill="#FFFFFF", layer="00_Canvas")

    # Stage I (Left, dashed frame) & Stage II (Right, soft ice-blue frame)
    sc.rect(8, 8, 404, 372, fill="#FFFFFF", stroke="#94A3B8", sw=1.0, radius=6.0, dash=[4.0, 2.5], layer="01_Panels")
    sc.text(210, 22, "(a) Stage I   Multi-Scale Representation & Module Adaptation", size=9.6, font="Arial-BoldMT", align="center", valign="center")

    sc.rect(420, 8, 292, 372, fill="#F2F6FC", stroke="#94A3B8", sw=1.0, radius=6.0, layer="01_Panels")
    sc.text(566, 22, "(b) Stage II   Frozen Calibration & Decision", size=9.6, font="Arial-BoldMT", align="center", valign="center")

    # Trapezoid + 3D Cuboid Pyramid (Clean Academic Restraint — No Decorative Badges)
    sc.trapezoid(96, 108, 128, 70, 32, fill="#F1F5F9", stroke="#94A3B8", sw=0.75, layer="01_Panels")
    for idx, (x, h, w) in enumerate([(106, 50, 11), (134, 38, 13), (166, 28, 15), (200, 20, 18)]):
        sc.cuboid_3d(x, 108 - h / 2.0, w, h, dx=3.4, dy=-2.8, group=f"enc_{idx}")

    # Highlighted Core Module + Diverging Zoom Cone into Warm-Cream Internal Circuit Card
    sc.rect(246, 87, 68, 42, fill="#EFF6FF", stroke=PALETTE["u4"], sw=1.2, radius=4.5, layer="02_Architecture")
    sc.rich_text(280, 108, [("T", {"serif_italic": True, "bold": True}), ("φ", {"sub": True, "serif_italic": True})], size=9.8, fill=PALETTE["u4"], align="center", valign="center")

    sc.zoom_cone((248, 129), (312, 129), (20, 196), (398, 196), stroke=PALETTE["u4"], fill="#DBEAFE", fill_opacity=24)
    sc.rect(20, 196, 378, 172, fill="#FFFDF4", stroke="#F59E0B", sw=0.85, radius=5.0, dash=[3.0, 2.0], layer="01_Panels")

    # Cross-stage block arrow into Frozen Stage II with calibration density plot
    sc.block_arrow(396, 108, 428, 108, fill="#DBEAFE", stroke=PALETTE["u4"])
    sc.trapezoid(436, 108, 56, 38, 28, fill=PALETTE["u4_pale"], stroke=PALETTE["u4"])

    sc.rect(432, 196, 268, 172, fill="#FFFFFF", stroke="#93C5FD", sw=0.8, radius=4.5, layer="01_Panels")
    sc.density_curve(450, 320, 230, 68, mu_frac=0.28, sigma_frac=0.11, fill="#34D399", stroke=PALETTE["ref"])
    sc.density_curve(450, 320, 230, 74, mu_frac=0.72, sigma_frac=0.11, fill="#60A5FA", stroke=PALETTE["u4"])

    # Clean Pathway Bottom Legend Strip
    sc.rect(8, 388, 704, 24, fill="#FAFCFF", stroke="#94A3B8", sw=0.8, radius=4.0, dash=[3.0, 2.0], layer="01_Panels")
    sc.arrow([(24, 400), (48, 400)], stroke=PALETTE["u4"], sw=1.35)
    sc.text(54, 400, "Active pathway", size=7.4, valign="center")
    sc.arrow([(160, 400), (184, 400)], stroke=PALETTE["real"], sw=1.35, dash=[2.6, 1.6])
    sc.text(190, 400, "Counterfactual bypass", size=7.4, valign="center")

    jsx_path = out_dir / "Demo_Dual_Stage_DL_Framework.jsx"
    jsx_path.write_text(
        sc.to_jsx(
            out_dir / "Demo_Dual_Stage_DL_Framework.ai",
            out_dir / "Demo_Dual_Stage_DL_Framework.pdf",
            out_dir / "Demo_Dual_Stage_DL_Framework.png",
        ),
        encoding="utf-8",
    )
    return submit_jsx_file(jsx_path, queue_dir=queue_dir)


if __name__ == "__main__":
    base = Path("./illustrator_demo_out").resolve()
    print(build_demo(base, base / "com_queue"))
