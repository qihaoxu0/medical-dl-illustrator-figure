"""Reusable Python -> ExtendScript (ES3) generator for Adobe Illustrator 2025 scientific figures.

Builds structured, named-layer, grouped, 100% editable native Adobe Illustrator (.ai) documents
with real typographic math runs (subscripts/superscripts/italics), native linear gradients,
3D isometric feature cuboids, embedded clipped medical slices, precision vector charts,
and exports .ai + vector .pdf + high-res .png directly from Adobe Illustrator 2025.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any


def js(val: Any) -> str:
    return json.dumps(val, ensure_ascii=True, allow_nan=False)


PALETTE = {
    "bg_canvas": "#FFFFFF",
    "panel_fill": "#F8FAFC",
    "panel_alt": "#F1F5F9",
    "panel_border": "#CBD5E1",
    "header_slate": "#1E293B",
    "text_dark": "#0F172A",
    "text_mid": "#334155",
    "text_muted": "#64748B",
    "grid": "#E2E8F0",
    "axis": "#334155",
    # Okabe-Ito / Nature-Medical harmonious scientific palette
    "u4": "#0066A2",          # Deep Sapphire Blue (Unitary U(4))
    "u4_mid": "#3B82F6",
    "u4_light": "#DBEAFE",
    "u4_pale": "#EFF6FF",
    "real": "#D97706",        # Warm Amber/Ochre (Real Orthogonal SO(8))
    "real_mid": "#F59E0B",
    "real_light": "#FEF3C7",
    "real_pale": "#FFFBEB",
    "ref": "#059669",         # Emerald Teal (Operator-free Reference Decoder / Perturb)
    "ref_mid": "#34D399",
    "ref_light": "#D1FAE5",
    "ref_pale": "#ECFDF5",
    "perm": "#7C3AED",        # Royal Violet (Single / Reversible Perm)
    "perm_light": "#EDE9FE",
    "verm": "#DC2626",        # Crimson/Vermilion (Outliers / Active Gate Threshold)
    "verm_light": "#FEE2E2",
    "enc_front1": "#F1F5F9",
    "enc_front2": "#CBD5E1",
    "enc_top": "#F8FAFC",
    "enc_side": "#94A3B8",
    "enc_stroke": "#475569",
}


class AISceneBuilder:
    def __init__(self, width: float, height: float, doc_title: str):
        self.width = float(width)
        self.height = float(height)
        self.doc_title = doc_title
        self.ops: list[dict[str, Any]] = []
        self._id_counter = 0

    def _next_id(self, prefix: str = "item") -> str:
        self._id_counter += 1
        return f"{prefix}_{self._id_counter:04d}"

    def rect(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        fill: str | None = None,
        stroke: str | None = None,
        sw: float = 0.8,
        radius: float = 0.0,
        dash: list[float] | None = None,
        opacity: float = 100.0,
        gradient: dict[str, Any] | None = None,
        layer: str = "01_Panels",
        group: str | None = None,
        item_id: str | None = None,
    ) -> str:
        iid = item_id or self._next_id("rect")
        self.ops.append(
            {
                "op": "rect",
                "id": iid,
                "layer": layer,
                "group": group,
                "x": float(x),
                "y": float(y),
                "w": float(w),
                "h": float(h),
                "fill": fill,
                "stroke": stroke,
                "sw": float(sw),
                "radius": float(radius),
                "dash": dash,
                "opacity": float(opacity),
                "gradient": gradient,
            }
        )
        return iid

    def ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float | None = None,
        *,
        fill: str | None = None,
        stroke: str | None = None,
        sw: float = 0.8,
        opacity: float = 100.0,
        layer: str = "03_Data",
        group: str | None = None,
        item_id: str | None = None,
    ) -> str:
        if ry is None:
            ry = rx
        iid = item_id or self._next_id("ell")
        self.ops.append(
            {
                "op": "ellipse",
                "id": iid,
                "layer": layer,
                "group": group,
                "x": float(cx - rx),
                "y": float(cy - ry),
                "w": float(2 * rx),
                "h": float(2 * ry),
                "fill": fill,
                "stroke": stroke,
                "sw": float(sw),
                "opacity": float(opacity),
            }
        )
        return iid

    def poly(
        self,
        points: list[tuple[float, float] | list[float]],
        *,
        closed: bool = False,
        fill: str | None = None,
        stroke: str | None = None,
        sw: float = 0.9,
        dash: list[float] | None = None,
        opacity: float = 100.0,
        gradient: dict[str, Any] | None = None,
        cap: str = "butt",
        join: str = "miter",
        layer: str = "03_Data",
        group: str | None = None,
        item_id: str | None = None,
    ) -> str:
        iid = item_id or self._next_id("poly")
        self.ops.append(
            {
                "op": "poly",
                "id": iid,
                "layer": layer,
                "group": group,
                "points": [[float(px), float(py)] for px, py in points],
                "closed": bool(closed),
                "fill": fill,
                "stroke": stroke,
                "sw": float(sw),
                "dash": dash,
                "opacity": float(opacity),
                "gradient": gradient,
                "cap": cap,
                "join": join,
            }
        )
        return iid

    def line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        stroke: str = "#334155",
        sw: float = 0.8,
        dash: list[float] | None = None,
        opacity: float = 100.0,
        layer: str = "03_Data",
        group: str | None = None,
    ) -> str:
        return self.poly(
            [(x1, y1), (x2, y2)],
            closed=False,
            fill=None,
            stroke=stroke,
            sw=sw,
            dash=dash,
            opacity=opacity,
            layer=layer,
            group=group,
        )

    def bezier_ribbon(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        h1: float,
        h2: float,
        *,
        c1: str,
        c2: str,
        opacity: float = 45.0,
        steps: int = 28,
        layer: str = "02_Architecture",
        group: str | None = None,
    ) -> str:
        """Smooth Sankey-like cubic Bezier ribbon between vertical intervals [y1-h1/2, y1+h1/2] and [y2-h2/2, y2+h2/2]."""
        top_pts = []
        bot_pts = []
        for i in range(steps + 1):
            t = i / steps
            # Smoothstep S-curve
            s = t * t * (3 - 2 * t)
            xx = x1 + (x2 - x1) * t
            yt = (y1 - h1 / 2.0) + ((y2 - h2 / 2.0) - (y1 - h1 / 2.0)) * s
            yb = (y1 + h1 / 2.0) + ((y2 + h2 / 2.0) - (y1 + h1 / 2.0)) * s
            top_pts.append((xx, yt))
            bot_pts.append((xx, yb))
        pts = top_pts + list(reversed(bot_pts))
        return self.poly(
            pts,
            closed=True,
            stroke=None,
            sw=0,
            opacity=opacity,
            gradient={
                "angle": 0.0,
                "stops": [
                    {"offset": 0, "color": c1},
                    {"offset": 100, "color": c2},
                ],
            },
            layer=layer,
            group=group,
        )

    def arrow(
        self,
        points: list[tuple[float, float] | list[float]],
        *,
        stroke: str = "#334155",
        sw: float = 1.15,
        head_len: float = 5.2,
        head_w: float = 3.4,
        dash: list[float] | None = None,
        both_ends: bool = False,
        opacity: float = 100.0,
        layer: str = "04_Arrows",
        group: str | None = None,
    ) -> str:
        """Crisp grouped vector arrow (shaft + sleek triangular/chevron head) editable as a single Illustrator group."""
        gid = group or self._next_id("arrow")
        pts = [[float(px), float(py)] for px, py in points]
        # Shorten shaft slightly at tip so thick stroke doesn't poke through sharp vertex
        x_prev, y_prev = pts[-2]
        x_tip, y_tip = pts[-1]
        dx, dy = x_tip - x_prev, y_tip - y_prev
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        px_n, py_n = -uy, ux

        shaft_pts = [p[:] for p in pts]
        if dist > head_len * 0.7:
            shaft_pts[-1] = [x_tip - ux * (head_len * 0.65), y_tip - uy * (head_len * 0.65)]
        if both_ends:
            x0, y0 = pts[0]
            x1, y1 = pts[1]
            dx0, dy0 = x0 - x1, y0 - y1
            d0 = math.hypot(dx0, dy0) or 1.0
            ux0, uy0 = dx0 / d0, dy0 / d0
            if d0 > head_len * 0.7:
                shaft_pts[0] = [x0 - ux0 * (head_len * 0.65), y0 - uy0 * (head_len * 0.65)]

        self.poly(
            shaft_pts,
            closed=False,
            stroke=stroke,
            sw=sw,
            dash=dash,
            opacity=opacity,
            cap="round",
            join="round",
            layer=layer,
            group=gid,
        )

        # Sleek swept arrowhead
        bx, by = x_tip - ux * head_len, y_tip - uy * head_len
        ix, iy = x_tip - ux * (head_len * 0.78), y_tip - uy * (head_len * 0.78)
        head_poly = [
            (x_tip, y_tip),
            (bx + px_n * (head_w * 0.55), by + py_n * (head_w * 0.55)),
            (ix, iy),
            (bx - px_n * (head_w * 0.55), by - py_n * (head_w * 0.55)),
        ]
        self.poly(head_poly, closed=True, fill=stroke, stroke=None, opacity=opacity, layer=layer, group=gid)

        if both_ends:
            x0, y0 = pts[0]
            x1, y1 = pts[1]
            dx0, dy0 = x0 - x1, y0 - y1
            d0 = math.hypot(dx0, dy0) or 1.0
            ux0, uy0 = dx0 / d0, dy0 / d0
            px0, py0 = -uy0, ux0
            bx0, by0 = x0 - ux0 * head_len, y0 - uy0 * head_len
            ix0, iy0 = x0 - ux0 * (head_len * 0.78), y0 - uy0 * (head_len * 0.78)
            h0 = [
                (x0, y0),
                (bx0 + px0 * (head_w * 0.55), by0 + py0 * (head_w * 0.55)),
                (ix0, iy0),
                (bx0 - px0 * (head_w * 0.55), by0 - py0 * (head_w * 0.55)),
            ]
            self.poly(h0, closed=True, fill=stroke, stroke=None, opacity=opacity, layer=layer, group=gid)
        return gid

    def cuboid_3d(
        self,
        x: float,
        y: float,
        w: float,
        h: float,
        dx: float = 4.5,
        dy: float = -3.8,
        *,
        front_c1: str = "#EFF6FF",
        front_c2: str = "#BFDBFE",
        top_c: str = "#F8FAFC",
        side_c: str = "#60A5FA",
        stroke: str = "#1D4ED8",
        sw: float = 0.65,
        opacity: float = 100.0,
        layer: str = "02_Architecture",
        group: str | None = None,
    ) -> str:
        """True 3-face isometric 3D feature-map cuboid grouped as one editable Illustrator GroupItem."""
        gid = group or self._next_id("cuboid")
        # Top parallelogram
        top_pts = [(x, y), (x + dx, y + dy), (x + w + dx, y + dy), (x + w, y)]
        self.poly(top_pts, closed=True, fill=top_c, stroke=stroke, sw=sw, opacity=opacity, join="round", layer=layer, group=gid)
        # Right depth parallelogram
        side_pts = [(x + w, y), (x + w + dx, y + dy), (x + w + dx, y + h + dy), (x + w, y + h)]
        self.poly(side_pts, closed=True, fill=side_c, stroke=stroke, sw=sw, opacity=opacity, join="round", layer=layer, group=gid)
        # Front face with vertical native linear gradient
        self.rect(
            x,
            y,
            w,
            h,
            stroke=stroke,
            sw=sw,
            opacity=opacity,
            gradient={
                "angle": -90.0,
                "stops": [
                    {"offset": 0, "color": front_c1},
                    {"offset": 100, "color": front_c2},
                ],
            },
            layer=layer,
            group=gid,
        )
        return gid

    def placed_image(
        self,
        image_path: Path,
        x: float,
        y: float,
        w: float,
        h: float,
        *,
        border_color: str = "#334155",
        border_sw: float = 0.8,
        radius: float = 3.0,
        extrude_3d: bool = False,
        extrude_dx: float = 4.5,
        extrude_dy: float = -4.0,
        extrude_top: str = "#64748B",
        extrude_side: str = "#334155",
        layer: str = "02_Medical_Images",
        group: str | None = None,
    ) -> str:
        """Embeds a real medical image PNG inside an optional 3D cube or rounded vector frame."""
        gid = group or self._next_id("img")
        if extrude_3d:
            top_pts = [(x, y), (x + extrude_dx, y + extrude_dy), (x + w + extrude_dx, y + extrude_dy), (x + w, y)]
            side_pts = [(x + w, y), (x + w + extrude_dx, y + extrude_dy), (x + w + extrude_dx, y + h + extrude_dy), (x + w, y + h)]
            self.poly(top_pts, closed=True, fill=extrude_top, stroke=border_color, sw=border_sw * 0.85, join="round", layer=layer, group=gid)
            self.poly(side_pts, closed=True, fill=extrude_side, stroke=border_color, sw=border_sw * 0.85, join="round", layer=layer, group=gid)
        self.ops.append(
            {
                "op": "image",
                "id": self._next_id("placed"),
                "layer": layer,
                "group": gid,
                "file": Path(image_path).resolve().as_posix(),
                "x": float(x),
                "y": float(y),
                "w": float(w),
                "h": float(h),
                "radius": float(radius if not extrude_3d else 0.0),
                "stroke": border_color,
                "sw": float(border_sw),
            }
        )
        return gid

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float = 9.5,
        font: str = "ArialMT",
        fill: str = "#0F172A",
        align: str = "left",
        valign: str = "top",
        rotation: float = 0.0,
        leading: float | None = None,
        runs: list[dict[str, Any]] | None = None,
        layer: str = "05_Text",
        group: str | None = None,
        item_id: str | None = None,
    ) -> str:
        """Single editable Illustrator point-text frame with optional character-level runs (subscripts/superscripts/italics/bold)."""
        iid = item_id or self._next_id("txt")
        self.ops.append(
            {
                "op": "text",
                "id": iid,
                "layer": layer,
                "group": group,
                "x": float(x),
                "y": float(y),
                "text": content,
                "size": float(size),
                "font": font,
                "fill": fill,
                "align": align,
                "valign": valign,
                "rotation": float(rotation),
                "leading": float(leading) if leading is not None else None,
                "runs": runs or [],
            }
        )
        return iid

    def rich_text(
        self,
        x: float,
        y: float,
        segments: list[tuple[str, dict[str, Any]]],
        *,
        size: float = 9.5,
        font: str = "ArialMT",
        fill: str = "#0F172A",
        align: str = "left",
        valign: str = "center",
        rotation: float = 0.0,
        leading: float | None = None,
        layer: str = "05_Text",
        group: str | None = None,
    ) -> str:
        """Builds ONE single editable Illustrator TextFrame from (substring, style_dict) tuples!
        Supports style keys: 'sub': True, 'sup': True, 'italic': True, 'bold': True, 'serif_italic': True, 'color': '#RRGGBB', 'size': float.
        """
        full_chars = []
        runs = []
        cursor = 0
        for seg_txt, st in segments:
            if not seg_txt:
                continue
            n = len(seg_txt)
            full_chars.append(seg_txt)
            if st:
                r: dict[str, Any] = {"start": cursor, "length": n}
                if st.get("sub"):
                    r["size"] = round(size * 0.72, 2)
                    r["shift"] = round(-size * 0.26, 2)
                elif st.get("sup"):
                    r["size"] = round(size * 0.72, 2)
                    r["shift"] = round(size * 0.34, 2)
                if "size" in st:
                    r["size"] = float(st["size"])
                if "shift" in st:
                    r["shift"] = float(st["shift"])
                if "color" in st:
                    r["color"] = st["color"]
                if st.get("serif_italic"):
                    r["font"] = "TimesNewRomanPS-ItalicMT"
                elif st.get("serif"):
                    r["font"] = "TimesNewRomanPSMT"
                elif st.get("serif_bold"):
                    r["font"] = "TimesNewRomanPS-BoldMT"
                elif st.get("bold"):
                    r["font"] = "Arial-BoldMT"
                elif st.get("italic"):
                    r["font"] = "Arial-ItalicMT"
                elif "font" in st:
                    r["font"] = st["font"]
                runs.append(r)
            cursor += n
        return self.text(
            x,
            y,
            "".join(full_chars),
            size=size,
            font=font,
            fill=fill,
            align=align,
            valign=valign,
            rotation=rotation,
            leading=leading,
            runs=runs,
            layer=layer,
            group=group,
        )

    def marker(
        self,
        cx: float,
        cy: float,
        kind: str = "circle",
        r: float = 3.2,
        *,
        fill: str = "#0066A2",
        stroke: str = "#0F172A",
        sw: float = 0.7,
        layer: str = "03_Data",
        group: str | None = None,
    ) -> str:
        if kind == "circle":
            return self.ellipse(cx, cy, r, r, fill=fill, stroke=stroke, sw=sw, layer=layer, group=group)
        if kind == "square":
            return self.rect(cx - r * 0.88, cy - r * 0.88, 2 * r * 0.88, 2 * r * 0.88, fill=fill, stroke=stroke, sw=sw, layer=layer, group=group)
        if kind == "triangle":
            pts = [(cx, cy - r * 1.15), (cx + r * 1.05, cy + r * 0.85), (cx - r * 1.05, cy + r * 0.85)]
            return self.poly(pts, closed=True, fill=fill, stroke=stroke, sw=sw, layer=layer, group=group)
        if kind == "diamond":
            pts = [(cx, cy - r * 1.18), (cx + r * 1.05, cy), (cx, cy + r * 1.18), (cx - r * 1.05, cy)]
            return self.poly(pts, closed=True, fill=fill, stroke=stroke, sw=sw, layer=layer, group=group)
        return self.ellipse(cx, cy, r, r, fill=fill, stroke=stroke, sw=sw, layer=layer, group=group)

    def flame_icon(
        self,
        cx: float,
        cy: float,
        scale: float = 1.0,
        *,
        layer: str = "04_Arrows",
        group: str | None = None,
    ) -> str:
        """CF-IPT / TTL style vector 'Learnable' flame badge (3-layer solid vector flame: crimson + orange + gold)."""
        gid = group or self._next_id("flame")
        s = float(scale)
        outer_rel = [
            (0.0, -6.2),
            (1.3, -4.4),
            (2.4, -2.5),
            (2.2, -0.8),
            (3.4, -2.1),
            (4.3, -0.3),
            (4.5, 1.9),
            (3.7, 4.0),
            (2.1, 5.4),
            (0.0, 5.8),
            (-2.2, 5.3),
            (-3.9, 3.8),
            (-4.4, 1.6),
            (-3.8, -0.7),
            (-2.3, -2.4),
            (-1.9, -0.7),
            (-1.2, -3.5),
        ]
        outer_pts = [(cx + dx * s, cy + dy * s) for dx, dy in outer_rel]
        self.poly(
            outer_pts,
            closed=True,
            fill="#EF4444",
            stroke="#B91C1C",
            sw=0.45 * max(0.75, s),
            join="round",
            layer=layer,
            group=gid,
        )
        mid_rel = [
            (0.0, -3.4),
            (1.6, -1.0),
            (2.8, 1.3),
            (2.2, 3.8),
            (0.0, 5.1),
            (-2.2, 3.8),
            (-2.7, 1.3),
            (-1.4, -1.0),
        ]
        self.poly([(cx + dx * s, cy + dy * s) for dx, dy in mid_rel], closed=True, fill="#FB923C", stroke=None, join="round", layer=layer, group=gid)
        inner_rel = [
            (0.1, -1.1),
            (1.2, 0.5),
            (1.8, 2.2),
            (1.3, 4.0),
            (0.0, 4.9),
            (-1.3, 4.0),
            (-1.7, 2.2),
            (-0.9, 0.4),
        ]
        self.poly([(cx + dx * s, cy + dy * s) for dx, dy in inner_rel], closed=True, fill="#FEF08A", stroke=None, join="round", layer=layer, group=gid)
        return gid

    def snowflake_icon(
        self,
        cx: float,
        cy: float,
        scale: float = 1.0,
        *,
        color: str = "#0284C7",
        layer: str = "04_Arrows",
        group: str | None = None,
    ) -> str:
        """CF-IPT / TTL style crisp 6-arm vector 'Frozen' snowflake badge."""
        gid = group or self._next_id("snow")
        s = float(scale)
        r_main = 5.0 * s
        r_br = 2.9 * s
        br_len = 1.9 * s
        sw_arm = 0.85 * max(0.75, s)
        sw_br = 0.68 * max(0.75, s)
        # Subtle white halo disc underneath so snowflake pops on any tinted block
        self.ellipse(cx, cy, r_main * 1.05, r_main * 1.05, fill="#FFFFFF", stroke=None, opacity=75, layer=layer, group=gid)
        for k in range(6):
            ang = math.radians(k * 60.0 - 90.0)
            ux, uy = math.cos(ang), math.sin(ang)
            self.poly([(cx, cy), (cx + ux * r_main, cy + uy * r_main)], closed=False, stroke=color, sw=sw_arm, cap="round", layer=layer, group=gid)
            bx, by = cx + ux * r_br, cy + uy * r_br
            for side in (-1.0, 1.0):
                ang_b = ang + side * math.radians(52.0)
                self.poly(
                    [(bx, by), (bx + math.cos(ang_b) * br_len, by + math.sin(ang_b) * br_len)],
                    closed=False,
                    stroke=color,
                    sw=sw_br,
                    cap="round",
                    layer=layer,
                    group=gid,
                )
        self.ellipse(cx, cy, 1.05 * s, 1.05 * s, fill="#FFFFFF", stroke=color, sw=0.6 * max(0.75, s), layer=layer, group=gid)
        return gid

    def op_node(
        self,
        cx: float,
        cy: float,
        kind: str = "plus",
        r: float = 5.4,
        *,
        fill: str = "#FFFFFF",
        stroke: str = "#334155",
        sym_color: str | None = None,
        sw: float = 0.85,
        layer: str = "04_Arrows",
        group: str | None = None,
    ) -> str:
        """Pure-vector operator circle node: 'plus' (⊕), 'times' (⊗), 'concat' (©), or 'sigmoid' (S)."""
        gid = group or self._next_id(f"op_{kind}")
        scol = sym_color or stroke
        self.ellipse(cx, cy, r, r, fill=fill, stroke=stroke, sw=sw, layer=layer, group=gid)
        if kind in ("plus", "xor"):
            arm = r * 0.58
            self.poly([(cx - arm, cy), (cx + arm, cy)], closed=False, stroke=scol, sw=sw * 1.05, cap="round", layer=layer, group=gid)
            self.poly([(cx, cy - arm), (cx, cy + arm)], closed=False, stroke=scol, sw=sw * 1.05, cap="round", layer=layer, group=gid)
        elif kind == "times":
            arm = r * 0.46
            self.poly([(cx - arm, cy - arm), (cx + arm, cy + arm)], closed=False, stroke=scol, sw=sw * 1.05, cap="round", layer=layer, group=gid)
            self.poly([(cx - arm, cy + arm), (cx + arm, cy - arm)], closed=False, stroke=scol, sw=sw * 1.05, cap="round", layer=layer, group=gid)
        elif kind == "concat":
            self.text(cx, cy, "C", size=r * 1.35, font="Arial-BoldMT", fill=scol, align="center", valign="center", layer="05_Text", group=gid)
        elif kind == "sigmoid":
            self.text(cx, cy, "S", size=r * 1.35, font="Arial-BoldMT", fill=scol, align="center", valign="center", layer="05_Text", group=gid)
        return gid

    def block_arrow(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        shaft_w: float = 4.6,
        head_w: float = 9.0,
        head_len: float = 5.8,
        fill: str | None = "#F1F5F9",
        stroke: str | None = "#64748B",
        sw: float = 0.75,
        gradient: dict[str, Any] | None = None,
        opacity: float = 100.0,
        layer: str = "03_Data",
        group: str | None = None,
    ) -> str:
        """CF-IPT style wide hollow or gradient block transformation arrow."""
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy) or 1.0
        ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux
        hl = min(head_len, dist * 0.55)
        bx, by = x2 - ux * hl, y2 - uy * hl
        hs = shaft_w / 2.0
        hh = head_w / 2.0
        pts = [
            (x1 + nx * hs, y1 + ny * hs),
            (bx + nx * hs, by + ny * hs),
            (bx + nx * hh, by + ny * hh),
            (x2, y2),
            (bx - nx * hh, by - ny * hh),
            (bx - nx * hs, by - ny * hs),
            (x1 - nx * hs, y1 - ny * hs),
        ]
        return self.poly(pts, closed=True, fill=fill, stroke=stroke, sw=sw, gradient=gradient, opacity=opacity, join="round", layer=layer, group=group)

    def trapezoid(
        self,
        x: float,
        yc: float,
        w: float,
        h_left: float,
        h_right: float,
        *,
        fill: str | None = "#E0F2FE",
        stroke: str | None = "#0369A1",
        sw: float = 0.85,
        gradient: dict[str, Any] | None = None,
        opacity: float = 100.0,
        layer: str = "02_Architecture",
        group: str | None = None,
    ) -> str:
        """TTL style encoder/decoder trapezoid centered vertically at yc."""
        pts = [
            (x, yc - h_left / 2.0),
            (x + w, yc - h_right / 2.0),
            (x + w, yc + h_right / 2.0),
            (x, yc + h_left / 2.0),
        ]
        return self.poly(pts, closed=True, fill=fill, stroke=stroke, sw=sw, gradient=gradient, opacity=opacity, join="round", layer=layer, group=group)

    def zoom_cone(
        self,
        p_src1: tuple[float, float],
        p_src2: tuple[float, float],
        p_dst1: tuple[float, float],
        p_dst2: tuple[float, float],
        *,
        stroke: str = "#475569",
        fill: str | None = "#EFF6FF",
        fill_opacity: float = 28.0,
        sw: float = 0.85,
        dash: list[float] | None = None,
        layer: str = "01_Panels",
        group: str | None = None,
    ) -> str:
        """CF-IPT style diverging dashed zoom-out projection cone linking a module to its expanded sub-panel."""
        gid = group or self._next_id("zoom_cone")
        d_pat = dash if dash is not None else [2.6, 1.8]
        if fill:
            self.poly([p_src1, p_dst1, p_dst2, p_src2], closed=True, fill=fill, stroke=None, opacity=fill_opacity, layer=layer, group=gid)
        self.poly([p_src1, p_dst1], closed=False, stroke=stroke, sw=sw, dash=d_pat, layer=layer, group=gid)
        self.poly([p_src2, p_dst2], closed=False, stroke=stroke, sw=sw, dash=d_pat, layer=layer, group=gid)
        return gid

    def density_curve(
        self,
        x0: float,
        y_base: float,
        w: float,
        peak_h: float,
        *,
        mu_frac: float = 0.5,
        sigma_frac: float = 0.16,
        fill: str = "#93C5FD",
        stroke: str = "#0066A2",
        fill_opacity: float = 42.0,
        sw: float = 1.1,
        steps: int = 36,
        layer: str = "03_Data",
        group: str | None = None,
    ) -> str:
        """TTL style smooth Gaussian distribution curve (translucent shaded fill + crisp top outline)."""
        gid = group or self._next_id("density")
        curve_pts = []
        for i in range(steps + 1):
            t = i / steps
            z = (t - mu_frac) / max(1e-4, sigma_frac)
            val = math.exp(-0.5 * z * z)
            xx = x0 + t * w
            yy = y_base - peak_h * val
            curve_pts.append((xx, yy))
        fill_pts = [(x0, y_base)] + curve_pts + [(x0 + w, y_base)]
        self.poly(fill_pts, closed=True, fill=fill, stroke=None, opacity=fill_opacity, layer=layer, group=gid)
        self.poly(curve_pts, closed=False, fill=None, stroke=stroke, sw=sw, cap="round", join="round", layer=layer, group=gid)
        return gid

    def to_jsx(self, out_ai: Path, out_pdf: Path, out_png: Path, png_scale: float = 400.0) -> str:
        payload = {
            "width": self.width,
            "height": self.height,
            "title": self.doc_title,
            "ops": self.ops,
            "out_ai": out_ai.resolve().as_posix(),
            "out_pdf": out_pdf.resolve().as_posix(),
            "out_png": out_png.resolve().as_posix(),
            "png_scale": float(png_scale),
        }
        return f"""// Auto-generated Native Adobe Illustrator 2025 Scientific Figure Builder
(function() {{
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
    var spec = {js(payload)};
    var priorCoord = app.coordinateSystem;
    app.coordinateSystem = CoordinateSystem.DOCUMENTCOORDINATESYSTEM;

    function rgb(hex) {{
        var c = new RGBColor();
        c.red = parseInt(hex.substr(1, 2), 16);
        c.green = parseInt(hex.substr(3, 2), 16);
        c.blue = parseInt(hex.substr(5, 2), 16);
        return c;
    }}

    // Close existing document with same target filename if open so re-runs are clean
    var targetAiFile = new File(spec.out_ai);
    for (var d = app.documents.length - 1; d >= 0; d--) {{
        try {{
            if (app.documents[d].name === targetAiFile.name || app.documents[d].name === spec.title + '.ai') {{
                app.documents[d].close(SaveOptions.DONOTSAVECHANGES);
            }}
        }} catch (eClose) {{}}
    }}

    var doc = app.documents.add(DocumentColorSpace.RGB, spec.width, spec.height);
    var ab = doc.artboards[0].artboardRect; // [left, top, right, bottom]
    function xy(x, y) {{ return [ab[0] + x, ab[1] - y]; }}

    // Pre-create ordered layers from bottom to top so Z-stacking is deterministic
    var layerOrder = [];
    var seenLayers = {{}};
    for (var i = 0; i < spec.ops.length; i++) {{
        var ln = spec.ops[i].layer || '01_Panels';
        if (!seenLayers[ln]) {{ seenLayers[ln] = true; layerOrder.push(ln); }}
    }}
    layerOrder.sort(); // e.g. 01_Panels (bottom) -> 05_Text (top)

    var defaultLayer = doc.layers[0];
    var layers = {{}};
    for (var li = 0; li < layerOrder.length; li++) {{
        var lyr = (li === 0) ? defaultLayer : doc.layers.add();
        lyr.name = layerOrder[li];
        // doc.layers.add() places new layer at TOP of stack! So sorting ascending puts 01 at bottom and 05 at top!
        layers[layerOrder[li]] = lyr;
    }}
    var groups = {{}};
    var gradCounter = 0;
    var warnings = [];

    function getParent(op) {{
        var lyr = layers[op.layer || '01_Panels'];
        if (!op.group) return lyr;
        var gkey = (op.layer || '01_Panels') + '::' + op.group;
        if (!groups[gkey]) {{
            var g = lyr.groupItems.add();
            g.name = op.group;
            groups[gkey] = g;
        }}
        return groups[gkey];
    }}

    function applyGradient(item, gspec) {{
        gradCounter++;
        var grad = doc.gradients.add();
        grad.name = 'PR_GRAD_' + gradCounter + '_' + (new Date().getTime() % 100000);
        grad.type = GradientType.LINEAR;
        while (grad.gradientStops.length < gspec.stops.length) grad.gradientStops.add();
        for (var s = 0; s < gspec.stops.length; s++) {{
            var st = grad.gradientStops[s];
            st.rampPoint = gspec.stops[s].offset;
            st.color = rgb(gspec.stops[s].color);
            if (gspec.stops[s].opacity !== undefined) st.opacity = gspec.stops[s].opacity;
            st.midPoint = 50;
        }}
        var gc = new GradientColor();
        gc.gradient = grad;
        item.filled = true;
        item.fillColor = gc;
        if (gspec.angle) {{
            item.rotate(gspec.angle, false, false, true, false, Transformation.CENTER);
        }}
    }}

    var currentOp = 'init';
    try {{
        for (var idx = 0; idx < spec.ops.length; idx++) {{
            var o = spec.ops[idx];
            currentOp = o.id + '(' + o.op + ')';
            var parent = getParent(o);

            if (o.op === 'rect') {{
                var rItem;
                if (o.radius && o.radius > 0) {{
                    rItem = parent.pathItems.roundedRectangle(ab[1] - o.y, ab[0] + o.x, o.w, o.h, o.radius, o.radius);
                }} else {{
                    rItem = parent.pathItems.rectangle(ab[1] - o.y, ab[0] + o.x, o.w, o.h);
                }}
                rItem.name = o.id;
                if (o.gradient) {{
                    applyGradient(rItem, o.gradient);
                }} else if (o.fill) {{
                    rItem.filled = true; rItem.fillColor = rgb(o.fill);
                }} else {{
                    rItem.filled = false;
                }}
                if (o.stroke) {{
                    rItem.stroked = true; rItem.strokeColor = rgb(o.stroke); rItem.strokeWidth = o.sw || 0.8;
                    if (o.dash && o.dash.length) rItem.strokeDashes = o.dash;
                }} else {{
                    rItem.stroked = false;
                }}
                if (o.opacity !== undefined && o.opacity < 100) rItem.opacity = o.opacity;

            }} else if (o.op === 'ellipse') {{
                var eItem = parent.pathItems.ellipse(ab[1] - o.y, ab[0] + o.x, o.w, o.h);
                eItem.name = o.id;
                if (o.fill) {{ eItem.filled = true; eItem.fillColor = rgb(o.fill); }} else {{ eItem.filled = false; }}
                if (o.stroke) {{ eItem.stroked = true; eItem.strokeColor = rgb(o.stroke); eItem.strokeWidth = o.sw || 0.8; }} else {{ eItem.stroked = false; }}
                if (o.opacity !== undefined && o.opacity < 100) eItem.opacity = o.opacity;

            }} else if (o.op === 'poly') {{
                var pItem = parent.pathItems.add();
                pItem.name = o.id;
                var pts = [];
                for (var p = 0; p < o.points.length; p++) pts.push(xy(o.points[p][0], o.points[p][1]));
                pItem.setEntirePath(pts);
                pItem.closed = !!o.closed;
                if (o.gradient) {{
                    applyGradient(pItem, o.gradient);
                }} else if (o.fill) {{
                    pItem.filled = true; pItem.fillColor = rgb(o.fill);
                }} else {{
                    pItem.filled = false;
                }}
                if (o.stroke) {{
                    pItem.stroked = true; pItem.strokeColor = rgb(o.stroke); pItem.strokeWidth = o.sw || 0.9;
                    if (o.dash && o.dash.length) pItem.strokeDashes = o.dash;
                    if (o.cap === 'round') pItem.strokeCap = StrokeCap.ROUNDENDCAP;
                    if (o.join === 'round') pItem.strokeJoin = StrokeJoin.ROUNDENDJOIN;
                }} else {{
                    pItem.stroked = false;
                }}
                if (o.opacity !== undefined && o.opacity < 100) pItem.opacity = o.opacity;

            }} else if (o.op === 'image') {{
                var imgFile = new File(o.file);
                if (!imgFile.exists) throw new Error('Missing image asset: ' + o.file);
                var subG = parent.groupItems.add();
                subG.name = o.id + '_clipgrp';
                var placed = subG.placedItems.add();
                placed.file = imgFile;
                placed.width = o.w;
                placed.height = o.h;
                placed.left = ab[0] + o.x;
                placed.top = ab[1] - o.y;
                try {{ placed.embed(); }} catch (eEmb) {{}}
                if (o.radius && o.radius > 0) {{
                    var maskPath = subG.pathItems.roundedRectangle(ab[1] - o.y, ab[0] + o.x, o.w, o.h, o.radius, o.radius);
                    maskPath.filled = false; maskPath.stroked = false;
                    maskPath.move(subG, ElementPlacement.PLACEATBEGINNING);
                    maskPath.clipping = true;
                    subG.clipped = true;
                    if (o.stroke) {{
                        var borderR = parent.pathItems.roundedRectangle(ab[1] - o.y, ab[0] + o.x, o.w, o.h, o.radius, o.radius);
                        borderR.filled = false; borderR.stroked = true;
                        borderR.strokeColor = rgb(o.stroke); borderR.strokeWidth = o.sw || 0.8;
                    }}
                }} else if (o.stroke) {{
                    var borderB = parent.pathItems.rectangle(ab[1] - o.y, ab[0] + o.x, o.w, o.h);
                    borderB.filled = false; borderB.stroked = true;
                    borderB.strokeColor = rgb(o.stroke); borderB.strokeWidth = o.sw || 0.8;
                }}

            }} else if (o.op === 'text') {{
                var tf = parent.textFrames.add();
                tf.name = o.id;
                tf.contents = o.text.replace(/\\r\\n/g, '\\n').replace(/\\n/g, '\\r');
                var ca = tf.textRange.characterAttributes;
                ca.size = o.size;
                ca.fillColor = rgb(o.fill);
                if (o.leading) {{ ca.autoLeading = false; ca.leading = o.leading; }}
                try {{ ca.textFont = app.textFonts.getByName(o.font); }}
                catch (eFont) {{ warnings.push('FallbackFont:' + o.font); }}

                var just = Justification.LEFT;
                if (o.align === 'center') just = Justification.CENTER;
                else if (o.align === 'right') just = Justification.RIGHT;
                for (var pi = 0; pi < tf.paragraphs.length; pi++) {{
                    tf.paragraphs[pi].paragraphAttributes.justification = just;
                }}

                if (o.runs && o.runs.length) {{
                    for (var ri = 0; ri < o.runs.length; ri++) {{
                        var run = o.runs[ri];
                        for (var ci = run.start; ci < run.start + run.length && ci < tf.characters.length; ci++) {{
                            var chAttr = tf.characters[ci].characterAttributes;
                            if (run.size !== undefined) chAttr.size = run.size;
                            if (run.shift !== undefined) chAttr.baselineShift = run.shift;
                            if (run.color) chAttr.fillColor = rgb(run.color);
                            if (run.font) {{
                                try {{ chAttr.textFont = app.textFonts.getByName(run.font); }} catch (ef2) {{}}
                            }}
                        }}
                    }}
                }}

                if (o.rotation) tf.rotate(o.rotation);
                var bnd = tf.geometricBounds; // [left, top, right, bottom]
                var tw = bnd[2] - bnd[0], th = bnd[1] - bnd[3];
                var tx = ab[0] + o.x;
                if (o.align === 'center') tx -= tw / 2.0;
                else if (o.align === 'right') tx -= tw;
                var ty = ab[1] - o.y;
                if (o.valign === 'center') ty += th / 2.0;
                else if (o.valign === 'bottom') ty += th;
                tf.left = tx + (tf.left - bnd[0]);
                tf.top = ty + (tf.top - bnd[1]);
            }}
        }}

        app.redraw();

        // 1. Export high-res PNG24 preview directly from Illustrator
        var pngFile = new File(spec.out_png);
        if (pngFile.exists) pngFile.remove();
        var pngOpts = new ExportOptionsPNG24();
        pngOpts.antiAliasing = true;
        pngOpts.transparency = false;
        pngOpts.artBoardClipping = true;
        pngOpts.horizontalScale = spec.png_scale;
        pngOpts.verticalScale = spec.png_scale;
        doc.exportFile(pngFile, ExportType.PNG24, pngOpts);

        // 2. Save vector PDF directly from Illustrator
        var pdfFile = new File(spec.out_pdf);
        if (pdfFile.exists) pdfFile.remove();
        var pdfOpts = new PDFSaveOptions();
        pdfOpts.compatibility = PDFCompatibility.ACROBAT7;
        pdfOpts.preserveEditability = false;
        pdfOpts.acrobatLayers = false;
        doc.saveAs(pdfFile, pdfOpts);

        // 3. Save native editable Adobe Illustrator .ai document, then close cleanly so RAM stays pristine
        if (targetAiFile.exists) targetAiFile.remove();
        var aiOpts = new IllustratorSaveOptions();
        aiOpts.pdfCompatible = true;
        aiOpts.compressed = true;
        doc.saveAs(targetAiFile, aiOpts);
        var summary = 'OK|items=' + doc.pageItems.length + '|texts=' + doc.textFrames.length + '|layers=' + doc.layers.length + '|warn=' + warnings.join(',');
        doc.close(SaveOptions.DONOTSAVECHANGES);
        return summary;
    }} catch (err) {{
        return 'ERROR|' + currentOp + '|line=' + err.line + '|' + err.message;
    }} finally {{
        app.coordinateSystem = priorCoord;
    }}
}})();
"""
