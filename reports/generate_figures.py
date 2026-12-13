#!/usr/bin/env python3
"""Generate publication-quality vector SVG figures directly from week8/data CSV logs."""

from __future__ import annotations

import glob
import math
from pathlib import Path
from typing import List, Tuple

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
FIG_DIR = Path(__file__).resolve().parent / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

import sys
sys.path.insert(0, str(ROOT))
from gui.physics import correct_arm_parallax, prism_critical_incidence_deg, prism_min_deviation_deg, ray_trace_prism


def snell_d(i_deg: np.ndarray, n: float, apex_deg: float = 60.0) -> np.ndarray:
    i_rad = np.radians(i_deg)
    sr1 = np.sin(i_rad) / n
    out = np.full_like(i_deg, np.nan, dtype=float)
    ok1 = np.abs(sr1) < 1.0
    r1 = np.arcsin(sr1[ok1])
    r2 = np.radians(apex_deg) - r1
    se = n * np.sin(r2)
    ok2 = np.abs(se) < 1.0 - 1e-9
    idx = np.where(ok1)[0][ok2]
    out[idx] = i_deg[idx] + np.degrees(np.arcsin(se[ok2])) - apex_deg
    return out


def load_exp17(path: Path) -> List[Tuple[float, float, int]]:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or line.startswith("index"):
                continue
            parts = line.strip().split(",")
            if len(parts) >= 6:
                rows.append((float(parts[1]), float(parts[2]), int(parts[5])))
    return rows


def load_exp18(path: Path) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    is_, n2, l2, d2 = [], [], [], []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.startswith("#") or line.startswith("index"):
                continue
            parts = line.strip().split(",")
            if len(parts) >= 7:
                is_.append(float(parts[2]))
                n2.append(int(parts[3]))
                l2.append(int(parts[5]))
                d2.append(int(parts[6]))
    return np.array(is_), np.array(n2), np.array(l2), np.array(d2)


def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build_fig1_exp17() -> None:
    files = sorted(DATA_DIR.glob("exp17_*.csv"))
    r2 = load_exp17(files[1])
    r3 = load_exp17(files[2])
    r4 = load_exp17(files[3])

    # Run 2 valid transmission points (i >= 29) & sub-critical points
    r2_sub = [(i, -a) for i, a, _ in r2 if i < 29.0]
    r2_ok = [(i, -a) for i, a, _ in r2 if i >= 29.0]
    r3_ok = [(i, -a) for i, a, _ in r3 if a < -15.0 and i >= 28.5]
    r4_ok = [(i, -a) for i, a, _ in r4 if a < -15.0 and i >= 28.5]

    n_raw = 1.4948
    n_par = 1.5398
    dm_raw, im_raw = prism_min_deviation_deg(n_raw)
    ic_raw = prism_critical_incidence_deg(n_raw)

    W, H = 680.0, 248.0
    # Left plot box (d vs i) and right plot box (residuals)
    L_box = (46.0, 24.0, 388.0, 206.0)
    R_box = (452.0, 24.0, 664.0, 206.0)

    def map_pt(box, x, y, x0, x1, y0, y1):
        bx0, by0, bx1, by1 = box
        px = bx0 + (x - x0) / (x1 - x0) * (bx1 - bx0)
        py = by1 - (y - y0) / (y1 - y0) * (by1 - by0)
        return px, py

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
        '<style>',
        'text { font-family: "DejaVu Sans", sans-serif; fill: #1f2937; }',
        '.title { font-size: 10.5px; font-weight: bold; }',
        '.ax { font-size: 9px; fill: #374151; }',
        '.tick { font-size: 8px; fill: #4b5563; }',
        '.leg { font-size: 7.8px; fill: #1f2937; }',
        '</style>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>',
    ]

    # --- LEFT PANEL: d vs i ---
    lx0, lx1, ly0, ly1 = 20.0, 65.0, 32.0, 56.0
    bx0, by0, bx1, by1 = L_box
    svg.append(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#fcfdff" stroke="#374151" stroke-width="0.9"/>')
    svg.append(f'<text x="{(bx0+bx1)/2:.1f}" y="14" text-anchor="middle" class="title">Deviation vs incidence angle (Runs 2–4)</text>')

    # Grid & ticks
    for xv in [25, 30, 35, 40, 45, 50, 55, 60, 65]:
        px, _ = map_pt(L_box, xv, ly0, lx0, lx1, ly0, ly1)
        svg.append(f'<line x1="{px:.1f}" y1="{by0}" x2="{px:.1f}" y2="{by1}" stroke="#e5e7eb" stroke-width="0.7"/>')
        svg.append(f'<line x1="{px:.1f}" y1="{by1}" x2="{px:.1f}" y2="{by1+3.5}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{px:.1f}" y="{by1+12.5}" text-anchor="middle" class="tick">{xv}</text>')
    for yv in [35, 40, 45, 50, 55]:
        _, py = map_pt(L_box, lx0, yv, lx0, lx1, ly0, ly1)
        svg.append(f'<line x1="{bx0}" y1="{py:.1f}" x2="{bx1}" y2="{py:.1f}" stroke="#e5e7eb" stroke-width="0.7"/>')
        svg.append(f'<line x1="{bx0-3.5}" y1="{py:.1f}" x2="{bx0}" y2="{py:.1f}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{bx0-6}" y="{py+2.8:.1f}" text-anchor="end" class="tick">{yv}</text>')

    svg.append(f'<text x="{(bx0+bx1)/2:.1f}" y="{H-6}" text-anchor="middle" class="ax">Angle of incidence i (deg)</text>')
    svg.append(f'<text x="13" y="{(by0+by1)/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 13 {(by0+by1)/2:.1f})">Deviation |arm| or d (deg)</text>')

    # Shaded TIR cutoff zone (i < ic_raw)
    px_ic, _ = map_pt(L_box, ic_raw, ly0, lx0, lx1, ly0, ly1)
    svg.append(f'<rect x="{bx0+0.5:.1f}" y="{by0+0.5:.1f}" width="{px_ic-bx0-0.5:.1f}" height="{by1-by0-1:.1f}" fill="#fef2f2" opacity="0.75"/>')
    svg.append(f'<line x1="{px_ic:.1f}" y1="{by0}" x2="{px_ic:.1f}" y2="{by1}" stroke="#dc2626" stroke-width="1.0" stroke-dasharray="3,2.5"/>')
    svg.append(f'<text x="{bx0+5:.1f}" y="{by0+12:.1f}" class="tick" style="fill:#b91c1c;font-weight:bold;">TIR (i &lt; i_c)</text>')

    # Curves: Snell fit (raw n=1.495) and parallax-corrected (n=1.540)
    for n_val, col, dash in [(n_raw, "#1d4ed8", ""), (n_par, "#7c3aed", 'stroke-dasharray="4,2.5"')]:
        ic_v = prism_critical_incidence_deg(n_val)
        xs = np.linspace(ic_v + 0.5, 64.5, 180)
        ys = snell_d(xs, n_val)
        pts = []
        for x, y in zip(xs, ys):
            if np.isfinite(y) and ly0 <= y <= ly1:
                px, py = map_pt(L_box, x, y, lx0, lx1, ly0, ly1)
                pts.append(f"{px:.1f},{py:.1f}")
        svg.append(f'<polyline fill="none" stroke="{col}" stroke-width="1.6" {dash} points="{" ".join(pts)}"/>')

    # Scatter: Run 3 (green triangles), Run 4 (orange diamonds), Run 2 sub-critical (open gray squares), Run 2 fit pts (solid blue circles)
    for x, y in r3_ok:
        if ly0 <= y <= ly1:
            px, py = map_pt(L_box, x, y, lx0, lx1, ly0, ly1)
            svg.append(f'<polygon points="{px:.1f},{py-3.4:.1f} {px-3.2:.1f},{py+2.6:.1f} {px+3.2:.1f},{py+2.6:.1f}" fill="#16a34a" opacity="0.82"/>')
    for x, y in r4_ok:
        if ly0 <= y <= ly1:
            px, py = map_pt(L_box, x, y, lx0, lx1, ly0, ly1)
            svg.append(f'<polygon points="{px:.1f},{py-3.3:.1f} {px+3.3:.1f},{py:.1f} {px:.1f},{py+3.3:.1f} {px-3.3:.1f},{py:.1f}" fill="#ea580c" opacity="0.82"/>')
    for x, y in r2_sub:
        px, py = map_pt(L_box, x, y, lx0, lx1, ly0, ly1)
        svg.append(f'<rect x="{px-2.6:.1f}" y="{py-2.6:.1f}" width="5.2" height="5.2" fill="#ffffff" stroke="#6b7280" stroke-width="1.1"/>')
    for x, y in r2_ok:
        px, py = map_pt(L_box, x, y, lx0, lx1, ly0, ly1)
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.3" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.8"/>')

    # Minimum deviation star/dot
    px_m, py_m = map_pt(L_box, im_raw, dm_raw, lx0, lx1, ly0, ly1)
    svg.append(f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="4.0" fill="#dc2626" stroke="#ffffff" stroke-width="1.0"/>')
    svg.append(f'<text x="{px_m-2:.1f}" y="{py_m+14:.1f}" text-anchor="middle" class="tick" style="fill:#b91c1c;font-weight:bold;">D_min = 36.7°</text>')

    # Legend inside top-right of left panel
    lg_x, lg_y = 222.0, 30.0
    svg.append(f'<rect x="{lg_x}" y="{lg_y}" width="160" height="74" rx="3" fill="#ffffff" fill-opacity="0.93" stroke="#d1d5db" stroke-width="0.7"/>')
    entries = [
        ("circle", "#1d4ed8", "Run 2 |arm| (fit, N=7)"),
        ("line", "#1d4ed8", "Snell fit (n=1.495, R²=0.976)"),
        ("dash", "#7c3aed", "Parallax fit (n=1.540)"),
        ("tri", "#16a34a", "Run 3 |arm| (left branch)"),
        ("dia", "#ea580c", "Run 4 |arm| (full sweep)"),
        ("sq", "#6b7280", "Run 2 sub-critical (excluded)"),
    ]
    for idx, (kind, col, text) in enumerate(entries):
        yy = lg_y + 10.5 + idx * 11.2
        if kind == "circle":
            svg.append(f'<circle cx="{lg_x+10}" cy="{yy-2.5}" r="2.8" fill="{col}"/>')
        elif kind == "line":
            svg.append(f'<line x1="{lg_x+5}" y1="{yy-2.5}" x2="{lg_x+15}" y2="{yy-2.5}" stroke="{col}" stroke-width="1.6"/>')
        elif kind == "dash":
            svg.append(f'<line x1="{lg_x+5}" y1="{yy-2.5}" x2="{lg_x+15}" y2="{yy-2.5}" stroke="{col}" stroke-width="1.5" stroke-dasharray="3,1.8"/>')
        elif kind == "tri":
            svg.append(f'<polygon points="{lg_x+10},{yy-5.2} {lg_x+7},{yy+0.2} {lg_x+13},{yy+0.2}" fill="{col}"/>')
        elif kind == "dia":
            svg.append(f'<polygon points="{lg_x+10},{yy-5.2} {lg_x+13},{yy-2.5} {lg_x+10},{yy+0.2} {lg_x+7},{yy-2.5}" fill="{col}"/>')
        elif kind == "sq":
            svg.append(f'<rect x="{lg_x+7.5}" y="{yy-5.0}" width="5" height="5" fill="#fff" stroke="{col}" stroke-width="1"/>')
        svg.append(f'<text x="{lg_x+20}" y="{yy}" class="leg">{esc(text)}</text>')

    # --- RIGHT PANEL: Run 2 Residuals ---
    rx0, rx1, ry0, ry1 = 26.0, 65.0, -1.6, 1.6
    bx0, by0, bx1, by1 = R_box
    svg.append(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#fcfdff" stroke="#374151" stroke-width="0.9"/>')
    svg.append(f'<text x="{(bx0+bx1)/2:.1f}" y="14" text-anchor="middle" class="title">Run 2 Snell fit residuals</text>')

    for xv in [30, 40, 50, 60]:
        px, _ = map_pt(R_box, xv, ry0, rx0, rx1, ry0, ry1)
        svg.append(f'<line x1="{px:.1f}" y1="{by0}" x2="{px:.1f}" y2="{by1}" stroke="#e5e7eb" stroke-width="0.7"/>')
        svg.append(f'<line x1="{px:.1f}" y1="{by1}" x2="{px:.1f}" y2="{by1+3.5}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{px:.1f}" y="{by1+12.5}" text-anchor="middle" class="tick">{xv}</text>')
    for yv in [-1.5, -1.0, -0.5, 0.0, 0.5, 1.0, 1.5]:
        _, py = map_pt(R_box, rx0, yv, rx0, rx1, ry0, ry1)
        col = "#9ca3af" if yv == 0 else "#e5e7eb"
        sw = "0.9" if yv == 0 else "0.6"
        svg.append(f'<line x1="{bx0}" y1="{py:.1f}" x2="{bx1}" y2="{py:.1f}" stroke="{col}" stroke-width="{sw}"/>')
        svg.append(f'<line x1="{bx0-3.5}" y1="{py:.1f}" x2="{bx0}" y2="{py:.1f}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{bx0-6}" y="{py+2.8:.1f}" text-anchor="end" class="tick">{yv:+.1f}</text>')

    # ±0.61 deg RMSE band
    for y_band in (-0.61, 0.61):
        _, pyb = map_pt(R_box, rx0, y_band, rx0, rx1, ry0, ry1)
        svg.append(f'<line x1="{bx0}" y1="{pyb:.1f}" x2="{bx1}" y2="{pyb:.1f}" stroke="#2563eb" stroke-width="0.9" stroke-dasharray="3,2.5"/>')
    svg.append(f'<text x="{bx1-5}" y="{map_pt(R_box, rx0, 0.72, rx0, rx1, ry0, ry1)[1]:.1f}" text-anchor="end" class="tick" style="fill:#1d4ed8;">±RMSE (0.61°)</text>')

    _, py0 = map_pt(R_box, rx0, 0.0, rx0, rx1, ry0, ry1)
    i2_arr = np.array([x for x, _ in r2_ok])
    y2_arr = np.array([y for _, y in r2_ok])
    res_arr = y2_arr - snell_d(i2_arr, n_raw)
    for x, r in zip(i2_arr, res_arr):
        px, py = map_pt(R_box, x, r, rx0, rx1, ry0, ry1)
        svg.append(f'<line x1="{px:.1f}" y1="{py0:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="#60a5fa" stroke-width="1.4"/>')
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="#1d4ed8" stroke="#ffffff" stroke-width="0.8"/>')

    svg.append(f'<text x="{(bx0+bx1)/2:.1f}" y="{H-6}" text-anchor="middle" class="ax">Angle of incidence i (deg)</text>')
    svg.append(f'<text x="415" y="{(by0+by1)/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 415 {(by0+by1)/2:.1f})">Residual (deg)</text>')

    svg.append("</svg>")
    out_path = FIG_DIR / "fig1_exp17_snell.svg"
    out_path.write_text("\n".join(svg), encoding="utf-8")
    print(f"Wrote {out_path}")


def build_fig2_exp18() -> None:
    files = sorted(DATA_DIR.glob("exp18_*.csv"))
    # Sweep 2 (N=713, covers wide range including 0..64 deg)
    is_, n2, l2, d2 = load_exp18(files[1])
    # Focus on positive sweep range [0, 62 deg]
    m = (is_ >= 0.0) & (is_ <= 62.0)
    ix = is_[m]
    order = np.argsort(ix)
    ix, n2m, l2m, d2m = ix[order], n2[m][order], l2[m][order], d2[m][order]

    W, H = 350.0, 212.0
    box = (44.0, 22.0, 336.0, 174.0)
    bx0, by0, bx1, by1 = box
    x0, x1, y0, y1 = 0.0, 62.0, -180.0, 820.0

    def mp(x, y):
        px = bx0 + (x - x0) / (x1 - x0) * (bx1 - bx0)
        py = by1 - (y - y0) / (y1 - y0) * (by1 - by0)
        return px, py

    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.0f} {H:.0f}" width="{W:.0f}" height="{H:.0f}">',
        '<style>',
        'text { font-family: "DejaVu Sans", sans-serif; fill: #1f2937; }',
        '.title { font-size: 9.8px; font-weight: bold; }',
        '.ax { font-size: 8.6px; fill: #374151; }',
        '.tick { font-size: 7.8px; fill: #4b5563; }',
        '.leg { font-size: 7.5px; fill: #1f2937; }',
        '</style>',
        f'<rect x="0" y="0" width="{W}" height="{H}" fill="#ffffff"/>',
        f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="#fcfdff" stroke="#374151" stroke-width="0.9"/>',
        f'<text x="{(bx0+bx1)/2:.1f}" y="13.5" text-anchor="middle" class="title">Exp 18 Sweep 2: Sensor R (A2) fault vs expected TIR</text>',
    ]

    for xv in [0, 10, 20, 30, 40, 50, 60]:
        px, _ = mp(xv, y0)
        svg.append(f'<line x1="{px:.1f}" y1="{by0}" x2="{px:.1f}" y2="{by1}" stroke="#e5e7eb" stroke-width="0.7"/>')
        svg.append(f'<line x1="{px:.1f}" y1="{by1}" x2="{px:.1f}" y2="{by1+3.5}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{px:.1f}" y="{by1+12.5}" text-anchor="middle" class="tick">{xv}</text>')
    for yv in [-150, 0, 200, 400, 600, 800]:
        _, py = mp(x0, yv)
        col = "#9ca3af" if yv == 0 else "#e5e7eb"
        svg.append(f'<line x1="{bx0}" y1="{py:.1f}" x2="{bx1}" y2="{py:.1f}" stroke="{col}" stroke-width="0.7"/>')
        svg.append(f'<line x1="{bx0-3.5}" y1="{py:.1f}" x2="{bx0}" y2="{py:.1f}" stroke="#374151" stroke-width="0.8"/>')
        svg.append(f'<text x="{bx0-6}" y="{py+2.6:.1f}" text-anchor="end" class="tick">{yv}</text>')

    # Expected TIR knee vertical guide from Exp 17 n=1.495 -> ic = 27.53 deg
    ic_pred = prism_critical_incidence_deg(1.4948)
    px_ic, _ = mp(ic_pred, y0)
    svg.append(f'<line x1="{px_ic:.1f}" y1="{by0}" x2="{px_ic:.1f}" y2="{by1}" stroke="#16a34a" stroke-width="1.0" stroke-dasharray="3,2.5"/>')

    # Theoretical expected Fresnel curve (scaled 20..460 ADC)
    fx = np.linspace(2.0, 60.0, 120)
    f_pts = []
    for ang in fx:
        r_frac = ray_trace_prism(float(ang), n=1.4948)["reflected_r_fraction"]
        px, py = mp(ang, 15.0 + 445.0 * r_frac)
        f_pts.append(f"{px:.1f},{py:.1f}")
    svg.append(f'<polyline fill="none" stroke="#16a34a" stroke-width="1.5" stroke-dasharray="4,2.5" points="{" ".join(f_pts)}"/>')

    # Actual logged traces (subsampled cleanly for crisp vector SVG)
    step = max(1, len(ix) // 140)
    for arr, col, sw in [(d2m, "#9ca3af", 1.5), (l2m, "#f59e0b", 1.5), (n2m, "#dc2626", 1.8)]:
        pts = [f"{mp(x, y)[0]:.1f},{mp(x, y)[1]:.1f}" for x, y in zip(ix[::step], arr[::step])]
        svg.append(f'<polyline fill="none" stroke="{col}" stroke-width="{sw}" points="{" ".join(pts)}"/>')

    # Clean direct trace annotations
    svg.append(f'<text x="{bx1-5}" y="{mp(58, 775)[1]:.1f}" text-anchor="end" class="leg" style="fill:#4b5563;">dark2 = 751 (3.67 V rail)</text>')
    svg.append(f'<text x="{bx1-5}" y="{mp(58, 560)[1]:.1f}" text-anchor="end" class="leg" style="fill:#b45309;">lit2 = 617 (laser ON droop)</text>')
    svg.append(f'<text x="{bx1-5}" y="{mp(58, -95)[1]:.1f}" text-anchor="end" class="leg" style="fill:#dc2626;font-weight:bold;">net2 = -135 (flat, no TIR)</text>')
    svg.append(f'<text x="{px_ic+4:.1f}" y="{mp(30, 325)[1]:.1f}" class="leg" style="fill:#15803d;">Expected TIR</text>')
    svg.append(f'<text x="{px_ic+4:.1f}" y="{mp(30, 245)[1]:.1f}" class="leg" style="fill:#15803d;">(i_c ≈ 27.5°)</text>')

    svg.append(f'<text x="{(bx0+bx1)/2:.1f}" y="{H-5}" text-anchor="middle" class="ax">Prism incidence angle i (deg)</text>')
    svg.append(f'<text x="12" y="{(by0+by1)/2:.1f}" text-anchor="middle" class="ax" transform="rotate(-90 12 {(by0+by1)/2:.1f})">ADC count (10-bit)</text>')

    svg.append("</svg>")
    out_path = FIG_DIR / "fig2_exp18_diag.svg"
    out_path.write_text("\n".join(svg), encoding="utf-8")
    print(f"Wrote {out_path}")


if __name__ == "__main__":
    build_fig1_exp17()
    build_fig2_exp18()
