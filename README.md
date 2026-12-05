# opi5plus-power

Progetto dedicato ad alimentare e controllare da remoto un **Orange Pi 5 Plus** in un case con PSU ATX/SFX (Thermaltake TR-TGFX850 550W) e storage su SATA (2x HDD 12TB NAS + 1x SSD 1TB).

## Contenuto

```
opi5plus-5v6a-fusibile/        # cavo custom 5V/6A + modulo power/reset
├── README.md                  # spec completa (EN) del progetto
├── BOM.csv                    # BOM per ordine LCSC Cable
├── schema-cablaggio.svg       # disegno cablaggio (caricare su lcsccable.com)
├── ordine_note.txt            # note in inglese da incollare nell'ordine LCSC
├── render_cavo_opi5plus.png   # render illustrativo del cavo (generato)
├── render_powerctl.png        # render illustrativo del modulo powerctl (generato)
├── render_cavo_opi5plus.py    # script che genera il render del cavo
├── render_powerctl.py         # script che genera il render del modulo
├── docs/                      # screenshot dal manuale utente ufficiale OPi5+
└── esp32c3-powerctl/          # modulo ESP32-C3 power/reset remoto
    ├── README.md              # design, schema, firmware ESPHome, note
    ├── schema-esp32c3-powerctl.svg
    └── BOM.csv
```

## Sottoprogetti

1. **Cavo custom 5V/6A** (`opi5plus-5v6a-fusibile/`): SATA power maschio (solo pin 5V/GND) → cavo 40 cm 2x20AWG → **PTC 6A autoresettante inline** → USB-C maschio (Rp 56k su CC, no PD). Alimenta SOLO la OPi5+; i dischi restano sui cavi SATA power diretti del PSU. Ordine su https://lcsccable.com/customize caricando `schema-cablaggio.svg` + `BOM.csv`, qty 10, note da `ordine_note.txt`.

2. **Power/reset remoto ESP32-C3** (`esp32c3-powerctl/`): P-MOSFET high-side che taglia **solo i 5V della OPi** (PSU e dischi restano accesi) + optocoupler sui pad del tasto power onboard (la OPi5+ non ha pin RESET sul 40 pin — vedi `docs/`). Watchdog: ping → soft reset → hard power-cycle.

## Rigenerare i render

```bash
cd opi5plus-5v6a-fusibile
python3 render_cavo_opi5plus.py .
python3 render_powerctl.py .
```
