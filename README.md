# opi5plus-power

Progetto dedicado ad alimentare e controllare da remoto un **Orange Pi 5 Plus** in un case con PSU ATX/SFX (Thermaltake TR-TGFX850 550W) e storage SATA (2x HDD 12TB NAS + 1x SSD 1TB).

![Topologia del sistema](opi5plus-5v6a-fusibile/render_topologia.png)

## Contenuto

```
opi5plus-5v6a-fusibile/        # cavo custom 5V/6A + modulo power/reset
├── README.md                  # spec completa (EN) + problemi noti
├── BOM.csv                    # BOM per ordine LCSC Cable
├── schema-cablaggio.svg       # disegno cablaggio (caricare su lcsccable.com)
├── ordine_note.txt            # note in inglese da incollare nell'ordine LCSC
├── render_topologia.png       # render topologia sistema (generato)
├── render_cavo_opi5plus.png   # render cavo (generato)
├── render_powerctl.png        # render modulo powerctl (generato)
├── render_*.py                # script che generano i render
├── OVERMOLD_ALTERNATIVE.md   # overmold vs alternative per housing PTC
├── docs/                      # screenshot dal manuale utente ufficiale OPi5+
└── esp32c3-powerctl/          # modulo power/reset remoto (MCU a scelta)
    ├── README.md              # design, firmware, MCU alternativi, build DIY
    ├── schema-esp32c3-powerctl.svg
    ├── enclosure.scad         # case 3D-printabile (clamshell, PG7, snap-fit)
    ├── pcb/                   # schematic.svg + layout.svg per JLCPCB (50x30 mm)
    └── BOM.csv
LISTA_SPESA.md                 # lista della spesa consolidata (cavo + modulo, qty e prezzi)
```

## Sottoprogetti

1. **Cavo custom 5V/6A**: SATA power maschio (solo pin 5V/GND) → cavo 40 cm 2x20AWG → **PTC 6A autoresettante inline** → USB-C maschio (Rp 56k su CC, no PD).
   ![Cavo custom](opi5plus-5v6a-fusibile/render_cavo_opi5plus.png)
   Alimenta SOLO la OPi5+; i dischi restano sui cavi SATA power diretti del PSU. Ordine su https://lcsccable.com/customize con `schema-cablaggio.svg` + `BOM.csv`, qty 10, note da `ordine_note.txt`.

2. **Power/reset remoto ESP32-C3**: P-MOSFET high-side che taglia **solo i 5V della OPi** (PSU e dischi restano accesi) + optocoupler sui pad del tasto power onboard (la OPi5+ non ha pin RESET sul 40 pin — vedi `docs/`). Watchdog: ping → soft reset → hard power-cycle.
   ![Modulo powerctl](opi5plus-5v6a-fusibile/render_powerctl.png)

## Lista della spesa

Vedi [`LISTA_SPESA.md`](LISTA_SPESA.md) — totale stimato ~100–180 € (10 cavi + 2–3 moduli powerctl).

## Rigenerare i render

```bash
cd opi5plus-5v6a-fusibile
python3 render_topologia.py .
python3 render_cavo_opi5plus.py .
python3 render_powerctl.py .
```
