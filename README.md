# opi5plus-power

Alimentazione e controllo remoto (power/reset) di un **Orange Pi 5 Plus** con PSU ATX/SFX (**Thermaltake TR-TGFX850 550W**) e storage SATA (2× HDD 12TB NAS + 1× SSD 1TB).

Due sottoprogetti:
1. **Cavo custom 5V/6A** con fusibile PTC autoresettante inline, da far fare a LCSC Cable
2. **Modulo power/reset remoto** con MCU (ESP32-C3 o equivalente), case 3D-printato e PCB da JLCPCB — taglia/resetta **solo la OPi**, il PSU e i dischi restano sempre accesi

---

## 1. Topologia del sistema

![Topologia del sistema](opi5plus-5v6a-fusibile/render_topologia.png)

- Il PSU resta **sempre acceso**: la linea +5V/
+12V dei connettori SATA power alimenta direttamente i dischi (mai interrotti)
- Un **cavo custom** preleva i 5V da un SATA power del PSU e li porta alla porta USB-C della OPi5+, con **PTC 6A** in linea
- Il **modulo powerctl** (ESP32-C3) è alimentato dalla rail 5V always-on e controlla:
  - **GPIO4 → P-MOSFET high-side**: taglia/ripristina i 5V verso la OPi (hard power)
  - **GPIO5 → optocoupler sui pad del tasto power** della OPi: soft reset / graceful shutdown
- Il **K2** (WITRN) può restare in linea solo per misurare V/A, non nel power path

**Logica watchdog (ESPHome/Home Assistant):** ping della OPi ogni 60 s → se down da 3 min, soft reset via tasto power → se ancora down, power-cycle hard (GPIO4 LOW 5 s → HIGH). Solo la OPi viene spenta/riaccesa.

---

## 2. Sottoprogetto A — cavo custom 5V/6A (ordine LCSC Cable)

![Render del cavo](opi5plus-5v6a-fusibile/render_cavo_opi5plus.png)

**Schema di cablaggio** (da caricare su lcsccable.com):

![Schema cablaggio cavo](opi5plus-5v6a-fusibile/schema-cablaggio.svg)

| Estremità | Connettore | Collegamenti |
|---|---|---|
| END 1 (PSU) | SATA power 15 pin **maschio** | 5V su pin 7-8-9 (3 in parallelo), GND su 4-5-6-10-12, **pin 12V/3.3V VUOTI** |
| mid-cable | PTC inline | 2920 SMD, Ihold 6A / Itrip ~12A / ≥16V, in serie su VBUS, housing: heat-shrink dual-wall (default) — vedi `OVERMOLD_ALTERNATIVE.md` |
| END 2 (board) | USB-C **maschio** | VBUS A4/A9/B4/B9, GND A1/A12/B1/B12, CC1/CC2 con Rp 56kΩ→VBUS, **no PD** (la OPi non negozia) |

Spec: 40 cm ± 2 cm, 2×20AWG VBUS + 2×20AWG GND, ΔV ≤ 0,15 V a 6A (≥ 4,85V lato USB-C), etichetta "5V 6A MAX — Orange Pi 5 Plus". Collaudo 100%: continuità, no-contatto verso 12V, hipot 500V/1s, carico 5V/6A 10 min, trip+autoreset PTC.

File d'ordine: `opi5plus-5v6a-fusibile/{schema-cablaggio.svg, BOM.csv, ordine_note.txt}` — qty 10.

---

## 3. Sottoprogetto B — modulo power/reset remoto

![Render del modulo powerctl](opi5plus-5v6a-fusibile/render_powerctl.png)

**Schema elettrico:**

![Schema modulo powerctl](opi5plus-5v6a-fusibile/esp32c3-powerctl/schema-esp32c3-powerctl.svg)

**PCB (60×40 mm, 2 layer, solo PCB da JLCPCB + montaggio a mano):** progetto KiCad completo in `esp32c3-powerctl/kicad/` (Gerber pronti, schema PDF, disegno di montaggio, istruzioni in `kicad/README.md`).

![Render PCB top](opi5plus-5v6a-fusibile/esp32c3-powerctl/kicad/output/powerctl-render-top.png)

**Case 3D-printabile:** `esp32c3-powerctl/enclosure.scad` (OpenSCAD → STL, clamshell con PG7 e snap-fit).

### Collegamenti esterni

| Da | A | Segnale |
|---|---|---|
| PSU SATA power | J1 del modulo | +5V_PSU (sempre on) + GND |
| J2 del modulo | cavo custom END 1 | +5V_OPI (switchato) + GND |
| J3 del modulo | pad tasto power OPi5+ | PWRKEY (via opto) |
| PSU SATA power | dischi | +5V/+12V diretti (mai interrotti) |

### MCU (quello che hai già)

Requisiti: ≥2 GPIO, WiFi (o ESP-01), VIN tollerante 5V o LDO 3.3V. Compatibili: ESP32-C3 SuperMini, ESP32-WROOM, ESP8266-12F, Pico W, STM32+ESP-01. Mapping: **GPIO4 = switch 5V**, **GPIO5 = opto tasto power**.

### Firmware (ESPHome, estratto)

```yaml
switch:
  - platform: gpio
    pin: GPIO4
    id: opi_power
    name: "OPi5+ 5V power"
    restore_mode: RESTORE_DEFAULT_ON   # auto-on dopo boot ESP32
button:
  - platform: gpio
    pin: GPIO5
    id: opi_key_pulse
    internal: true
    on_turn_on:
      - delay: 500ms                   # pressione breve = soft
      - switch.turn_off: opi_key_pulse
```

---

## 4. Documentazione di riferimento (manuale ufficiale OPi5+)

Dalla user manual (585 pp) — perché il 40 pin **non ha pin RESET** e l'unico reset è il tasto power onboard (RK806 PMIC):

| Pagina | Contenuto | File |
|---|---|---|
| p.3 (PDF 14) | spec: tasti (1 MaskROM, 1 RECOVERY, 1 power), Type-C 5V@4A | ![spec](opi5plus-5v6a-fusibile/docs/manual_p14_specs_buttons.png) |
| p.4 (PDF 15) | viste top/bottom della board | ![board](opi5plus-5v6a-fusibile/docs/manual_p15_board_top_bottom.png) |
| p.224 (PDF 235) | header 40 pin, marking pin 1/40 | ![40pin foto](opi5plus-5v6a-fusibile/docs/manual_p235_40pin_header_photo.png) |
| p.225 (PDF 236) | tabella pinout 40 pin completa | ![40pin tabella](opi5plus-5v6a-fusibile/docs/manual_p236_40pin_pinout_table.png) |

## 5. Lista della spesa, problemi noti, build

- **Lista della spesa e workflow ordini** (LCSC Cables cavo / LCSC componenti / JLCPCB PCBA): [`LISTA_SPESA.md`](LISTA_SPESA.md) (~100–180 € totali)
- **Problemi noti e mitigazioni**: tabella in `opi5plus-5v6a-fusibile/README.md` §9b (PTC 6A→8A, default MOSFET, K2 escluso dal path, pin 12V vuoti, VIN 5V-tollerant...)
- **Alternative housing PTC**: `opi5plus-5v6a-fusibile/OVERMOLD_ALTERNATIVE.md`
- **Rigenerare i render**: `cd opi5plus-5v6a-fusibile && python3 render_topologia.py . && python3 render_cavo_opi5plus.py . && python3 render_powerctl.py .`

## Struttura

```
opi5plus-5v6a-fusibile/        # progetto cavo + modulo (spec EN)
├── README.md / BOM.csv / ordine_note.txt / schema-cablaggio.svg
├── OVERMOLD_ALTERNATIVE.md
├── render_topologia.png / render_cavo_opi5plus.png / render_powerctl.png (+ .py)
├── docs/                      # screenshot manuale OPi5+
└── esp32c3-powerctl/
    ├── README.md / schema-esp32c3-powerctl.svg
    ├── enclosure.scad         # case 3D
    └── kicad/                 # progetto KiCad + output/ (Gerber JLCPCB, schema PDF, montaggio, BOM)
LISTA_SPESA.md                 # lista spesa (3 varianti)
BOM_LCSC.csv                   # BOM pronto per ordine su LCSC (cavo DIY x2 + PCB)
```
