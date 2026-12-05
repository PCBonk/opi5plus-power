"""Render illustrativo del cavo 5V/6A SATA-power -> USB-C con PTC per Orange Pi 5 Plus
(non e' un disegno tecnico: le misure stanno nello schema SVG / note ordine)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Circle, FancyArrowPatch
from matplotlib.path import Path
from matplotlib.patches import PathPatch
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
BG, FG = "#1d2026", "#e9e9e9"
RED, RED_D, RED_H = "#e03a3a", "#6e1414", "#ff9a9a"
BLK, BLK_D, BLK_H = "#2c2c2c", "#000000", "#9a9a9a"
YEL, YEL_D = "#f2c200", "#7a6100"
HOUS, HOUS_E = "#2b2b2b", "#555"
METAL, METAL_E = "#8f9aa8", "#c9d4e0"

fig = plt.figure(figsize=(16, 9), facecolor=BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 16); ax.set_ylim(0, 9); ax.axis("off"); ax.set_facecolor(BG)
ax.text(0.4, 8.5, "Cavo 5V/6A per Orange Pi 5 Plus — SATA power (PSU) → USB-C, con PTC 6A inline", fontsize=15, color=FG, weight="bold")

def tube(pts, col, dark, hi, lw=8, z=2):
    p = Path(pts, [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4])
    for w, c, a in [(lw+2.5, dark, 1), (lw, col, 1), (lw*0.28, hi, 0.85)]:
        ax.add_patch(PathPatch(p, fc="none", ec=c, lw=w, alpha=a, capstyle="butt", zorder=z))

def housing(x, y, w, h, r=0.12, z=5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}", fc=HOUS, ec=HOUS_E, lw=1.5, zorder=z))
    ax.add_patch(Rectangle((x+0.08, y+h-0.2), w-0.16, 0.09, fc="#4a4a4a", ec="none", zorder=z+0.1))

# ---------- END 1: SATA power male (lato PSU) ----------
x0, y0, w, h = 0.7, 3.0, 2.6, 3.4
housing(x0, y0, w, h)
# faccia con cavita': 5V (pin 7-9) rosse, GND nere, 12V/3.3V vuote (hatch)
cw, ch = 0.62, 0.5
cells = []
labels5 = ["5V", "5V", "5V"]
for r in range(5):  # 5 righe x 3 colonne = 15 pin
    row = []
    for c in range(3):
        pin = r*3 + c + 1
        if pin in (7, 8, 9):
            row.append(("5V", "R"))
        elif pin in (4, 5, 6, 10, 12):
            row.append(("G", "G"))
        else:
            row.append(("NC", "-"))
    cells.append(row)
for r, row in enumerate(cells):
    for c, (lab, t) in enumerate(row):
        cx, cy = x0+0.35+c*cw, y0+0.45+(4-r)*ch
        fc = {"R": RED, "G": "#0b0b0b", "-": "#3a3a3a"}[t]
        ax.add_patch(Rectangle((cx, cy), cw-0.08, ch-0.08, fc=fc, ec="#888" if t != "-" else "#555",
                               lw=0.8, zorder=6, hatch="////" if t == "-" else None))
        ax.text(cx+(cw-0.08)/2, cy+(ch-0.08)/2, lab, ha="center", va="center", fontsize=6,
                color="black" if t == "R" else FG, weight="bold", zorder=7)
ax.text(x0+w/2, y0+h+0.25, "END 1 — SATA power MASCHIO (lato PSU)", ha="center", fontsize=10, color=FG, weight="bold")
ax.text(2.6, y0-0.25, "5V su pin 7-8-9 (rossi) · GND su 4-5-6-10-12 · 12V/3.3V VUOTI (hatched)",
        ha="center", va="top", fontsize=7.5, color="#ff8b8b", weight="bold")

# ---------- cavi ----------
mid = 8.0
tube([(x0+w, 5.6), (5.0, 5.9), (6.5, 5.0), (7.1, 5.0)], RED, RED_D, RED_H)
tube([(x0+w, 4.6), (5.0, 4.4), (6.5, 4.0), (7.1, 4.0)], BLK, BLK_D, BLK_H)
ax.text(5.6, 5.75, "VBUS 2x20AWG", fontsize=8, color=RED_H)
ax.text(5.6, 4.15, "GND 2x20AWG", fontsize=8, color=BLK_H)

# ---------- overmold con PTC ----------
housing(7.1, 3.3, 1.8, 2.4, r=0.3)
ax.add_patch(Rectangle((7.35, 4.0), 1.3, 1.0, fc=YEL, ec=YEL_D, lw=1.5, zorder=6))
ax.text(8.0, 4.5, "PTC\n6A", ha="center", va="center", fontsize=11, weight="bold", color="black", zorder=7)
ax.text(8.0, 3.05, "overmold PTC autoreset", ha="center", va="top", fontsize=8, color=YEL, weight="bold")

# ---------- cavi dopo PTC ----------
tube([(8.9, 5.0), (10.0, 5.0), (10.6, 5.2), (11.3, 5.2)], RED, RED_D, RED_H)
tube([(8.9, 4.0), (10.0, 4.0), (10.6, 4.0), (11.3, 4.0)], BLK, BLK_D, BLK_H)

# ---------- END 2: USB-C male ----------
cx, cy, cw2, ch2 = 11.3, 3.6, 1.5, 2.8
ax.add_patch(FancyBboxPatch((cx, cy), cw2, ch2, boxstyle="round,pad=0,rounding_size=0.25", fc=METAL, ec=METAL_E, lw=2, zorder=5))
ax.add_patch(Rectangle((cx+0.12, cy+0.12), cw2-0.24, ch2*0.55, fc="#3c4654", ec="#222", zorder=6))
ax.text(cx+cw2/2, cy+ch2*0.38, "USB-C\nMASCHIO", ha="center", va="center", fontsize=8, color=FG, weight="bold", zorder=7)
ax.text(cx+cw2/2, cy+ch2+0.25, "END 2 — USB-C maschio", ha="center", fontsize=10, color=FG, weight="bold")
ax.text(cx+cw2/2, cy-0.25, "VBUS A4/A9/B4/B9 · GND A1/A12/B1/B12 · CC 56kΩ→VBUS · no PD",
        ha="center", va="top", fontsize=7.5, color="#9fd0ff")

# ---------- freccia verso OPi5+ ----------
ax.add_patch(FancyArrowPatch((12.9, 5.0), (14.2, 5.0), arrowstyle="-|>", mutation_scale=28, lw=4, color=RED))
# board OPi5+
bx, by, bw, bh = 14.0, 3.4, 1.7, 3.2
ax.add_patch(FancyBboxPatch((bx, by), bw, bh, boxstyle="round,pad=0,rounding_size=0.1", fc="#1550a0", ec="#3f8cff", lw=2, zorder=5))
ax.text(bx+bw/2, by+bh/2+0.3, "Orange Pi\n5 Plus", ha="center", va="center", fontsize=9, color="white", weight="bold", zorder=6)
ax.add_patch(Circle((bx+0.35, by+0.4), 0.12, fc="#3f8cff", zorder=6))
ax.text(bx+bw/2, by-0.25, "porta USB-C power (5V@4A)", ha="center", va="top", fontsize=8, color="#9fd0ff")

ax.text(0.4, 1.6, "Lunghezza 40 cm ± 2 cm · ΔV a 6A ≤ 0,15 V (≥ 4,85V lato USB-C) · etichetta: “5V 6A MAX — Orange Pi 5 Plus”", fontsize=10, color="#bbb")
ax.text(0.4, 1.2, "Il cavo alimenta SOLO la OPi5+: i dischi SATA restano sui cavi power diretti del PSU (TR-TGFX850).", fontsize=10, color="#bbb")

fig.savefig(f"{OUT}/render_cavo_opi5plus.png", dpi=150, facecolor=BG)
print("saved", f"{OUT}/render_cavo_opi5plus.png")
