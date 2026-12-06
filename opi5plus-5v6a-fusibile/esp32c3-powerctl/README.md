# ESP32-C3 remote power/reset module for the Orange Pi 5 Plus

Adds **remote power control of the Orange Pi 5 Plus only** (the PSU and the SATA disks keep running) plus **remote reset**, driven by an ESP32-C3 over WiFi (ESPHome/Home Assistant).

## Why this design (from the official Orange Pi 5 Plus user manual — see `../docs/`)

- The 40-pin header has **no RESET pin** (only 3.3V/5V/GND/GPIO/UART/I2C/SPI/CAN/PWM — see `docs/manual_p236_40pin_pinout_table.png`).
- The board has **1 onboard power on/off key** (plus MaskROM and RECOVERY keys — see `docs/manual_p14_specs_buttons.png`, `docs/manual_p15_board_top_bottom.png`). That key goes to the RK806 PMIC PWRKEY input: **short press = graceful shutdown/boot, long press (>5 s) = force off**. This is the only "reset pin" the board exposes.
- Power input: **Type-C 5V@4A** (manual, `docs/manual_p14_specs_buttons.png`).

**Conclusion: cut power vs reset pins?** Do both:
1. **Soft reset/shutdown**: optocoupler across the onboard power-key pads (safe, filesystem-friendly).
2. **Hard power cut**: P-MOSFET high-side switch on the 5V line feeding only the OPi5+ (PSU stays on, disks unaffected). Use when the board is hung.

## Wiring (see `schema-esp32c3-powerctl.svg`)

- PSU 5V (always-on SATA pins 7-8-9) → J1 → AMS1117-3.3 → ESP32-C3 3V3 **and** → P-MOSFET Q1 source.
- Q1 drain → custom cable VBUS → OPi5+ USB-C power port. Q1 gate: 100k pull-up to source, pulled low by Q2 (2N7002, 100k gate pull-down) driven by **ESP32 GPIO4** through 1k. GPIO4 HIGH = OPi powered.
- **ESP32 GPIO5** → 1k → PC817 LED; PC817 C-E across the OPi5+ power-key pads. Pulse 0.5 s = soft, >5 s = force-off.
- Common GND between ESP32, PSU, and OPi.

## Firmware (ESPHome sketch)

```yaml
esphome:
  name: opi5plus-powerctl
esp32:
  board: esp32-c3-devkitm-1
  framework:
    type: esp-idf
wifi: ...
api: {}
ota: {}

switch:
  - platform: gpio          # hard power to the OPi
    pin: GPIO4
    id: opi_power
    name: "OPi5+ 5V power"
    restore_mode: RESTORE_DEFAULT_ON

button:
  - platform: template      # soft press of the power key
    name: "OPi5+ power key (soft)"
    on_press:
      - switch.turn_on: opi_key_pulse
  - platform: gpio          # internal pulse helper
    id: opi_key_pulse
    pin: GPIO5
    internal: true
    on_turn_on:
      - delay: 500ms
      - switch.turn_off: opi_key_pulse

# watchdog: ping the OPi; if unreachable, soft-reset then hard power-cycle
interval:
  - interval: 60s
    then:
      - if:
          condition:
            - wifi.connected
          then:
            - lambda: 'id(opi_reachable) = WiFi.is_connected();'
```
(Use a proper `ping`/`http` health check against the OPi in Home Assistant automations: if unreachable for 3 min → press soft button → wait 60 s → if still down, toggle `opi_power` off 5 s then on.)

## PCB, BOM, assembly

The real board is the KiCad project in **`kicad/`** (60x40 mm, 2 layers, routed, DRC/ERC clean):
Gerber zip for JLCPCB, schematic PDF, assembly drawing, BOM with LCSC part numbers, hand-assembly and
first-flash instructions (Italian) in `kicad/README.md`. LCSC order list: `../../BOM_LCSC.csv`.

Key parts: ESP32-C3-WROOM-02-N4 (castellated, hand-solderable), AMS1117-3.3 (the module needs 3.3 V, never 5 V),
AO4435 P-MOSFET (SOP-8), 2N7002, PC817C, KF301 screw terminals, 1x6 UART/boot header.

- **Case**: `enclosure.scad` (OpenSCAD clamshell for the 60x40 mm board, M3 standoffs, PG7 glands, snap-fit lid).
  Render STL: `openscad -D 'CASE="bottom"' -o bottom.stl enclosure.scad` and the same for `"top"`. Print in PETG.

## Safety notes

- The P-MOSFET switches only the OPi's 5V: the PSU and the 2× 12TB HDDs + SSD stay powered (their 12V/5V never interrupted).
- At 6 A with Rds(on) ≈ 10 mΩ, Q1 dissipates ~0.36 W — no heatsink.
- Prefer soft reset first; hard cut is the last resort (risk of fs corruption if disks are writing, although ext4 journal mitigates).
- ESP32-C3 is powered (via the AMS1117) from the always-on PSU rail, so remote re-power-on always works.
- At ESP32 boot the OPi stays off until the firmware drives GPIO4 high (R1/R6 defaults): keep `restore_mode` ON in ESPHome.
