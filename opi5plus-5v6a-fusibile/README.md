# Custom 5V/6A power cable for Orange Pi 5 Plus — with integrated resettable fuse

Project package for the LCSC cable assembly service (https://lcsccable.com/customize).

## 1. Scope / Application

This cable powers an **Orange Pi 5 Plus** single-board computer (RK3588) from the **5V rail of a PC ATX/SFX PSU** — in this build a **Thermaltake Toughpower SFX 550W Gold (TR-TGFX850)**. The Orange Pi 5 Plus does **not** negotiate USB-PD and runs on fixed 5V; the official recommendation is a 5V/4A–5V/5A Type-C supply.

The cable feeds **only the Orange Pi 5 Plus** (max ~5A). The storage (2x 12TB NAS HDDs + 1x 1TB SATA SSD) is powered directly by the PSU's own SATA power cables, NOT through this cable.

END 1 plugs into a PSU **male SATA power** output (5V + GND pins only); END 2 is a **male USB-C** plug that goes into the board's USB-C power port.

## 2. Block diagram

```
ATX PSU ── SATA power M ──[cable 40 cm]──[PTC 6A in overmold]── USB-C M ──► Orange Pi 5 Plus
 5V (pins 7,8,9) ────────────────────────── VBUS (A4/A9/B4/B9)
 GND (pins 4,5,6,10,12) ─────────────────── GND  (A1/A12/B1/B12)
 CC (A5/B5) ──[56kΩ]──► VBUS   (advertises 5V default, no PD chip)
```

## 3. Electrical spec

| Parameter | Value |
|---|---|
| Nominal voltage | 5 V DC (PSU 5V rail) |
| Max continuous current | **6 A** (board draws max ~5A) |
| Total voltage drop at 6 A | **≤ 0.15 V** (loop resistance ≤ 25 mΩ) |
| Voltage at USB-C end at 6 A | ≥ 4.85 V |
| Fuse | **Resettable PTC (polyfuse), Ihold 6.0 A, Itrip ≈ 12 A, Vmax ≥ 16 V**, inline on VBUS inside overmold — **self-resetting, never needs replacement** |
| USB-C | VBUS/GND only + Rp 56 kΩ on CC1/CC2 to VBUS; **no PD circuitry**; D+/D-/SBU not connected |
| Hi-pot | 500 V DC, 1 s, VBUS/GND vs shell: leakage < 1 mA |
| Insulation resistance | ≥ 100 MΩ |

## 4. Cable

- Length: **40 cm ± 2 cm** (short to minimize voltage drop)
- Conductors: **2× 20 AWG VBUS, 2× 20 AWG GND** (≈17 AWG effective), 1× 28 AWG CC
- Insulation: PVC, UL2464 (or UL1007), cable OD ≤ 6 mm
- Shield: not required

## 5. Connectors

### END 1 — PSU side: SATA power 15-pin MALE
- **5V → pins 7, 8, 9** (all three in parallel)
- **GND → pins 4, 5, 6, 10, 12**
- **Pins 13, 14, 15 (12V) and pins 1, 2, 3 (3.3V): DO NOT POPULATE** (safety: never feed 12V to the board)

### END 2 — board side: USB-C MALE plug
- VBUS: A4, A9, B4, B9
- GND: A1, A12, B1, B12
- CC1 (A5), CC2 (B5): each with **Rp = 56 kΩ ±1%, 0402** to VBUS
- D+/D- (A6/A7, B6/B7), SBU: NC

## 6. Mechanical

- PVC overmold on both connectors with strain relief
- Mid-cable overmold (near PSU end) containing the **PTC in 2920 SMD package** inline on VBUS
- Heat-shrink label: `5V 6A MAX — Orange Pi 5 Plus`
- RoHS

## 7. Testing (every piece)

1. Pin-to-pin continuity per diagram
2. NO continuity to 12V/3.3V pins of the SATA plug
3. Hi-pot 500 V DC 1 s
4. Load test: 5 V / 6 A for 10 min, measure ≥ 4.85 V at USB-C end, ΔV ≤ 0.15 V
5. PTC check: must NOT trip at 6 A; must trip and auto-reset on short circuit

## 8. Quantity

10 pcs (samples + spares).

## 9. Renders (illustrative only — dimensions are in the SVG drawing / order notes)

![Cable render](render_cavo_opi5plus.png)
![Power/reset module render](render_powerctl.png)
![System topology](../README.md#opi5plus-power) — see top-level README for `render_topologia.png`

- `render_cavo_opi5plus.png` — cable render (regenerate with `python3 render_cavo_opi5plus.py .`)
- `render_powerctl.png` — ESP32-C3 power/reset module render (regenerate with `python3 render_powerctl.py .`)
- `render_topologia.png` — full system topology render (regenerate with `python3 render_topologia.py .`)

## 9b. Known issues / potential problems and mitigations

| # | Problema | Mitigazione |
|---|---|---|
| 1 | **PTC 6A può scattare a skeleton** — Ihold è garantito a 23°C; a 5,5–6A sustained con cavo in overmold caldo può trippare | Valutare PTC 2920L800/16MR (Ihold 8A, Itrip ~16A): la board assorbe max ~5A, resta protetta da corto. In alternativa 6A ma con overmold ventilato |
| 2 | Caduta di tensione sul cavo a 6A | 2x20AWG su 40 cm → ΔV < 0,15V; testare ≥ 4,85V lato USB-C a 6A (già in spec di collaudo) |
| 3 | Boot di default del MOSFET: GPIO4 a boot è input con pull-down → pull-up 100k tiene Q1 OFF → OPi spenta finché l'ESP32 non setta GPIO4 | Intenzionale (sicuro). Per auto-on: `restore_mode: RESTORE_DEFAULT_ON` in ESPHome |
| 4 | Taglio 5V con dischi in scrittura → rischio fs corruption | Sequenza watchdog: prima soft reset (tasto power), hard cut solo come ultima ratio; ext4 journal mitiga |
| 5 | K2 inline aggiunge resistenza e può far calare la tensione sotto carico | K2 solo per misura, non nel power path definitivo |
| 6 | Pin 12V del SATA power: se peuplati per errore bruciano la board | Pin 12V/3.3V lasciati vuoti + test "no continuità verso 12V" in collaudo 100% |
| 7 | LCSC deve montare il PTC dentro l'overmold (saldatura diretta) — fattibilità da confermare | Scrivere in ordine_note; in caso di PCB mini dentro overmold, aggiornare BOM |
| 8 | ESP32-C3 SuperMini: VIN deve tollerare 5V (LDO onboard) | Scegliere la variante con regolatore 5V-tollerant (ME6211); non alimentare VDD pin a 5V |
| 9 | Ground loop se si aggiungono altre sorgenti | Una sola massa: PSU comune; mai due alimentatori sulla OPi |

## 10. Remote power/reset add-on (ESP32-C3)

See `esp32c3-powerctl/` for a module that lets you **remotely cut power to the Orange Pi 5 Plus only** (PSU and disks stay on) and **remotely reset it**. Per the official manual (`docs/`), the 40-pin header has no reset pin; the only reset path is the onboard power on/off key (RK806 PMIC), so the module implements both: optocoupler on the power-key pads (soft reset) + P-MOSFET high-side switch on the 5V line (hard cut, watchdog-driven).

## 11. Reference docs from the Orange Pi 5 Plus user manual

- `docs/manual_p14_specs_buttons.png` — specs: buttons (1 MaskROM, 1 RECOVERY, 1 power on/off), Type-C 5V@4A power
- `docs/manual_p15_board_top_bottom.png` — board top/bottom views
- `docs/manual_p235_40pin_header_photo.png` — 40-pin header location, pin 1/40 marking
- `docs/manual_p236_40pin_pinout_table.png` — full 40-pin pinout table (no RESET pin present)

## 12. Safety notes

- The cable carries ONLY 5V: SATA 12V pins are left empty.
- The PTC is self-resetting: after a short, removing the short restores operation — no replacement.
- Never connect the board to two power sources at the same time.
