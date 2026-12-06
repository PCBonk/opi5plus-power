"""Single source of truth for the powerctl board: parts, nets, placement.

Used by gen_project.py (schematic + PCB + DSN) and finish_pcb.py.
Coordinates in mm, board-local (0,0 = top-left corner of the 60x40 board, y down).
"""

PROJECT = "powerctl"
BOARD_W, BOARD_H = 60.0, 40.0
ORIGIN = (100.0, 100.0)  # where the board-local (0,0) sits in KiCad coordinates

FP = "/usr/share/kicad/footprints/"

R0603 = ("Resistor_SMD", "R_0603_1608Metric_Pad0.98x0.95mm_HandSolder")
C0603 = ("Capacitor_SMD", "C_0603_1608Metric_Pad1.08x0.95mm_HandSolder")
C0805 = ("Capacitor_SMD", "C_0805_2012Metric_Pad1.18x1.45mm_HandSolder")
TERM = ("TerminalBlock", "TerminalBlock_MaiXu_MX126-5.0-02P_1x02_P5.00mm")  # same size/pitch as KF301-5.0-2P
HOLE = ("MountingHole", "MountingHole_3.2mm_M3")

# ref: symbol, footprint, value, LCSC, MPN, pcb (x, y, rot), sch (x, y), pins {pin: net}
# Unlisted symbol pins get a no-connect flag.
PARTS = {
    "U1": dict(sym="RF_Module:ESP32-C3-WROOM-02", fp=("RF_Module", "ESP32-C3-WROOM-02"),
               val="ESP32-C3-WROOM-02-N4", lcsc="C2934560", mpn="ESP32-C3-WROOM-02-N4",
               pcb=(30.0, 13.5, 0), sch=(140, 95),
               pins={"1": "+3V3", "2": "EN", "3": "PWR_CTRL", "4": "KEY_CTRL", "7": "IO8", "8": "IO9",
                     "9": "GND", "19": "GND", "11": "RXD", "12": "TXD", "16": "IO2"}),
    "U3": dict(sym="Regulator_Linear:AMS1117-3.3", fp=("Package_TO_SOT_SMD", "SOT-223-3_TabPin2"),
               val="AMS1117-3.3", lcsc="C6186", mpn="AMS1117-3.3",
               pcb=(53.4, 14.5, 0), sch=(60, 45),
               pins={"1": "GND", "2": "+3V3", "3": "+5V_PSU"}),
    "U2": dict(sym="Isolator:PC817", fp=("Package_DIP", "SMDIP-4_W9.53mm"),
               val="PC817C", lcsc="C3025164", mpn="PC817C",
               pcb=(12.5, 13.0, 90), sch=(230, 150), sprops=(-4, -9),
               pins={"1": "OPTO_A", "2": "GND", "3": "PWRKEY_E", "4": "PWRKEY_C"}),
    "Q1": dict(sym="Transistor_FET:IRF7404", fp=("Package_SO", "SOIC-8_3.9x4.9mm_P1.27mm"),
               val="AO4435", lcsc="C5122006", mpn="AO4435",
               pcb=(30.0, 28.5, 180), sch=(230, 50), sprops=(6, -1),
               pins={"1": "+5V_PSU", "2": "+5V_PSU", "3": "+5V_PSU", "4": "Q1_GATE",
                     "5": "+5V_OPI", "6": "+5V_OPI", "7": "+5V_OPI", "8": "+5V_OPI"}),
    "Q2": dict(sym="Transistor_FET:2N7002", fp=("Package_TO_SOT_SMD", "SOT-23"),
               val="2N7002", lcsc="C8545", mpn="2N7002",
               pcb=(36.5, 23.8, 180), sch=(230, 95), sprops=(6, -1),
               pins={"1": "Q2_GATE", "2": "GND", "3": "Q1_GATE"}),
    "R1": dict(sym="Device:R", fp=R0603, val="100k", lcsc="C25803", mpn="0603WAF1003T5E",
               pcb=(36.8, 28.6, 0), sch=(205, 40), pins={"1": "+5V_PSU", "2": "Q1_GATE"}),
    "R2": dict(sym="Device:R", fp=R0603, val="1k", lcsc="C21190", mpn="0603WAF1001T5E",
               pcb=(40.5, 22.2, 0), sch=(195, 95), pins={"1": "PWR_CTRL", "2": "Q2_GATE"}),
    "R3": dict(sym="Device:R", fp=R0603, val="1k", lcsc="C21190", mpn="0603WAF1001T5E",
               pcb=(12.5, 21.0, 0), sch=(195, 150), pins={"1": "KEY_CTRL", "2": "OPTO_A"}),
    "R4": dict(sym="Device:R", fp=R0603, val="10k", lcsc="C25804", mpn="0603WAF1002T5E",
               pcb=(18.2, 11.9, 90), sch=(40, 110), pins={"1": "+3V3", "2": "EN"}),
    "R5": dict(sym="Device:R", fp=R0603, val="10k", lcsc="C25804", mpn="0603WAF1002T5E",
               pcb=(18.2, 22.4, 90), sch=(55, 110), pins={"1": "+3V3", "2": "IO9"}),
    "R6": dict(sym="Device:R", fp=R0603, val="100k", lcsc="C25803", mpn="0603WAF1003T5E",
               pcb=(40.5, 24.6, 0), sch=(205, 115), pins={"1": "Q2_GATE", "2": "GND"}),
    "R7": dict(sym="Device:R", fp=R0603, val="10k", lcsc="C25804", mpn="0603WAF1002T5E",
               pcb=(18.2, 18.9, 90), sch=(70, 110), pins={"1": "+3V3", "2": "IO8"}),
    "R8": dict(sym="Device:R", fp=R0603, val="10k", lcsc="C25804", mpn="0603WAF1002T5E",
               pcb=(42.0, 10.1, 0), sch=(85, 110), pins={"1": "+3V3", "2": "IO2"}),
    "C1": dict(sym="Device:C", fp=C0603, val="100nF", lcsc="C1591", mpn="CL10B104KB8NNNC",
               pcb=(18.2, 8.4, 90), sch=(100, 45), pins={"1": "+3V3", "2": "GND"}),
    "C2": dict(sym="Device:C", fp=C0805, val="10uF", lcsc="C15850", mpn="CL21A106KAYNNNE",
               pcb=(12.0, 27.0, 90), sch=(255, 75), pins={"1": "+5V_OPI", "2": "GND"}),
    "C3": dict(sym="Device:C", fp=C0805, val="10uF", lcsc="C15850", mpn="CL21A106KAYNNNE",
               pcb=(52.0, 20.0, 0), sch=(30, 60), pins={"1": "+5V_PSU", "2": "GND"}),
    "C4": dict(sym="Device:C", fp=C0805, val="10uF", lcsc="C15850", mpn="CL21A106KAYNNNE",
               pcb=(52.0, 9.0, 0), sch=(85, 60), pins={"1": "+3V3", "2": "GND"}),
    "C7": dict(sym="Device:C", fp=C0805, val="10uF", lcsc="C15850", mpn="CL21A106KAYNNNE",
               pcb=(13.5, 4.3, 0), sch=(115, 45), pins={"1": "+3V3", "2": "GND"}),
    "C5": dict(sym="Device:C", fp=C0603, val="1uF", lcsc="C15849", mpn="CL10A105KB8NNNC",
               pcb=(18.2, 15.4, 90), sch=(40, 140), pins={"1": "EN", "2": "GND"}),
    "C6": dict(sym="Device:C", fp=C0603, val="100nF", lcsc="C1591", mpn="CL10B104KB8NNNC",
               pcb=(48.5, 23.6, 0), sch=(15, 60), pins={"1": "+5V_PSU", "2": "GND"}),
    "J1": dict(sym="Connector:Screw_Terminal_01x02", fp=TERM, val="IN 5V PSU", lcsc="C474881",
               mpn="KF301-5.0-2P", pcb=(55.35, 29.4, 90), sch=(30, 25),
               pins={"1": "+5V_PSU", "2": "GND"}),
    "J2": dict(sym="Connector:Screw_Terminal_01x02", fp=TERM, val="OUT 5V OPi", lcsc="C474881",
               mpn="KF301-5.0-2P", pcb=(4.65, 22.7, -90), sch=(255, 45),
               pins={"1": "+5V_OPI", "2": "GND"}),
    "J3": dict(sym="Connector:Screw_Terminal_01x02", fp=TERM, val="PWRKEY OPi", lcsc="C474881",
               mpn="KF301-5.0-2P", pcb=(4.65, 10.8, -90), sch=(270, 150),
               pins={"1": "PWRKEY_C", "2": "PWRKEY_E"}),
    "J4": dict(sym="Connector_Generic:Conn_01x06", fp=("Connector_PinHeader_2.54mm", "PinHeader_1x06_P2.54mm_Vertical"),
               val="UART/BOOT", lcsc="C2337", mpn="2.54-1*40P (6 pin)", pcb=(47.0, 6.8, 0), sch=(100, 150),
               pins={"1": "+3V3", "2": "GND", "3": "TXD", "4": "RXD", "5": "IO9", "6": "EN"}),
}
for i, (x, y) in enumerate([(3.5, 3.5), (56.5, 3.5), (3.5, 36.5), (56.5, 36.5)], 1):
    PARTS[f"H{i}"] = dict(sym="Mechanical:MountingHole", fp=HOLE, val="M3", lcsc="", mpn="",
                          pcb=(x, y, 0), sch=(85 + 12 * i, 180), pins={})

POWER_FLAGS = {"#FLG01": ("+5V_PSU", (15, 185)), "#FLG02": ("GND", (35, 185))}

# Copper zones (board-local polygons). Priority: higher wins.
POWER_ZONES = [
    ("+5V_OPI", "F.Cu", 2, [(0.3, 20.4), (29.0, 20.4), (29.0, 39.7), (0.3, 39.7)]),
    ("+5V_PSU", "F.Cu", 2, [(31.0, 25.8), (59.7, 25.8), (59.7, 39.7), (31.0, 39.7)]),
]
GND_ZONES = [("GND", "F.Cu", 0), ("GND", "B.Cu", 0)]

POWER_NETS = ["+5V_PSU", "+5V_OPI", "+3V3", "GND"]

SILK = [  # text, x, y, size, layer, rotation  (labels on the back, along the wire-entry edges)
    ("J1 IN PSU (+ basso)", 58.9, 26.9, 0.9, "B.Silkscreen", 90),
    ("J2 OUT OPi (+ alto)", 1.1, 25.2, 0.9, "B.Silkscreen", 90),
    ("J3 PWRKEY", 1.1, 13.3, 0.9, "B.Silkscreen", 90),
    ("J4: 1=3V3 2=GND 3=TX 4=RX 5=IO9 6=EN", 30.0, 38.3, 0.8, "B.Silkscreen", 0),
    ("OPi5+ powerctl v2  2026-12", 30.0, 36.6, 1.0, "B.Silkscreen", 0),
]
