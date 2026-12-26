#!/usr/bin/env python3
"""
Builds the deterministic 1920x1080 Industrial Tech-Brutalist FUI + Three.js 3D
Beginner Walkthrough Video (video/index.html) for PH 3039 LEGO Mini-Spectrometer V2.

- Embeds real V2 TopOpt 3D CAD meshes recolored to the user's EXACT real-world PLA colors:
    Matte Black (#1E2126), Pure White (#F4F6F8), Cobalt Blue (#2563EB), Safety Red-Orange (#FF4500)
- Integrates real lab photos & frame-synced H.264 video clips from video/assets/
- Integrates synthesized FUI mechanical SFX (video/assets/sfx.m4a)
- 100% deterministic GSAP timeline (108.0s) with window.OPENER = {W, H, DURATION, ready, tl, seek, seekFrame, clipsReady}
- Zero visible player chrome by default; ?debug=1 enables scrub bar; ?clean=1 holds at t=0 for snap.mjs / export-frames.mjs
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = ROOT / "cad"
OUT_HTML = ROOT / "video" / "index.html"

# Real-world filament colors extracted directly from user's lab photos in images and videos source/
REAL_PART_COLORS = {
    "01_unified_baseplate":     "#2A303B",  # Matte Black PLA (studio-lit charcoal so TopOpt ribs pop on #0D0D0D!)
    "02_prism_table_gear":      "#F4F6F8",  # Pure Matte White PLA
    "02b_center_shaft_pin":     "#A8B3C4",  # Light Slate / Steel-Grey PLA (clear visibility through bearings)
    "03_sensor_r_diffuser_box": "#2D3340",  # Matte Black PLA
    "04_stepper_pinion":        "#FF5C00",  # Safety Orange (optional stepper)
    "05_manual_detector_arm":   "#2563EB",  # Cobalt Royal Blue PLA
    "06_arm_slit_head":         "#2D3340",  # Matte Black PLA
    "07_laser_mount_block":     "#2D3340",  # Matte Black PLA
    "08_arm_encoder_pinion":    "#FF4500",  # Vibrant Red-Orange PLA
    "08b_pinion_retention_cap": "#FF5C00",  # Matching Red-Orange PLA
    "09_as5600_cradle":         "#2E3542",  # Matte Black PLA
    "10_base_foot":             "#282E38",  # Matte Black PLA
    "11_stepper_under_cradle":  "#2D3340",  # Matte Black PLA
}


def load_real_color_meshes():
    with open(CAD_DIR / "assembly_meshes.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    topopt_path = CAD_DIR / "topopt_meshes.json"
    topopt_map = {}
    if topopt_path.exists():
        with open(topopt_path, "r", encoding="utf-8") as f:
            topopt_map = json.load(f)

    # Keep only the 11 manual-mode parts (matches real lab photos!) & use TopOpt geometry where available
    skip_ids = {"04_stepper_pinion", "11_stepper_under_cradle"}
    out_parts = []
    for p in data["parts"]:
        pid = p["id"]
        if pid in skip_ids:
            continue
        mesh = topopt_map[pid]["mesh"] if pid in topopt_map else p["mesh"]
        out_parts.append({
            "id": pid,
            "label": p["label"],
            "qty": p["qty"],
            "color": REAL_PART_COLORS.get(pid, p["color"]),
            "group": p["group"],
            "mesh": mesh,
        })
    return {"meta": data["meta"], "parts": out_parts}


HTML_TEMPLATE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>PH 3039 // LEGO Mini-Spectrometer V2 — Beginner Guide</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<script src="https://cdn.jsdelivr.net/npm/gsap@3.12.5/dist/gsap.min.js"></script>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.161.0/build/three.module.js"}}
</script>
<style>
:root {
  --bg: #0D0D0D;
  --surface: #14161B;
  --surface-hi: #1C1F26;
  --border: rgba(255, 255, 255, 0.13);
  --border-hi: rgba(255, 255, 255, 0.28);
  --ink: #F4F5F7;
  --muted: #9CA3AF;
  --orange: #FF5C00;
  --orange-soft: rgba(255, 92, 0, 0.16);
  --blue: #2563EB;
  --cyan: #38BDF8;
  --mint: #10B981;
  --laser: #FF2438;
  --mono: "JetBrains Mono", ui-monospace, monospace;
  --disp: "Space Grotesk", system-ui, sans-serif;
}
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body {
  width: 100%; height: 100%; background: #000; overflow: hidden;
  font-family: var(--disp); color: var(--ink); -webkit-font-smoothing: antialiased;
}

/* Fixed 1920x1080 stage scaled cleanly to viewport */
#stage {
  position: fixed; left: 50%; top: 50%; width: 1920px; height: 1080px;
  transform: translate(-50%, -50%) scale(1);
  overflow: hidden; background: var(--bg);
}

/* Multi-layer Industrial Tech-Brutalist background (never flat!) */
#bg-grad {
  position: absolute; inset: 0; pointer-events: none;
  background:
    radial-gradient(62% 48% at 54% 96%, rgba(255, 92, 0, 0.14), transparent 72%),
    radial-gradient(50% 42% at 14% 12%, rgba(37, 99, 235, 0.12), transparent 68%),
    linear-gradient(180deg, #0A0B0E 0%, #0E1014 55%, #121318 100%);
}
#bg-grid {
  position: absolute; inset: -160px; pointer-events: none; opacity: 0.45;
  background-image:
    linear-gradient(to right, rgba(255,255,255,0.045) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(255,255,255,0.045) 1px, transparent 1px);
  background-size: 80px 80px;
  will-change: transform;
}
#bg-crosshairs {
  position: absolute; inset: -160px; pointer-events: none; opacity: 0.35;
  background-image: radial-gradient(circle, rgba(255, 92, 0, 0.55) 1.5px, transparent 1.5px);
  background-size: 240px 240px;
  background-position: 0 0;
  will-change: transform;
}

/* Live Three.js 3D CAD Stage */
#gl {
  position: absolute; inset: 0; width: 1920px; height: 1080px; display: block;
  z-index: 2;
}

/* Dark contrast scrims behind kinetic text zones */
.scrim-left {
  position: absolute; left: 0; top: 0; bottom: 0; width: 920px; z-index: 5; pointer-events: none;
  background: linear-gradient(90deg, rgba(10,11,14,0.88) 0%, rgba(10,11,14,0.52) 55%, transparent 100%);
  opacity: 0;
}
.scrim-bottom {
  position: absolute; left: 0; right: 0; bottom: 0; height: 340px; z-index: 5; pointer-events: none;
  background: linear-gradient(0deg, rgba(10,11,14,0.92) 0%, rgba(10,11,14,0.48) 55%, transparent 100%);
  opacity: 0;
}

/* Persistent Industrial FUI Outer Frame (stays outside camera zoom!) */
#fui-chrome {
  position: absolute; inset: 0; z-index: 30; pointer-events: none;
}
.fui-bar-top {
  position: absolute; top: 26px; left: 42px; right: 42px; height: 34px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 13px; letter-spacing: 0.08em; color: var(--muted);
}
.fui-bar-top .sys-id { color: var(--ink); font-weight: 600; display: flex; align-items: center; gap: 10px; }
.fui-bar-top .dot {
  width: 8px; height: 8px; border-radius: 50%; background: var(--orange);
  box-shadow: 0 0 10px var(--orange);
}
.fui-bar-top .mid-telemetry { display: flex; gap: 28px; color: #CBD5E1; }
.fui-bar-top .mid-telemetry b { color: var(--orange); font-weight: 600; }

.fui-bar-bot {
  position: absolute; bottom: 24px; left: 42px; right: 42px; height: 28px;
  display: flex; align-items: center; justify-content: space-between;
  border-top: 1px solid var(--border);
  font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; color: var(--muted);
}
.fui-progress-track {
  position: relative; width: 520px; height: 4px; background: rgba(255,255,255,0.12); overflow: hidden;
}
.fui-progress-fill {
  position: absolute; left: 0; top: 0; bottom: 0; width: 0%; background: var(--orange);
}

/* Corner industrial brackets */
.brk { position: absolute; width: 18px; height: 18px; border-color: rgba(255,92,0,0.65); border-style: solid; }
.brk.tl { top: 18px; left: 32px; border-width: 2px 0 0 2px; }
.brk.tr { top: 18px; right: 32px; border-width: 2px 2px 0 0; }
.brk.bl { bottom: 18px; left: 32px; border-width: 0 0 2px 2px; }
.brk.br { bottom: 18px; right: 32px; border-width: 0 2px 2px 0; }

/* Millimeter ruler edge ticks */
.ruler-left {
  position: absolute; left: 16px; top: 110px; bottom: 110px; width: 12px; opacity: 0.35;
  background-image: repeating-linear-gradient(to bottom, rgba(255,255,255,0.7) 0 1px, transparent 1px 16px);
}
.ruler-right {
  position: absolute; right: 16px; top: 110px; bottom: 110px; width: 12px; opacity: 0.35;
  background-image: repeating-linear-gradient(to bottom, rgba(255,255,255,0.7) 0 1px, transparent 1px 16px);
}

/* Dynamic DOM Overlay Layer */
#dom { position: absolute; inset: 0; z-index: 12; pointer-events: none; }

/* Kinetic Headlines — strictly max 2 tiers (1 tag + 1 bold sentence-case line) */
.k-block {
  position: absolute; opacity: 0; will-change: transform, opacity;
}
.k-tag {
  display: inline-flex; align-items: center; gap: 8px;
  font-family: var(--mono); font-size: 15px; font-weight: 600; letter-spacing: 0.1em;
  color: var(--orange); text-transform: uppercase;
  padding: 5px 11px; border: 1px solid rgba(255,92,0,0.55); background: rgba(13,13,13,0.82);
  margin-bottom: 14px;
}
.k-tag.blue { color: #60A5FA; border-color: rgba(59,130,246,0.55); }
.k-tag.mint { color: #34D399; border-color: rgba(16,185,129,0.55); }
.k-title {
  font-size: 64px; font-weight: 600; line-height: 1.05; letter-spacing: -0.025em;
  color: var(--ink); text-shadow: 0 6px 28px rgba(0,0,0,0.75);
}
.k-title.xl { font-size: 86px; }
.k-title.md { font-size: 52px; }
.k-title .acc { color: var(--orange); }
.k-title .blue { color: #60A5FA; }
.k-sub {
  margin-top: 14px; font-family: var(--mono); font-size: 20px; line-height: 1.45;
  color: #D1D5DB; background: rgba(13,13,13,0.72); display: inline-block; padding: 6px 12px;
  border-left: 3px solid var(--orange);
}

/* FUI Evidence Media Frames (Real Lab Photos & Video Clips) */
.fui-frame {
  position: absolute; opacity: 0; background: #101216;
  border: 1px solid var(--border-hi);
  box-shadow: 0 24px 64px rgba(0,0,0,0.72);
  overflow: hidden; will-change: transform, opacity;
}
.fui-frame-hdr {
  height: 30px; padding: 0 12px;
  display: flex; align-items: center; justify-content: space-between;
  background: #171A21; border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; color: #CBD5E1;
}
.fui-frame-hdr .rec { color: var(--orange); font-weight: 700; display: flex; align-items: center; gap: 6px; }
.fui-frame-hdr .rec::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--orange); }
.fui-frame-body { position: relative; width: 100%; height: calc(100% - 30px); overflow: hidden; background: #000; }
.fui-frame-body img, .fui-frame-body video {
  width: 100%; height: 100%; object-fit: cover; display: block;
}
.fui-frame-cap {
  position: absolute; left: 10px; bottom: 10px;
  font-family: var(--mono); font-size: 13px; font-weight: 600; color: #fff;
  background: rgba(13,13,13,0.82); padding: 4px 10px; border-left: 3px solid var(--orange);
}

/* Floating 3D-tracked FUI callout badges (Chapter 2 & 3) */
.callout {
  position: absolute; opacity: 0; pointer-events: none;
  font-family: var(--mono); font-size: 14px; font-weight: 600;
  color: var(--ink); background: rgba(13,13,13,0.88);
  border: 1px solid var(--border-hi); border-left: 4px solid var(--orange);
  padding: 7px 12px; white-space: nowrap; will-change: transform, opacity;
}
.callout small { display: block; font-size: 11px; color: var(--muted); font-weight: 500; margin-top: 2px; }
.callout.blue { border-left-color: var(--blue); }
.callout.white { border-left-color: #F4F6F8; }
.callout.mint { border-left-color: var(--mint); }

/* Hardware Spec Strip */
.spec-strip {
  position: absolute; left: 68px; bottom: 78px; display: flex; gap: 16px; opacity: 0;
}
.spec-cell {
  background: rgba(16,18,22,0.9); border: 1px solid var(--border-hi);
  padding: 12px 18px; min-width: 195px;
}
.spec-cell .k { font-family: var(--mono); font-size: 11px; color: var(--muted); letter-spacing: 0.08em; }
.spec-cell .v { font-family: var(--mono); font-size: 24px; font-weight: 700; color: var(--ink); margin-top: 4px; }
.spec-cell .v.org { color: var(--orange); }
.spec-cell .v.blu { color: #60A5FA; }
.spec-cell .v.mnt { color: var(--mint); }

/* Wiring Schematic Card (Chapter 4) */
#wiring-card {
  position: absolute; right: 64px; top: 110px; width: 720px; height: 530px; opacity: 0;
  background: rgba(16,18,23,0.94); border: 1px solid var(--border-hi);
  box-shadow: 0 24px 60px rgba(0,0,0,0.7);
}
#wiring-card .hdr {
  height: 36px; padding: 0 16px; display: flex; align-items: center; justify-content: space-between;
  background: #191D26; border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 13px; color: var(--orange); font-weight: 600;
}

/* Faithful Daylight-Mode PySide6 Desktop Studio UI (Chapter 5) */
#gui-mask {
  position: absolute; left: 56px; right: 56px; top: 80px; bottom: 70px;
  overflow: hidden; pointer-events: none; z-index: 15;
}
#gui-stage-wrap {
  position: absolute; left: 204px; top: 28px; width: 1400px; height: 840px;
  opacity: 0; transform-origin: 50% 50%; will-change: transform, opacity;
  background: #F4F5F7; color: #111827; border-radius: 12px;
  border: 2px solid rgba(255,255,255,0.3);
  box-shadow: 0 36px 90px rgba(0,0,0,0.85);
  overflow: hidden;
}
.gui-titlebar {
  height: 40px; background: #E5E7EB; border-bottom: 1px solid #D1D5DB;
  display: flex; align-items: center; justify-content: space-between; padding: 0 16px;
  font-family: var(--disp); font-size: 14px; font-weight: 600; color: #1F2937;
}
.gui-dots { display: flex; gap: 7px; }
.gui-dots span { width: 11px; height: 11px; border-radius: 50%; background: #9CA3AF; }
.gui-dots span:nth-child(1) { background: #EF4444; }
.gui-dots span:nth-child(2) { background: #F59E0B; }
.gui-dots span:nth-child(3) { background: #10B981; }
.gui-body { display: grid; grid-template-columns: 340px 1fr; height: calc(100% - 40px); }
.gui-side {
  background: #FFFFFF; border-right: 1px solid #E5E7EB; padding: 16px;
  display: flex; flex-direction: column; gap: 12px;
}
.gui-card {
  background: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 8px; padding: 11px 13px;
}
.gui-card-h {
  font-family: var(--mono); font-size: 11px; font-weight: 700; color: #6B7280;
  letter-spacing: 0.06em; margin-bottom: 8px; text-transform: uppercase;
}
.gui-btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 6px;
  padding: 8px 12px; border-radius: 6px; font-size: 13px; font-weight: 600;
  border: 1px solid #D1D5DB; background: #FFFFFF; color: #111827;
}
.gui-btn.primary { background: #2563EB; border-color: #2563EB; color: #FFFFFF; }
.gui-btn.active { background: #10B981; border-color: #059669; color: #FFFFFF; }
.gui-btn.clicked { box-shadow: 0 0 0 4px rgba(255,92,0,0.45); transform: scale(0.96); }
.gui-row {
  display: flex; align-items: center; justify-content: space-between;
  font-family: var(--mono); font-size: 13px; padding: 4px 0; border-bottom: 1px dashed #E5E7EB;
}
.gui-row:last-child { border-bottom: none; }
.gui-pill {
  font-family: var(--mono); font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 99px;
  background: #E5E7EB; color: #4B5563;
}
.gui-pill.ok { background: #D1FAE5; color: #065F46; }
.gui-main { padding: 16px 20px; display: flex; flex-direction: column; gap: 12px; background: #F3F4F6; }
.gui-tabs { display: flex; gap: 8px; }
.gui-tab {
  padding: 8px 16px; border-radius: 7px; font-size: 14px; font-weight: 600;
  background: #E5E7EB; color: #4B5563;
}
.gui-tab.on { background: #FFFFFF; color: #111827; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border-bottom: 2px solid #2563EB; }
.gui-dial-bar {
  background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; padding: 10px 16px;
  display: flex; align-items: center; justify-content: space-between;
}
.gui-plot-box {
  flex: 1; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; padding: 14px;
  display: flex; flex-direction: column;
}
#gui-cursor {
  position: absolute; left: 180px; top: 180px; width: 28px; height: 28px; z-index: 50;
  pointer-events: none; opacity: 0;
}

/* Chapter 6 Live Data Graphs Panel (Exp 17 Snell & Exp 18 TIR) */
#data-panel {
  position: absolute; right: 56px; top: 94px; width: 920px; height: 860px; opacity: 0;
  background: rgba(14,16,21,0.95); border: 1px solid var(--border-hi);
  box-shadow: 0 28px 80px rgba(0,0,0,0.8);
  padding: 22px 26px; display: flex; flex-direction: column; gap: 16px;
}
.dp-hdr {
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid var(--border); padding-bottom: 12px;
}
.dp-hdr .t { font-size: 28px; font-weight: 600; color: var(--ink); }
.dp-hdr .badge {
  font-family: var(--mono); font-size: 13px; font-weight: 700; padding: 5px 10px;
  background: var(--orange-soft); color: var(--orange); border: 1px solid rgba(255,92,0,0.5);
}
.dp-stats {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px;
}
.dp-stat {
  background: #171A22; border: 1px solid var(--border); padding: 12px 14px;
}
.dp-stat .k { font-family: var(--mono); font-size: 11px; color: var(--muted); }
.dp-stat .v { font-family: var(--mono); font-size: 21px; font-weight: 700; color: var(--ink); margin-top: 4px; white-space: nowrap; }
.dp-stat .v.org { color: var(--orange); }
.dp-stat .v.mnt { color: var(--mint); }
.dp-stat .v.cyn { color: var(--cyan); }

/* Chapter 7 Conclusion 4-Step Brutalist Strip */
#outro-strip {
  position: absolute; left: 72px; right: 72px; bottom: 84px;
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; opacity: 0;
}
.o-step {
  background: rgba(14,16,21,0.92); border: 1px solid var(--border-hi); border-top: 3px solid var(--orange);
  padding: 18px 20px; opacity: 0; transform: translateY(24px);
}
.o-step .n { font-family: var(--mono); font-size: 13px; color: var(--orange); font-weight: 700; }
.o-step .h { font-size: 28px; font-weight: 600; color: var(--ink); margin: 6px 0 4px; }
.o-step .d { font-family: var(--mono); font-size: 13px; color: var(--muted); }

/* Optional ?debug=1 scrubber bar (hidden by default!) */
#debug-bar {
  display: none; position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
  z-index: 9999; background: rgba(15,17,22,0.92); border: 1px solid rgba(255,92,0,0.6);
  border-radius: 8px; padding: 8px 14px; gap: 12px; align-items: center;
  font-family: var(--mono); font-size: 12px; color: #fff;
}
#debug-bar input[type=range] { width: 420px; accent-color: var(--orange); }
#debug-bar button {
  background: var(--orange); color: #000; border: none; border-radius: 4px;
  padding: 4px 10px; font-family: var(--mono); font-weight: 700; cursor: pointer;
}
</style>
</head>
<body>
<div id="stage">
  <div id="bg-grad"></div>
  <div id="bg-grid"></div>
  <div id="bg-crosshairs"></div>
  <canvas id="gl" width="1920" height="1080"></canvas>
  <div class="scrim-left" id="scrim-left"></div>
  <div class="scrim-bottom" id="scrim-bottom"></div>

  <!-- Persistent Industrial Tech-Brutalist FUI Chrome -->
  <div id="fui-chrome">
    <div class="brk tl"></div><div class="brk tr"></div>
    <div class="brk bl"></div><div class="brk br"></div>
    <div class="ruler-left"></div><div class="ruler-right"></div>

    <div class="fui-bar-top">
      <div class="sys-id"><span class="dot"></span>PH 3039 // LEGO MINI-SPECTROMETER V2.0</div>
      <div class="mid-telemetry">
        <span>CH: <b id="hud-ch">01_INTRO</b></span>
        <span>i_PRISM: <b id="hud-i">48.6°</b></span>
        <span>ARM_PHI: <b id="hud-arm">37.2°</b></span>
        <span>Z_BEAM: <b>34.0mm</b></span>
      </div>
      <div id="hud-clock">T+000.00s / 108.00s</div>
    </div>

    <div class="fui-bar-bot">
      <span>OPTICAL RIG // 40mm EQUILATERAL PRISM (A=60°) · 650nm LASER · DUAL AS5600</span>
      <div class="fui-progress-track"><div class="fui-progress-fill" id="hud-prog"></div></div>
      <span>1920×1080 // 60FPS · ZERO GLUE</span>
    </div>
  </div>

  <!-- Dynamic Motion Graphic Layer -->
  <div id="dom">

    <!-- CH 01: HOOK & REAL PROOF (0–12s) -->
    <div class="k-block" id="ch1-a" style="left:68px; top:128px; max-width:860px;">
      <div class="k-tag">01 // THE PROBLEM</div>
      <div class="k-title xl">Pin-and-protractor<br>optics is <span class="acc">slow</span></div>
      <div class="k-sub">Manual sighting · ±0.5° limit · 60 min per run</div>
    </div>

    <div class="k-block" id="ch1-b" style="left:68px; top:128px; max-width:900px;">
      <div class="k-tag">01 // THE SOLUTION</div>
      <div class="k-title xl">A Rs. 5,000 digital<br><span class="acc">LEGO spectrometer</span></div>
      <div class="k-sub">3D-printed · ±0.03° encoders · Live PC Snell &amp; TIR curves</div>
    </div>

    <div class="fui-frame" id="vid-hook" style="right:64px; bottom:84px; width:560px; height:345px;">
      <div class="fui-frame-hdr"><span class="rec">LAB_EVIDENCE // LIVE RUN</span><span>UOC PH 3039</span></div>
      <div class="fui-frame-body">
        <video id="clip-arm" src="assets/clips/clip_arm_sweep.mp4" muted playsinline preload="auto"></video>
        <div class="fui-frame-cap">ACTUAL BUILT RIG + LIVE PYSIDE6 CAPTURE</div>
      </div>
    </div>

    <!-- CH 02: PARTS & REAL PLA COLORS (12–25s) -->
    <div class="k-block" id="ch2-hdr" style="left:68px; top:102px;">
      <div class="k-tag">02 // COLOR-CODED KIT</div>
      <div class="k-title">13 printable parts.<br><span class="acc">Zero supports. Zero glue.</span></div>
    </div>

    <div class="callout white" id="c-table" style="left:1040px; top:182px;">02 // 48T PRISM TABLE<small>WHITE PLA · FLUSH M3×25 HUB</small></div>
    <div class="callout blue" id="c-arm" style="left:1200px; top:490px;">05 // DETECTOR ARM<small>COBALT BLUE PLA · 3:1 SECTOR</small></div>
    <div class="callout" id="c-pinion" style="left:460px; top:590px;">08 // 12T ENCODER PINION<small>RED-ORANGE PLA · 0.029° STEP</small></div>
    <div class="callout" id="c-base" style="left:120px; top:455px;">01 // UNIFIED BASEPLATE<small>MATTE BLACK PLA · CO-PLANAR Z=34mm</small></div>
    <div class="callout mint" id="c-cradle" style="left:1020px; top:745px;">09 // 2× UNIFIED AS5600 CRADLES<small>BLACK PLA · ZERO LOOSE SPACERS</small></div>

    <div class="fui-frame" id="photo-topdown-box" style="right:56px; top:96px; width:420px; height:320px;">
      <div class="fui-frame-hdr"><span class="rec">REAL_BUILD // OVERHEAD</span><span>MATCHING PLA</span></div>
      <div class="fui-frame-body">
        <img src="assets/photos/photo_topdown.jpg" alt="Real overhead build">
        <div class="fui-frame-cap">EXACT PRINTED COLORS MATCHED IN 3D</div>
      </div>
    </div>

    <div class="spec-strip" id="ch2-specs">
      <div class="spec-cell"><div class="k">PLA MASS (15% INFILL)</div><div class="v org">139 g</div></div>
      <div class="spec-cell"><div class="k">FASTENERS (ZERO GLUE)</div><div class="v">19× M3</div></div>
      <div class="spec-cell"><div class="k">BEARINGS</div><div class="v blu">2× 608ZZ</div></div>
      <div class="spec-cell"><div class="k">SENSORS</div><div class="v mnt">2× AS5600 + 2× BPW34</div></div>
    </div>

    <!-- CH 03: ZERO-GLUE 3D ASSEMBLY (25–49s) -->
    <div class="k-block" id="ch3-s1" style="left:68px; top:104px; max-width:680px;">
      <div class="k-tag">03 // ASSEMBLY · STEP 1 OF 3</div>
      <div class="k-title md">Dual 608ZZ bearings<br>+ <span class="acc">bolted prism core</span></div>
      <div class="k-sub">02b sleeve + side M3 nut + M3×25 from top → zero wobble</div>
    </div>

    <div class="k-block" id="ch3-s2" style="left:68px; top:104px; max-width:680px;">
      <div class="k-tag blue">03 // ASSEMBLY · STEP 2 OF 3</div>
      <div class="k-title md">Blue 3:1 arm +<br><span class="acc">screw-on red pinion</span></div>
      <div class="k-sub">08 pinion + 08b hex cap + M3×12 bolt → 100% removable</div>
    </div>

    <div class="k-block" id="ch3-s3" style="left:68px; top:104px; max-width:720px;">
      <div class="k-tag mint">03 // ASSEMBLY · STEP 3 OF 3</div>
      <div class="k-title md">Co-planar optics<br>&amp; <span class="acc">unified cradles</span></div>
      <div class="k-sub">KY-008 PCB bay + Sensor R + 2× identical cradles (1.75mm gap)</div>
    </div>

    <div class="fui-frame" id="photo-bench-box" style="right:56px; bottom:78px; width:450px; height:325px;">
      <div class="fui-frame-hdr"><span class="rec">HARDWARE_CHECK // BENCH</span><span>ASSEMBLED</span></div>
      <div class="fui-frame-body">
        <img src="assets/photos/photo_bench.jpg" alt="Assembled bench rig">
        <div class="fui-frame-cap">CO-PLANAR AT Z = 34.0mm · ZERO LEVELING SCREWS</div>
      </div>
    </div>

    <!-- CH 04: WIRING & PINHOLE ZERO CALIBRATION (49–61s) -->
    <div class="k-block" id="ch4-hdr" style="left:68px; top:100px; max-width:760px;">
      <div class="k-tag">04 // WIRING &amp; ZEROING</div>
      <div class="k-title md">Plug USB. Bounce the red<br>beam back to <span class="acc">the pinhole.</span></div>
    </div>

    <div class="fui-frame" id="photo-wire-box" style="left:68px; bottom:84px; width:560px; height:375px;">
      <div class="fui-frame-hdr"><span class="rec">ELECTRONICS // ARDUINO UNO + LM358</span><span>5V USB</span></div>
      <div class="fui-frame-body">
        <img src="assets/photos/photo_breadboard.jpg" alt="Arduino Uno and LM358 breadboard">
        <div class="fui-frame-cap">DUAL I2C AS5600 (3.3V) · LM358 100kΩ AMP · D6 NPN LASER</div>
      </div>
    </div>

    <div id="wiring-card">
      <div class="hdr"><span>PIN MAP // ARDUINO UNO (115200 BAUD CSV)</span><span>SINGLE USB POWER</span></div>
      <svg viewBox="0 0 720 490" width="720" height="490" style="display:block;">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto">
            <path d="M0,1 L9,5 L0,9 z" fill="#FF5C00"/>
          </marker>
        </defs>
        <!-- Arduino Uno central block -->
        <rect x="260" y="75" width="200" height="330" rx="6" fill="#172554" stroke="#3B82F6" stroke-width="2"/>
        <text x="360" y="112" text-anchor="middle" fill="#F4F5F7" font-family="Space Grotesk" font-size="22" font-weight="700">ARDUINO UNO</text>
        <text x="360" y="136" text-anchor="middle" fill="#93C5FD" font-family="JetBrains Mono" font-size="13">USB → PC (115200)</text>
        <!-- Pin labels inside Uno -->
        <g font-family="JetBrains Mono" font-size="13" fill="#E5E7EB">
          <text x="276" y="184">A0/A3</text><text x="276" y="246">A4/A5</text><text x="276" y="308">3.3V</text>
          <text x="444" y="184" text-anchor="end">A1</text><text x="444" y="246" text-anchor="end">A2</text>
          <text x="444" y="308" text-anchor="end">D6</text><text x="444" y="366" text-anchor="end">D7</text>
        </g>
        <!-- Left blocks: AS5600 encoders -->
        <rect x="24" y="150" width="178" height="58" rx="4" fill="#1E2128" stroke="#F4F6F8" stroke-width="1.5"/>
        <text x="36" y="176" fill="#F4F6F8" font-family="JetBrains Mono" font-size="14" font-weight="700">AS5600 #1 PRISM</text>
        <text x="36" y="196" fill="#9CA3AF" font-family="JetBrains Mono" font-size="11">1:1 · 0.088°/step</text>
        <line x1="202" y1="179" x2="258" y2="179" stroke="#F4F6F8" stroke-width="2.2" marker-end="url(#arr)"/>

        <rect x="24" y="220" width="178" height="58" rx="4" fill="#1E2128" stroke="#FF5C00" stroke-width="1.5"/>
        <text x="36" y="246" fill="#FF5C00" font-family="JetBrains Mono" font-size="14" font-weight="700">AS5600 #2 ARM</text>
        <text x="36" y="266" fill="#9CA3AF" font-family="JetBrains Mono" font-size="11">3:1 · 0.029°/step</text>
        <line x1="202" y1="249" x2="258" y2="249" stroke="#FF5C00" stroke-width="2.2" marker-end="url(#arr)"/>

        <rect x="24" y="290" width="178" height="44" rx="4" fill="#102A22" stroke="#10B981" stroke-width="1.5"/>
        <text x="36" y="317" fill="#34D399" font-family="JetBrains Mono" font-size="13" font-weight="700">3.3V RAIL ONLY!</text>
        <line x1="202" y1="312" x2="258" y2="312" stroke="#10B981" stroke-width="2"/>

        <!-- Right blocks: Photodiodes & Laser -->
        <rect x="518" y="150" width="178" height="58" rx="4" fill="#1E2128" stroke="#60A5FA" stroke-width="1.5"/>
        <text x="530" y="176" fill="#60A5FA" font-family="JetBrains Mono" font-size="14" font-weight="700">BPW34 #1 (ARM)</text>
        <text x="530" y="196" fill="#9CA3AF" font-family="JetBrains Mono" font-size="11">LM358 Ch.A · Exp 17</text>
        <line x1="518" y1="179" x2="462" y2="179" stroke="#60A5FA" stroke-width="2.2" marker-end="url(#arr)"/>

        <rect x="518" y="220" width="178" height="58" rx="4" fill="#1E2128" stroke="#F59E0B" stroke-width="1.5"/>
        <text x="530" y="246" fill="#FBBF24" font-family="JetBrains Mono" font-size="14" font-weight="700">BPW34 #2 (R)</text>
        <text x="530" y="266" fill="#9CA3AF" font-family="JetBrains Mono" font-size="11">LM358 Ch.B · Exp 18</text>
        <line x1="518" y1="249" x2="462" y2="249" stroke="#FBBF24" stroke-width="2.2" marker-end="url(#arr)"/>

        <rect x="518" y="290" width="178" height="58" rx="4" fill="#2A1215" stroke="#FF2438" stroke-width="1.5"/>
        <text x="530" y="316" fill="#FF2438" font-family="JetBrains Mono" font-size="14" font-weight="700">KY-008 650nm</text>
        <text x="530" y="336" fill="#FCA5A5" font-family="JetBrains Mono" font-size="11">NPN Switch · 85/12ms</text>
        <line x1="462" y1="308" x2="516" y2="308" stroke="#FF2438" stroke-width="2.2" marker-end="url(#arr)"/>

        <rect x="518" y="358" width="178" height="44" rx="4" fill="#1E2128" stroke="#9CA3AF" stroke-width="1.5"/>
        <text x="530" y="385" fill="#E5E7EB" font-family="JetBrains Mono" font-size="13">5V BUZZER (PEAK)</text>
        <line x1="462" y1="366" x2="516" y2="378" stroke="#9CA3AF" stroke-width="2"/>

        <text x="360" y="458" text-anchor="middle" fill="#9CA3AF" font-family="JetBrains Mono" font-size="13">AMBIENT SUBTRACTION: NET_ADC = LIT (85ms) − DARK (12ms) · 9.32 Hz</text>
      </svg>
    </div>

    <div class="fui-frame" id="vid-zero" style="right:64px; top:112px; width:740px; height:490px;">
      <div class="fui-frame-hdr"><span class="rec">CALIBRATION // NORMAL INCIDENCE i = 0.00°</span><span>PINHOLE CARD</span></div>
      <div class="fui-frame-body">
        <video id="clip-laser" src="assets/clips/clip_laser_align.mp4" muted playsinline preload="auto"></video>
        <div class="fui-frame-cap">REFLECT 650nm SPOT BACK ONTO PINHOLE → LOCK i = 0°</div>
      </div>
    </div>

    <!-- CH 05: LIVE ANIMATED PYSIDE6 DESKTOP STUDIO (61–77s) -->
    <div class="k-block" id="ch5-hdr" style="left:68px; top:96px; z-index:20;">
      <div class="k-tag blue">05 // DESKTOP STUDIO APP</div>
      <div class="k-title md">One app reads <span class="acc">every sensor live</span></div>
    </div>

    <div id="gui-mask">
    <div id="gui-stage-wrap">
      <div class="gui-titlebar">
        <div class="gui-dots"><span></span><span></span><span></span></div>
        <span>PH 3039 Mini-Spectrometer Studio — Python PySide6</span>
        <span style="font-family:var(--mono); font-size:12px; color:#6B7280;">python3 run_gui.py</span>
      </div>
      <div class="gui-body">
        <div class="gui-side">
          <div class="gui-card">
            <div class="gui-card-h">Serial Connection</div>
            <div style="display:flex; gap:8px; align-items:center;">
              <div style="flex:1; padding:7px 10px; background:#fff; border:1px solid #D1D5DB; border-radius:6px; font-family:var(--mono); font-size:12px;">/dev/ttyACM0</div>
              <div class="gui-btn primary" id="gui-btn-conn">Connect</div>
            </div>
          </div>
          <div class="gui-card">
            <div class="gui-card-h">Live Component Health</div>
            <div class="gui-row"><span>AS5600 #1 Prism</span><span class="gui-pill" id="p-enc1">IDLE</span></div>
            <div class="gui-row"><span>AS5600 #2 Arm</span><span class="gui-pill" id="p-enc2">IDLE</span></div>
            <div class="gui-row"><span>BPW34 A1 (Slit)</span><span class="gui-pill" id="p-pd1">IDLE</span></div>
            <div class="gui-row"><span>BPW34 A2 (SensR)</span><span class="gui-pill" id="p-pd2">IDLE</span></div>
            <div class="gui-row"><span>KY-008 Laser</span><span class="gui-pill" id="p-las">AMBIENT</span></div>
          </div>
          <div class="gui-card">
            <div class="gui-card-h">Live Telemetry (9.3 Hz)</div>
            <div class="gui-row"><span>Prism angle i</span><strong id="gui-val-i" style="color:#2563EB;">0.00°</strong></div>
            <div class="gui-row"><span>Arm angle φ</span><strong id="gui-val-arm" style="color:#059669;">0.00°</strong></div>
            <div class="gui-row"><span>Arm A1 net</span><strong id="gui-val-a1">12</strong></div>
            <div class="gui-row"><span>SensR A2 net</span><strong id="gui-val-a2">420</strong></div>
          </div>
          <div class="gui-card">
            <div class="gui-card-h">Zero Calibration</div>
            <div style="display:grid; grid-template-columns:1fr 1fr; gap:8px;">
              <div class="gui-btn" id="gui-btn-zp">Set prism = 0°</div>
              <div class="gui-btn" id="gui-btn-za">Set arm = 0°</div>
            </div>
          </div>
        </div>

        <div class="gui-main">
          <div class="gui-tabs">
            <div class="gui-tab on" id="gui-tab17">Experiment 17 — Minimum Deviation (D)</div>
            <div class="gui-tab" id="gui-tab18">Experiment 18 — Critical Angle (TIR)</div>
          </div>
          <div class="gui-dial-bar">
            <div style="display:flex; align-items:center; gap:16px;">
              <svg width="74" height="74" viewBox="-40 -40 80 80">
                <circle r="36" fill="#F9FAFB" stroke="#D1D5DB" stroke-width="1.5"/>
                <line x1="-38" y1="0" x2="0" y2="0" stroke="#EF4444" stroke-width="2.2"/>
                <g id="gui-prism-tri" transform="rotate(0)">
                  <polygon points="0,-20 0,20 34,0" fill="rgba(59,130,246,0.22)" stroke="#2563EB" stroke-width="2"/>
                </g>
              </svg>
              <div>
                <div style="font-size:12px; font-weight:700; color:#6B7280; font-family:var(--mono);">LIVE PRISM ORIENTATION (A = 60°)</div>
                <div id="gui-dial-read" style="font-size:26px; font-weight:700; font-family:var(--mono); color:#111827;">i = 0.00° · Ready for Exp 17 Auto-Capture</div>
              </div>
            </div>
            <div class="gui-btn active">Auto-Capture ON</div>
          </div>
          <div class="gui-plot-box">
            <div style="display:flex; justify-content:space-between; margin-bottom:8px;">
              <strong style="font-size:15px;">Live Snell Deviation Curve — d(i) vs Incidence Angle i</strong>
              <span style="font-family:var(--mono); font-size:12px; color:#2563EB;">Table 17.1 + CSV / PNG Export</span>
            </div>
            <svg viewBox="0 0 960 440" width="100%" height="100%">
              <rect x="60" y="20" width="870" height="360" fill="#FAFAFA" stroke="#E5E7EB"/>
              <g stroke="#E5E7EB" stroke-width="1">
                <line x1="60" y1="110" x2="930" y2="110"/><line x1="60" y1="200" x2="930" y2="200"/>
                <line x1="60" y1="290" x2="930" y2="290"/>
                <line x1="234" y1="20" x2="234" y2="380"/><line x1="408" y1="20" x2="408" y2="380"/>
                <line x1="582" y1="20" x2="582" y2="380"/><line x1="756" y1="20" x2="756" y2="380"/>
              </g>
              <g font-family="JetBrains Mono" font-size="13" fill="#6B7280">
                <text x="50" y="384" text-anchor="end">32°</text><text x="50" y="294" text-anchor="end">40°</text>
                <text x="50" y="204" text-anchor="end">48°</text><text x="50" y="114" text-anchor="end">56°</text>
                <text x="60" y="408">25°</text><text x="234" y="408">35°</text><text x="408" y="408">45°</text>
                <text x="582" y="408">55°</text><text x="756" y="408">65°</text>
                <text x="495" y="432" text-anchor="middle" fill="#374151" font-weight="600">Prism Incidence Angle i (°)</text>
              </g>
              <path id="gui-snell-path" d="M 134,82 Q 240,295 466,327 T 840,256" fill="none" stroke="#2563EB" stroke-width="3.5" stroke-dasharray="1000" stroke-dashoffset="1000"/>
              <g id="gui-dots" opacity="0">
                <circle cx="134" cy="197" r="7" fill="#FF5C00"/><circle cx="240" cy="295" r="7" fill="#FF5C00"/>
                <circle cx="324" cy="312" r="7" fill="#FF5C00"/><circle cx="428" cy="338" r="7" fill="#FF5C00"/>
                <circle cx="536" cy="331" r="7" fill="#FF5C00"/><circle cx="591" cy="319" r="7" fill="#FF5C00"/>
                <circle cx="692" cy="306" r="7" fill="#FF5C00"/>
              </g>
            </svg>
          </div>
        </div>
      </div>
      <!-- Animated SVG Pointer Cursor -->
      <svg id="gui-cursor" viewBox="0 0 28 28">
        <path d="M4,2 L4,23 L10,17 L15,26 L19,24 L14,15 L23,15 Z" fill="#111827" stroke="#FFFFFF" stroke-width="2"/>
      </svg>
    </div>
    </div>

    <!-- CH 06: LIVE EXP 17 & EXP 18 REAL EVIDENCE (77–97s) -->
    <div class="k-block" id="ch6-e17" style="left:60px; top:94px; max-width:820px;">
      <div class="k-tag">06 // EXP 17 · MINIMUM DEVIATION</div>
      <div class="k-title md">Rotate prism. Track the<br><span class="acc">minimum deviation D</span></div>
    </div>

    <div class="k-block" id="ch6-e18" style="left:60px; top:94px; max-width:820px;">
      <div class="k-tag mint">06 // EXP 18 · CRITICAL ANGLE (TIR)</div>
      <div class="k-title md">Sweep past i<sub style="font-size:34px;">c</sub>. Watch<br><span class="acc">total internal reflection</span></div>
    </div>

    <div class="fui-frame" id="vid-exp17" style="left:60px; bottom:76px; width:560px; height:340px;">
      <div class="fui-frame-hdr"><span class="rec">REAL_LAB // EXP 17 RUN 2</span><span>UOC BENCH</span></div>
      <div class="fui-frame-body">
        <video id="clip-prism" src="assets/clips/clip_prism_turn.mp4" muted playsinline preload="auto"></video>
        <div class="fui-frame-cap">MANUAL PRISM ROTATION + REAL-TIME PC FIT</div>
      </div>
    </div>

    <div class="fui-frame" id="photo-exp18-box" style="left:60px; bottom:76px; width:560px; height:340px;">
      <div class="fui-frame-hdr"><span class="rec">REAL_LAB // FULL BENCH EVIDENCE</span><span>9.32 Hz LOG</span></div>
      <div class="fui-frame-body">
        <img src="assets/photos/photo_lab_live.jpg" alt="Full physics lab bench with laptop">
        <div class="fui-frame-cap">3,011 CONTINUOUS ROWS LOGGED · ZERO I2C DROPS</div>
      </div>
    </div>

    <div id="data-panel">
      <div class="dp-hdr">
        <div class="t" id="dp-title">Experiment 17 — Measured Run 2 Snell Fit</div>
        <div class="badge" id="dp-badge">REAL DATA · N = 7 POINTS</div>
      </div>
      <!-- Exp 17 SVG Graph -->
      <svg id="svg-exp17" viewBox="0 0 860 540" width="860" height="540" style="display:block;">
        <rect x="74" y="24" width="756" height="440" fill="#101319" stroke="rgba(255,255,255,0.16)"/>
        <g stroke="rgba(255,255,255,0.08)" stroke-width="1">
          <line x1="74" y1="134" x2="830" y2="134"/><line x1="74" y1="244" x2="830" y2="244"/>
          <line x1="74" y1="354" x2="830" y2="354"/>
          <line x1="225" y1="24" x2="225" y2="464"/><line x1="376" y1="24" x2="376" y2="464"/>
          <line x1="527" y1="24" x2="527" y2="464"/><line x1="678" y1="24" x2="678" y2="464"/>
        </g>
        <g font-family="JetBrains Mono" font-size="14" fill="#9CA3AF">
          <text x="62" y="468" text-anchor="end">32°</text><text x="62" y="358" text-anchor="end">38°</text>
          <text x="62" y="248" text-anchor="end">44°</text><text x="62" y="138" text-anchor="end">50°</text>
          <text x="62" y="34" text-anchor="end">56°</text>
          <text x="74" y="492">25°</text><text x="225" y="492">35°</text><text x="376" y="492">45°</text>
          <text x="527" y="492">55°</text><text x="678" y="492">65°</text>
          <text x="452" y="524" text-anchor="middle" fill="#E5E7EB">Incidence Angle i (°)</text>
        </g>
        <!-- Exact Run 2 Snell fit curve (n=1.4948, Dmin=36.73° at im=48.37°) -->
        <path id="e17-curve" d="M 139,180 C 200,295 290,365 427,377 C 540,384 630,348 730,274"
              fill="none" stroke="#38BDF8" stroke-width="4" stroke-dasharray="900" stroke-dashoffset="900"/>
        <!-- Dmin crosshair (placed cleanly above data points with zero overlap!) -->
        <g id="e17-min-mark" opacity="0">
          <line x1="427" y1="24" x2="427" y2="464" stroke="#FF5C00" stroke-width="1.5" stroke-dasharray="6 6"/>
          <line x1="74" y1="377" x2="830" y2="377" stroke="#FF5C00" stroke-width="1.5" stroke-dasharray="6 6"/>
          <rect x="444" y="210" width="248" height="42" fill="#0D0D0D" stroke="#FF5C00" stroke-width="1.5"/>
          <text x="458" y="236" fill="#FF5C00" font-family="JetBrains Mono" font-size="16" font-weight="700">D_min = 36.73° @ 48.4°</text>
          <line x1="444" y1="252" x2="427" y2="372" stroke="#FF5C00" stroke-width="1.5"/>
        </g>
        <!-- 7 REAL Run 2 measured points mapped accurately to pixel coords -->
        <g id="e17-pts">
          <circle class="e17-pt" cx="139" cy="165" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="230" cy="325" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="303" cy="353" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="394" cy="395" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="488" cy="385" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="536" cy="365" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
          <circle class="e17-pt" cx="623" cy="344" r="8" fill="#FF5C00" stroke="#fff" stroke-width="2" opacity="0"/>
        </g>
      </svg>

      <!-- Exp 18 SVG Graph (swaps cleanly in at t=87s) -->
      <svg id="svg-exp18" viewBox="0 0 860 540" width="860" height="540" style="display:none;">
        <rect x="74" y="24" width="756" height="440" fill="#101319" stroke="rgba(255,255,255,0.16)"/>
        <!-- Shaded TIR zone left of ic=27.9° -->
        <rect id="e18-tir-zone" x="74" y="24" width="290" height="440" fill="rgba(255,92,0,0.12)" opacity="0"/>
        <g stroke="rgba(255,255,255,0.08)" stroke-width="1">
          <line x1="74" y1="134" x2="830" y2="134"/><line x1="74" y1="244" x2="830" y2="244"/>
          <line x1="74" y1="354" x2="830" y2="354"/>
          <line x1="225" y1="24" x2="225" y2="464"/><line x1="364" y1="24" x2="364" y2="464"/>
          <line x1="527" y1="24" x2="527" y2="464"/><line x1="678" y1="24" x2="678" y2="464"/>
        </g>
        <g font-family="JetBrains Mono" font-size="14" fill="#9CA3AF">
          <text x="62" y="468" text-anchor="end">0%</text><text x="62" y="248" text-anchor="end">50%</text>
          <text x="62" y="40" text-anchor="end">100%</text>
          <text x="74" y="492">10°</text><text x="225" y="492">20°</text><text x="364" y="492" fill="#FF5C00" font-weight="700">27.9° (i_c)</text>
          <text x="527" y="492">40°</text><text x="678" y="492">50°</text>
          <text x="452" y="524" text-anchor="middle" fill="#E5E7EB">Prism Incidence Angle i (°) — Fresnel Reflectance at Exit Face AC</text>
        </g>
        <path id="e18-curve" d="M 74,56 L 360,56 C 368,56 376,340 430,418 C 510,446 660,452 828,454"
              fill="none" stroke="#10B981" stroke-width="4.5" stroke-dasharray="1200" stroke-dashoffset="1200"/>
        <g id="e18-ic-mark" opacity="0">
          <line x1="364" y1="24" x2="364" y2="464" stroke="#FF5C00" stroke-width="2" stroke-dasharray="7 5"/>
          <rect x="94" y="84" width="250" height="62" fill="#0D0D0D" stroke="#FF5C00"/>
          <text x="108" y="110" fill="#FF5C00" font-family="JetBrains Mono" font-size="16" font-weight="700">100% TIR → SENSOR R</text>
          <text x="108" y="134" fill="#E5E7EB" font-family="JetBrains Mono" font-size="13">c = 41.8° · n = 1 / sin(c)</text>
        </g>
      </svg>

      <div class="dp-stats">
        <div class="dp-stat"><div class="k" id="st1-k">RUN 2 INDEX n</div><div class="v org" id="st1-v">1.495</div></div>
        <div class="dp-stat"><div class="k" id="st2-k">MEAN (RUNS 2–4)</div><div class="v mnt" id="st2-v">1.503 ± 0.036</div></div>
        <div class="dp-stat"><div class="k" id="st3-k">SNELL FIT R²</div><div class="v cyn" id="st3-v">0.976</div></div>
        <div class="dp-stat"><div class="k" id="st4-k">VS BK7 GLASS</div><div class="v" id="st4-v">0.8% ERR</div></div>
      </div>
    </div>

    <!-- CH 07: CONCLUSION & RECAP (97–108s) -->
    <div class="k-block" id="ch7-hdr" style="left:72px; top:106px;">
      <div class="k-tag">07 // READY FOR THE LAB</div>
      <div class="k-title xl">Print. Bolt. Zero.<br><span class="acc">Measure n.</span></div>
      <div class="k-sub">PH 3039 LEGO Mini-Spectrometer V2 · Open CAD · Arduino Uno · PySide6</div>
    </div>

    <div id="outro-strip">
      <div class="o-step" id="os1"><div class="n">STEP 01</div><div class="h">Print</div><div class="d">139g PLA · 3 plates · 0 supports</div></div>
      <div class="o-step" id="os2"><div class="n">STEP 02</div><div class="h">Bolt</div><div class="d">19× M3 screws · 0 glue · 2× 608ZZ</div></div>
      <div class="o-step" id="os3"><div class="n">STEP 03</div><div class="h">Zero</div><div class="d">650nm pinhole lock · i = 0.00°</div></div>
      <div class="o-step" id="os4"><div class="n">STEP 04</div><div class="h">Measure</div><div class="d">Exp 17 &amp; 18 · n = 1.503 ± 0.036</div></div>
    </div>
  </div>
</div>

<!-- Synthesized FUI Mechanical SFX (bound to timeline!) -->
<audio id="sfx-audio" src="assets/sfx.m4a" preload="auto"></audio>

<!-- Hidden unless ?debug=1 -->
<div id="debug-bar">
  <button id="dbg-play">PAUSE</button>
  <input id="dbg-scrub" type="range" min="0" max="108" step="0.05" value="0">
  <span id="dbg-time">0.00s / 108.00s</span>
</div>

<script id="cad-data" type="application/json">__CAD_JSON__</script>

<script type="module">
import * as THREE from 'three';

const W = 1920, H = 1080, DURATION = 108.0;
const DEG = Math.PI / 180;
const params = new URLSearchParams(location.search);
const IS_CLEAN = params.get('clean') === '1';
const IS_DEBUG = params.get('debug') === '1';

// Fit 1920x1080 stage cleanly into any browser window
const stageEl = document.getElementById('stage');
function fitStage() {
  const s = Math.min(window.innerWidth / W, window.innerHeight / H);
  stageEl.style.transform = `translate(-50%, -50%) scale(${s})`;
}
window.addEventListener('resize', fitStage);
fitStage();

// --- 1. THREE.JS REAL-COLOR V2 SPECTROMETER SCENE ---
const CAD = JSON.parse(document.getElementById('cad-data').textContent);
const M = CAD.meta;

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.18;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, W / H, 1, 2000);
camera.up.set(0, 0, 1);

// Crisp Teenage Engineering / Industrial Studio Lighting
scene.add(new THREE.HemisphereLight(0xf8fafc, 0x1e293b, 0.95));
const keyLight = new THREE.DirectionalLight(0xffffff, 1.45);
keyLight.position.set(140, -170, 240);
scene.add(keyLight);
const rimOrange = new THREE.DirectionalLight(0xff7a29, 0.68);
rimOrange.position.set(-190, 130, 110);
scene.add(rimOrange);
const fillBlue = new THREE.DirectionalLight(0x60a5fa, 0.55);
fillBlue.position.set(160, 150, -60);
scene.add(fillBlue);

const root = new THREE.Group();
scene.add(root);
const prismPivot = new THREE.Group();
const armPivot = new THREE.Group();
const pinionPivot = new THREE.Group();
pinionPivot.position.set(M.enc_shaft[0], M.enc_shaft[1], 0);
root.add(prismPivot, armPivot, pinionPivot);

function buildGeom(meshData, offset = [0,0,0]) {
  const g = new THREE.BufferGeometry();
  const v = new Float32Array(meshData.v.length);
  for (let i = 0; i < meshData.v.length; i += 3) {
    v[i]   = meshData.v[i]   - offset[0];
    v[i+1] = meshData.v[i+1] - offset[1];
    v[i+2] = meshData.v[i+2] - offset[2];
  }
  g.setAttribute('position', new THREE.BufferAttribute(v, 3));
  g.setIndex(meshData.f);
  g.computeVertexNormals();
  return g;
}

const partMeshes = {};
CAD.parts.forEach((p) => {
  let parent = root, off = [0, 0, 0];
  if (p.group === 'prism_table') parent = prismPivot;
  else if (p.group === 'detector_arm') parent = armPivot;
  else if (p.group === 'arm_pinion') { parent = pinionPivot; off = [M.enc_shaft[0], M.enc_shaft[1], 0]; }

  const isBlack = p.color.toLowerCase().startsWith('#1') || p.color.toLowerCase().startsWith('#2');
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(p.color),
    roughness: isBlack ? 0.52 : 0.36,
    metalness: isBlack ? 0.14 : 0.08,
  });
  const mesh = new THREE.Mesh(buildGeom(p.mesh, off), mat);
  parent.add(mesh);
  partMeshes[p.id] = mesh;

  // Duplicate 2x AS5600 cradle and 4x corner feet
  if (p.id === '09_as5600_cradle') {
    const m2 = new THREE.Mesh(mesh.geometry, mat);
    m2.position.set(M.enc_shaft[0], M.enc_shaft[1], 0);
    m2.rotation.z = Math.PI / 2;
    root.add(m2);
    partMeshes['09_as5600_cradle_2'] = m2;
  } else if (p.id === '10_base_foot') {
    const coords = [[-78, -86], [52, -86], [4, 70], [-78, 70]];
    partMeshes['10_feet'] = [mesh];
    for (let k = 1; k < coords.length; k++) {
      const fk = new THREE.Mesh(mesh.geometry, mat);
      fk.position.set(coords[k][0] - coords[0][0], coords[k][1] - coords[0][1], 0);
      root.add(fk);
      partMeshes['10_feet'].push(fk);
    }
  }
});

// --- Off-the-Shelf Hardware Models ---
const steelMat = new THREE.MeshStandardMaterial({ color: 0xd1d5db, metalness: 0.88, roughness: 0.22 });
const goldNutMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, metalness: 0.85, roughness: 0.22 });

// 1. Glass Prism (40mm equilateral)
const prismGlass = new THREE.Group();
{
  const s = M.prism_side, hTri = Math.sqrt(3) / 2 * s;
  const tri = new THREE.Shape();
  tri.moveTo(0, s/2); tri.lineTo(0, -s/2); tri.lineTo(hTri, 0); tri.closePath();
  const pg = new THREE.ExtrudeGeometry(tri, { depth: M.prism_h, bevelEnabled: false });
  const pm = new THREE.MeshPhysicalMaterial({
    color: 0xbae6fd, transparent: true, opacity: 0.34, roughness: 0.06, metalness: 0.05, clearcoat: 1.0,
  });
  const m = new THREE.Mesh(pg, pm); m.position.z = M.table_deck_z + 0.1;
  const e = new THREE.LineSegments(new THREE.EdgesGeometry(pg), new THREE.LineBasicMaterial({ color: 0xe0f2fe }));
  e.position.z = M.table_deck_z + 0.1;
  prismGlass.add(m, e);
  prismPivot.add(prismGlass);
}

// 2. Dual 608ZZ Steel Bearings
function makeBearing() {
  const o = new THREE.Shape(); o.absarc(0,0,11,0,Math.PI*2,false);
  const h = new THREE.Path(); h.absarc(0,0,4,0,Math.PI*2,true); o.holes.push(h);
  return new THREE.Mesh(new THREE.ExtrudeGeometry(o, { depth: 6.8, bevelEnabled: false }), steelMat);
}
const b1 = makeBearing(); b1.position.z = 1.0; root.add(b1);
const b2 = makeBearing(); b2.position.z = 8.0; root.add(b2);

// 3. M3x25 Prism Bolt + Side Nut + M3x12 Pinion Bolt + Side Nut
function makeBolt(len) {
  const g = new THREE.Group();
  const hd = new THREE.CylinderGeometry(2.75, 2.75, 2.8, 18); hd.rotateX(Math.PI/2);
  const sk = new THREE.CylinderGeometry(1.5, 1.5, len, 14); sk.rotateX(Math.PI/2);
  const hm = new THREE.Mesh(hd, steelMat); hm.position.z = 1.4;
  const sm = new THREE.Mesh(sk, steelMat); sm.position.z = -len/2;
  g.add(hm, sm); return g;
}
function makeNut() {
  const ng = new THREE.CylinderGeometry(3.18, 3.18, 2.4, 6); ng.rotateX(Math.PI/2);
  return new THREE.Mesh(ng, goldNutMat);
}
const prismBolt = makeBolt(25); prismBolt.position.z = 18.7; prismPivot.add(prismBolt);
const prismNut = makeNut(); prismNut.position.z = -5.2; prismPivot.add(prismNut);

const pinionBolt = makeBolt(12); pinionBolt.position.z = 3.4; pinionPivot.add(pinionBolt);
const pinionNut = makeNut(); pinionNut.position.z = -6.9; pinionPivot.add(pinionNut);

// 4. N/S Diametric Magnets + AS5600 PCBs
function makeMagnet() {
  const g = new THREE.Group();
  const n = new THREE.CylinderGeometry(3,3,2.5,20,1,false,0,Math.PI); n.rotateX(Math.PI/2);
  const s = new THREE.CylinderGeometry(3,3,2.5,20,1,false,Math.PI,Math.PI); s.rotateX(Math.PI/2);
  g.add(new THREE.Mesh(n, new THREE.MeshStandardMaterial({ color: 0xef4444, metalness: 0.35, roughness: 0.3 })));
  g.add(new THREE.Mesh(s, new THREE.MeshStandardMaterial({ color: 0x3b82f6, metalness: 0.35, roughness: 0.3 })));
  return g;
}
const zMagCtr = (M.z_magnet_bot ?? -12.35) + 1.25;
const mag1 = makeMagnet(); mag1.position.z = zMagCtr; prismPivot.add(mag1);
const mag2 = makeMagnet(); mag2.position.z = zMagCtr; pinionPivot.add(mag2);

const as5600Group1 = new THREE.Group(), as5600Group2 = new THREE.Group();
[ [as5600Group1, 0, 0, 0], [as5600Group2, M.enc_shaft[0], M.enc_shaft[1], Math.PI/2] ].forEach(([grp, x, y, rz]) => {
  grp.position.set(x, y, 0); grp.rotation.z = rz;
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(23.2, 22.7, 1.6), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.45 }));
  pcb.position.z = -16.1;
  const ic = new THREE.Mesh(new THREE.BoxGeometry(5, 5, 1.2), new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.3 }));
  ic.position.z = -14.7;
  grp.add(pcb, ic);
  root.add(grp);
});

// 5. KY-008 Brass Laser + Yellow Driver + Black PCB + White Pinhole Card
const laserHw = new THREE.Group();
{
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(3.25, 3.25, 13, 20), new THREE.MeshStandardMaterial({ color: 0xeab308, metalness: 0.82, roughness: 0.22 }));
  barrel.rotation.z = Math.PI/2; barrel.position.set(M.laser_x + 4.0, 0, M.z_beam);
  const drv = new THREE.Mesh(new THREE.BoxGeometry(2, 8, 8.5), new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.5 }));
  drv.position.set(M.laser_x - 3.2, 0, M.z_beam + 0.5);
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(20, 15, 1.6), new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.45 }));
  pcb.position.set(M.laser_x - 8.5, 0, M.z_beam - 4.6);
  const card = new THREE.Mesh(new THREE.BoxGeometry(1.0, 14, 14), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.9 }));
  card.position.set(M.laser_x + 10.2, 0, M.z_beam);
  laserHw.add(barrel, drv, pcb, card);
  root.add(laserHw);
}

// 6. Live 650nm Laser Rays (Snell + TIR physics)
const rayGroup = new THREE.Group();
scene.add(rayGroup);
function makeRay(r = 0.72) {
  const g = new THREE.CylinderGeometry(r, r, 1, 10);
  const m = new THREE.MeshBasicMaterial({ color: 0xff2438, transparent: true, opacity: 0.95 });
  return new THREE.Mesh(g, m);
}
const rayIn = makeRay(0.75), rayInt = makeRay(0.7), rayExit = makeRay(0.75), rayRefl = makeRay(0.75), rayBack = makeRay(0.8);
rayGroup.add(rayIn, rayInt, rayExit, rayRefl, rayBack);

function setRay(mesh, p1, p2, vis, op = 0.95) {
  mesh.visible = vis;
  if (!vis) return;
  const a = new THREE.Vector3(...p1), b = new THREE.Vector3(...p2);
  const d = b.clone().sub(a), len = d.length();
  if (len < 0.2) { mesh.visible = false; return; }
  mesh.position.copy(a).addScaledVector(d, 0.5);
  mesh.scale.set(1, len, 1);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0), d.normalize());
  mesh.material.opacity = op;
}

// --- 2. DETERMINISTIC WORLD & CAMERA STATE ---
const S = {
  camTheta: -0.78, camPhi: 1.05, camRad: 310,
  tgtX: 18, tgtY: -6, tgtZ: 14,
  iDeg: 48.6, armDeg: 37.2, autoTrack: 1,
  showLaser: 1, rigOpacity: 1,
  // Explode / Assembly offsets (0 = assembled, 1 = exploded)
  zTable: 0, zB1: 0, zB2: 0, z02b: 0, xPrismNut: 0, zPrismBolt: 0, zMag1: 0, zGlass: 0,
  zArm: 0, zPinion: 0, z08b: 0, yPinionNut: 0, zPinionBolt: 0, zMag2: 0,
  zLaser: 0, zSlit: 0, zSensR: 0, zCradle: 0, zFeet: 0,
  // GUI state
  guiI: 0, guiArm: 0, guiConnected: 0, guiCurve: 0,
  // Data state
  chIdx: 1,
};

const CH_NAMES = {
  1: '01_HOOK_PROOF', 2: '02_KIT_COLORS', 3: '03_ASSEMBLY_3D',
  4: '04_WIRE_ZERO', 5: '05_STUDIO_APP', 6: '06_EXP17_18_DATA', 7: '07_RECAP'
};

const hudCh = document.getElementById('hud-ch');
const hudI = document.getElementById('hud-i');
const hudArm = document.getElementById('hud-arm');
const hudClock = document.getElementById('hud-clock');
const hudProg = document.getElementById('hud-prog');
const bgGrid = document.getElementById('bg-grid');
const bgCross = document.getElementById('bg-crosshairs');

const guiPrismTri = document.getElementById('gui-prism-tri');
const guiDialRead = document.getElementById('gui-dial-read');
const guiValI = document.getElementById('gui-val-i');
const guiValArm = document.getElementById('gui-val-arm');
const guiSnellPath = document.getElementById('gui-snell-path');

function computeOptics(iDeg, n = 1.515, A = 60) {
  const iRad = iDeg * DEG;
  const r1 = Math.asin(Math.sin(iRad) / n);
  const r2 = A * DEG - r1;
  const sinE = n * Math.sin(r2);
  if (sinE >= 0.9999) return { isTIR: true, devDeg: null, r1 };
  const e = Math.asin(sinE);
  return { isTIR: false, devDeg: iDeg + e / DEG - A, r1 };
}

function renderWorld(t) {
  // Subtle deterministic background breathing parallax
  const gx = -Math.sin(S.camTheta) * 24 - t * 2.5;
  const gy = -Math.cos(S.camPhi) * 18;
  bgGrid.style.transform = `translate3d(${(gx % 80).toFixed(1)}px, ${(gy % 80).toFixed(1)}px, 0)`;
  bgCross.style.transform = `translate3d(${((gx * 1.4) % 240).toFixed(1)}px, ${((gy * 1.4) % 240).toFixed(1)}px, 0)`;

  // Camera
  const sinP = Math.sin(S.camPhi);
  camera.position.set(
    S.tgtX + S.camRad * sinP * Math.cos(S.camTheta),
    S.tgtY + S.camRad * sinP * Math.sin(S.camTheta),
    S.tgtZ + S.camRad * Math.cos(S.camPhi)
  );
  camera.lookAt(S.tgtX, S.tgtY, S.tgtZ);

  // Optics & Kinematics
  const opt = computeOptics(S.iDeg, 1.515, 60);
  const armUse = (S.autoTrack > 0.5 && !opt.isTIR && opt.devDeg !== null) ? opt.devDeg : S.armDeg;
  const iRad = S.iDeg * DEG;
  prismPivot.rotation.z = -iRad;
  armPivot.rotation.z = -armUse * DEG;
  pinionPivot.rotation.z = +armUse * DEG * 3.0;

  // Individual V2 part assembly / explode transforms
  partMeshes['02_prism_table_gear'].position.z = S.zTable;
  b1.position.z = 1.0 + S.zB1;
  b2.position.z = 8.0 + S.zB2;
  partMeshes['02b_center_shaft_pin'].position.z = S.z02b;
  prismNut.position.set(S.xPrismNut, 0, -5.2 + S.z02b);
  prismBolt.position.z = 18.7 + S.zPrismBolt;
  mag1.position.z = zMagCtr + S.zMag1;
  prismGlass.position.z = S.zGlass;

  partMeshes['05_manual_detector_arm'].position.z = S.zArm;
  partMeshes['06_arm_slit_head'].position.z = S.zArm + S.zSlit;
  partMeshes['08_arm_encoder_pinion'].position.z = S.zPinion;
  partMeshes['08b_pinion_retention_cap'].position.z = S.z08b;
  pinionNut.position.set(0, S.yPinionNut, -6.9 + S.z08b);
  pinionBolt.position.z = 3.4 + S.zPinionBolt;
  mag2.position.z = zMagCtr + S.zMag2;

  partMeshes['07_laser_mount_block'].position.z = S.zLaser;
  laserHw.position.z = S.zLaser;
  partMeshes['03_sensor_r_diffuser_box'].position.z = S.zTable + S.zSensR;
  partMeshes['09_as5600_cradle'].position.z = S.zCradle;
  partMeshes['09_as5600_cradle_2'].position.z = S.zCradle;
  as5600Group1.position.z = S.zCradle;
  as5600Group2.position.z = S.zCradle;
  partMeshes['10_feet'].forEach((f) => { f.position.z = S.zFeet; });

  // Laser rays
  const z = M.z_beam;
  const raysOn = S.showLaser > 0.5 && Math.abs(S.zTable) < 1 && Math.abs(S.zGlass) < 1;
  rayGroup.visible = raysOn;
  if (raysOn) {
    const locToW = (lx, ly) => {
      const c = Math.cos(iRad), s = Math.sin(iRad);
      return [lx*c + ly*s, -lx*s + ly*c, z];
    };
    setRay(rayIn, [M.laser_x + 8, 0, z], [0, 0, z], true, 1.0);
    const s = M.prism_side, hTri = Math.sqrt(3)/2 * s;
    const tAC = hTri / (Math.cos(opt.r1) + Math.sqrt(3) * Math.sin(opt.r1));
    const p2L = [tAC * Math.cos(opt.r1), tAC * Math.sin(opt.r1)];
    const p2W = locToW(p2L[0], p2L[1]);
    setRay(rayInt, [0, 0, z], p2W, true, 0.95);
    setRay(rayBack, [0, 0, z], [M.laser_x + 8, 0, z], S.iDeg <= 1.2, 0.95);
    if (S.iDeg > 0.6) {
      const reflA = (-60 - opt.r1 / DEG) * DEG;
      const rdx = Math.cos(reflA), rdy = Math.sin(reflA);
      const tBC = (hTri - (p2L[0] - Math.sqrt(3)*p2L[1])) / (rdx - Math.sqrt(3)*rdy);
      if (tBC > 0) {
        const p3L = [p2L[0] + tBC*rdx, p2L[1] + tBC*rdy];
        const outA = (-60 - S.iDeg) * DEG;
        const p4L = [p3L[0] + 5*Math.cos(outA), p3L[1] + 5*Math.sin(outA)];
        setRay(rayRefl, p2W, locToW(p4L[0], p4L[1]), true, opt.isTIR ? 1.0 : 0.25);
      }
    } else { rayRefl.visible = false; }
    if (!opt.isTIR && opt.devDeg !== null) {
      const dx = Math.cos(-opt.devDeg * DEG), dy = Math.sin(-opt.devDeg * DEG);
      setRay(rayExit, p2W, [p2W[0] + dx*92, p2W[1] + dy*92, z], true, 0.95);
    } else { rayExit.visible = false; }
  }

  canvas.style.opacity = S.rigOpacity.toFixed(3);
  renderer.render(scene, camera);

  // HUD telemetry (100% deterministic from t!)
  hudCh.textContent = CH_NAMES[Math.round(S.chIdx)] || '01_HOOK_PROOF';
  hudI.textContent = `${S.iDeg.toFixed(1)}°`;
  hudArm.textContent = `${armUse.toFixed(1)}°`;
  hudClock.textContent = `T+${String(Math.floor(t)).padStart(3,'0')}.${String(Math.floor((t%1)*100)).padStart(2,'0')}s / ${DURATION.toFixed(2)}s`;
  hudProg.style.width = `${Math.min(100, (t / DURATION) * 100).toFixed(2)}%`;

  // GUI live dial bindings (Chapter 5)
  guiPrismTri.setAttribute('transform', `rotate(${S.guiI.toFixed(1)})`);
  guiValI.textContent = `${S.guiI.toFixed(2)}°`;
  guiValArm.textContent = `${S.guiArm.toFixed(2)}°`;
  guiSnellPath.setAttribute('stroke-dashoffset', String(Math.round(1000 * (1 - S.guiCurve))));
}

// --- 3. FRAME-SYNCED VIDEO CLIP HELPER ---
const clips = [
  { el: document.getElementById('clip-arm'),   start: 4.4,  end: 12.0, offset: 0.0 },
  { el: document.getElementById('clip-laser'), start: 54.0, end: 61.0, offset: 0.5 },
  { el: document.getElementById('clip-prism'), start: 77.2, end: 87.0, offset: 0.5 },
];
let clipsLoaded = false;
Promise.all(clips.map((c) => new Promise((res) => {
  if (c.el.readyState >= 2) return res();
  c.el.addEventListener('loadeddata', res, { once: true });
  c.el.addEventListener('error', res, { once: true });
}))).then(() => { clipsLoaded = true; });

function syncClipsRealtime(t, playing) {
  clips.forEach((c) => {
    const active = t >= c.start - 0.05 && t <= c.end + 0.05;
    if (!active) { if (!c.el.paused) c.el.pause(); return; }
    const target = Math.max(0, Math.min((c.el.duration || 10) - 0.05, c.offset + (t - c.start)));
    if (playing) {
      if (Math.abs(c.el.currentTime - target) > 0.25) c.el.currentTime = target;
      if (c.el.paused) c.el.play().catch(() => {});
    } else {
      if (!c.el.paused) c.el.pause();
      if (Math.abs(c.el.currentTime - target) > 0.04) c.el.currentTime = target;
    }
  });
}

async function seekFrameExact(t) {
  tl.pause(t, false);
  renderWorld(t);
  await Promise.all(clips.map((c) => new Promise((res) => {
    if (t < c.start - 0.1 || t > c.end + 0.1) return res();
    const target = Math.max(0, Math.min((c.el.duration || 10) - 0.05, c.offset + (t - c.start)));
    if (Math.abs(c.el.currentTime - target) < 0.02) return res();
    const done = () => { clearTimeout(timer); res(); };
    const timer = setTimeout(done, 400);
    c.el.addEventListener('seeked', done, { once: true });
    c.el.currentTime = target;
  })));
}

// --- 4. MASTER 108-SECOND DETERMINISTIC GSAP TIMELINE ---
const tl = gsap.timeline({
  paused: true,
  onUpdate: () => {
    const t = tl.time();
    renderWorld(t);
    if (!IS_CLEAN) syncClipsRealtime(t, !tl.paused());
    if (IS_DEBUG) {
      document.getElementById('dbg-scrub').value = t.toFixed(2);
      document.getElementById('dbg-time').textContent = `${t.toFixed(2)}s / ${DURATION.toFixed(2)}s`;
    }
  },
  onComplete: () => {
    if (!IS_CLEAN) {
      tl.play(0);
      if (sfxEl && !sfxEl.muted) { sfxEl.currentTime = 0; sfxEl.play().catch(() => {}); }
    }
  }
});

// Helper for crisp industrial kinetic block enter/exit
function showBlock(sel, tIn, tOut, dx = -36) {
  tl.fromTo(sel, { opacity: 0, x: dx }, { opacity: 1, x: 0, duration: 0.55, ease: 'power4.out' }, tIn);
  tl.to(sel, { opacity: 0, x: -dx * 0.4, duration: 0.35, ease: 'power2.in' }, tOut);
}

// ==================== CHAPTER 01: HOOK & REAL PROOF (0.0 -> 12.0s) ====================
tl.set(S, { chIdx: 1, camTheta: -1.15, camPhi: 1.08, camRad: 270, tgtX: -20, tgtY: -10, tgtZ: 22, iDeg: 34, showLaser: 1, rigOpacity: 1 }, 0);
tl.to('#scrim-left', { opacity: 0.9, duration: 0.5 }, 0);
tl.to(S, { camTheta: -0.52, camPhi: 0.94, camRad: 295, tgtX: -26, tgtY: -6, tgtZ: 16, iDeg: 48.6, duration: 6.0, ease: 'power2.inOut' }, 0);
tl.to(S, { camTheta: -0.25, camPhi: 0.88, camRad: 305, iDeg: 29.0, duration: 5.8, ease: 'sine.inOut' }, 6.0);

showBlock('#ch1-a', 0.35, 4.1);
showBlock('#ch1-b', 4.45, 11.4);
tl.fromTo('#vid-hook', { opacity: 0, y: 40, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.65, ease: 'power4.out' }, 4.6);
tl.to('#vid-hook', { opacity: 0, y: 24, duration: 0.4, ease: 'power2.in' }, 11.4);

// ==================== CHAPTER 02: PARTS & REAL PLA COLORS (12.0 -> 25.0s) ====================
tl.set(S, { chIdx: 2 }, 12.0);
tl.to(S, {
  camTheta: -0.78, camPhi: 0.72, camRad: 390, tgtX: 4, tgtY: -10, tgtZ: 18,
  iDeg: 48.6, showLaser: 0,
  zTable: 38, zGlass: 66, zB2: 24, zB1: 12, z02b: -24, xPrismNut: 14, zPrismBolt: 64, zMag1: -36,
  zArm: 14, zSlit: 22, zPinion: 20, z08b: -24, yPinionNut: 14, zPinionBolt: 34, zMag2: -36,
  zLaser: 24, zSensR: 22, zCradle: -46, zFeet: -24,
  duration: 1.8, ease: 'power3.out'
}, 12.0);
tl.to(S, { camTheta: -0.42, camPhi: 0.82, duration: 10.6, ease: 'none' }, 13.8);

showBlock('#ch2-hdr', 12.3, 24.4);
tl.fromTo('#photo-topdown-box', { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power4.out' }, 13.2);
tl.to('#photo-topdown-box', { opacity: 0, x: 40, duration: 0.4, ease: 'power2.in' }, 24.4);
tl.fromTo('#ch2-specs', { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power4.out' }, 13.8);
tl.to('#ch2-specs', { opacity: 0, y: 20, duration: 0.35, ease: 'power2.in' }, 24.4);

['#c-base', '#c-table', '#c-arm', '#c-pinion', '#c-cradle'].forEach((id, idx) => {
  tl.fromTo(id, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.4, ease: 'power3.out' }, 14.0 + idx * 0.42);
  tl.to(id, { opacity: 0, duration: 0.35 }, 24.2);
});

// ==================== CHAPTER 03: ZERO-GLUE 3D ASSEMBLY (25.0 -> 49.0s) ====================
tl.set(S, { chIdx: 3 }, 25.0);
// Step 3.1 (25–33s): Close-up on Dual 608ZZ + 02b + Side M3 Nut + White 02 Prism Table + M3x25 Bolt
tl.to(S, {
  camTheta: -0.62, camPhi: 1.24, camRad: 185, tgtX: -20, tgtY: -4, tgtZ: 8,
  zArm: 140, zPinion: 140, z08b: -140, zPinionBolt: 160, zMag2: -150, zLaser: 140, zSensR: 120, zCradle: -140, zFeet: -120, zGlass: 140,
  zTable: 52, zB2: 32, zB1: 18, z02b: -32, xPrismNut: 18, zPrismBolt: 72, zMag1: -44,
  duration: 1.3, ease: 'power3.inOut'
}, 25.0);
showBlock('#ch3-s1', 25.4, 33.0);
// Snap bearings down into collar
tl.to(S, { zB1: 0, duration: 0.65, ease: 'power4.out' }, 26.5);
tl.to(S, { zB2: 0, duration: 0.65, ease: 'power4.out' }, 27.1);
// Slide gold M3 nut into 02b + push Magnet #1 in + slide 02b UP through bearings
tl.to(S, { xPrismNut: 0, zMag1: -32, duration: 0.6, ease: 'power3.out' }, 28.4);
tl.to(S, { z02b: 0, zMag1: 0, duration: 0.85, ease: 'power4.out' }, 29.2);
// Drop White 02 prism table + drive M3x25 bolt flush
tl.to(S, { zTable: 0, duration: 0.75, ease: 'power4.out' }, 30.5);
tl.to(S, { zPrismBolt: 0, duration: 0.75, ease: 'power4.out' }, 31.5);
tl.to(S, { camTheta: -0.35, duration: 6.5, ease: 'none' }, 26.5);

// Step 3.2 (33.2–41.2s): Blue 3:1 Detector Arm + Red-Orange 12T Pinion + 08b Hex Cap + M3x12
tl.to(S, {
  camTheta: -1.95, camPhi: 1.18, camRad: 180, tgtX: -28, tgtY: -36, tgtZ: 2,
  zArm: 36, zSlit: 50, zPinion: 32, z08b: -32, yPinionNut: 16, zPinionBolt: 46, zMag2: -44,
  duration: 1.1, ease: 'power3.inOut'
}, 33.2);
showBlock('#ch3-s2', 33.5, 41.0);
// Drop cobalt blue arm onto collar
tl.to(S, { zArm: 0, duration: 0.7, ease: 'power4.out' }, 34.5);
// Drop red-orange pinion from top, nut into 08b, lock 08b up from below, drive M3x12 bolt
tl.to(S, { zPinion: 0, duration: 0.65, ease: 'power4.out' }, 36.2);
tl.to(S, { yPinionNut: 0, zMag2: -32, duration: 0.55, ease: 'power3.out' }, 37.1);
tl.to(S, { z08b: 0, zMag2: 0, duration: 0.7, ease: 'power4.out' }, 37.6);
tl.to(S, { zPinionBolt: 0, duration: 0.65, ease: 'power4.out' }, 38.5);
// Quick kinematic test swing!
tl.to(S, { autoTrack: 0, armDeg: 18, duration: 0.9, ease: 'sine.inOut' }, 39.2);
tl.to(S, { armDeg: 37.2, duration: 0.8, ease: 'sine.inOut' }, 40.1);

// Step 3.3 (41.2–49.0s): Optics (KY-008 + Slit + Sensor R + Prism) + Unified Cradles & Feet + Real Bench Photo
tl.to(S, {
  camTheta: -0.72, camPhi: 0.98, camRad: 310, tgtX: -12, tgtY: -10, tgtZ: 14,
  zLaser: 44, zSlit: 40, zSensR: 42, zGlass: 52, zCradle: -48, zFeet: -34,
  duration: 1.0, ease: 'power3.inOut'
}, 41.2);
showBlock('#ch3-s3', 41.5, 48.6);
tl.to(S, { zLaser: 0, duration: 0.6, ease: 'power4.out' }, 42.1);
tl.to(S, { zSlit: 0, duration: 0.6, ease: 'power4.out' }, 43.2);
tl.to(S, { zSensR: 0, duration: 0.6, ease: 'power4.out' }, 44.3);
tl.to(S, { zCradle: 0, zFeet: 0, duration: 0.75, ease: 'power4.out' }, 45.4);
tl.to(S, { zGlass: 0, duration: 0.75, ease: 'power4.out' }, 46.6);
tl.fromTo('#photo-bench-box', { opacity: 0, y: 36 }, { opacity: 1, y: 0, duration: 0.55, ease: 'power4.out' }, 45.6);
tl.to('#photo-bench-box', { opacity: 0, y: 24, duration: 0.35, ease: 'power2.in' }, 48.6);

// ==================== CHAPTER 04: WIRING & PINHOLE ZERO CALIBRATION (49.0 -> 61.0s) ====================
tl.set(S, { chIdx: 4, autoTrack: 1, showLaser: 1 }, 49.0);
tl.to(S, { camTheta: -1.35, camPhi: 0.96, camRad: 290, tgtX: 30, tgtY: 0, tgtZ: 24, iDeg: 18, duration: 1.2, ease: 'power3.inOut' }, 49.0);
showBlock('#ch4-hdr', 49.3, 60.5);
tl.fromTo('#photo-wire-box', { opacity: 0, y: 32 }, { opacity: 1, y: 0, duration: 0.55, ease: 'power4.out' }, 49.6);
tl.fromTo('#wiring-card', { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.55, ease: 'power4.out' }, 50.0);
tl.to('#wiring-card', { opacity: 0, x: 30, duration: 0.35, ease: 'power2.in' }, 54.0);

// Swap right panel to live red laser pinhole zeroing clip & drive 3D prism to i = 0.0°!
tl.fromTo('#vid-zero', { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.55, ease: 'power4.out' }, 54.2);
tl.to(S, { iDeg: 0.0, camTheta: -0.95, camPhi: 0.85, camRad: 260, duration: 3.4, ease: 'power2.inOut' }, 54.6);
tl.to(['#photo-wire-box', '#vid-zero'], { opacity: 0, duration: 0.4, ease: 'power2.in' }, 60.5);

// ==================== CHAPTER 05: LIVE ANIMATED PYSIDE6 DESKTOP STUDIO (61.0 -> 77.0s) ====================
tl.set(S, { chIdx: 5 }, 61.0);
tl.to(S, { rigOpacity: 0.22, camRad: 360, duration: 0.8 }, 61.0);
tl.to('#scrim-left', { opacity: 0.35, duration: 0.6 }, 61.0);
showBlock('#ch5-hdr', 61.2, 64.2);

tl.fromTo('#gui-stage-wrap', { opacity: 0, scale: 0.92, y: 30 }, { opacity: 1, scale: 1.0, y: 0, duration: 0.75, ease: 'power4.out' }, 61.6);
tl.set('#gui-cursor', { opacity: 1, left: 420, top: 260 }, 63.2);

// Zoom camera gently toward Connect button & click (cleanly inside #gui-mask!)
tl.to('#gui-stage-wrap', { scale: 1.18, x: 115, y: 65, duration: 0.85, ease: 'power2.inOut' }, 63.4);
tl.to('#gui-cursor', { left: 265, top: 102, duration: 0.8, ease: 'power2.inOut' }, 63.5);
tl.to('#gui-btn-conn', { scale: 0.94, duration: 0.12 }, 64.6);
tl.call(() => {
  const b = document.getElementById('gui-btn-conn');
  b.textContent = 'Connected'; b.className = 'gui-btn active';
  ['p-enc1','p-enc2','p-pd1','p-pd2','p-las'].forEach((id) => {
    const el = document.getElementById(id);
    el.textContent = id === 'p-las' ? 'ACTIVE' : 'ONLINE';
    el.className = 'gui-pill ok';
  });
}, [], 64.8);
tl.to('#gui-btn-conn', { scale: 1.0, duration: 0.15 }, 64.85);

// Move cursor to Set prism = 0° and Set arm = 0°
tl.to('#gui-stage-wrap', { y: -115, duration: 0.8, ease: 'power2.inOut' }, 66.2);
tl.to('#gui-cursor', { left: 102, top: 618, duration: 0.75, ease: 'power2.inOut' }, 66.3);
tl.to('#gui-btn-zp', { backgroundColor: '#DBEAFE', borderColor: '#2563EB', duration: 0.15 }, 67.3);
tl.to('#gui-cursor', { left: 252, top: 618, duration: 0.55, ease: 'power2.inOut' }, 68.0);
tl.to('#gui-btn-za', { backgroundColor: '#D1FAE5', borderColor: '#10B981', duration: 0.15 }, 68.7);

// Pull back wide to watch live prism dial & Snell curve fill in!
tl.to('#gui-stage-wrap', { scale: 1.0, x: 0, y: 0, duration: 0.9, ease: 'power3.inOut' }, 69.5);
tl.to('#gui-cursor', { opacity: 0, duration: 0.3 }, 69.5);
tl.to(S, { guiI: 48.4, guiArm: 36.73, guiCurve: 1.0, duration: 4.4, ease: 'power2.inOut' }, 70.4);
tl.to('#gui-dots', { opacity: 1, duration: 0.6 }, 73.2);
tl.call(() => {
  guiDialRead.textContent = 'i = 48.4° · Minimum Deviation Locked (n = 1.495)';
}, [], 74.2);
tl.to('#gui-stage-wrap', { opacity: 0, scale: 0.94, duration: 0.5, ease: 'power2.in' }, 76.4);

// ==================== CHAPTER 06: EXP 17 & EXP 18 LIVE EVIDENCE (77.0 -> 97.0s) ====================
tl.set(S, { chIdx: 6, rigOpacity: 1, showLaser: 1, autoTrack: 1 }, 77.0);
tl.to('#scrim-left', { opacity: 0.72, duration: 0.5 }, 77.0);
// Position 3D spectrometer cleanly in upper-left quadrant beside right data panel!
tl.to(S, { camTheta: -0.92, camPhi: 0.76, camRad: 365, tgtX: 102, tgtY: -48, tgtZ: 12, iDeg: 29.3, duration: 0.9, ease: 'power3.out' }, 77.0);

showBlock('#ch6-e17', 77.2, 86.6);
tl.fromTo('#vid-exp17', { opacity: 0, y: 32 }, { opacity: 1, y: 0, duration: 0.55, ease: 'power4.out' }, 77.4);
tl.fromTo('#data-panel', { opacity: 0, x: 45 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power4.out' }, 77.4);

// Sweep 3D prism across real Exp 17 Run 2 range (29.3° -> 48.4° -> 61.3°) as curve & 7 measured points plot!
tl.to(S, { iDeg: 61.3, duration: 7.4, ease: 'power1.inOut' }, 78.2);
tl.to('#e17-curve', { attr: { 'stroke-dashoffset': 0 }, duration: 4.5, ease: 'power2.out' }, 78.8);
document.querySelectorAll('.e17-pt').forEach((pt, idx) => {
  tl.to(pt, { opacity: 1, duration: 0.22 }, 79.2 + idx * 0.52);
});
tl.to('#e17-min-mark', { opacity: 1, duration: 0.45 }, 83.6);
tl.to('#vid-exp17', { opacity: 0, duration: 0.35 }, 86.6);

// 87.0 -> 97.0s: Switch seamlessly to Exp 18 Critical Angle (TIR)
showBlock('#ch6-e18', 87.0, 96.4);
tl.fromTo('#photo-exp18-box', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5, ease: 'power4.out' }, 87.2);
tl.call(() => {
  document.getElementById('svg-exp17').style.display = 'none';
  document.getElementById('svg-exp18').style.display = 'block';
  document.getElementById('dp-title').textContent = 'Experiment 18 — Critical Angle & Fresnel TIR';
  document.getElementById('dp-badge').textContent = 'CROSS-CHECK · 3,011 ROWS LOGGED';
  document.getElementById('st1-k').textContent = 'CRITICAL ANGLE c';
  document.getElementById('st1-v').textContent = '41.8°';
  document.getElementById('st2-k').textContent = 'INCIDENCE KNEE i_c';
  document.getElementById('st2-v').textContent = '27.9°';
  document.getElementById('st3-k').textContent = 'EXP 17 + 18 MEAN';
  document.getElementById('st3-v').textContent = '1.503';
  document.getElementById('st4-k').textContent = 'SAMPLE RATE';
  document.getElementById('st4-v').textContent = '9.32 Hz';
}, [], 87.0);
// Sweep 3D prism DOWN from 48° across ic = 27.9° down to 16° so user watches exit ray snap into 100% TIR onto Sensor R!
tl.to(S, { iDeg: 16.0, duration: 6.5, ease: 'power2.inOut' }, 87.5);
tl.to('#e18-curve', { attr: { 'stroke-dashoffset': 0 }, duration: 4.2, ease: 'power2.out' }, 88.0);
tl.to('#e18-tir-zone', { opacity: 1, duration: 0.7 }, 91.0);
tl.to('#e18-ic-mark', { opacity: 1, duration: 0.5 }, 91.4);

tl.to(['#photo-exp18-box', '#data-panel'], { opacity: 0, duration: 0.45, ease: 'power2.in' }, 96.4);

// ==================== CHAPTER 07: CONCLUSION & BEGINNER RECAP (97.0 -> 108.0s) ====================
tl.set(S, { chIdx: 7 }, 97.0);
tl.to('#scrim-left', { opacity: 0.55, duration: 0.6 }, 97.0);
tl.to('#scrim-bottom', { opacity: 0.85, duration: 0.6 }, 97.0);
tl.to(S, { camTheta: -0.82, camPhi: 0.92, camRad: 295, tgtX: -12, tgtY: -6, tgtZ: 14, iDeg: 48.6, duration: 1.4, ease: 'power3.out' }, 97.0);
tl.to(S, { camTheta: -0.22, duration: 9.4, ease: 'none' }, 98.4);

tl.fromTo('#ch7-hdr', { opacity: 0, x: -36 }, { opacity: 1, x: 0, duration: 0.65, ease: 'power4.out' }, 97.6);
tl.to('#outro-strip', { opacity: 1, duration: 0.2 }, 99.6);
['#os1', '#os2', '#os3', '#os4'].forEach((id, idx) => {
  tl.to(id, { opacity: 1, y: 0, duration: 0.5, ease: 'power4.out' }, 99.8 + idx * 0.75);
});
// Hold cleanly until 108.0s
tl.to({}, { duration: 0.1 }, DURATION - 0.1);

// --- 5. AUDIO SYNC, PLAYBACK & DEBUG CONTROLS ---
const sfxEl = document.getElementById('sfx-audio');
let startedWithGesture = false;

function startPlayback() {
  tl.play(0);
  if (sfxEl) {
    sfxEl.currentTime = 0;
    sfxEl.play().catch(() => {
      // Autoplay blocked with sound: pause at frame 0 and start cleanly on first click/key!
      tl.pause(0, false);
      renderWorld(0);
      const unlock = () => {
        if (startedWithGesture) return;
        startedWithGesture = true;
        sfxEl.currentTime = tl.time();
        sfxEl.play().catch(() => {});
        tl.play();
      };
      window.addEventListener('pointerdown', unlock, { once: true });
      window.addEventListener('keydown', unlock, { once: true });
    });
  }
}

// Hidden keyboard shortcuts: Space = pause/resume, R = restart
window.addEventListener('keydown', (e) => {
  if (e.code === 'Space') {
    e.preventDefault();
    if (tl.paused()) { tl.play(); if (sfxEl) { sfxEl.currentTime = tl.time(); sfxEl.play().catch(()=>{}); } }
    else { tl.pause(); if (sfxEl) sfxEl.pause(); }
  } else if (e.key === 'r' || e.key === 'R') {
    tl.play(0);
    if (sfxEl) { sfxEl.currentTime = 0; sfxEl.play().catch(()=>{}); }
  }
});

if (IS_DEBUG) {
  const bar = document.getElementById('debug-bar');
  const scrub = document.getElementById('dbg-scrub');
  const btn = document.getElementById('dbg-play');
  bar.style.display = 'flex';
  scrub.addEventListener('input', () => {
    const t = Number(scrub.value);
    tl.pause(t, false);
    if (sfxEl) sfxEl.pause();
    renderWorld(t);
    syncClipsRealtime(t, false);
  });
  btn.addEventListener('click', () => {
    if (tl.paused()) { tl.play(); btn.textContent = 'PAUSE'; if (sfxEl) { sfxEl.currentTime = tl.time(); sfxEl.play().catch(()=>{}); } }
    else { tl.pause(); btn.textContent = 'PLAY'; if (sfxEl) sfxEl.pause(); }
  });
}

// Expose deterministic Bang Motion API for snap.mjs & export-frames.mjs
window.OPENER = {
  W, H, DURATION, ready: true, tl,
  clipsReady: () => clipsLoaded,
  seek: (t) => { tl.pause(t, false); renderWorld(t); syncClipsRealtime(t, false); },
  seekFrame: seekFrameExact,
};

// Initial render
renderWorld(0);
if (IS_CLEAN) {
  tl.pause(0, false);
  renderWorld(0);
} else {
  startPlayback();
}
</script>
</body>
</html>
"""


def main():
    bundle = load_real_color_meshes()
    cad_json = json.dumps(bundle, separators=(",", ":"))
    html = HTML_TEMPLATE.replace("__CAD_JSON__", cad_json)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"Generated {OUT_HTML} ({len(html)/1024:.1f} KB) with {len(bundle['parts'])} real-color V2 CAD parts.")


if __name__ == "__main__":
    main()
