"""Render di topologia completa del sistema: PSU TR-TGFX850 -> cavo custom -> OPi5+,
modulo ESP32-C3 powerctl, dischi SATA diretti, K2 opzionale in linea (monitor)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG, FG = "#1d2026", "#e9e9e9"
RED, BLK, YEL, GRN, BLU = "#e03a3a", "#2c2c2c", "#f2c200", "#3fae5a", "#3f8cff"
HOUS, HOUS_E = "#2b2b2b", "#555"

fig = plt.figure(figsize=(16, 10), facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 10); ax.axis("off"); ax.set_facecolor(BG)
ax.text(0.4, 9.5, "Topologia sistema — Orange Pi 5 Plus + PSU TR-TGFX850 + storage SATA", fontsize=15, color=FG, weight="bold")

def box(x, y, w, h, fc, ec, title, lines, tfs=11, lfs=8.5, tc=FG, r=0.12):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=2, zorder=5))
    ax.text(x+w/2, y+h-0.35, title, ha="center", fontsize=tfs, color=tc, weight="bold", zorder=6)
    for i, ln in enumerate(lines):
        ax.text(x+w/2, y+h-0.75-i*0.32, ln, ha="center", fontsize=lfs, color=tc, zorder=6)

def arr(x0, y0, x1, y1, col, lw=4, label=None, lx=None, ly=None, dashed=False, fs=8):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=22, lw=lw, color=col, ls="--" if dashed else "-", zorder=3))
    if label:
        ax.text(lx if lx else (x0+x1)/2, ly if ly else (y0+y1)/2+0.15, label, fontsize=fs, color=col, ha="center", weight="bold", zorder=7)

# PSU
box(0.5, 6.8, 3.2, 2.4, HOUS, HOUS_E, "PSU ATX/SFX", ["Thermaltake TR-TGFX850 550W", "rail +5V ~20A, +12V single rail ~45A", "SATA power: 4.5A/pin/rail"], tc=FG)
# Cavo custom
box(4.6, 7.3, 3.0, 1.4, "#4a3a08", YEL, "CAVO CUSTOM 5V/6A", ["SATA M -> USB-C M, 40 cm", "PTC 6A inline (autoreset)", "solo pin 5V/GND peuplati"], tc=FG)
# OPi5+
box(8.6, 7.0, 3.4, 2.0, "#1550a0", BLU, "Orange Pi 5 Plus", ["USB-C power 5V@4A (no PD)", "RK3588 + eMMC + M.2 NVMe", "M.2 ASM1166 -> SATA disks"], tc="white")
# Dischi
box(12.8, 7.0, 2.9, 2.0, HOUS, HOUS_E, "Storage SATA", ["2x HDD 12TB NAS", "1x SSD 1TB", "SATA power diretti dal PSU"], tc=FG)
# ESP32
box(4.6, 3.4, 3.0, 2.0, "#123a5e", BLU, "ESP32-C3 powerctl", ["VIN = 5V PSU (sempre on)", "GPIO4 -> P-MOSFET (taglia 5V OPi)", "GPIO5 -> opto su tasto power"], tc="white")
# K2
box(8.6, 3.6, 2.2, 1.4, "#0d3a1d", GRN, "WITRN K2 (opz.)", ["monitor V/A in linea", "escludibile dal path"], tc="white")

# frecce
arr(3.7, 8.3, 4.6, 8.1, RED, lw=5, label="+5V rail", lx=4.1, ly=8.6)
arr(7.6, 8.0, 8.6, 8.0, RED, lw=6, label="5V 6A max -> OPi", lx=8.1, ly=8.35)
arr(11.0, 8.6, 12.8, 8.2, "#888", lw=3, dashed=True, label="SATA data (ASM1166)", lx=11.8, ly=8.9)
arr(3.7, 7.4, 12.8, 7.6, "#777", lw=3, dashed=True, label="+5V/+12V SATA power diretti ai dischi (mai interrotti)", lx=8.0, ly=6.7, fs=8)
arr(6.1, 5.4, 6.1, 7.3, YEL, lw=3, dashed=True, label="GPIO4 (switch 5V)", lx=6.9, ly=6.3)
arr(7.6, 4.6, 8.6, 7.6, GRN, lw=3, dashed=True, label="GPIO5 (tasto power)", lx=8.6, ly=5.4)
arr(3.7, 6.9, 5.5, 5.4, BLU, lw=3, dashed=True, label="+5V a VIN ESP32", lx=3.6, ly=5.9)
arr(8.6, 4.3, 7.6, 7.9, GRN, lw=2, dashed=True, label="K2 in linea (opz.)", lx=8.0, ly=5.6)
ax.plot([0.5, 15.7], [2.6, 2.6], color="#555", lw=3)
ax.text(8.1, 2.75, "GND comune (PSU / OPi / ESP32 / dischi)", fontsize=9, color="#999", ha="center")

ax.text(0.4, 1.7, "Flusso di controllo remoto (ESPHome/Home Assistant):", fontsize=10, color=FG, weight="bold")
ax.text(0.4, 1.35, "1) ping OPi ogni 60 s — 2) se down 3 min: GPIO5 soft (tasto power 0.5 s) — 3) se ancora down: GPIO4 LOW 5 s -> HIGH (power-cycle hard SOLO della OPi)", fontsize=9.5, color="#bbb")
ax.text(0.4, 0.95, "Il PSU non viene mai spento: i dischi SATA restano alimentati, zero stress su 12V/spin-up.", fontsize=9.5, color="#bbb")
fig.savefig(f"{OUT}/render_topologia.png", dpi=150, facecolor=BG)
print("saved", f"{OUT}/render_topologia.png")
