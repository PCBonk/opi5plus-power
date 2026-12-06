#!/usr/bin/env python3
"""Import the Freerouting session, add GND pours, place reference designators, fill zones.

Usage: python3 finish_pcb.py <project_dir>
"""
import os
import sys

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import BOARD_H, BOARD_W, ORIGIN, PROJECT  # noqa: E402
from gen_project import P, add_zone  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
pcb_path = os.path.join(OUT, PROJECT + ".kicad_pcb")
board = pcbnew.LoadBoard(pcb_path)
assert pcbnew.ImportSpecctraSES(board, os.path.join(OUT, PROJECT + ".ses")), "SES import failed"

gnd = board.FindNet("/GND")
outline = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
for layer in ("F.Cu", "B.Cu"):
    add_zone(board, gnd, layer, 0, outline)


# ---------------------------------------------------------------- reference placement
def mm(v):
    return pcbnew.ToMM(v)


def rect(bb, grow=0.0):
    return (mm(bb.GetX()) - grow, mm(bb.GetY()) - grow, mm(bb.GetRight()) + grow, mm(bb.GetBottom()) + grow)


def hit(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


fps = list(board.GetFootprints())
court = {fp.GetReference(): rect(fp.GetCourtyard(pcbnew.F_CrtYd).BBox()) for fp in fps}
pads = [rect(p.GetBoundingBox(), 0.15) for fp in fps for p in fp.Pads()]
holes = [rect(fp.GetBoundingBox(), 0.2) for fp in fps if fp.GetReference().startswith("H")]
placed = [rect(t.GetBoundingBox(), 0.2) for t in board.GetDrawings() if isinstance(t, pcbnew.PCB_TEXT)
          and t.GetLayer() == pcbnew.F_SilkS]
ox, oy = ORIGIN
inside = (ox + 0.4, oy + 0.4, ox + BOARD_W - 0.4, oy + BOARD_H - 0.4)
SIZE = 0.8

order = sorted([fp for fp in fps if fp.Reference().IsVisible()],
               key=lambda f: (court[f.GetReference()][2] - court[f.GetReference()][0]) *
                             (court[f.GetReference()][3] - court[f.GetReference()][1]))
unplaced = []
for fp in order:
    ref = fp.GetReference()
    c = court[ref]
    cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
    w, h = len(ref) * SIZE * 0.9 + 0.2, SIZE + 0.3
    cands = []
    for rot in (0, 90):
        tw, th = (w, h) if rot == 0 else (h, w)
        cands += [((cx, c[1] - th / 2 - 0.1), rot), ((cx, c[3] + th / 2 + 0.1), rot),
                  ((c[0] - tw / 2 - 0.1, cy), rot), ((c[2] + tw / 2 + 0.1, cy), rot)]
    cands.append(((cx, cy), 0))  # on the body (big parts)
    best = None
    for (x, y), rot in cands:
        tw, th = (w, h) if rot == 0 else (h, w)
        r = (x - tw / 2, y - th / 2, x + tw / 2, y + th / 2)
        if not (r[0] >= inside[0] and r[1] >= inside[1] and r[2] <= inside[2] and r[3] <= inside[3]):
            continue
        others = [v for k, v in court.items() if k != ref and not k.startswith("H")] + holes
        on_body = (x, y) == (cx, cy)
        if any(hit(r, o) for o in pads + placed) or any(hit(r, o) for o in others):
            continue
        if on_body and not ref.startswith("U"):
            continue
        best = ((x, y), rot, r)
        break
    t = fp.Reference()
    t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(SIZE), pcbnew.FromMM(SIZE)))
    t.SetTextThickness(pcbnew.FromMM(0.13))
    if best is None:
        t.SetVisible(False)
        unplaced.append(ref)
        continue
    (x, y), rot, r = best
    t.SetTextAngleDegrees(rot)
    t.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
    placed.append(r)

filler = pcbnew.ZONE_FILLER(board)
filler.Fill(board.Zones())

# GND stitching vias: wherever a via (plus clearance) fits fully inside both GND pours
def gnd_fill(layer):
    for z in board.Zones():
        if z.GetNetname() == "/GND" and z.GetLayer() == layer:
            return z.GetFilledPolysList(layer)


top, bot = gnd_fill(pcbnew.F_Cu), gnd_fill(pcbnew.B_Cu)
VIA_D, VIA_DRILL, STEP = 0.8, 0.4, 3.0
stitched = 0
y = 1.5
while y < BOARD_H - 1.0:
    x = 1.5
    while x < BOARD_W - 1.0:
        c = P(x, y)
        ring = [pcbnew.VECTOR2I(c.x + int(pcbnew.FromMM(0.75) * dx), c.y + int(pcbnew.FromMM(0.75) * dy))
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (.7, .7), (-.7, .7), (.7, -.7), (-.7, -.7))]
        if all(top.Contains(q) and bot.Contains(q) for q in ring):
            v = pcbnew.PCB_VIA(board)
            v.SetPosition(c)
            v.SetWidth(pcbnew.FromMM(VIA_D))
            v.SetDrill(pcbnew.FromMM(VIA_DRILL))
            v.SetNet(gnd)
            board.Add(v)
            stitched += 1
        x += STEP
    y += STEP
filler.Fill(board.Zones())
print("GND stitching vias:", stitched)
pcbnew.SaveBoard(pcb_path, board)
tracks = list(board.GetTracks())
print("tracks:", sum(1 for t in tracks if t.GetClass() == "PCB_TRACK"),
      "vias:", sum(1 for t in tracks if t.GetClass() == "PCB_VIA"),
      "refs not on silk (see fab/assembly):", unplaced)
