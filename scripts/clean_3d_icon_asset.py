"""Processes text-free 3D scientific icon assets generated on pure white (#FFFFFF) backgrounds
for seamless borderless embedding inside native Adobe Illustrator vector cards:
1. 4-connected border BFS isolates ONLY the exterior white background (preserving interior glass highlights!).
2. 1.1-px Gaussian boundary feathering yields razor-clean anti-aliased edges with zero white halo.
3. Tightly crops around the 3D object and composites onto the exact target Illustrator card fill color.
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def hex_to_rgb(hex_str: str) -> np.ndarray:
    h = hex_str.lstrip("#")
    return np.array([int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)], dtype=np.float32)


def process_3d_icon_asset(
    in_path: Path,
    out_path: Path,
    *,
    bg_top_hex: str = "#FFFFFF",
    bg_bot_hex: str | None = None,
    target_size: tuple[int, int] = (480, 480),
    margin_ratio: float = 1.05,
    white_min: int = 240,
    chroma_max: int = 18,
) -> dict:
    img = Image.open(in_path).convert("RGB")
    arr = np.array(img, dtype=np.int16)
    h, w, _ = arr.shape

    c_min = arr.min(axis=-1)
    c_max = arr.max(axis=-1)
    is_bg_cand = (c_min >= white_min) & ((c_max - c_min) <= chroma_max)

    ext = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if is_bg_cand[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if is_bg_cand[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_bg_cand[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if is_bg_cand[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and is_bg_cand[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))

    fg = ~ext
    ys, xs = np.where(fg)
    if ys.size == 0:
        raise RuntimeError(f"No foreground object detected in {in_path}")

    fg_img = Image.fromarray((fg.astype(np.uint8) * 255), mode="L")
    alpha_soft = np.array(fg_img.filter(ImageFilter.GaussianBlur(radius=1.1)), dtype=np.float32) / 255.0
    alpha_soft = np.clip((alpha_soft - 0.08) / 0.88, 0.0, 1.0)

    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    fh, fw = y1 - y0 + 1, x1 - x0 + 1

    tw, th = target_size
    target_aspect = tw / th
    if (fw / fh) > target_aspect:
        box_w = int(round(fw * margin_ratio))
        box_h = int(round(box_w / target_aspect))
    else:
        box_h = int(round(fh * margin_ratio))
        box_w = int(round(box_h * target_aspect))

    c_top = hex_to_rgb(bg_top_hex)
    c_bot = hex_to_rgb(bg_bot_hex or bg_top_hex)
    t_lin = np.linspace(0.0, 1.0, box_h, dtype=np.float32)[:, None, None]
    canvas = (1.0 - t_lin) * c_top[None, None, :] + t_lin * c_bot[None, None, :]
    canvas = np.broadcast_to(canvas, (box_h, box_w, 3)).copy()

    oy = (box_h - fh) // 2
    ox = (box_w - fw) // 2
    crop_rgb = arr[y0 : y1 + 1, x0 : x1 + 1].astype(np.float32)
    crop_a = alpha_soft[y0 : y1 + 1, x0 : x1 + 1][:, :, None]

    bg_patch = canvas[oy : oy + fh, ox : ox + fw]
    canvas[oy : oy + fh, ox : ox + fw] = crop_a * crop_rgb + (1.0 - crop_a) * bg_patch

    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8), mode="RGB").resize(
        target_size, Image.Resampling.LANCZOS
    ).save(out_path)
    return {"in_shape": [h, w], "bbox": [x0, y0, x1, y1], "out_size": list(target_size)}


def main():
    parser = argparse.ArgumentParser(description="Clean and composite white-bg 3D icon asset onto Illustrator card hex")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--bg", default="#FFFFFF", help="Target Illustrator card fill hex")
    parser.add_argument("--size", type=int, default=480)
    args = parser.parse_args()
    print(process_3d_icon_asset(args.input, args.output, bg_top_hex=args.bg, target_size=(args.size, args.size)))


if __name__ == "__main__":
    main()
