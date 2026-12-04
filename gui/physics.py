"""PH 3039 LEGO Mini-Spectrometer — Optical Physics & Data Analysis Engine.

Exact ray-trace geometry matched to ``cad/build_spectrometer.py``:
  - Equilateral glass prism: side length s = 40.0 mm, apex angle A = 60.0 deg
  - Incident laser strikes entry face AB at the prism pivot origin (0, 0)
  - Detector arm slit radius: R_slit = 96.0 mm from the prism pivot axis
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Iterable, List, Optional, Tuple

import numpy as np

PRISM_APEX_DEG: float = 60.0
PRISM_SIDE_MM: float = 40.0
ARM_SLIT_RADIUS_MM: float = 96.0


def fresnel_reflectance(n1: float, n2: float, theta_i_rad: float) -> float:
    """Unpolarized Fresnel power reflectance R at an interface n1 -> n2."""
    sin_t = (n1 / n2) * math.sin(theta_i_rad)
    if abs(sin_t) >= 1.0 - 1e-12:
        return 1.0
    cos_i = math.cos(theta_i_rad)
    cos_t = math.sqrt(max(0.0, 1.0 - sin_t * sin_t))
    rs = (n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)
    rp = (n1 * cos_t - n2 * cos_i) / (n1 * cos_t + n2 * cos_i)
    return 0.5 * (rs * rs + rp * rp)


def prism_critical_incidence_deg(n: float, apex_deg: float = PRISM_APEX_DEG) -> float:
    """Incidence angle i_c (deg) where internal ray hits exit face AC at critical angle c."""
    if n <= 1.0:
        return 0.0
    c_rad = math.asin(1.0 / n)
    r1_rad = math.radians(apex_deg) - c_rad
    sin_ic = n * math.sin(r1_rad)
    sin_ic = max(-1.0, min(1.0, sin_ic))
    return math.degrees(math.asin(sin_ic))


def prism_min_deviation_deg(n: float, apex_deg: float = PRISM_APEX_DEG) -> Tuple[float, float]:
    """Return (D_min_deg, i_m_deg) for refractive index n and prism angle A."""
    a_rad = math.radians(apex_deg)
    sin_im = n * math.sin(a_rad / 2.0)
    if sin_im >= 1.0:
        return float("nan"), float("nan")
    i_m_deg = math.degrees(math.asin(sin_im))
    d_min_deg = 2.0 * i_m_deg - apex_deg
    return d_min_deg, i_m_deg


def refractive_index_from_min_deviation(
    d_min_deg: float, apex_deg: float = PRISM_APEX_DEG
) -> float:
    """Exact Snell formula: n = sin((A + D_min)/2) / sin(A/2)."""
    return math.sin(math.radians(0.5 * (apex_deg + d_min_deg))) / math.sin(
        math.radians(0.5 * apex_deg)
    )


def refractive_index_from_critical_incidence(
    i_c_deg: float, apex_deg: float = PRISM_APEX_DEG
) -> Tuple[float, float, float]:
    """Exact closed-form inversion from prism TIR incidence angle i_c.

    Returns (n, c_deg, r1_deg) where:
        sin(i_c) = n * sin(A - c),  sin(c) = 1 / n
        => n = sqrt(1 + ((sin(i_c) + cos(A)) / sin(A))^2)
    """
    a_rad = math.radians(apex_deg)
    ic_rad = math.radians(i_c_deg)
    term = (math.sin(ic_rad) + math.cos(a_rad)) / math.sin(a_rad)
    n = math.sqrt(1.0 + term * term)
    c_deg = math.degrees(math.asin(1.0 / n))
    r1_deg = apex_deg - c_deg
    return n, c_deg, r1_deg


def ray_trace_prism(
    i_deg: float,
    n: float = 1.515,
    apex_deg: float = PRISM_APEX_DEG,
    prism_side_mm: float = PRISM_SIDE_MM,
    arm_radius_mm: float = ARM_SLIT_RADIUS_MM,
) -> dict:
    """Trace a laser ray hitting entry face AB at (0, 0) through the equilateral prism.

    Returns dict with keys:
        is_tir, r1_deg, r2_deg, e_deg, dev_deg, arm_deg, parallax_deg,
        exit_xy_mm, transmitted_fraction, reflected_r_fraction.
    """
    i_rad = math.radians(i_deg)
    sin_r1 = math.sin(i_rad) / n
    if abs(sin_r1) >= 1.0:
        return {
            "is_tir": True,
            "r1_deg": float("nan"),
            "r2_deg": float("nan"),
            "e_deg": None,
            "dev_deg": None,
            "arm_deg": None,
            "parallax_deg": None,
            "exit_xy_mm": (0.0, 0.0),
            "transmitted_fraction": 0.0,
            "reflected_r_fraction": 0.0,
        }

    r1_rad = math.asin(sin_r1)
    r1_deg = math.degrees(r1_rad)
    r2_deg = apex_deg - r1_deg
    r2_rad = math.radians(r2_deg)

    # Exit point P2 on face AC in prism-local frame, rotated by -i into world frame
    h_tri = 0.5 * math.sqrt(3.0) * prism_side_mm
    denom = math.cos(r1_rad) + math.sqrt(3.0) * math.sin(r1_rad)
    t_ac = h_tri / denom if abs(denom) > 1e-9 else 0.0
    p2_lx = t_ac * math.cos(r1_rad)
    p2_ly = t_ac * math.sin(r1_rad)
    ci, si = math.cos(i_rad), math.sin(i_rad)
    p2_x = p2_lx * ci + p2_ly * si
    p2_y = -p2_lx * si + p2_ly * ci

    t1 = 1.0 - fresnel_reflectance(1.0, n, abs(i_rad))
    t3 = 1.0 - fresnel_reflectance(n, 1.0, abs(r1_rad))
    sin_e = n * math.sin(r2_rad)
    is_tir = sin_e >= 1.0 - 1e-9

    if is_tir:
        r2_refl = 1.0
        t2 = 0.0
        e_deg = None
        dev_deg = None
        arm_deg = None
        parallax_deg = None
    else:
        e_deg = math.degrees(math.asin(sin_e))
        dev_deg = i_deg + e_deg - apex_deg
        r2_refl = fresnel_reflectance(n, 1.0, abs(r2_rad))
        t2 = 1.0 - r2_refl

        # Intersect emergent ray P2 + L * (cos(-d), sin(-d)) with circle x^2 + y^2 = R^2
        d_rad = math.radians(dev_deg)
        ux, uy = math.cos(d_rad), -math.sin(d_rad)
        b_dot = p2_x * ux + p2_y * uy
        c_val = p2_x * p2_x + p2_y * p2_y - arm_radius_mm * arm_radius_mm
        disc = max(0.0, b_dot * b_dot - c_val)
        L = -b_dot + math.sqrt(disc)
        qx = p2_x + L * ux
        qy = p2_y + L * uy
        arm_deg = math.degrees(math.atan2(-qy, qx))
        parallax_deg = arm_deg - dev_deg

    return {
        "is_tir": is_tir,
        "r1_deg": r1_deg,
        "r2_deg": r2_deg,
        "e_deg": e_deg,
        "dev_deg": dev_deg,
        "arm_deg": arm_deg,
        "parallax_deg": parallax_deg,
        "exit_xy_mm": (p2_x, p2_y),
        "transmitted_fraction": max(0.0, t1 * t2),
        "reflected_r_fraction": max(0.0, t1 * r2_refl * t3),
    }


def correct_arm_parallax(
    i_deg: float,
    arm_deg: float,
    n_est: float = 1.515,
    prism_side_mm: float = PRISM_SIDE_MM,
    arm_radius_mm: float = ARM_SLIT_RADIUS_MM,
) -> float:
    """Convert raw detector arm angle phi_arm into true ray deviation d (deg).

    The emergent ray leaves face AC at P2(i, n_est) != (0, 0), hitting the arm slit
    at Q = R * (cos(phi_arm), -sin(phi_arm)). The exact ray direction vector is Q - P2,
    so true deviation d = atan2(-(Qy - P2y), (Qx - P2x)).
    """
    if i_deg <= 0.1 or n_est <= 1.0:
        return arm_deg

    i_rad = math.radians(i_deg)
    sin_r1 = math.sin(i_rad) / n_est
    if abs(sin_r1) >= 1.0:
        return arm_deg

    r1_rad = math.asin(sin_r1)
    h_tri = 0.5 * math.sqrt(3.0) * prism_side_mm
    denom = math.cos(r1_rad) + math.sqrt(3.0) * math.sin(r1_rad)
    t_ac = h_tri / denom if abs(denom) > 1e-9 else 0.0
    p2_lx = t_ac * math.cos(r1_rad)
    p2_ly = t_ac * math.sin(r1_rad)
    ci, si = math.cos(i_rad), math.sin(i_rad)
    p2_x = p2_lx * ci + p2_ly * si
    p2_y = -p2_lx * si + p2_ly * ci

    phi_rad = math.radians(arm_deg)
    qx = arm_radius_mm * math.cos(phi_rad)
    qy = -arm_radius_mm * math.sin(phi_rad)
    return math.degrees(math.atan2(-(qy - p2_y), qx - p2_x))


@dataclass
class Exp17FitResult:
    """Fitted optical parameters from Experiment 17 (d vs i) measurements."""

    valid: bool
    n_fit: float = float("nan")
    n_err: float = float("nan")
    d_min_deg: float = float("nan")
    d_min_err: float = float("nan")
    i_m_deg: float = float("nan")
    rmse_deg: float = float("nan")
    r_squared: float = float("nan")
    curve_i: Tuple[float, ...] = ()
    curve_d: Tuple[float, ...] = ()
    message: str = ""


def _snell_deviation_array(i_arr: np.ndarray, n: float, apex_deg: float = PRISM_APEX_DEG) -> np.ndarray:
    """Vectorized Snell deviation d(i; n) returning NaN in the TIR region."""
    i_rad = np.radians(i_arr)
    sin_r1 = np.sin(i_rad) / n
    out = np.full_like(i_arr, np.nan, dtype=float)
    valid1 = np.abs(sin_r1) < 1.0
    if not np.any(valid1):
        return out
    r1 = np.arcsin(sin_r1[valid1])
    r2 = math.radians(apex_deg) - r1
    sin_e = n * np.sin(r2)
    valid2 = np.abs(sin_e) < 1.0 - 1e-9
    idx = np.where(valid1)[0][valid2]
    e_deg = np.degrees(np.arcsin(sin_e[valid2]))
    out[idx] = i_arr[idx] + e_deg - apex_deg
    return out


def fit_exp17_snell(
    i_values: Iterable[float],
    d_values: Iterable[float],
    apex_deg: float = PRISM_APEX_DEG,
) -> Exp17FitResult:
    """Fit exact Snell prism deviation curve d(i; n) by coarse grid + Gauss-Newton.

    Zero SciPy dependency — pure NumPy so it runs natively with system Python + PySide6.
    """
    i_arr = np.asarray(list(i_values), dtype=float)
    d_arr = np.asarray(list(d_values), dtype=float)
    mask = np.isfinite(i_arr) & np.isfinite(d_arr) & (i_arr > 5.0) & (i_arr < 88.0)
    i_arr = i_arr[mask]
    d_arr = d_arr[mask]

    if i_arr.size < 2:
        return Exp17FitResult(valid=False, message="Capture at least 2 points to fit Snell's Law.")

    # Coarse search over realistic optical glass / acrylic / liquid prism range [1.25, 1.95]
    n_grid = np.linspace(1.25, 1.95, 701)
    best_n = 1.515
    best_sse = float("inf")
    for n_cand in n_grid:
        pred = _snell_deviation_array(i_arr, float(n_cand), apex_deg)
        if np.any(~np.isfinite(pred)):
            continue
        sse = float(np.sum((d_arr - pred) ** 2))
        if sse < best_sse:
            best_sse = sse
            best_n = float(n_cand)

    if not math.isfinite(best_sse):
        # Fallback: drop points that are physically impossible for all n, or estimate from min d
        d_min_obs = float(np.min(d_arr))
        best_n = refractive_index_from_min_deviation(d_min_obs, apex_deg)
        best_n = max(1.20, min(1.95, best_n))

    # Fine golden-section / damped Gauss-Newton refinement
    n_cur = best_n
    eps = 1e-5
    for _ in range(15):
        p0 = _snell_deviation_array(i_arr, n_cur, apex_deg)
        pp = _snell_deviation_array(i_arr, n_cur + eps, apex_deg)
        pm = _snell_deviation_array(i_arr, n_cur - eps, apex_deg)
        if np.any(~np.isfinite(p0)) or np.any(~np.isfinite(pp)) or np.any(~np.isfinite(pm)):
            break
        res = d_arr - p0
        jac = (pp - pm) / (2.0 * eps)
        jj = float(np.dot(jac, jac))
        if jj < 1e-12:
            break
        step = float(np.dot(jac, res)) / jj
        n_next = max(1.15, min(2.05, n_cur + 0.8 * step))
        p_next = _snell_deviation_array(i_arr, n_next, apex_deg)
        if np.all(np.isfinite(p_next)) and np.sum((d_arr - p_next) ** 2) <= np.sum(res ** 2):
            n_cur = n_next
        else:
            break
        if abs(step) < 1e-6:
            break

    pred = _snell_deviation_array(i_arr, n_cur, apex_deg)
    valid_pred = np.isfinite(pred)
    if np.count_nonzero(valid_pred) < 2:
        return Exp17FitResult(valid=False, message="Points lie outside physical transmission range.")

    res = d_arr[valid_pred] - pred[valid_pred]
    dof = max(1, res.size - 1)
    sse = float(np.sum(res ** 2))
    rmse = math.sqrt(sse / res.size)
    ss_tot = float(np.sum((d_arr[valid_pred] - np.mean(d_arr[valid_pred])) ** 2))
    r2 = 1.0 - (sse / ss_tot) if ss_tot > 1e-9 else 1.0

    # Parameter standard error from Jacobian
    pp = _snell_deviation_array(i_arr[valid_pred], n_cur + 1e-4, apex_deg)
    pm = _snell_deviation_array(i_arr[valid_pred], n_cur - 1e-4, apex_deg)
    if np.all(np.isfinite(pp)) and np.all(np.isfinite(pm)):
        jac = (pp - pm) / 2e-4
        jj = float(np.dot(jac, jac))
        sigma2 = sse / dof
        n_err = math.sqrt(sigma2 / jj) if jj > 1e-12 else 0.005
    else:
        n_err = 0.005
    # Include encoder resolution floor (~0.09 deg => ~0.0015 in n)
    n_err = max(n_err, 0.0015)

    d_min, i_m = prism_min_deviation_deg(n_cur, apex_deg)
    # Propagate dD/dn = 2 * sin(A/2) / cos((A + D_min)/2) [rad] -> deg
    cos_half = math.cos(math.radians(0.5 * (apex_deg + d_min)))
    dd_dn_deg = math.degrees(2.0 * math.sin(math.radians(0.5 * apex_deg)) / max(0.05, cos_half))
    d_min_err = max(0.05, dd_dn_deg * n_err)

    # Generate smooth fitted curve from just above i_c to 78 deg
    ic = prism_critical_incidence_deg(n_cur, apex_deg)
    i_start = max(ic + 0.6, min(float(np.min(i_arr)) - 3.0, 22.0))
    i_end = max(float(np.max(i_arr)) + 4.0, 75.0)
    i_end = min(84.0, i_end)
    i_curve = np.linspace(i_start, i_end, 160)
    d_curve = _snell_deviation_array(i_curve, n_cur, apex_deg)
    ok_c = np.isfinite(d_curve)

    return Exp17FitResult(
        valid=True,
        n_fit=n_cur,
        n_err=n_err,
        d_min_deg=d_min,
        d_min_err=d_min_err,
        i_m_deg=i_m,
        rmse_deg=rmse,
        r_squared=r2,
        curve_i=tuple(float(x) for x in i_curve[ok_c]),
        curve_d=tuple(float(x) for x in d_curve[ok_c]),
        message=f"Snell fit converged ({res.size} pts, RMSE = {rmse:.2f}°)",
    )


@dataclass
class Exp18AnalysisResult:
    """TIR critical-angle analysis result from Sensor R (A2) sweep."""

    valid: bool
    i_c_deg: float = float("nan")
    i_c_err: float = float("nan")
    c_deg: float = float("nan")
    osr_deg: float = float("nan")
    r1_deg: float = float("nan")
    n_crit: float = float("nan")
    n_err: float = float("nan")
    baseline_low: float = 0.0
    plateau_high: float = 0.0
    snr: float = 0.0
    binned_i: Tuple[float, ...] = ()
    binned_intensity: Tuple[float, ...] = ()
    binned_slope: Tuple[float, ...] = ()
    fresnel_curve_i: Tuple[float, ...] = ()
    fresnel_curve_y: Tuple[float, ...] = ()
    message: str = ""


def analyze_exp18_tir(
    i_values: Iterable[float],
    intensity_values: Iterable[float],
    manual_ic_deg: Optional[float] = None,
    apex_deg: float = PRISM_APEX_DEG,
) -> Exp18AnalysisResult:
    """Detect the TIR critical-angle knee i_c from a Sensor R (A2) intensity sweep.

    Because the A4 paper diffuser broadens the laser transition slightly (~0.8-1.5 deg),
    we bin the raw sweep into 0.25 deg bins, apply a lightweight Gaussian smoothing kernel,
    compute the negative slope (-dI/di), and locate the steepest Fresnel drop (or use the
    user's manual cursor override) to compute exact c, OSR=2c, and n = 1 / sin(c).
    """
    i_arr = np.asarray(list(i_values), dtype=float)
    y_arr = np.asarray(list(intensity_values), dtype=float)
    mask = np.isfinite(i_arr) & np.isfinite(y_arr)
    i_arr = i_arr[mask]
    y_arr = y_arr[mask]

    if i_arr.size < 8:
        return Exp18AnalysisResult(
            valid=False,
            message="Sweep prism slowly across 15°–50° to capture TIR transition (need ≥ 8 samples).",
        )

    i_min, i_max = float(np.min(i_arr)), float(np.max(i_arr))
    if i_max - i_min < 4.0:
        return Exp18AnalysisResult(
            valid=False,
            message=f"Angle span too narrow ({i_max - i_min:.1f}°). Rotate prism across at least 10°.",
        )

    # Bin into regular 0.30 deg grid to handle irregular manual rotation speed cleanly
    bin_step = 0.30
    edges = np.arange(i_min, i_max + bin_step, bin_step)
    bx_list: List[float] = []
    by_list: List[float] = []
    for k in range(len(edges) - 1):
        in_bin = (i_arr >= edges[k]) & (i_arr < edges[k + 1])
        if np.any(in_bin):
            bx_list.append(float(0.5 * (edges[k] + edges[k + 1])))
            by_list.append(float(np.median(y_arr[in_bin])))

    if len(bx_list) < 6:
        return Exp18AnalysisResult(valid=False, message="Need wider continuous sweep across TIR knee.")

    bx = np.asarray(bx_list, dtype=float)
    by = np.asarray(by_list, dtype=float)

    # Interpolate onto uniform 0.25 deg grid for clean derivative & smoothing
    ux = np.arange(bx[0], bx[-1] + 1e-6, 0.25)
    uy_raw = np.interp(ux, bx, by)

    # Smooth with a 7-point Gaussian kernel (sigma ~ 0.45 deg, matches A4 diffuser width)
    k_idx = np.arange(-3, 4, dtype=float)
    kernel = np.exp(-0.5 * (k_idx / 1.6) ** 2)
    kernel /= np.sum(kernel)
    uy_pad = np.pad(uy_raw, 3, mode="edge")
    uy = np.convolve(uy_pad, kernel, mode="valid")

    # Numerical derivative: TIR is HIGH for small i, LOW for large i -> -dI/di peaks at i_c!
    neg_slope = -np.gradient(uy, ux)

    low_val = float(np.percentile(uy, 10))
    high_val = float(np.percentile(uy, 92))
    span = high_val - low_val
    noise_est = max(1.0, float(np.std(uy_raw - uy)))
    snr = span / noise_est

    if manual_ic_deg is not None:
        i_c = float(manual_ic_deg)
        i_c_err = 0.25
        method = "manual cursor"
    else:
        if span < 12.0:
            return Exp18AnalysisResult(
                valid=False,
                baseline_low=low_val,
                plateau_high=high_val,
                snr=snr,
                binned_i=tuple(float(v) for v in ux),
                binned_intensity=tuple(float(v) for v in uy),
                binned_slope=tuple(float(v) for v in np.maximum(0.0, neg_slope)),
                message=f"Signal contrast too small (ΔA2 = {span:.1f}). Check Sensor R diffuser & laser.",
            )
        # Peak of -dI/di in the physically reasonable incidence range [10, 55] deg
        phys = (ux >= 8.0) & (ux <= 55.0)
        search_slope = np.where(phys, neg_slope, -1e9)
        peak_idx = int(np.argmax(search_slope))

        # Parabolic sub-bin interpolation around peak slope for smooth precision
        if 0 < peak_idx < len(ux) - 1:
            y0, y1, y2 = neg_slope[peak_idx - 1], neg_slope[peak_idx], neg_slope[peak_idx + 1]
            denom = y0 - 2.0 * y1 + y2
            delta = 0.5 * (y0 - y2) / denom if abs(denom) > 1e-9 else 0.0
            delta = max(-0.5, min(0.5, delta))
            i_c = float(ux[peak_idx] + delta * 0.25)
        else:
            i_c = float(ux[peak_idx])

        # Estimate uncertainty from half-max width of the transition slope
        half_peak = 0.5 * float(neg_slope[peak_idx])
        above = np.where(neg_slope >= half_peak)[0]
        fwhm = float((above[-1] - above[0]) * 0.25) if above.size >= 2 else 1.0
        i_c_err = max(0.15, min(1.5, 0.35 * fwhm))
        method = "auto dI/di knee"

    n_crit, c_deg, r1_deg = refractive_index_from_critical_incidence(i_c, apex_deg)
    n_hi, _, _ = refractive_index_from_critical_incidence(i_c + i_c_err, apex_deg)
    n_lo, _, _ = refractive_index_from_critical_incidence(i_c - i_c_err, apex_deg)
    n_err = max(0.002, 0.5 * abs(n_hi - n_lo))

    # Theoretical Fresnel reflectance curve scaled onto [low_val, high_val] for visual comparison
    fx = np.linspace(max(2.0, ux[0]), min(70.0, ux[-1]), 160)
    fy_norm = np.array(
        [ray_trace_prism(float(ang), n=n_crit, apex_deg=apex_deg)["reflected_r_fraction"] for ang in fx],
        dtype=float,
    )
    f_min, f_max = float(np.min(fy_norm)), float(np.max(fy_norm))
    if f_max - f_min > 1e-6:
        fy_scaled = low_val + (fy_norm - f_min) / (f_max - f_min) * span
    else:
        fy_scaled = np.full_like(fx, low_val)

    return Exp18AnalysisResult(
        valid=True,
        i_c_deg=i_c,
        i_c_err=i_c_err,
        c_deg=c_deg,
        osr_deg=2.0 * c_deg,
        r1_deg=r1_deg,
        n_crit=n_crit,
        n_err=n_err,
        baseline_low=low_val,
        plateau_high=high_val,
        snr=snr,
        binned_i=tuple(float(v) for v in ux),
        binned_intensity=tuple(float(v) for v in uy),
        binned_slope=tuple(float(v) for v in np.maximum(0.0, neg_slope)),
        fresnel_curve_i=tuple(float(v) for v in fx),
        fresnel_curve_y=tuple(float(v) for v in fy_scaled),
        message=f"TIR knee locked ({method}): i_c = {i_c:.2f}° ± {i_c_err:.2f}°  (SNR {snr:.1f}×)",
    )
