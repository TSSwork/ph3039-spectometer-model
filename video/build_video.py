#!/usr/bin/env python3
"""
Builds the deterministic 1920x1080 Industrial Tech-Brutalist FUI + Three.js 3D
Beginner Walkthrough Video (video/index.html) for PH 3039 LEGO Mini-Spectrometer V2.

V2 Upgrade:
- ZERO ghost duplicates (assembly_meshes.json already includes 2x cradles & 4x feet at exact coordinates!)
- Detailed 3D electronic modules inside every mount:
    * 2x AS5600 white PCBs (4 corner pads, black SOIC-8 Hall IC, bright yellow pin headers + jumper plugs)
    * 1x KY-008 650nm laser (black PCB, brass barrel, vertical yellow driver circuit, 3 rear pins + pinhole card)
    * 2x BPW34 silicon photodiodes (clear epoxy body, dark-blue square silicon die, silver leads + wires)
    * Matte white A4 paper diffuser strip inside Sensor R box
- School/beginner-friendly Introduction explaining WHAT refractive index is and WHY we built this
- Clean Parts & Modules Inventory Board with real module photos (as5600.png, ky008.png, bpw34.png)
- True IKEA-style ONE-PART-AT-A-TIME assembly starting from an empty baseplate WITH under-base camera flips!
- 126.0s deterministic GSAP timeline + 89 mechanical SFX cues (video/assets/sfx.m4a)
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CAD_DIR = ROOT / "cad"
OUT_HTML = ROOT / "video" / "index.html"

# Real-world PLA colors matched directly to user's printed rig photos
REAL_PART_COLORS = {
    "01_unified_baseplate":     "#2A303B",  # Matte Black PLA (studio-lit charcoal so TopOpt ribs stay crisp)
    "02_prism_table_gear":      "#F4F6F8",  # Pure Matte White PLA
    "02b_center_shaft_pin":     "#A8B3C4",  # Light Brushed Slate PLA
    "03_sensor_r_diffuser_box": "#2D3340",  # Matte Black PLA
    "04_stepper_pinion":        "#FF5C00",
    "05_manual_detector_arm":   "#2563EB",  # Cobalt Royal Blue PLA
    "06_arm_slit_head":         "#2D3340",  # Matte Black PLA
    "07_laser_mount_block":     "#2D3340",  # Matte Black PLA
    "08_arm_encoder_pinion":    "#FF4500",  # Vibrant Red-Orange PLA
    "08b_pinion_retention_cap": "#FF5C00",  # Matching Red-Orange PLA
    "09_as5600_cradle":         "#2E3542",  # Matte Black PLA (already contains BOTH unified cradles!)
    "10_base_foot":             "#282E38",  # Matte Black PLA (already contains ALL 4 corner feet!)
    "11_stepper_under_cradle":  "#2D3340",
}


def load_real_color_meshes():
    with open(CAD_DIR / "assembly_meshes.json", "r", encoding="utf-8") as f:
        data = json.load(f)
    topopt_path = CAD_DIR / "topopt_meshes.json"
    topopt_map = {}
    if topopt_path.exists():
        with open(topopt_path, "r", encoding="utf-8") as f:
            topopt_map = json.load(f)

    # Manual-mode kit (11 distinct mesh groups matching real lab photos; 09 has 2 cradles, 10 has 4 feet)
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
<title>PH 3039 // LEGO Mini-Spectrometer V2 — Complete Beginner Guide</title>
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

#stage {
  position: fixed; left: 50%; top: 50%; width: 1920px; height: 1080px;
  transform: translate(-50%, -50%) scale(1);
  overflow: hidden; background: var(--bg);
}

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
  will-change: transform;
}

#gl { position: absolute; inset: 0; width: 1920px; height: 1080px; display: block; z-index: 2; }

.scrim-left {
  position: absolute; left: 0; top: 0; bottom: 0; width: 900px; z-index: 5; pointer-events: none;
  background: linear-gradient(90deg, rgba(10,11,14,0.88) 0%, rgba(10,11,14,0.48) 56%, transparent 100%);
  opacity: 0;
}
.scrim-bottom {
  position: absolute; left: 0; right: 0; bottom: 0; height: 340px; z-index: 5; pointer-events: none;
  background: linear-gradient(0deg, rgba(10,11,14,0.92) 0%, rgba(10,11,14,0.46) 55%, transparent 100%);
  opacity: 0;
}

/* Persistent Industrial FUI Chrome */
#fui-chrome { position: absolute; inset: 0; z-index: 30; pointer-events: none; }
.fui-bar-top {
  position: absolute; top: 24px; left: 42px; right: 42px; height: 34px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 13px; letter-spacing: 0.08em; color: var(--muted);
}
.fui-bar-top .sys-id { color: var(--ink); font-weight: 600; display: flex; align-items: center; gap: 10px; }
.fui-bar-top .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--orange); box-shadow: 0 0 10px var(--orange); }
.fui-bar-top .mid-telemetry { display: flex; gap: 26px; color: #CBD5E1; }
.fui-bar-top .mid-telemetry b { color: var(--orange); font-weight: 600; }

.fui-bar-bot {
  position: absolute; bottom: 22px; left: 42px; right: 42px; height: 28px;
  display: flex; align-items: center; justify-content: space-between;
  border-top: 1px solid var(--border);
  font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; color: var(--muted);
}
.fui-progress-track { position: relative; width: 520px; height: 4px; background: rgba(255,255,255,0.12); overflow: hidden; }
.fui-progress-fill { position: absolute; left: 0; top: 0; bottom: 0; width: 0%; background: var(--orange); }

.brk { position: absolute; width: 18px; height: 18px; border-color: rgba(255,92,0,0.65); border-style: solid; }
.brk.tl { top: 16px; left: 32px; border-width: 2px 0 0 2px; }
.brk.tr { top: 16px; right: 32px; border-width: 2px 2px 0 0; }
.brk.bl { bottom: 16px; left: 32px; border-width: 0 0 2px 2px; }
.brk.br { bottom: 16px; right: 32px; border-width: 0 2px 2px 0; }
.ruler-left { position: absolute; left: 16px; top: 110px; bottom: 110px; width: 12px; opacity: 0.35; background-image: repeating-linear-gradient(to bottom, rgba(255,255,255,0.7) 0 1px, transparent 1px 16px); }
.ruler-right { position: absolute; right: 16px; top: 110px; bottom: 110px; width: 12px; opacity: 0.35; background-image: repeating-linear-gradient(to bottom, rgba(255,255,255,0.7) 0 1px, transparent 1px 16px); }

/* Camera Angle Pill (clearly tells beginners TOP VIEW vs UNDER-BASE VIEW!) */
#cam-badge {
  position: absolute; right: 56px; top: 82px; z-index: 25; opacity: 0;
  font-family: var(--mono); font-size: 14px; font-weight: 700; letter-spacing: 0.1em;
  padding: 7px 14px; background: rgba(13,13,13,0.9); border: 1px solid var(--orange);
  color: var(--orange); display: flex; align-items: center; gap: 8px;
}
#cam-badge.under { border-color: #38BDF8; color: #38BDF8; background: rgba(12, 26, 40, 0.92); }

#dom { position: absolute; inset: 0; z-index: 12; pointer-events: none; }

.k-block { position: absolute; opacity: 0; will-change: transform, opacity; }
.k-tag {
  display: inline-flex; align-items: center; gap: 8px;
  font-family: var(--mono); font-size: 15px; font-weight: 600; letter-spacing: 0.1em;
  color: var(--orange); text-transform: uppercase;
  padding: 5px 11px; border: 1px solid rgba(255,92,0,0.55); background: rgba(13,13,13,0.84);
  margin-bottom: 12px;
}
.k-tag.blue { color: #60A5FA; border-color: rgba(59,130,246,0.55); }
.k-tag.mint { color: #34D399; border-color: rgba(16,185,129,0.55); }
.k-tag.cyan { color: #38BDF8; border-color: rgba(56,189,248,0.55); }
.k-title {
  font-size: 62px; font-weight: 600; line-height: 1.06; letter-spacing: -0.025em;
  color: var(--ink); text-shadow: 0 6px 28px rgba(0,0,0,0.8);
}
.k-title.xl { font-size: 80px; }
.k-title.md { font-size: 50px; }
.k-title .acc { color: var(--orange); }
.k-title .cyan { color: var(--cyan); }
.k-sub {
  margin-top: 14px; font-family: var(--mono); font-size: 19px; line-height: 1.45;
  color: #E5E7EB; background: rgba(13,13,13,0.78); display: inline-block; padding: 7px 13px;
  border-left: 3px solid var(--orange);
}
.k-sub.cyan { border-left-color: var(--cyan); }

/* FUI Evidence Media Frames */
.fui-frame {
  position: absolute; opacity: 0; background: #101216;
  border: 1px solid var(--border-hi); box-shadow: 0 24px 64px rgba(0,0,0,0.75);
  overflow: hidden; will-change: transform, opacity;
}
.fui-frame-hdr {
  height: 30px; padding: 0 12px; display: flex; align-items: center; justify-content: space-between;
  background: #171A21; border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 12px; letter-spacing: 0.08em; color: #CBD5E1;
}
.fui-frame-hdr .rec { color: var(--orange); font-weight: 700; display: flex; align-items: center; gap: 6px; }
.fui-frame-hdr .rec::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--orange); }
.fui-frame-body { position: relative; width: 100%; height: calc(100% - 30px); overflow: hidden; background: #000; }
.fui-frame-body img, .fui-frame-body video { width: 100%; height: 100%; object-fit: cover; display: block; }
.fui-frame-cap {
  position: absolute; left: 10px; bottom: 10px; font-family: var(--mono); font-size: 13px; font-weight: 600;
  color: #fff; background: rgba(13,13,13,0.84); padding: 4px 10px; border-left: 3px solid var(--orange);
}

/* Chapter 2: Clean Beginner Parts & Real Modules Inventory Board (ZERO clutter!) */
#kit-board {
  position: absolute; right: 56px; top: 88px; width: 890px; opacity: 0;
  background: rgba(14,16,21,0.95); border: 1px solid var(--border-hi);
  box-shadow: 0 28px 80px rgba(0,0,0,0.8); padding: 20px 22px;
  display: flex; flex-direction: column; gap: 16px;
}
.kb-sec-h {
  font-family: var(--mono); font-size: 12px; font-weight: 700; letter-spacing: 0.1em;
  color: var(--orange); border-bottom: 1px solid var(--border); padding-bottom: 6px;
  display: flex; justify-content: space-between;
}
.mod-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
.mod-card {
  background: #191D26; border: 1px solid var(--border); padding: 12px;
  display: flex; flex-direction: column; gap: 8px;
}
.mod-card .img-wrap {
  height: 146px; background: #FFFFFF; border-radius: 4px; padding: 8px;
  display: flex; align-items: center; justify-content: center;
}
.mod-card .img-wrap img { max-width: 100%; max-height: 100%; object-fit: contain; }
.mod-card .nm { font-family: var(--mono); font-size: 14px; font-weight: 700; color: var(--ink); }
.mod-card .ds { font-family: var(--mono); font-size: 11.5px; color: var(--muted); line-height: 1.35; }

.pla-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }
.pla-chip {
  background: #171A22; border: 1px solid var(--border); padding: 10px 12px;
  display: flex; flex-direction: column; gap: 5px;
}
.pla-swatch { height: 8px; border-radius: 2px; }
.pla-chip .t { font-family: var(--mono); font-size: 12px; font-weight: 700; color: var(--ink); }
.pla-chip .s { font-family: var(--mono); font-size: 11px; color: var(--muted); }

/* Chapter 3: Clean Step Checklist Sidebar (bottom-left during assembly) */
#asm-checklist {
  position: absolute; left: 68px; bottom: 78px; width: 470px; opacity: 0;
  background: rgba(14,16,21,0.92); border: 1px solid var(--border-hi);
  padding: 14px 18px; display: flex; flex-direction: column; gap: 9px;
}
.asm-item {
  font-family: var(--mono); font-size: 14px; color: var(--muted);
  display: flex; align-items: center; gap: 10px; padding: 4px 0;
  border-bottom: 1px dashed rgba(255,255,255,0.08);
}
.asm-item:last-child { border-bottom: none; }
.asm-item .bx {
  width: 16px; height: 16px; border: 1.5px solid var(--muted); display: inline-flex;
  align-items: center; justify-content: center; font-size: 11px; flex-shrink: 0;
}
.asm-item.active { color: var(--ink); font-weight: 700; }
.asm-item.active .bx { border-color: var(--orange); background: var(--orange); color: #000; }
.asm-item.done { color: var(--mint); }
.asm-item.done .bx { border-color: var(--mint); background: rgba(16,185,129,0.2); color: var(--mint); }

/* Wiring Schematic Card */
#wiring-card {
  position: absolute; right: 64px; top: 108px; width: 720px; height: 530px; opacity: 0;
  background: rgba(16,18,23,0.94); border: 1px solid var(--border-hi);
  box-shadow: 0 24px 60px rgba(0,0,0,0.7);
}
#wiring-card .hdr {
  height: 36px; padding: 0 16px; display: flex; align-items: center; justify-content: space-between;
  background: #191D26; border-bottom: 1px solid var(--border);
  font-family: var(--mono); font-size: 13px; color: var(--orange); font-weight: 600;
}

/* Faithful Daylight-Mode PySide6 Desktop Studio UI (Chapter 5) */
#gui-mask { position: absolute; left: 56px; right: 56px; top: 80px; bottom: 70px; overflow: hidden; pointer-events: none; z-index: 15; }
#gui-stage-wrap {
  position: absolute; left: 204px; top: 28px; width: 1400px; height: 840px;
  opacity: 0; transform-origin: 50% 50%; will-change: transform, opacity;
  background: #F4F5F7; color: #111827; border-radius: 12px;
  border: 2px solid rgba(255,255,255,0.3); box-shadow: 0 36px 90px rgba(0,0,0,0.85); overflow: hidden;
}
.gui-titlebar {
  height: 40px; background: #E5E7EB; border-bottom: 1px solid #D1D5DB;
  display: flex; align-items: center; justify-content: space-between; padding: 0 16px;
  font-family: var(--disp); font-size: 14px; font-weight: 600; color: #1F2937;
}
.gui-dots { display: flex; gap: 7px; }
.gui-dots span { width: 11px; height: 11px; border-radius: 50%; }
.gui-dots span:nth-child(1) { background: #EF4444; }
.gui-dots span:nth-child(2) { background: #F59E0B; }
.gui-dots span:nth-child(3) { background: #10B981; }
.gui-body { display: grid; grid-template-columns: 340px 1fr; height: calc(100% - 40px); }
.gui-side { background: #FFFFFF; border-right: 1px solid #E5E7EB; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
.gui-card { background: #F9FAFB; border: 1px solid #E5E7EB; border-radius: 8px; padding: 11px 13px; }
.gui-card-h { font-family: var(--mono); font-size: 11px; font-weight: 700; color: #6B7280; letter-spacing: 0.06em; margin-bottom: 8px; text-transform: uppercase; }
.gui-btn { display: inline-flex; align-items: center; justify-content: center; gap: 6px; padding: 8px 12px; border-radius: 6px; font-size: 13px; font-weight: 600; border: 1px solid #D1D5DB; background: #FFFFFF; color: #111827; }
.gui-btn.primary { background: #2563EB; border-color: #2563EB; color: #FFFFFF; }
.gui-btn.active { background: #10B981; border-color: #059669; color: #FFFFFF; }
.gui-row { display: flex; align-items: center; justify-content: space-between; font-family: var(--mono); font-size: 13px; padding: 4px 0; border-bottom: 1px dashed #E5E7EB; }
.gui-row:last-child { border-bottom: none; }
.gui-pill { font-family: var(--mono); font-size: 11px; font-weight: 700; padding: 2px 7px; border-radius: 99px; background: #E5E7EB; color: #4B5563; }
.gui-pill.ok { background: #D1FAE5; color: #065F46; }
.gui-main { padding: 16px 20px; display: flex; flex-direction: column; gap: 12px; background: #F3F4F6; }
.gui-tabs { display: flex; gap: 8px; }
.gui-tab { padding: 8px 16px; border-radius: 7px; font-size: 14px; font-weight: 600; background: #E5E7EB; color: #4B5563; }
.gui-tab.on { background: #FFFFFF; color: #111827; box-shadow: 0 1px 3px rgba(0,0,0,0.1); border-bottom: 2px solid #2563EB; }
.gui-dial-bar { background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; padding: 10px 16px; display: flex; align-items: center; justify-content: space-between; }
.gui-plot-box { flex: 1; background: #FFFFFF; border: 1px solid #E5E7EB; border-radius: 8px; padding: 14px; display: flex; flex-direction: column; }
#gui-cursor { position: absolute; left: 180px; top: 180px; width: 28px; height: 28px; z-index: 50; pointer-events: none; opacity: 0; }

/* Live Data Graphs Panel */
#data-panel {
  position: absolute; right: 56px; top: 94px; width: 920px; height: 860px; opacity: 0;
  background: rgba(14,16,21,0.95); border: 1px solid var(--border-hi);
  box-shadow: 0 28px 80px rgba(0,0,0,0.8); padding: 22px 26px; display: flex; flex-direction: column; gap: 16px;
}
.dp-hdr { display: flex; align-items: center; justify-content: space-between; border-bottom: 1px solid var(--border); padding-bottom: 12px; }
.dp-hdr .t { font-size: 28px; font-weight: 600; color: var(--ink); }
.dp-hdr .badge { font-family: var(--mono); font-size: 13px; font-weight: 700; padding: 5px 10px; background: var(--orange-soft); color: var(--orange); border: 1px solid rgba(255,92,0,0.5); }
.dp-stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; }
.dp-stat { background: #171A22; border: 1px solid var(--border); padding: 12px 14px; }
.dp-stat .k { font-family: var(--mono); font-size: 11px; color: var(--muted); }
.dp-stat .v { font-family: var(--mono); font-size: 21px; font-weight: 700; color: var(--ink); margin-top: 4px; white-space: nowrap; }
.dp-stat .v.org { color: var(--orange); }
.dp-stat .v.mnt { color: var(--mint); }
.dp-stat .v.cyn { color: var(--cyan); }

/* Conclusion 4-Step Brutalist Strip */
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

/* Optional ?debug=1 scrubber bar */
#debug-bar {
  display: none; position: fixed; left: 50%; bottom: 14px; transform: translateX(-50%);
  z-index: 9999; background: rgba(15,17,22,0.94); border: 1px solid rgba(255,92,0,0.65);
  border-radius: 8px; padding: 8px 14px; gap: 12px; align-items: center;
  font-family: var(--mono); font-size: 12px; color: #fff;
}
#debug-bar input[type=range] { width: 440px; accent-color: var(--orange); }
#debug-bar button { background: var(--orange); color: #000; border: none; border-radius: 4px; padding: 4px 10px; font-family: var(--mono); font-weight: 700; cursor: pointer; }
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

  <!-- Persistent FUI Frame -->
  <div id="fui-chrome">
    <div class="brk tl"></div><div class="brk tr"></div>
    <div class="brk bl"></div><div class="brk br"></div>
    <div class="ruler-left"></div><div class="ruler-right"></div>

    <div class="fui-bar-top">
      <div class="sys-id"><span class="dot"></span>PH 3039 // LEGO MINI-SPECTROMETER V2.0</div>
      <div class="mid-telemetry">
        <span>CH: <b id="hud-ch">01_WHY_OPTICS</b></span>
        <span>i_PRISM: <b id="hud-i">48.6°</b></span>
        <span>ARM_PHI: <b id="hud-arm">37.2°</b></span>
        <span>Z_BEAM: <b>34.0mm</b></span>
      </div>
      <div id="hud-clock">T+000.00s / 265.00s</div>
    </div>

    <div class="fui-bar-bot">
      <span>OPTICAL RIG // 40mm EQUILATERAL PRISM (A=60°) · 650nm LASER · DUAL AS5600 · 2× BPW34</span>
      <div class="fui-progress-track"><div class="fui-progress-fill" id="hud-prog"></div></div>
      <span>1920×1080 // 60FPS · ZERO GLUE</span>
    </div>
  </div>

  <!-- Top/Underneath Camera Indicator -->
  <div id="cam-badge">CAM // TOP VIEW</div>

  <div id="dom">

    <!-- CH 01: WHY THIS EXISTS — SCHOOL / BEGINNER INTRODUCTION (0 -> 16s) -->
    <div class="k-block" id="ch1-why" style="left:68px; top:120px; max-width:860px;">
      <div class="k-tag">01 // WHY WE MEASURE LIGHT</div>
      <div class="k-title xl">How strongly does<br>glass <span class="acc">bend light?</span></div>
      <div class="k-sub">Refractive Index (n) — key to lenses, fiber optics &amp; Physics Practicals 17 &amp; 18</div>
    </div>

    <div class="k-block" id="ch1-prob" style="left:68px; top:120px; max-width:860px;">
      <div class="k-tag blue">01 // THE CLASSROOM PROBLEM</div>
      <div class="k-title xl">Lab spectrometers cost<br><span class="acc">Rs. 150,000+</span></div>
      <div class="k-sub">Pin-on-paper school practicals take 60 min · ±0.5° eye error · no live graph</div>
    </div>

    <div class="k-block" id="ch1-sol" style="left:68px; top:120px; max-width:860px;">
      <div class="k-tag mint">01 // OUR STUDENT SOLUTION</div>
      <div class="k-title xl">Build a digital lab<br><span class="acc">for Rs. 5,000</span></div>
      <div class="k-sub">3D-printed LEGO rig · Arduino Uno · Live Snell &amp; TIR curves on any laptop</div>
    </div>

    <div class="fui-frame" id="vid-hook" style="right:64px; bottom:84px; width:560px; height:345px;">
      <div class="fui-frame-hdr"><span class="rec">LAB_EVIDENCE // WORKING RIG</span><span>UOC PH 3039</span></div>
      <div class="fui-frame-body">
        <video id="clip-arm" src="assets/clips/clip_arm_sweep.mp4" muted playsinline preload="auto"></video>
        <div class="fui-frame-cap">REAL BUILT RIG + LIVE PYSIDE6 GRAPHING</div>
      </div>
    </div>

    <!-- CH 02: CLEAN PARTS & REAL ELECTRONIC MODULES INVENTORY (16 -> 30s) -->
    <div class="k-block" id="ch2-hdr" style="left:68px; top:98px; max-width:780px;">
      <div class="k-tag">02 // WHAT YOU NEED</div>
      <div class="k-title md">3 real modules +<br><span class="acc">color-coded 3D parts</span></div>
      <div class="k-sub">139g PLA · 0 supports · 0 glue · 19× M3 screws &amp; 18× hex nuts</div>
    </div>

    <div id="kit-board">
      <div class="kb-sec-h"><span>ELECTRONIC MODULES (SNAP DIRECTLY INTO 3D MOUNTS)</span><span>ARDUINO UNO + LM358</span></div>
      <div class="mod-grid">
        <div class="mod-card">
          <div class="img-wrap"><img src="assets/modules/as5600.png" alt="AS5600 magnetic encoder and magnet"></div>
          <div class="nm">2× AS5600 + Magnets</div>
          <div class="ds">12-bit magnetic angle sensors (3.3V). Yellow pins point down through cradles!</div>
        </div>
        <div class="mod-card">
          <div class="img-wrap"><img src="assets/modules/ky008.png" alt="KY-008 650nm laser module"></div>
          <div class="nm">1× KY-008 650nm Laser</div>
          <div class="ds">Brass barrel + yellow driver board + 3-pin header slides into open rear bay.</div>
        </div>
        <div class="mod-card">
          <div class="img-wrap"><img src="assets/modules/bpw34.png" alt="BPW34 silicon photodiode"></div>
          <div class="nm">2× BPW34 Photodiodes</div>
          <div class="ds">#1 reads arm slit (Exp 17). #2 reads white paper diffuser box (Exp 18).</div>
        </div>
      </div>

      <div class="kb-sec-h"><span>3D-PRINTED COLOR CODE (MATCHES REAL BUILD)</span><span>+ 2× 608ZZ BEARINGS · 40mm PRISM</span></div>
      <div class="pla-grid">
        <div class="pla-chip">
          <div class="pla-swatch" style="background:#2A303B; border:1px solid #525B6B;"></div>
          <div class="t">MATTE BLACK</div>
          <div class="s">Baseplate, laser/slit/R mounts, 2× cradles, 4× feet</div>
        </div>
        <div class="pla-chip">
          <div class="pla-swatch" style="background:#F4F6F8;"></div>
          <div class="t">PURE WHITE</div>
          <div class="s">48T prism table gear w/ flush M3×25 hub</div>
        </div>
        <div class="pla-chip">
          <div class="pla-swatch" style="background:#2563EB;"></div>
          <div class="t">COBALT BLUE</div>
          <div class="s">Manual detector arm + 3:1 gear sector</div>
        </div>
        <div class="pla-chip">
          <div class="pla-swatch" style="background:#FF4500;"></div>
          <div class="t">RED-ORANGE</div>
          <div class="s">12T encoder pinion + screw-on hex cap</div>
        </div>
      </div>
    </div>

    <!-- CH 03: IKEA-CLEAR ONE-PART-AT-A-TIME 3D ASSEMBLY (30 -> 68s) — EXACT PHYSICAL ORDER! -->
    <div class="k-block" id="ch3-s1" style="left:68px; top:96px; max-width:650px;">
      <div class="k-tag blue">03 // BUILD · STEP 1 OF 4</div>
      <div class="k-title md">Blue 3:1 arm &amp;<br><span class="acc">zero-glue red pinion</span></div>
      <div class="k-sub" id="s1-sub">Install Cobalt Blue arm FIRST onto center collar</div>
    </div>

    <div class="k-block" id="ch3-s2" style="left:68px; top:96px; max-width:650px;">
      <div class="k-tag">03 // BUILD · STEP 2 OF 4</div>
      <div class="k-title md">Bearings, under-base<br>nut sleeve &amp; <span class="acc">white table</span></div>
      <div class="k-sub" id="s2-sub">Drop 2× 608ZZ bearings cleanly above the seated arm</div>
    </div>

    <div class="k-block" id="ch3-s3" style="left:68px; top:96px; max-width:690px;">
      <div class="k-tag cyan">03 // BUILD · STEP 3 OF 4 (UNDERNEATH)</div>
      <div class="k-title md">Tape AS5600s into covers,<br><span class="cyan">nut covers &amp; base legs</span></div>
      <div class="k-sub cyan" id="s3-sub">1. Stick double-sided tape inside covers so encoders never wobble</div>
    </div>

    <div class="k-block" id="ch3-s4" style="left:68px; top:96px; max-width:680px;">
      <div class="k-tag mint">03 // BUILD · STEP 4 OF 4 (OPTICS)</div>
      <div class="k-title md">Load KY-008 laser,<br><span class="acc">2× BPW34</span> &amp; glass prism</div>
      <div class="k-sub" id="s4-sub">Every optical component locks co-planar at Z = 34.0 mm!</div>
    </div>

    <div id="asm-checklist">
      <div class="asm-item" id="chk-1"><span class="bx">1</span><span>Blue 05 arm + Red 08 pinion + 08b cap (nut + Mag #2)</span></div>
      <div class="asm-item" id="chk-2"><span class="bx">2</span><span>2× 608ZZ + 02b sleeve (nut + Mag #1) + White 02 table</span></div>
      <div class="asm-item" id="chk-3"><span class="bx">3</span><span>Double-tape AS5600 into covers → nut covers → nut 4 legs</span></div>
      <div class="asm-item" id="chk-4"><span class="bx">4</span><span>KY-008 laser + 2× BPW34 diodes + A4 paper + Prism</span></div>
    </div>

    <div class="fui-frame" id="photo-bench-box" style="right:56px; bottom:78px; width:430px; height:310px;">
      <div class="fui-frame-hdr"><span class="rec">HARDWARE_CHECK // REAL RIG</span><span>MATCHES 3D</span></div>
      <div class="fui-frame-body">
        <img src="assets/photos/photo_topdown.jpg" alt="Real overhead spectrometer">
        <div class="fui-frame-cap">ACTUAL ASSEMBLED RIG — ZERO GLUE</div>
      </div>
    </div>

    <!-- CH 04: WIRING & PINHOLE ZERO (68 -> 80s) -->
    <div class="k-block" id="ch4-hdr" style="left:68px; top:98px; max-width:760px;">
      <div class="k-tag">04 // WIRING &amp; PINHOLE ZERO</div>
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
        <rect x="260" y="75" width="200" height="330" rx="6" fill="#172554" stroke="#3B82F6" stroke-width="2"/>
        <text x="360" y="112" text-anchor="middle" fill="#F4F5F7" font-family="Space Grotesk" font-size="22" font-weight="700">ARDUINO UNO</text>
        <text x="360" y="136" text-anchor="middle" fill="#93C5FD" font-family="JetBrains Mono" font-size="13">USB → PC (115200)</text>
        <g font-family="JetBrains Mono" font-size="13" fill="#E5E7EB">
          <text x="276" y="184">A0/A3</text><text x="276" y="246">A4/A5</text><text x="276" y="308">3.3V</text>
          <text x="444" y="184" text-anchor="end">A1</text><text x="444" y="246" text-anchor="end">A2</text>
          <text x="444" y="308" text-anchor="end">D6</text><text x="444" y="366" text-anchor="end">D7</text>
        </g>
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

    <!-- CH 05: LIVE ANIMATED PYSIDE6 DESKTOP STUDIO (80 -> 96s) -->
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
              <div class="gui-tab on">Experiment 17 — Minimum Deviation (D)</div>
              <div class="gui-tab">Experiment 18 — Critical Angle (TIR)</div>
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
        <svg id="gui-cursor" viewBox="0 0 28 28">
          <path d="M4,2 L4,23 L10,17 L15,26 L19,24 L14,15 L23,15 Z" fill="#111827" stroke="#FFFFFF" stroke-width="2"/>
        </svg>
      </div>
    </div>

    <!-- CH 06: LIVE EXP 17 & EXP 18 EVIDENCE (96 -> 116s) -->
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
        <path id="e17-curve" d="M 139,180 C 200,295 290,365 427,377 C 540,384 630,348 730,274"
              fill="none" stroke="#38BDF8" stroke-width="4" stroke-dasharray="900" stroke-dashoffset="900"/>
        <g id="e17-min-mark" opacity="0">
          <line x1="427" y1="24" x2="427" y2="464" stroke="#FF5C00" stroke-width="1.5" stroke-dasharray="6 6"/>
          <line x1="74" y1="377" x2="830" y2="377" stroke="#FF5C00" stroke-width="1.5" stroke-dasharray="6 6"/>
          <rect x="444" y="210" width="248" height="42" fill="#0D0D0D" stroke="#FF5C00" stroke-width="1.5"/>
          <text x="458" y="236" fill="#FF5C00" font-family="JetBrains Mono" font-size="16" font-weight="700">D_min = 36.73° @ 48.4°</text>
          <line x1="444" y1="252" x2="427" y2="372" stroke="#FF5C00" stroke-width="1.5"/>
        </g>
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

      <svg id="svg-exp18" viewBox="0 0 860 540" width="860" height="540" style="display:none;">
        <rect x="74" y="24" width="756" height="440" fill="#101319" stroke="rgba(255,255,255,0.16)"/>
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

    <!-- CH 07: CONCLUSION & RECAP (116 -> 126s) -->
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

<audio id="sfx-audio" src="assets/audio_final.m4a" preload="auto"></audio>

<div id="debug-bar">
  <button id="dbg-play">PAUSE</button>
  <input id="dbg-scrub" type="range" min="0" max="265" step="0.05" value="0">
  <span id="dbg-time">0.00s / 265.00s</span>
</div>

<script id="cad-data" type="application/json">__CAD_JSON__</script>

<script type="module">
import * as THREE from 'three';

const W = 1920, H = 1080, DURATION = 265.0;
const DEG = Math.PI / 180;
const params = new URLSearchParams(location.search);
const IS_CLEAN = params.get('clean') === '1';
const IS_DEBUG = params.get('debug') === '1';

const stageEl = document.getElementById('stage');
function fitStage() {
  const s = Math.min(window.innerWidth / W, window.innerHeight / H);
  stageEl.style.transform = `translate(-50%, -50%) scale(${s})`;
}
window.addEventListener('resize', fitStage);
fitStage();

// --- 1. THREE.JS REAL-COLOR V2 SPECTROMETER + DETAILED ELECTRONIC MODULES ---
const CAD = JSON.parse(document.getElementById('cad-data').textContent);
const M = CAD.meta;

const canvas = document.getElementById('gl');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.setPixelRatio(1);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.22;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(34, W / H, 1, 2000);
camera.up.set(0, 0, 1);

// Balanced studio lighting — BOTH top and underside illuminated cleanly so under-base assembly looks crisp!
scene.add(new THREE.HemisphereLight(0xf8fafc, 0x334155, 1.05));
const keyTop = new THREE.DirectionalLight(0xffffff, 1.4); keyTop.position.set(140, -170, 240); scene.add(keyTop);
const keyUnder = new THREE.DirectionalLight(0xe0f2fe, 1.15); keyUnder.position.set(-120, -150, -210); scene.add(keyUnder);
const rimOrange = new THREE.DirectionalLight(0xff7a29, 0.72); rimOrange.position.set(-190, 130, 90); scene.add(rimOrange);
const fillBlue = new THREE.DirectionalLight(0x60a5fa, 0.55); fillBlue.position.set(170, 150, -40); scene.add(fillBlue);

const root = new THREE.Group(); scene.add(root);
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

// NO DUPLICATE CLONING! assembly_meshes.json ALREADY contains both 09 cradles and all 4 10 feet at exact CAD coords!
const partMeshes = {};
CAD.parts.forEach((p) => {
  let parent = root, off = [0, 0, 0];
  if (p.group === 'prism_table') parent = prismPivot;
  else if (p.group === 'detector_arm') parent = armPivot;
  else if (p.group === 'arm_pinion') { parent = pinionPivot; off = [M.enc_shaft[0], M.enc_shaft[1], 0]; }

  const isDark = p.color.toLowerCase().startsWith('#2');
  const mat = new THREE.MeshStandardMaterial({
    color: new THREE.Color(p.color),
    roughness: isDark ? 0.48 : 0.35,
    metalness: isDark ? 0.14 : 0.08,
  });
  const mesh = new THREE.Mesh(buildGeom(p.mesh, off), mat);
  parent.add(mesh);
  partMeshes[p.id] = mesh;
});

// --- Detailed Real Electronic Modules & Hardware ---
const steelMat = new THREE.MeshStandardMaterial({ color: 0xd1d5db, metalness: 0.88, roughness: 0.2 });
const goldNutMat = new THREE.MeshStandardMaterial({ color: 0xfbbf24, metalness: 0.85, roughness: 0.22 });
const yellowPinMat = new THREE.MeshStandardMaterial({ color: 0xfacc15, roughness: 0.35, metalness: 0.05 });

// 1. Glass Prism (40mm equilateral)
const prismGlass = new THREE.Group();
{
  const s = M.prism_side, hTri = Math.sqrt(3) / 2 * s;
  const tri = new THREE.Shape();
  tri.moveTo(0, s/2); tri.lineTo(0, -s/2); tri.lineTo(hTri, 0); tri.closePath();
  const pg = new THREE.ExtrudeGeometry(tri, { depth: M.prism_h, bevelEnabled: false });
  const pm = new THREE.MeshPhysicalMaterial({ color: 0xbae6fd, transparent: true, opacity: 0.34, roughness: 0.06, metalness: 0.05, clearcoat: 1.0 });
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
const b1 = makeBearing(); root.add(b1);
const b2 = makeBearing(); root.add(b2);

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
const prismBolt = makeBolt(25); prismPivot.add(prismBolt);
const prismNut = makeNut(); prismPivot.add(prismNut);
const pinionBolt = makeBolt(12); pinionPivot.add(pinionBolt);
const pinionNut = makeNut(); pinionPivot.add(pinionNut);

// 4. N/S Diametric Magnets (Ø6 x 2.5 mm)
function makeMagnet() {
  const g = new THREE.Group();
  const n = new THREE.CylinderGeometry(3,3,2.5,20,1,false,0,Math.PI); n.rotateX(Math.PI/2);
  const s = new THREE.CylinderGeometry(3,3,2.5,20,1,false,Math.PI,Math.PI); s.rotateX(Math.PI/2);
  g.add(new THREE.Mesh(n, new THREE.MeshStandardMaterial({ color: 0xef4444, metalness: 0.35, roughness: 0.3 })));
  g.add(new THREE.Mesh(s, new THREE.MeshStandardMaterial({ color: 0x3b82f6, metalness: 0.35, roughness: 0.3 })));
  return g;
}
const zMagCtr = (M.z_magnet_bot ?? -12.35) + 1.25;
const mag1 = makeMagnet(); prismPivot.add(mag1);
const mag2 = makeMagnet(); pinionPivot.add(mag2);

// 5. 2x DETAILED White AS5600 Modules (White PCB + 4 corner holes + Black SOIC-8 IC + Bright YELLOW pin headers + silver pins!)
function makeDetailedAS5600() {
  const grp = new THREE.Group();
  // White 23x23x1.6 mm PCB (centered at Z = -16.1 mm when seated in cradle)
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(23.0, 22.6, 1.6), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.4 }));
  pcb.position.z = -16.1;
  grp.add(pcb);
  // 4 silver corner mounting rings
  const ringG = new THREE.CylinderGeometry(2.1, 2.1, 1.7, 14); ringG.rotateX(Math.PI/2);
  [[-8.5,-8.5],[8.5,-8.5],[-8.5,8.5],[8.5,8.5]].forEach(([rx, ry]) => {
    const r = new THREE.Mesh(ringG, steelMat); r.position.set(rx, ry, -16.1); grp.add(r);
  });
  // Black central SOIC-8 Hall IC chip (top at Z = -14.1 mm, 1.75 mm below magnet!)
  const ic = new THREE.Mesh(new THREE.BoxGeometry(5.0, 4.4, 1.2), new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.25 }));
  ic.position.z = -14.7;
  grp.add(ic);
  // Bright YELLOW pin header blocks (3-pin VCC/OUT/GND on -X, 4-pin DIR/SCL/SDA/GPO on +X) pointing DOWN through cradle slots!
  [[-6.8, 3], [6.8, 4]].forEach(([px, cnt]) => {
    const hdr = new THREE.Mesh(new THREE.BoxGeometry(2.6, cnt * 2.54 + 0.4, 2.8), yellowPinMat);
    hdr.position.set(px, 0, -18.3);
    grp.add(hdr);
    for (let k = 0; k < cnt; k++) {
      const py = (k - (cnt - 1) / 2) * 2.54;
      const pin = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.7, 8.5), steelMat);
      pin.position.set(px, py, -21.5);
      grp.add(pin);
    }
  });
  return grp;
}
const as5600Mod1 = makeDetailedAS5600();
const as5600Mod2 = makeDetailedAS5600();
as5600Mod2.position.set(M.enc_shaft[0], M.enc_shaft[1], 0);
as5600Mod2.rotation.z = Math.PI / 2;
root.add(as5600Mod1, as5600Mod2);

// Double-sided foam tape strips (stick onto cradle floor from open top BEFORE seating AS5600 so encoders never wobble!)
function makeDoubleTapePair() {
  const g = new THREE.Group();
  const tapeMat = new THREE.MeshStandardMaterial({ color: 0x34d399, roughness: 0.7, metalness: 0.05 }); // crisp mint foam tape
  const s1 = new THREE.Mesh(new THREE.BoxGeometry(3.2, 18.0, 0.45), tapeMat); s1.position.set(0, 0, -16.85);
  g.add(s1);
  return g;
}
const tape1 = makeDoubleTapePair();
const tape2 = makeDoubleTapePair();
tape2.position.set(M.enc_shaft[0], M.enc_shaft[1], 0);
tape2.rotation.z = Math.PI / 2;
root.add(tape1, tape2);

// 4x Gold M3 Hex Nuts for the 2x AS5600 Cradle Covers + 4x Gold M3 Hex Nuts for the 4x Corner Feet!
const cradleNuts = new THREE.Group();
[ [0, -18.5], [0, 18.5], [M.enc_shaft[0] - 18.5, M.enc_shaft[1]], [M.enc_shaft[0] + 18.5, M.enc_shaft[1]] ].forEach(([nx, ny], idx) => {
  const n = makeNut(); n.position.set(nx, ny, -11.0);
  n.userData = { bx: nx, by: ny, dx: idx < 2 ? 1 : 0, dy: idx < 2 ? 0 : 1 };
  cradleNuts.add(n);
});
root.add(cradleNuts);

const footNuts = new THREE.Group();
[ [-78, -86], [52, -86], [94, 6], [-78, 70] ].forEach(([fx, fy]) => {
  const n = makeNut(); n.position.set(fx, fy, -11.5);
  n.userData = { bx: fx, by: fy };
  footNuts.add(n);
});
root.add(footNuts);

// 6. DETAILED KY-008 650nm Laser Module (Black PCB + Brass Barrel + Yellow Vertical Driver + 3 Bent Metal Pins) + Pinhole Card
const ky008Mod = new THREE.Group();
{
  const barrel = new THREE.Mesh(new THREE.CylinderGeometry(3.25, 3.25, 13.0, 22), new THREE.MeshStandardMaterial({ color: 0xd9a726, metalness: 0.85, roughness: 0.22 }));
  barrel.rotation.z = Math.PI / 2; barrel.position.set(M.laser_x + 4.0, 0, M.z_beam);
  // Vertical yellow/tan rectangular driver board right behind brass barrel
  const drv = new THREE.Mesh(new THREE.BoxGeometry(2.0, 7.8, 8.2), new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.45 }));
  drv.position.set(M.laser_x - 3.2, 0, M.z_beam + 0.5);
  // Black 15 x 22 mm Keyes carrier PCB
  const pcb = new THREE.Mesh(new THREE.BoxGeometry(21.0, 15.0, 1.6), new THREE.MeshStandardMaterial({ color: 0x111827, roughness: 0.42 }));
  pcb.position.set(M.laser_x - 8.2, 0, M.z_beam - 4.6);
  // 3 rear silver header pins (S / + / -) + black plastic header block
  const hdr = new THREE.Mesh(new THREE.BoxGeometry(2.8, 8.4, 3.0), new THREE.MeshStandardMaterial({ color: 0x1f2937, roughness: 0.6 }));
  hdr.position.set(M.laser_x - 16.5, 0, M.z_beam - 2.8);
  ky008Mod.add(barrel, drv, pcb, hdr);
  [-2.54, 0, 2.54].forEach((py) => {
    const p = new THREE.Mesh(new THREE.BoxGeometry(7.5, 0.7, 0.7), steelMat);
    p.position.set(M.laser_x - 20.5, py, M.z_beam - 2.8);
    ky008Mod.add(p);
  });
  root.add(ky008Mod);
}
const pinholeCard = new THREE.Mesh(new THREE.BoxGeometry(1.0, 14.5, 14.5), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.88 }));
pinholeCard.position.set(M.laser_x + 10.2, 0, M.z_beam);
root.add(pinholeCard);

// 7. 2x DETAILED BPW34 Photodiodes (Clear epoxy body + Metallic dark-blue square silicon die + silver leads + red/black wires!)
function makeDetailedBPW34() {
  const g = new THREE.Group();
  // Clear flat rectangular epoxy body (thickness along local X, active face facing -X!)
  const body = new THREE.Mesh(
    new THREE.BoxGeometry(1.8, 5.4, 4.4),
    new THREE.MeshPhysicalMaterial({ color: 0xe2e8f0, transparent: true, opacity: 0.55, roughness: 0.1, clearcoat: 1.0 })
  );
  // Iconic dark slate-blue square silicon photodiode active die inside!
  const die = new THREE.Mesh(
    new THREE.BoxGeometry(0.4, 3.2, 3.2),
    new THREE.MeshStandardMaterial({ color: 0x2563eb, metalness: 0.75, roughness: 0.18, emissive: 0x1e3a8a, emissiveIntensity: 0.35 })
  );
  die.position.x = -0.35;
  // 2 silver metal leads + red/black wire stubs exiting back (+X)
  const lead1 = new THREE.Mesh(new THREE.BoxGeometry(6.5, 0.65, 0.5), steelMat); lead1.position.set(3.2, -1.6, 0);
  const lead2 = new THREE.Mesh(new THREE.BoxGeometry(6.5, 0.65, 0.5), steelMat); lead2.position.set(3.2, +1.6, 0);
  const wRed = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 7, 8), new THREE.MeshStandardMaterial({ color: 0xef4444 }));
  wRed.rotation.z = Math.PI/2; wRed.position.set(8.5, -1.6, 0);
  const wBlk = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 7, 8), new THREE.MeshStandardMaterial({ color: 0x111827 }));
  wBlk.rotation.z = Math.PI/2; wBlk.position.set(8.5, +1.6, 0);
  g.add(body, die, lead1, lead2, wRed, wBlk);
  return g;
}

// BPW34 #1 inside Arm Slit Head (06) at X = ARM_SLIT_R - 1.0, Z = Z_BEAM = 34.0
const bpw34Arm = makeDetailedBPW34();
bpw34Arm.position.set(M.arm_slit_r - 1.0, 0, M.z_beam);
armPivot.add(bpw34Arm);

// BPW34 #2 + Matte White A4 Paper Diffuser Strip inside Sensor R Box (03) on prismPivot!
const sensorRInternals = new THREE.Group();
{
  const tx = Math.sqrt(3) / 2, ty = 0.5;
  const nx = 0.5, ny = -Math.sqrt(3) / 2;
  const u_c = 27.0, boxDist = 2.0 + 7.5;
  const bx = u_c * tx + boxDist * nx;
  const by = -M.prism_side / 2 + u_c * ty + boxDist * ny;
  sensorRInternals.position.set(bx, by, M.z_beam);
  sensorRInternals.rotation.z = Math.atan2(ny, nx); // local +X points outward away from prism!

  const bpw2 = makeDetailedBPW34();
  bpw2.position.set(4.5, 0, 0); // against rear wall of Sensor R box facing prism (-X)
  const paper = new THREE.Mesh(new THREE.BoxGeometry(0.6, 17.5, 10.5), new THREE.MeshStandardMaterial({ color: 0xf8fafc, roughness: 0.92 }));
  paper.position.set(-5.5, 0, 0); // matte white A4 diffuser covering front 18mm slot!
  sensorRInternals.add(bpw2, paper);
  prismPivot.add(sensorRInternals);
}

// 8. Live 650nm Laser Rays
const rayGroup = new THREE.Group(); scene.add(rayGroup);
function makeRay(r = 0.75) {
  return new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 10), new THREE.MeshBasicMaterial({ color: 0xff2438, transparent: true, opacity: 0.95 }));
}
const rayIn = makeRay(0.78), rayInt = makeRay(0.72), rayExit = makeRay(0.78), rayRefl = makeRay(0.78), rayBack = makeRay(0.82);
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

// --- 2. DETERMINISTIC WORLD STATE (INCLUDING PER-PART VISIBILITY FOR ZERO-CLUTTER ASSEMBLY!) ---
const S = {
  camTheta: -0.78, camPhi: 1.05, camRad: 290,
  tgtX: -12, tgtY: -6, tgtZ: 18,
  iDeg: 48.6, armDeg: 37.2, autoTrack: 1, showLaser: 1, rigOpacity: 1,

  // Visibility flags (0 = hidden, 1 = visible -> clean one-by-one assembly!)
  vB1: 1, vB2: 1, v02b: 1, vPrismNut: 1, vMag1: 1, vTable: 1, vPrismBolt: 1,
  vArm: 1, vPinion: 1, v08b: 1, vPinionNut: 1, vMag2: 1, vPinionBolt: 1,
  vCradle: 1, vTape: 0, vAs5600: 1, vCradleNuts: 1, vFeet: 1, vFootNuts: 1,
  vLaserMount: 1, vKy008: 1, vCard: 1, vSlit: 1, vBpw1: 1, vSensR: 1, vSensRMod: 1, vGlass: 1,

  // Offsets (0 = seated cleanly in assembled position)
  zB1: 0, zB2: 0, z02b: 0, xPrismNut: 0, zMag1: 0, zTable: 0, zPrismBolt: 0,
  zArm: 0, zPinion: 0, z08b: 0, yPinionNut: 0, zMag2: 0, zPinionBolt: 0,
  zCradle: 0, zTape: 0, zAs5600: 0, dCradleNuts: 0, zFeet: 0, dFootNuts: 0,
  zLaserMount: 0, xKy008: 0, zCard: 0, zSlit: 0, zBpw1: 0, zSensR: 0, zSensRMod: 0, zGlass: 0,

  // GUI & HUD
  guiI: 0, guiArm: 0, guiCurve: 0, chIdx: 1,
};

const CH_NAMES = {
  1: '01_WHY_OPTICS', 2: '02_PARTS_MODULES', 3: '03_STEP1_ARM_PINION', 4: '03_STEP2_PRISM_CORE',
  5: '03_STEP3_COVERS_LEGS', 6: '03_STEP4_OPTICS', 7: '04_WIRE_ZERO', 8: '05_STUDIO_APP',
  9: '06_EXP17_18_DATA', 10: '07_RECAP'
};

const hudCh = document.getElementById('hud-ch');
const hudI = document.getElementById('hud-i');
const hudArm = document.getElementById('hud-arm');
const hudClock = document.getElementById('hud-clock');
const hudProg = document.getElementById('hud-prog');
const camBadge = document.getElementById('cam-badge');
const bgGrid = document.getElementById('bg-grid');
const bgCross = document.getElementById('bg-crosshairs');
const guiPrismTri = document.getElementById('gui-prism-tri');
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
  const gx = -Math.sin(S.camTheta) * 24 - t * 2.2;
  const gy = -Math.cos(S.camPhi) * 18;
  bgGrid.style.transform = `translate3d(${(gx % 80).toFixed(1)}px, ${(gy % 80).toFixed(1)}px, 0)`;
  bgCross.style.transform = `translate3d(${((gx * 1.4) % 240).toFixed(1)}px, ${((gy * 1.4) % 240).toFixed(1)}px, 0)`;

  const sinP = Math.sin(S.camPhi);
  camera.position.set(
    S.tgtX + S.camRad * sinP * Math.cos(S.camTheta),
    S.tgtY + S.camRad * sinP * Math.sin(S.camTheta),
    S.tgtZ + S.camRad * Math.cos(S.camPhi)
  );
  camera.lookAt(S.tgtX, S.tgtY, S.tgtZ);

  // Automatic TOP vs UNDER-BASE camera indicator during assembly!
  const isUnder = S.camPhi > 1.62 || (S.chIdx === 5 && S.camPhi > 1.35);
  if (S.chIdx >= 3 && S.chIdx <= 6) {
    camBadge.style.opacity = '1';
    camBadge.textContent = S.camPhi > 1.62 ? 'CAM // UNDER-BASE VIEW (LOOKING UP)'
      : (S.chIdx === 5 ? 'CAM // COVER DROP-IN VIEW (OPEN TOP)' : 'CAM // TOP ASSEMBLY VIEW');
    camBadge.className = isUnder ? 'under' : '';
  } else {
    camBadge.style.opacity = '0';
  }

  const opt = computeOptics(S.iDeg, 1.515, 60);
  const armUse = (S.autoTrack > 0.5 && !opt.isTIR && opt.devDeg !== null) ? opt.devDeg : S.armDeg;
  const iRad = S.iDeg * DEG;
  prismPivot.rotation.z = -iRad;
  armPivot.rotation.z = -armUse * DEG;
  pinionPivot.rotation.z = +armUse * DEG * 3.0;

  // Apply visibility & offsets cleanly (zero clutter!)
  b1.visible = S.vB1 > 0.5; b1.position.z = 1.0 + S.zB1;
  b2.visible = S.vB2 > 0.5; b2.position.z = 8.0 + S.zB2;
  partMeshes['02b_center_shaft_pin'].visible = S.v02b > 0.5; partMeshes['02b_center_shaft_pin'].position.z = S.z02b;
  prismNut.visible = S.vPrismNut > 0.5; prismNut.position.set(S.xPrismNut, 0, -5.2 + S.z02b);
  mag1.visible = S.vMag1 > 0.5; mag1.position.z = zMagCtr + S.zMag1;
  partMeshes['02_prism_table_gear'].visible = S.vTable > 0.5; partMeshes['02_prism_table_gear'].position.z = S.zTable;
  prismBolt.visible = S.vPrismBolt > 0.5; prismBolt.position.z = 18.7 + S.zPrismBolt;

  partMeshes['05_manual_detector_arm'].visible = S.vArm > 0.5; partMeshes['05_manual_detector_arm'].position.z = S.zArm;
  partMeshes['08_arm_encoder_pinion'].visible = S.vPinion > 0.5; partMeshes['08_arm_encoder_pinion'].position.z = S.zPinion;
  partMeshes['08b_pinion_retention_cap'].visible = S.v08b > 0.5; partMeshes['08b_pinion_retention_cap'].position.z = S.z08b;
  pinionNut.visible = S.vPinionNut > 0.5; pinionNut.position.set(0, S.yPinionNut, -6.9 + S.z08b);
  mag2.visible = S.vMag2 > 0.5; mag2.position.z = zMagCtr + S.zMag2;
  pinionBolt.visible = S.vPinionBolt > 0.5; pinionBolt.position.z = 3.4 + S.zPinionBolt;

  partMeshes['09_as5600_cradle'].visible = S.vCradle > 0.5; partMeshes['09_as5600_cradle'].position.z = S.zCradle;
  tape1.visible = S.vTape > 0.5; tape1.position.z = S.zCradle + S.zTape;
  tape2.visible = S.vTape > 0.5; tape2.position.z = S.zCradle + S.zTape;
  as5600Mod1.visible = S.vAs5600 > 0.5; as5600Mod1.position.z = S.zCradle + S.zAs5600;
  as5600Mod2.visible = S.vAs5600 > 0.5; as5600Mod2.position.z = S.zCradle + S.zAs5600;
  cradleNuts.visible = S.vCradleNuts > 0.5; cradleNuts.position.z = S.zCradle;
  cradleNuts.children.forEach((n) => {
    n.position.x = n.userData.bx + n.userData.dx * S.dCradleNuts;
    n.position.y = n.userData.by + n.userData.dy * S.dCradleNuts;
  });
  partMeshes['10_base_foot'].visible = S.vFeet > 0.5; partMeshes['10_base_foot'].position.z = S.zFeet;
  footNuts.visible = S.vFootNuts > 0.5; footNuts.position.z = S.zFeet;
  footNuts.children.forEach((n) => { n.position.x = n.userData.bx + S.dFootNuts; });

  partMeshes['07_laser_mount_block'].visible = S.vLaserMount > 0.5; partMeshes['07_laser_mount_block'].position.z = S.zLaserMount;
  ky008Mod.visible = S.vKy008 > 0.5; ky008Mod.position.set(S.xKy008, 0, S.zLaserMount);
  pinholeCard.visible = S.vCard > 0.5; pinholeCard.position.z = M.z_beam + S.zCard;

  partMeshes['06_arm_slit_head'].visible = S.vSlit > 0.5; partMeshes['06_arm_slit_head'].position.z = S.zArm + S.zSlit;
  bpw34Arm.visible = S.vBpw1 > 0.5; bpw34Arm.position.z = M.z_beam + S.zArm + S.zSlit + S.zBpw1;

  partMeshes['03_sensor_r_diffuser_box'].visible = S.vSensR > 0.5; partMeshes['03_sensor_r_diffuser_box'].position.z = S.zTable + S.zSensR;
  sensorRInternals.visible = S.vSensRMod > 0.5; sensorRInternals.position.z = M.z_beam + S.zTable + S.zSensR + S.zSensRMod;

  prismGlass.visible = S.vGlass > 0.5; prismGlass.position.z = S.zGlass;

  // Live 650nm laser rays
  const z = M.z_beam;
  const raysOn = S.showLaser > 0.5 && S.vGlass > 0.5 && Math.abs(S.zGlass) < 1;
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

  hudCh.textContent = CH_NAMES[Math.round(S.chIdx)] || '01_WHY_OPTICS';
  hudI.textContent = `${S.iDeg.toFixed(1)}°`;
  hudArm.textContent = `${armUse.toFixed(1)}°`;
  hudClock.textContent = `T+${String(Math.floor(t)).padStart(3,'0')}.${String(Math.floor((t%1)*100)).padStart(2,'0')}s / ${DURATION.toFixed(2)}s`;
  hudProg.style.width = `${Math.min(100, (t / DURATION) * 100).toFixed(2)}%`;

  guiPrismTri.setAttribute('transform', `rotate(${S.guiI.toFixed(1)})`);
  guiValI.textContent = `${S.guiI.toFixed(2)}°`;
  guiValArm.textContent = `${S.guiArm.toFixed(2)}°`;
  guiSnellPath.setAttribute('stroke-dashoffset', String(Math.round(1000 * (1 - S.guiCurve))));
}

// --- 3. FRAME-SYNCED VIDEO CLIPS (Retimed to exact ElevenLabs VO chapters!) ---
const clips = [
  { el: document.getElementById('clip-arm'),   start: 23.4,  end: 34.4,  offset: 0.0 },
  { el: document.getElementById('clip-laser'), start: 193.2, end: 202.1, offset: 0.5 },
  { el: document.getElementById('clip-prism'), start: 217.5, end: 238.7, offset: 0.5 },
];
let clipsLoaded = false;
Promise.all(clips.map((c) => new Promise((res) => {
  if (c.el.readyState >= 2) return res();
  c.el.addEventListener('loadeddata', res, { once: true });
  c.el.addEventListener('error', res, { once: true });
}))).then(() => { clipsLoaded = true; });

function clipTargetTime(c, t) {
  const dur = Math.max(1, (c.el.duration || 10) - 0.15);
  return (c.offset + Math.max(0, t - c.start)) % dur;
}

function syncClipsRealtime(t, playing) {
  clips.forEach((c) => {
    const active = t >= c.start - 0.05 && t <= c.end + 0.05;
    if (!active) { if (!c.el.paused) c.el.pause(); return; }
    const target = clipTargetTime(c, t);
    if (playing) {
      if (Math.abs(c.el.currentTime - target) > 0.35) c.el.currentTime = target;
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
    const target = clipTargetTime(c, t);
    if (Math.abs(c.el.currentTime - target) < 0.02) return res();
    const done = () => { clearTimeout(timer); res(); };
    const timer = setTimeout(done, 400);
    c.el.addEventListener('seeked', done, { once: true });
    c.el.currentTime = target;
  })));
}

// --- 4. MASTER 126-SECOND DETERMINISTIC TIMELINE ---
const tl = gsap.timeline({
  paused: true,
  onUpdate: () => {
    let t = tl.time();
    if (!IS_CLEAN && !tl.paused() && sfxEl && !sfxEl.paused && sfxEl.readyState >= 2) {
      if (Math.abs(sfxEl.currentTime - t) > 0.18) { t = sfxEl.currentTime; tl.time(t, false); }
    }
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

function showBlock(sel, tIn, tOut, dx = -34) {
  tl.fromTo(sel, { opacity: 0, x: dx }, { opacity: 1, x: 0, duration: 0.5, ease: 'power4.out' }, tIn);
  tl.to(sel, { opacity: 0, x: -dx * 0.4, duration: 0.35, ease: 'power2.in' }, tOut);
}

function setChecklist(step) {
  for (let k = 1; k <= 4; k++) {
    const el = document.getElementById('chk-' + k);
    el.className = 'asm-item ' + (k < step ? 'done' : k === step ? 'active' : '');
    el.querySelector('.bx').textContent = k < step ? '✓' : String(k);
  }
}

// ==================== CH 01: SCHOOL-FRIENDLY INTRO — SYNCED TO VO (0.0 -> 34.4s) ====================
tl.set(S, {
  chIdx: 1, camTheta: -0.95, camPhi: 0.86, camRad: 190, tgtX: -12, tgtY: -4, tgtZ: 34,
  iDeg: 34.0, showLaser: 1, rigOpacity: 1, autoTrack: 1,
  vB1:1, vB2:1, v02b:1, vPrismNut:1, vMag1:1, vTable:1, vPrismBolt:1,
  vArm:1, vPinion:1, v08b:1, vPinionNut:1, vMag2:1, vPinionBolt:1,
  vCradle:1, vTape:0, vAs5600:1, vCradleNuts:1, vFeet:1, vFootNuts:1,
  vLaserMount:1, vKy008:1, vCard:1, vSlit:1, vBpw1:1, vSensR:1, vSensRMod:1, vGlass:1,
}, 0);
tl.to('#scrim-left', { opacity: 0.9, duration: 0.5 }, 0);
// 0–23s: Smooth reveal from tight glass prism refraction -> wide rig sweep
tl.to(S, { camTheta: -0.55, camPhi: 0.92, camRad: 295, tgtX: -24, tgtY: -6, tgtZ: 18, iDeg: 48.6, duration: 22.8, ease: 'power2.inOut' }, 0.3);
// 23.3–34.4s: Sweep across TIR and back while real lab video proves it works
tl.to(S, { camTheta: -0.25, camPhi: 0.88, camRad: 310, iDeg: 28.8, duration: 10.8, ease: 'sine.inOut' }, 23.3);

showBlock('#ch1-why', 0.25, 12.8);
showBlock('#ch1-prob', 13.1, 23.1);
showBlock('#ch1-sol', 23.4, 34.0);
tl.fromTo('#vid-hook', { opacity: 0, y: 36, scale: 0.94 }, { opacity: 1, y: 0, scale: 1, duration: 0.65, ease: 'power4.out' }, 23.8);
tl.to('#vid-hook', { opacity: 0, y: 24, duration: 0.4, ease: 'power2.in' }, 34.0);

// ==================== CH 02: CLEAN PARTS & REAL MODULES SHOWCASE (34.4 -> 67.0s) ====================
tl.set(S, { chIdx: 2, showLaser: 1 }, 34.4);
tl.to(S, { camTheta: -1.10, camPhi: 0.82, camRad: 345, tgtX: 72, tgtY: -22, tgtZ: 10, iDeg: 48.6, duration: 1.4, ease: 'power3.out' }, 34.4);
tl.to(S, { camTheta: 0.35, duration: 30.8, ease: 'none' }, 35.8);

showBlock('#ch2-hdr', 34.5, 66.5);
tl.fromTo('#kit-board', { opacity: 0, x: 46 }, { opacity: 1, x: 0, duration: 0.65, ease: 'power4.out' }, 34.8);
tl.to('#kit-board', { opacity: 0, x: 40, duration: 0.4, ease: 'power2.in' }, 66.5);

// ==================== CH 03: EXACT PHYSICAL ASSEMBLY — SYNCED TO VO (67.0 -> 181.7s) ====================
// STEP 1 (67.0 -> 92.8s): Empty black baseplate -> Blue 05 Arm (69.5s) -> Red-Orange 08 Pinion (74s) -> UNDERNEATH (78.3s) -> 08b + Nut + Mag #2 + M3x12 (80–91s)!
tl.set(S, {
  chIdx: 3, showLaser: 0,
  vB1:0, vB2:0, v02b:0, vPrismNut:0, vMag1:0, vTable:0, vPrismBolt:0,
  vArm:0, vPinion:0, v08b:0, vPinionNut:0, vMag2:0, vPinionBolt:0,
  vCradle:0, vTape:0, vAs5600:0, vCradleNuts:0, vFeet:0, vFootNuts:0,
  vLaserMount:0, vKy008:0, vCard:0, vSlit:0, vBpw1:0, vSensR:0, vSensRMod:0, vGlass:0,
  zArm:48, zPinion:44, z08b:-38, yPinionNut:18, zMag2:-52, zPinionBolt:52,
  zB1:48, zB2:64, z02b:-42, xPrismNut:18, zMag1:-56, zTable:55, zPrismBolt:78,
  zCradle:-62, zTape:26, zAs5600:30, dCradleNuts:14, zFeet:-42, dFootNuts:14,
  zLaserMount:48, xKy008:-42, zCard:36, zSlit:42, zBpw1:32, zSensR:42, zSensRMod:32, zGlass:56,
}, 67.0);
tl.to('#scrim-left', { opacity: 0.72, duration: 0.4 }, 67.0);
tl.fromTo('#asm-checklist', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.5 }, 67.2);
tl.call(() => setChecklist(1), [], 67.1);
showBlock('#ch3-s1', 67.2, 92.3);

// 67.0–78.3s (TOP VIEW): Empty baseplate -> Blue Arm drops at 70.0s -> Red Pinion meshes at 74.2s
tl.to(S, { camTheta: -1.45, camPhi: 0.82, camRad: 235, tgtX: -12, tgtY: -18, tgtZ: 6, duration: 1.2, ease: 'power3.inOut' }, 67.0);
tl.set(S, { vArm: 1 }, 69.8);
tl.to(S, { zArm: 0, duration: 1.2, ease: 'power4.out' }, 70.0);
tl.call(() => { document.getElementById('s1-sub').textContent = 'Mesh Red-Orange 12T pinion into the blue 3:1 gear teeth'; }, [], 73.6);
tl.set(S, { vPinion: 1 }, 74.0);
tl.to(S, { zPinion: 0, duration: 1.2, ease: 'power4.out' }, 74.2);

// 78.3–92.8s ("Now look underneath!" -> Flip camera UNDERNEATH -> Nut + Mag #2 -> 08b Cap -> M3x12 -> 3:1 Spin!)
tl.to(S, { camTheta: -1.85, camPhi: 2.26, camRad: 155, tgtX: -24, tgtY: -36, tgtZ: -12, duration: 1.2, ease: 'power3.inOut' }, 78.2);
tl.call(() => { document.getElementById('s1-sub').textContent = 'UNDERNEATH: Slide gold M3 nut & Mag #2 into 08b cap, clamp w/ M3×12'; }, [], 78.8);
tl.set(S, { v08b: 1, vPinionNut: 1, vMag2: 1, vPinionBolt: 1 }, 79.8);
tl.to(S, { yPinionNut: 0, duration: 1.1, ease: 'power3.out' }, 80.5);
tl.to(S, { zMag2: -38, duration: 1.0, ease: 'power3.out' }, 82.4);
tl.to(S, { z08b: 0, zMag2: 0, duration: 1.1, ease: 'power4.out' }, 84.8);
tl.to(S, { zPinionBolt: 0, duration: 1.0, ease: 'power4.out' }, 87.2);
tl.to(S, { autoTrack: 0, armDeg: 18, duration: 1.5, ease: 'sine.inOut' }, 89.2);
tl.to(S, { armDeg: 37.2, duration: 1.5, ease: 'sine.inOut' }, 90.8);

// STEP 2 (92.8 -> 118.9s): 2x 608ZZ (93–98s) -> "Flip underneath" (98.5s) 02b + Nut + Mag #1 (99–109s) -> "Flip back to top" (110s) White Table + M3x25 (111–118s)!
tl.set(S, { chIdx: 4 }, 92.8);
tl.call(() => setChecklist(2), [], 92.9);
showBlock('#ch3-s2', 93.0, 118.4);
tl.to(S, { camTheta: -0.78, camPhi: 0.85, camRad: 195, tgtX: -14, tgtY: -4, tgtZ: 10, duration: 1.1, ease: 'power3.inOut' }, 92.8);
tl.set(S, { vB1: 1, vB2: 1 }, 93.8);
tl.to(S, { zB1: 0, duration: 0.9, ease: 'power4.out' }, 94.0);
tl.to(S, { zB2: 0, duration: 0.9, ease: 'power4.out' }, 95.0);

// 98.5–109.9s ("Flip underneath" -> Gold M3 Nut + Mag #1 + Push 02b straight UP through bearings!)
tl.to(S, { camTheta: -0.45, camPhi: 2.24, camRad: 175, tgtX: -10, tgtY: -4, tgtZ: -12, duration: 1.1, ease: 'power3.inOut' }, 98.4);
tl.call(() => { document.getElementById('s2-sub').textContent = 'UNDERNEATH: Slide gold M3 nut + Mag #1 into 02b sleeve, push UP'; }, [], 99.0);
tl.set(S, { v02b: 1, vPrismNut: 1, vMag1: 1 }, 99.6);
tl.to(S, { xPrismNut: 0, duration: 1.1, ease: 'power3.out' }, 100.4);
tl.to(S, { zMag1: -42, duration: 1.0, ease: 'power3.out' }, 103.8);
tl.to(S, { z02b: 0, zMag1: 0, duration: 1.4, ease: 'power4.out' }, 106.2);

// 110.0–118.9s ("Flip back to the top" -> Seat White 48T Table -> Tighten flush M3x25 bolt -> Zero wobble!)
tl.to(S, { camTheta: -0.68, camPhi: 0.88, camRad: 225, tgtX: -16, tgtY: -4, tgtZ: 18, duration: 1.1, ease: 'power3.inOut' }, 109.9);
tl.call(() => { document.getElementById('s2-sub').textContent = 'TOP: Seat White 48T prism table & tighten flush M3×25 bolt'; }, [], 110.4);
tl.set(S, { vTable: 1, vPrismBolt: 1 }, 111.0);
tl.to(S, { zTable: 0, duration: 1.1, ease: 'power4.out' }, 111.3);
tl.to(S, { zPrismBolt: 0, duration: 1.2, ease: 'power4.out' }, 113.8);

// STEP 3 (118.9 -> 152.8s): Double-Tape (121.8s) -> Drop AS5600s DOWN from Open Top (129–139s) -> Nut Covers & Bolt UP (139.5–148s) -> Nut & Bolt 4 Base Legs (149–152.5s)!
tl.set(S, { chIdx: 5 }, 118.9);
tl.call(() => setChecklist(3), [], 119.0);
showBlock('#ch3-s3', 119.1, 152.3);
tl.to(S, { camTheta: -0.92, camPhi: 1.48, camRad: 255, tgtX: -14, tgtY: -18, tgtZ: -58, duration: 1.3, ease: 'power3.inOut' }, 118.9);
tl.set(S, { vCradle: 1, vTape: 1 }, 120.2);
// 121.8s: "First, stick a small strip of double-sided tape onto each inside floor"
tl.to(S, { zTape: 0, duration: 1.4, ease: 'power3.out' }, 121.8);
// 129.0s: "Then drop both white AS5600 boards down from the open top, letting their yellow pins poke cleanly through"
tl.call(() => { document.getElementById('s3-sub').textContent = '2. Drop AS5600 PCBs DOWN onto tape (yellow pins pass through slots)'; }, [], 128.5);
tl.set(S, { vAs5600: 1 }, 128.8);
tl.to(S, { zAs5600: 0, duration: 2.2, ease: 'power4.out' }, 129.4);
tl.to(S, { camTheta: -0.68, duration: 6.5, ease: 'sine.inOut' }, 131.6);
// 139.4s: "Slide gold M3 nuts into the cover slots. Bolt both covers up underneath the spinning magnets (1.75mm)"
tl.to(S, { camTheta: -0.82, camPhi: 2.16, camRad: 270, tgtX: -12, tgtY: -18, tgtZ: -20, duration: 1.3, ease: 'power3.inOut' }, 139.2);
tl.call(() => { document.getElementById('s3-sub').textContent = '3. Slide M3 nuts into covers & bolt UP (1.75mm magnet gap)'; }, [], 139.5);
tl.set(S, { vCradleNuts: 1 }, 139.8);
tl.to(S, { dCradleNuts: 0, duration: 1.2, ease: 'power3.out' }, 140.2);
tl.to(S, { zCradle: 0, duration: 2.0, ease: 'power4.out' }, 142.2);
// 149.0s: "And lastly, nut and bolt all four corner base legs!"
tl.call(() => { document.getElementById('s3-sub').textContent = '4. Lastly: Nut & bolt all 4 corner base legs'; }, [], 148.6);
tl.set(S, { vFeet: 1, vFootNuts: 1 }, 148.8);
tl.to(S, { dFootNuts: 0, duration: 0.9, ease: 'power3.out' }, 149.2);
tl.to(S, { zFeet: 0, duration: 1.6, ease: 'power4.out' }, 150.2);

// STEP 4 (152.8 -> 181.7s): "Flip back to the top" -> Laser + KY-008 + Pinhole (155–162s) -> Arm Slit + BPW34 #1 (163–168s) -> Sensor R + A4 + BPW34 #2 (168–173s) -> Prism + Laser ON (174–181s)!
tl.set(S, { chIdx: 6, autoTrack: 1 }, 152.8);
tl.call(() => setChecklist(4), [], 152.9);
showBlock('#ch3-s4', 153.0, 181.2);
tl.to(S, { camTheta: -0.88, camPhi: 0.92, camRad: 285, tgtX: -16, tgtY: -6, tgtZ: 24, duration: 1.4, ease: 'power3.inOut' }, 152.8);

tl.set(S, { vLaserMount: 1, vKy008: 1, vCard: 1 }, 154.6);
tl.to(S, { zLaserMount: 0, duration: 0.9, ease: 'power4.out' }, 154.8);
tl.to(S, { xKy008: 0, duration: 1.4, ease: 'power3.out' }, 156.6);
tl.to(S, { zCard: 0, duration: 0.9, ease: 'power4.out' }, 161.0);

tl.set(S, { vSlit: 1, vBpw1: 1 }, 163.0);
tl.to(S, { zSlit: 0, duration: 0.9, ease: 'power4.out' }, 163.2);
tl.to(S, { zBpw1: 0, duration: 1.1, ease: 'power4.out' }, 165.4);

tl.set(S, { vSensR: 1, vSensRMod: 1 }, 168.4);
tl.to(S, { zSensR: 0, duration: 0.9, ease: 'power4.out' }, 168.6);
tl.to(S, { zSensRMod: 0, duration: 1.2, ease: 'power4.out' }, 170.8);

tl.set(S, { vGlass: 1 }, 173.8);
tl.to(S, { zGlass: 0, duration: 1.3, ease: 'power4.out' }, 174.2);
tl.set(S, { showLaser: 1 }, 176.2);
tl.fromTo('#photo-bench-box', { opacity: 0, y: 32 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power4.out' }, 175.8);
tl.to(['#photo-bench-box', '#asm-checklist'], { opacity: 0, duration: 0.4, ease: 'power2.in' }, 181.2);

// ==================== CH 04: WIRING & PINHOLE ZERO CALIBRATION (181.7 -> 202.1s) ====================
tl.set(S, { chIdx: 7, autoTrack: 1, showLaser: 1 }, 181.7);
tl.to(S, { camTheta: -1.35, camPhi: 0.96, camRad: 290, tgtX: 30, tgtY: 0, tgtZ: 24, iDeg: 18, duration: 1.3, ease: 'power3.inOut' }, 181.7);
showBlock('#ch4-hdr', 182.0, 201.6);
tl.fromTo('#photo-wire-box', { opacity: 0, y: 32 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power4.out' }, 182.2);
tl.fromTo('#wiring-card', { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power4.out' }, 182.5);
tl.to('#wiring-card', { opacity: 0, x: 30, duration: 0.4, ease: 'power2.in' }, 192.8);

// 193.3s: "Now turn the prism until the red laser spot bounces straight back onto the pinhole card"
tl.fromTo('#vid-zero', { opacity: 0, x: 40 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power4.out' }, 193.2);
tl.to(S, { iDeg: 0.0, camTheta: -0.95, camPhi: 0.85, camRad: 260, duration: 5.5, ease: 'power2.inOut' }, 193.6);
tl.to(['#photo-wire-box', '#vid-zero'], { opacity: 0, duration: 0.4, ease: 'power2.in' }, 201.6);

// ==================== CH 05: LIVE ANIMATED PYSIDE6 DESKTOP STUDIO (202.1 -> 217.5s) ====================
tl.set(S, { chIdx: 8 }, 202.1);
tl.to(S, { rigOpacity: 0.22, camRad: 360, duration: 0.8 }, 202.1);
tl.to('#scrim-left', { opacity: 0.35, duration: 0.6 }, 202.1);
showBlock('#ch5-hdr', 202.2, 204.5);

tl.fromTo('#gui-stage-wrap', { opacity: 0, scale: 0.92, y: 30 }, { opacity: 1, scale: 1.0, y: 0, duration: 0.75, ease: 'power4.out' }, 202.4);
tl.set('#gui-cursor', { opacity: 1, left: 420, top: 260 }, 203.4);

// 205.0s: "...and click Connect!"
tl.to('#gui-stage-wrap', { scale: 1.18, x: 115, y: 65, duration: 0.9, ease: 'power2.inOut' }, 203.6);
tl.to('#gui-cursor', { left: 265, top: 102, duration: 0.9, ease: 'power2.inOut' }, 203.7);
tl.to('#gui-btn-conn', { scale: 0.94, duration: 0.12 }, 204.9);
tl.call(() => {
  const b = document.getElementById('gui-btn-conn');
  b.textContent = 'Connected'; b.className = 'gui-btn active';
  ['p-enc1','p-enc2','p-pd1','p-pd2','p-las'].forEach((id) => {
    const el = document.getElementById(id);
    el.textContent = id === 'p-las' ? 'ACTIVE' : 'ONLINE';
    el.className = 'gui-pill ok';
  });
}, [], 205.1);
tl.to('#gui-btn-conn', { scale: 1.0, duration: 0.15 }, 205.15);

// 209.0s: "Click Set Prism Zero and Set Arm Zero"
tl.to('#gui-stage-wrap', { y: -115, duration: 0.85, ease: 'power2.inOut' }, 208.2);
tl.to('#gui-cursor', { left: 102, top: 618, duration: 0.8, ease: 'power2.inOut' }, 208.3);
tl.to('#gui-btn-zp', { backgroundColor: '#DBEAFE', borderColor: '#2563EB', duration: 0.15 }, 209.5);
tl.to('#gui-cursor', { left: 252, top: 618, duration: 0.65, ease: 'power2.inOut' }, 210.2);
tl.to('#gui-btn-za', { backgroundColor: '#D1FAE5', borderColor: '#10B981', duration: 0.15 }, 211.1);

// 212.0s: "And see the live prism dial and Snell graph respond..."
tl.to('#gui-stage-wrap', { scale: 1.0, x: 0, y: 0, duration: 0.9, ease: 'power3.inOut' }, 211.8);
tl.to('#gui-cursor', { opacity: 0, duration: 0.3 }, 211.8);
tl.to(S, { guiI: 48.4, guiArm: 36.73, guiCurve: 1.0, duration: 4.0, ease: 'power2.inOut' }, 212.4);
tl.to('#gui-dots', { opacity: 1, duration: 0.6 }, 214.8);
tl.call(() => {
  document.getElementById('gui-dial-read').textContent = 'i = 48.4° · Minimum Deviation Locked (n = 1.495)';
}, [], 215.4);
tl.to('#gui-stage-wrap', { opacity: 0, scale: 0.94, duration: 0.5, ease: 'power2.in' }, 216.9);

// ==================== CH 06: EXP 17 & EXP 18 LIVE EVIDENCE (217.5 -> 254.5s) ====================
tl.set(S, { chIdx: 9, rigOpacity: 1, showLaser: 1, autoTrack: 1 }, 217.5);
tl.to('#scrim-left', { opacity: 0.72, duration: 0.5 }, 217.5);
tl.to(S, { camTheta: -0.92, camPhi: 0.76, camRad: 365, tgtX: 102, tgtY: -48, tgtZ: 12, iDeg: 29.3, duration: 1.0, ease: 'power3.out' }, 217.5);

showBlock('#ch6-e17', 217.6, 238.2);
tl.fromTo('#vid-exp17', { opacity: 0, y: 32 }, { opacity: 1, y: 0, duration: 0.6, ease: 'power4.out' }, 217.8);
tl.fromTo('#data-panel', { opacity: 0, x: 45 }, { opacity: 1, x: 0, duration: 0.6, ease: 'power4.out' }, 217.8);

// 219–237s: Sweep prism across real Exp 17 range (29.3° -> 61.3°) as 7 measured points + Snell curve draw!
tl.to(S, { iDeg: 61.3, duration: 14.5, ease: 'power1.inOut' }, 219.0);
tl.to('#e17-curve', { attr: { 'stroke-dashoffset': 0 }, duration: 6.5, ease: 'power2.out' }, 224.8);
document.querySelectorAll('.e17-pt').forEach((pt, idx) => {
  tl.to(pt, { opacity: 1, duration: 0.25 }, 225.4 + idx * 0.65);
});
tl.to('#e17-min-mark', { opacity: 1, duration: 0.5 }, 232.0);
tl.to('#vid-exp17', { opacity: 0, duration: 0.4 }, 238.2);

// 238.7–254.5s: Exp 18 Critical Angle (TIR)
showBlock('#ch6-e18', 238.7, 254.0);
tl.fromTo('#photo-exp18-box', { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.55, ease: 'power4.out' }, 238.9);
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
}, [], 238.7);
// Sweep down past ic = 27.9° right at 243.5s ("Suddenly, the exit beam vanishes!")
tl.to(S, { iDeg: 16.0, duration: 8.5, ease: 'power2.inOut' }, 240.0);
tl.to('#e18-curve', { attr: { 'stroke-dashoffset': 0 }, duration: 5.0, ease: 'power2.out' }, 240.5);
tl.to('#e18-tir-zone', { opacity: 1, duration: 0.7 }, 244.4);
tl.to('#e18-ic-mark', { opacity: 1, duration: 0.5 }, 244.8);
tl.to(['#photo-exp18-box', '#data-panel'], { opacity: 0, duration: 0.45, ease: 'power2.in' }, 254.0);

// ==================== CH 07: CONCLUSION & 4-BEAT RECAP (254.5 -> 265.0s) ====================
tl.set(S, { chIdx: 10 }, 254.5);
tl.to('#scrim-left', { opacity: 0.55, duration: 0.6 }, 254.5);
tl.to('#scrim-bottom', { opacity: 0.85, duration: 0.6 }, 254.5);
tl.to(S, { camTheta: -0.82, camPhi: 0.92, camRad: 295, tgtX: -12, tgtY: -6, tgtZ: 14, iDeg: 48.6, duration: 1.5, ease: 'power3.out' }, 254.5);
tl.to(S, { camTheta: -0.22, duration: 8.5, ease: 'none' }, 256.0);

tl.fromTo('#ch7-hdr', { opacity: 0, x: -36 }, { opacity: 1, x: 0, duration: 0.65, ease: 'power4.out' }, 254.6);
tl.to('#outro-strip', { opacity: 1, duration: 0.2 }, 254.7);
// Exact beat sync: 254.8s Print -> 257.0s Bolt -> 259.0s Zero -> 261.0s Measure!
tl.to('#os1', { opacity: 1, y: 0, duration: 0.45, ease: 'power4.out' }, 254.8);
tl.to('#os2', { opacity: 1, y: 0, duration: 0.45, ease: 'power4.out' }, 257.0);
tl.to('#os3', { opacity: 1, y: 0, duration: 0.45, ease: 'power4.out' }, 259.0);
tl.to('#os4', { opacity: 1, y: 0, duration: 0.45, ease: 'power4.out' }, 261.0);
tl.to({}, { duration: 0.1 }, DURATION - 0.1);

// --- 5. AUDIO SYNC, PLAYBACK & DEBUG ---
const sfxEl = document.getElementById('sfx-audio');
let startedWithGesture = false;

function startPlayback() {
  tl.play(0);
  if (sfxEl) {
    sfxEl.currentTime = 0;
    sfxEl.play().catch(() => {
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

window.OPENER = {
  W, H, DURATION, ready: true, tl,
  clipsReady: () => clipsLoaded,
  seek: (t) => { tl.pause(t, false); renderWorld(t); syncClipsRealtime(t, false); },
  seekFrame: seekFrameExact,
};

renderWorld(0);
if (IS_CLEAN) { tl.pause(0, false); renderWorld(0); }
else { startPlayback(); }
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
    print(f"Generated {OUT_HTML} ({len(html)/1024:.1f} KB) with {len(bundle['parts'])} real-color V2 CAD mesh groups (0 duplicates).")


if __name__ == "__main__":
    main()
