#!/usr/bin/env python3
"""Generate the KiCad project (schematic, PCB with placement + power zones, project rules)
and export a Specctra DSN for Freerouting.

Usage: python3 gen_project.py <output_dir>
"""
import json
import math
import os
import sys
import uuid

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from design import (BOARD_H, BOARD_W, FP, ORIGIN, PARTS, POWER_FLAGS, POWER_NETS,  # noqa: E402
                    POWER_ZONES, PROJECT, SILK)

SYMLIB = "/usr/share/kicad/symbols/"
OUT = os.path.abspath(sys.argv[1])
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------- s-expressions
class Sym(str):
    """Bare (unquoted) atom."""


def parse(text):
    pos, n = 0, len(text)

    def skip():
        nonlocal pos
        while pos < n and text[pos] in " \t\r\n":
            pos += 1

    def expr():
        nonlocal pos
        skip()
        c = text[pos]
        if c == "(":
            pos += 1
            out = []
            while True:
                skip()
                if text[pos] == ")":
                    pos += 1
                    return out
                out.append(expr())
        if c == '"':
            pos += 1
            buf = []
            while text[pos] != '"':
                if text[pos] == "\\":
                    pos += 1
                    buf.append({"n": "\n", "t": "\t"}.get(text[pos], text[pos]))
                else:
                    buf.append(text[pos])
                pos += 1
            pos += 1
            return "".join(buf)
        start = pos
        while text[pos] not in " \t\r\n()":
            pos += 1
        return Sym(text[start:pos])

    return expr()


def dump(e, ind=0):
    if isinstance(e, list):
        simple = all(not isinstance(x, list) for x in e)
        if simple:
            return "(" + " ".join(dump(x) for x in e) + ")"
        pad = "\t" * (ind + 1)
        parts, head = [], []
        for x in e:
            if isinstance(x, list):
                parts.append("\n" + pad + dump(x, ind + 1))
            elif parts:
                parts.append(" " + dump(x))
            else:
                head.append(dump(x))
        return "(" + " ".join(head) + "".join(parts) + "\n" + "\t" * ind + ")"
    if isinstance(e, Sym):
        return str(e)
    if isinstance(e, (int, float)):
        return fmt(e)
    return '"' + str(e).replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n") + '"'


def fmt(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def S(*a):
    return [Sym(a[0])] + list(a[1:])


def find(e, key):
    return [x for x in e if isinstance(x, list) and x and x[0] == key]


def uid():
    return str(uuid.uuid4())


# ---------------------------------------------------------------- symbol library
_libcache = {}
PIN_NAMES = {}  # lib_id -> {pin number: pin name}


def lib_symbols(lib):
    if lib not in _libcache:
        tree = parse(open(SYMLIB + lib + ".kicad_sym").read())
        _libcache[lib] = {x[1]: x for x in find(tree, "symbol")}
    return _libcache[lib]


def flat_symbol(lib_id):
    """Return the symbol definition (flattened if it 'extends' a parent), renamed to lib_id."""
    lib, name = lib_id.split(":")
    syms = lib_symbols(lib)
    sym = syms[name]
    ext = find(sym, "extends")
    if not ext:
        out = [Sym("symbol"), lib_id] + [x for x in sym[2:]]
        return out
    parent = flat_symbol(lib + ":" + ext[0][1])
    parent_name = parent[1].split(":")[1]
    child_props = {p[1]: p for p in find(sym, "property")}
    out = [Sym("symbol"), lib_id]
    for x in parent[2:]:
        if isinstance(x, list) and x[0] == "property" and x[1] in child_props:
            out.append(child_props.pop(x[1]))
        elif isinstance(x, list) and x[0] == "symbol":
            out.append([Sym("symbol"), x[1].replace(parent_name + "_", name + "_", 1)] + x[2:])
        else:
            out.append(x)
    # extra child properties not in parent, inserted before the first unit
    idx = next(i for i, x in enumerate(out) if isinstance(x, list) and x[0] == "symbol")
    for p in child_props.values():
        out.insert(idx, p)
        idx += 1
    return out


def symbol_pins(symdef):
    """{number: (x, y, angle)} from all units (KiCad symbol coords, y up)."""
    pins = {}
    for unit in find(symdef, "symbol"):
        for p in find(unit, "pin"):
            at = find(p, "at")[0]
            num = find(p, "number")[0][1]
            pins.setdefault(num, (float(at[1]), float(at[2]), float(at[3]) if len(at) > 3 else 0.0))
            PIN_NAMES.setdefault(symdef[1], {}).setdefault(num, find(p, "name")[0][1])
    return pins


# ---------------------------------------------------------------- schematic
def make_schematic():
    root = uid()
    lib_ids = sorted({p["sym"] for p in PARTS.values()} | {"power:PWR_FLAG"})
    defs = {lid: flat_symbol(lid) for lid in lib_ids}
    body = [S("lib_symbols", *defs.values())]
    sym_uuids = {}

    def place(ref, lib_id, x, y, value, footprint, extra, pins, in_bom=True, sprops=(2.54, -3.5)):
        u = uid()
        sym_uuids[ref] = u
        px, py = x + sprops[0], y + sprops[1]
        props = [
            S("property", "Reference", ref, S("at", px, py - 2.5, 0), S("effects", S("font", S("size", 1.27, 1.27)), S("justify", Sym("left")))),
            S("property", "Value", value, S("at", px, py, 0), S("effects", S("font", S("size", 1.27, 1.27)), S("justify", Sym("left")))),
            S("property", "Footprint", footprint, S("at", x, y, 0), S("hide", Sym("yes")), S("effects", S("font", S("size", 1.27, 1.27)))),
            S("property", "Datasheet", "", S("at", x, y, 0), S("hide", Sym("yes")), S("effects", S("font", S("size", 1.27, 1.27)))),
        ]
        for k, v in extra.items():
            props.append(S("property", k, v, S("at", x, y, 0), S("hide", Sym("yes")), S("effects", S("font", S("size", 1.27, 1.27)))))
        inst = S("instances", S("project", PROJECT, S("path", "/" + root, S("reference", ref), S("unit", 1))))
        body.append(S("symbol", S("lib_id", lib_id), S("at", x, y, 0), S("unit", 1),
                      S("exclude_from_sim", Sym("no")), S("in_bom", Sym("yes" if in_bom else "no")),
                      S("on_board", Sym("yes")), S("dnp", Sym("no")), S("uuid", u), *props,
                      *[S("pin", n, S("uuid", uid())) for n in pins], inst))

    def wire(x1, y1, x2, y2):
        body.append(S("wire", S("pts", S("xy", x1, y1), S("xy", x2, y2)),
                      S("stroke", S("width", 0), S("type", Sym("default"))), S("uuid", uid())))

    def label(net, x, y, ang):
        just = {0: "left", 90: "left", 180: "right", 270: "right"}[ang]
        body.append(S("label", net, S("at", x, y, ang), S("fields_autoplaced", Sym("yes")),
                      S("effects", S("font", S("size", 1.27, 1.27)), S("justify", Sym(just), Sym("bottom"))),
                      S("uuid", uid())))

    def connect(symdef, x, y, pinmap, nc_unlisted=True):
        pins = symbol_pins(symdef)
        done = set()
        for num, (px, py, ang) in pins.items():
            ax, ay = round(x + px, 2), round(y - py, 2)
            if (ax, ay) in done:
                continue
            done.add((ax, ay))
            # other pins stacked at the same spot share the net
            net = pinmap.get(num) or next((pinmap[n] for n, (qx, qy, _) in pins.items()
                                           if (round(x + qx, 2), round(y - qy, 2)) == (ax, ay) and n in pinmap), None)
            if net is None:
                if nc_unlisted:
                    body.append(S("no_connect", S("at", ax, ay), S("uuid", uid())))
                continue
            dx, dy = -math.cos(math.radians(ang)), math.sin(math.radians(ang))
            ex, ey = round(ax + 2.54 * dx, 2), round(ay + 2.54 * dy, 2)
            wire(ax, ay, ex, ey)
            la = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[(round(dx), round(dy))]
            label(net, ex, ey, la)

    def snap(v):
        return round(round(v / 2.54) * 2.54, 2)

    for ref, p in PARTS.items():
        x, y = map(snap, p["sch"])
        fp = ":".join(p["fp"])
        extra = {"LCSC": p["lcsc"], "MPN": p["mpn"]} if p["lcsc"] else {}
        place(ref, p["sym"], x, y, p["val"], fp, extra, symbol_pins(defs[p["sym"]]).keys(),
              in_bom=bool(p["lcsc"]), sprops=p.get("sprops", (2.54, -3.5)))
        connect(defs[p["sym"]], x, y, p["pins"])
    for ref, (net, (x, y)) in POWER_FLAGS.items():
        x, y = snap(x), snap(y)
        place(ref, "power:PWR_FLAG", x, y, "PWR_FLAG", "", {}, ["1"], in_bom=False)
        connect(defs["power:PWR_FLAG"], x, y, {"1": net})

    body.append(S("text", "Note: ESP32-C3-WROOM-02 alimentato a 3V3 da U3 (NON 5V).\n"
                  "Q1 high-side: GPIO4 alto = OPi alimentata. GPIO5 alto = PWRKEY premuto.\n"
                  "Flash: J4 (UART) con IO9 a GND durante reset EN.",
                  S("exclude_from_sim", Sym("no")), S("at", 20, 200, 0),
                  S("effects", S("font", S("size", 1.27, 1.27)), S("justify", Sym("left"), Sym("bottom"))),
                  S("uuid", uid())))
    tb = S("title_block", S("title", "OPi5+ powerctl v2 (ESP32-C3)"), S("date", "2026-12-06"), S("rev", "2"),
           S("comment", 1, "PCB nudo JLCPCB, assemblaggio a mano"), S("comment", 2, "Generato da tools/gen_project.py"))
    sch = S("kicad_sch", S("version", 20250114), S("generator", "eeschema"), S("generator_version", "9.0"),
            S("uuid", root), S("paper", "A4"), tb, *body,
            S("sheet_instances", S("path", "/", S("page", "1"))), S("embedded_fonts", Sym("no")))
    open(os.path.join(OUT, PROJECT + ".kicad_sch"), "w").write(dump(sch) + "\n")
    return sym_uuids


# ---------------------------------------------------------------- project file (rules)
def make_project():
    mm = 1.0
    pro = {
        "board": {"design_settings": {
            "defaults": {"copper_line_width": 0.2, "copper_text_size_h": 1.0, "copper_text_size_v": 1.0,
                         "silk_line_width": 0.15, "silk_text_size_h": 1.0, "silk_text_size_v": 1.0,
                         "silk_text_thickness": 0.15},
            "rules": {"min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6,
                      "min_through_hole_diameter": 0.3, "min_via_annular_width": 0.13,
                      "min_hole_to_hole": 0.5, "min_copper_edge_clearance": 0.3,
                      "min_hole_clearance": 0.25, "min_silk_clearance": 0.0,
                      "min_text_height": 0.8, "min_text_thickness": 0.08},
            "track_widths": [0.0, 0.3, 0.6, 1.0], "via_dimensions": [{"diameter": 0.0, "drill": 0.0}, {"diameter": 0.8, "drill": 0.4}],
        }},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.2, "track_width": 0.3, "via_diameter": 0.8, "via_drill": 0.4,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
                 "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 2147483647},
                {"name": "Power", "clearance": 0.25, "track_width": 0.6, "via_diameter": 0.8, "via_drill": 0.4,
                 "microvia_diameter": 0.3, "microvia_drill": 0.1, "diff_pair_width": 0.2, "diff_pair_gap": 0.25,
                 "diff_pair_via_gap": 0.25, "wire_width": 6, "bus_width": 12, "line_style": 0, "pcb_color": "rgba(0, 0, 0, 0.000)",
                 "schematic_color": "rgba(0, 0, 0, 0.000)", "priority": 0},
            ],
            "meta": {"version": 4},
            "netclass_patterns": [{"netclass": "Power", "pattern": "/" + n} for n in POWER_NETS],
        },
        "meta": {"filename": PROJECT + ".kicad_pro", "version": 3},
        "sheets": [], "boards": [], "text_variables": {},
    }
    del mm
    json.dump(pro, open(os.path.join(OUT, PROJECT + ".kicad_pro"), "w"), indent=2)


# ---------------------------------------------------------------- PCB
def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(ORIGIN[0] + x), pcbnew.FromMM(ORIGIN[1] + y))


def make_pcb(sym_uuids):
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(2)
    nets = {}

    def net(name):
        if name not in nets:
            ni = pcbnew.NETINFO_ITEM(board, name)
            board.Add(ni)
            nets[name] = ni
        return nets[name]

    for ref, p in PARTS.items():
        fp = pcbnew.FootprintLoad(FP + p["fp"][0] + ".pretty", p["fp"][1])
        fp.SetReference(ref)
        fp.SetValue(p["val"])
        fp.SetFPIDAsString(":".join(p["fp"]))
        fp.SetPath(pcbnew.KIID_PATH("/" + sym_uuids[ref]))
        fp.SetSheetname("Root")
        fp.SetSheetfile(PROJECT + ".kicad_sch")
        x, y, rot = p["pcb"]
        board.Add(fp)
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.8), pcbnew.FromMM(0.8)))
        fp.Reference().SetTextThickness(pcbnew.FromMM(0.12))
        fp.Value().SetVisible(False)
        fp.Reference().SetVisible(ref[0] != "H")
        if p["lcsc"]:
            fp.SetField("LCSC", p["lcsc"])
            fp.SetField("MPN", p["mpn"])
            for f in ("LCSC", "MPN"):
                fp.GetField(f).SetVisible(False)
                fp.GetField(f).SetLayer(pcbnew.F_Fab)
        names = PIN_NAMES.get(p["sym"], {})
        for pad in fp.Pads():
            n = pad.GetNumber()
            if n in p["pins"]:
                pad.SetNet(net("/" + p["pins"][n]))
            elif n in names:  # schematic no-connect pin
                pad.SetNet(net(f"unconnected-({ref}-{names[n]}-Pad{n})"))
        if ref == "U1":
            hand_solder_epad(board, fp)

    # outline
    pts = [(0, 0), (BOARD_W, 0), (BOARD_W, BOARD_H), (0, BOARD_H)]
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetStart(P(x1, y1))
        seg.SetEnd(P(x2, y2))
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(pcbnew.FromMM(0.1))
        board.Add(seg)

    for text, x, y, size, layer, rot in SILK:
        t = pcbnew.PCB_TEXT(board)
        t.SetText(text)
        t.SetPosition(P(x, y))
        t.SetLayer(board.GetLayerID(layer))
        t.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(size), pcbnew.FromMM(size)))
        t.SetTextThickness(pcbnew.FromMM(0.15))
        t.SetTextAngleDegrees(rot)
        if layer.startswith("B."):
            t.SetMirrored(True)
        board.Add(t)

    tb = board.GetTitleBlock()
    tb.SetTitle("OPi5+ powerctl v2 (ESP32-C3) - montaggio lato TOP")
    tb.SetDate("2026-12-06")
    tb.SetRevision("2")
    tb.SetComment(0, "PCB 60x40 mm, 2 strati, 1.6 mm, 1 oz - JLCPCB solo PCB")
    tb.SetComment(1, "Componenti: BOM_LCSC.csv / output/powerctl-bom.csv")
    board.SetTitleBlock(tb)

    for netname, layer, prio, poly in POWER_ZONES:
        add_zone(board, net("/" + netname), layer, prio, poly)

    path = os.path.join(OUT, PROJECT + ".kicad_pcb")
    pcbnew.SaveBoard(path, board)
    return path


def hand_solder_epad(board, fp):
    """Replace the 0.2 mm EPAD via array (below JLCPCB 2-layer min drill) with a single
    1.0 mm plated hole: the module's GND pad can then be soldered from the back with an iron."""
    epad = None
    for pad in list(fp.Pads()):
        if pad.GetNumber() == "19" and pad.GetDrillSize().x > 0:
            fp.Remove(pad)
        elif pad.GetNumber() == "19":
            epad = pad
    hole = pcbnew.PAD(fp)
    hole.SetAttribute(pcbnew.PAD_ATTRIB_PTH)
    hole.SetShape(pcbnew.PAD_SHAPE_CIRCLE)
    hole.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.8), pcbnew.FromMM(1.8)))
    hole.SetDrillSize(pcbnew.VECTOR2I(pcbnew.FromMM(1.0), pcbnew.FromMM(1.0)))
    hole.SetLayerSet(pcbnew.PAD.PTHMask())
    hole.SetNumber("19")
    fp.Add(hole)
    hole.SetPosition(epad.GetPosition())
    hole.SetNet(epad.GetNet())


def add_zone(board, netinfo, layer, prio, poly):
    z = pcbnew.ZONE(board)
    z.SetLayer(board.GetLayerID(layer))
    z.SetNet(netinfo)
    z.SetAssignedPriority(prio)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if netinfo.GetNetname() != "/GND" else pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetLocalClearance(pcbnew.FromMM(0.3))
    z.SetMinThickness(pcbnew.FromMM(0.25))
    z.SetThermalReliefGap(pcbnew.FromMM(0.4))
    z.SetThermalReliefSpokeWidth(pcbnew.FromMM(0.5))
    ol = z.Outline()
    ol.NewOutline()
    for x, y in poly:
        ol.Append(P(x, y).x, P(x, y).y)
    board.Add(z)
    return z


def patch_dsn(dsn):
    """Put power nets in their own Specctra class with wide tracks (KiCad exports one class)."""
    import re
    txt = open(dsn).read()
    m = re.search(r"\(class kicad_default(.*?)\(circuit(.*?)\)\s*\(rule.*?\)\s*\)\s*\)", txt, re.S)
    names = m.group(1).split()
    power = [n for n in names if n.strip('"').lstrip("/") in POWER_NETS]
    sig = [n for n in names if n not in power]
    circuit = "(circuit" + m.group(2) + ")"
    new = (f"(class kicad_default {' '.join(sig)}\n      {circuit}\n      (rule (width 300) (clearance 200))\n    )\n"
           f"    (class Power {' '.join(power)}\n      {circuit}\n      (rule (width 600) (clearance 250))\n    )")
    open(dsn, "w").write(txt[:m.start()] + new + txt[m.end():])


if __name__ == "__main__":
    make_project()
    uuids = make_schematic()
    pcb_path = make_pcb(uuids)
    board = pcbnew.LoadBoard(pcb_path)  # reload so project rules / netclasses apply
    dsn = os.path.join(OUT, PROJECT + ".dsn")
    ok = pcbnew.ExportSpecctraDSN(board, dsn)
    patch_dsn(dsn)
    print("pcb:", pcb_path, "dsn:", dsn, ok)
