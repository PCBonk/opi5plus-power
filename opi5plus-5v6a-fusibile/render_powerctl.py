"""Render illustrativo del modulo ESP32-C3 remote power/reset per Orange Pi 5 Plus."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG, FG = "#1d2026", "#e9e9e9"
RED, RED_D = "#e03a3a", "#6e1414"
BLK = "#2c2c2c"
YEL = "#f2c200"
GRN = "#3fae5a"
BLU = "#3f8cff"
HOUS, HOUS_E = "#2b2b2b", "#555"

fig = plt.figure(figsize=(16, 9), facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off"); ax.set_facecolor(BG)
ax.text(0.4, 8.5, "Modulo ESP32-C3 power/reset remoto — taglia SOLO i 5V della OPi5+ (PSU e dischi restano accesi)", fontsize=14, color=FG, weight="bold")

def box(x, y, w, h, fc, ec, title, lines, tfs=10, lfs=8, r=0.12, tc="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=fc, ec=ec, lw=2, zorder=5))
    ax.text(x+w/2, y+h-0.32, title, ha="center", fontsize=tfs, color=tc, weight="bold", zorder=6)
    for i, ln in enumerate(lines):
        ax.text(x+w/2, y+h-0.68-i*0.3, ln, ha="center", fontsize=lfs, color=tc, zorder=6)

def wire(x0, y0, x1, y1, col, lw=4, label=None, lx=None, ly=None, dashed=False):
    ax.plot([x0, x1], [y0, y1], color=col, lw=lw, zorder=3, ls="--" if dashed else "-")
    if label:
        ax.text(lx if lx else (x0+x1)/2, ly if ly else (y0+y1)/2+0.12, label, fontsize=8, color=col, ha="center", weight="bold")

# PSU
box(0.5, 6.6, 2.6, 1.6, HOUS, HOUS_E, "PSU TR-TGFX850", ["rail +5V (sempre ON)", "SATA power pin 7-8-9", "GND pin 4-5-6-10-12"], tc=FG)

# ESP32-C3
box(0.5, 2.2, 3.2, 2.6, "#123a5e", BLU, "ESP32-C3 SuperMini", ["VIN <- +5V PSU (sempre on)", "GPIO4 -> driver MOSFET", "GPIO5 -> optocoupler", "WiFi + ESPHome/HA"], tc="white")

# MOSFET switch
box(6.0, 5.6, 3.4, 2.2, "#4a3a08", YEL, "Q1 P-MOSFET + Q2 2N7002", ["high-side switch su linea 5V", "GPIO4 HIGH = OPi alimentata", "Rds ~10mΩ -> 0,36W @ 6A"], tc=FG)

# OPi5+
box(12.6, 5.2, 2.9, 2.6, "#1550a0", BLU, "Orange Pi 5 Plus", ["alimentata via cavo custom", "USB-C 5V", "tasto power onboard -> PMIC"], tc="white")

# optocoupler
box(6.0, 1.8, 3.4, 2.0, "#0d3a1d", GRN, "U2 PC817 optocoupler", ["C-E sui pad tasto power OPi", "GPIO5 pulse 0.5s = soft reset", ">5s = force off (PMIC)"], tc="white")

# wiring
wire(3.1, 7.4, 6.0, 6.7, RED, label="+5V always-on", lx=4.4, ly=7.55)
wire(3.1, 6.9, 0.5+1.6, 4.8, BLU, dashed=True, label="+5V a ESP32 VIN", lx=2.2, ly=5.6)
wire(3.7, 4.8, 6.0, 6.3, YEL, label="GPIO4", lx=4.6, ly=5.7)
wire(3.7, 3.4, 6.0, 2.8, GRN, label="GPIO5", lx=4.6, ly=3.0)
wire(9.4, 6.7, 12.6, 6.5, RED, lw=6, label="5V switched -> OPi (solo questa linea viene tagliata)", lx=11.0, ly=6.95)
wire(9.4, 2.8, 12.6, 5.4, GRN, dashed=True, label="a pad PWRKEY", lx=10.6, ly=3.6)
wire(3.1, 2.5, 15.0, 2.5, "#555", lw=3, label="GND comune", lx=8.5, ly=2.62)
# dischi
box(12.6, 1.2, 2.9, 1.2, HOUS, HOUS_E, "2x HDD 12TB + SSD 1TB", ["SATA power diretti dal PSU", "(mai interrotti)"], tc=FG)
wire(3.1, 6.75, 12.6, 1.8, "#777", lw=3, dashed=True, label="+5V/+12V diretti ai dischi", lx=8.2, ly=4.6)

ax.text(0.4, 0.5, "Watchdog: se OPi non risponde al ping ~3 min -> GPIO5 soft -> se ancora giù: GPIO4 LOW 5s -> HIGH (power-cycle hard solo della OPi)", fontsize=9.5, color="#bbb")
fig.savefig(f"{OUT}/render_powerctl.png", dpi=150, facecolor=BG)
print("saved", f"{OUT}/render_powerctl.png")
