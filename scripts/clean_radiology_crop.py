"""Radiology slice cleaner for scientific Illustrator panels.

Replaces ONLY exterior border-connected uniform background padding with deep radiological
obsidian (#0D131F) via 4-connected BFS from image edges (never touches interior gray tissue pixels),
and center-crops/pads to a clean 1:1 square plate.
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

DARK_BG = np.array([13, 19, 31], dtype=np.uint8)


def clean_radiology_crop(in_path: Path, out_path: Path, size: int = 420, margin_ratio: float = 1.14, tol: int = 2):
    arr = np.array(Image.open(in_path).convert("RGB"))
    h, w, _ = arr.shape
    bg = arr[2, 2].astype(np.int16)
    match = np.all(np.abs(arr.astype(np.int16) - bg) <= tol, axis=-1)

    ext = np.zeros((h, w), dtype=bool)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        if match[0, x]:
            ext[0, x] = True
            q.append((0, x))
        if match[h - 1, x]:
            ext[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if match[y, 0] and not ext[y, 0]:
            ext[y, 0] = True
            q.append((y, 0))
        if match[y, w - 1] and not ext[y, w - 1]:
            ext[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not ext[ny, nx] and match[ny, nx]:
                ext[ny, nx] = True
                q.append((ny, nx))

    out = arr.copy()
    out[ext] = DARK_BG

    fg_ys, fg_xs = np.where(~ext)
    y0, y1 = int(fg_ys.min()), int(fg_ys.max())
    x0, x1 = int(fg_xs.min()), int(fg_xs.max())
    fh, fw = y1 - y0 + 1, x1 - x0 + 1
    side = int(round(max(fh, fw) * margin_ratio))
    canvas = np.broadcast_to(DARK_BG, (side, side, 3)).copy()
    oy = (side - fh) // 2
    ox = (side - fw) // 2
    canvas[oy : oy + fh, ox : ox + fw] = out[y0 : y1 + 1, x0 : x1 + 1]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(canvas).resize((size, size), Image.Resampling.BICUBIC).save(out_path)


def main():
    parser = argparse.ArgumentParser(description="Clean exterior gray MRI padding into 1:1 dark radiology plate")
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--size", type=int, default=420)
    args = parser.parse_args()
    clean_radiology_crop(args.input, args.output, size=args.size)


if __name__ == "__main__":
    main()
