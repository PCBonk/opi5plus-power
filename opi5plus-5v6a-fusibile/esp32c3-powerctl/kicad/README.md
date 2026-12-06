# powerctl v2 — progetto KiCad (PCB 60×40 mm)

Modulo ESP32-C3 che accende/spegne la Orange Pi 5 Plus (P-MOS high-side sul 5V) e "preme" il tasto power (fotoaccoppiatore).
**PCB nudo da JLCPCB, componenti da LCSC, assemblaggio a mano.**

![render top](output/powerctl-render-top.png)

## File

| File | Cosa |
|---|---|
| `powerctl.kicad_pro/.kicad_sch/.kicad_pcb` | progetto KiCad 10 (apribile e modificabile normalmente) |
| `output/powerctl-gerber-JLCPCB.zip` | **da caricare su JLCPCB** (Gerber + forature) |
| `output/powerctl-schema.pdf` | schema elettrico |
| `output/powerctl-montaggio-top.pdf` | disegno di montaggio (tutti i riferimenti, numeri dei pad) |
| `output/powerctl-bom.csv` | BOM generata dallo schema (con codici LCSC) |
| `output/powerctl-render-top.png`, `-bottom.png` | render 3D |
| `output/drc.rpt`, `output/erc.rpt` | report verifiche (0 errori) |
| `tools/` | generatore: `design.py` (componenti, collegamenti, posizioni), `gen_project.py`, `finish_pcb.py`, `build.sh` |

Rigenerare tutto (serve KiCad 10 + freerouting): `./tools/build.sh`.
Attenzione: `build.sh` **sovrascrive** schema e PCB; se modifichi a mano in KiCad, non rilanciarlo (oppure riporta le modifiche in `tools/design.py`).

## Ordine JLCPCB (solo PCB)

1. jlcpcb.com → *Order now* → carica `output/powerctl-gerber-JLCPCB.zip`.
2. Parametri: 2 layer, 60×40 mm (rilevato), FR-4, **1.6 mm**, 1 oz, qualsiasi colore, HASL (lead-free se vuoi), qty 5.
3. **PCB Assembly: NO** (montaggio a mano).
Rame 1 oz basta: il percorso a 6 A è una zona di rame larga ≥12 mm (lato top) con ritorno su piano di massa (lato bottom).

## Componenti

Ordine LCSC: `../../../BOM_LCSC.csv` (C-number verificati, vedi `STOCK_CHECK.md`).

| Rif | Valore | Note |
|---|---|---|
| U1 | ESP32-C3-WROOM-02-N4 (C2934560) | pad sul bordo, saldabile a saldatore |
| U3 | AMS1117-3.3 SOT-223 | 5 V → 3,3 V per U1 |
| Q1 | AO4435 SOP-8 | interruttore 5 V verso la OPi |
| Q2 | 2N7002 SOT-23 | pilota il gate di Q1 |
| U2 | PC817C SMD-4 | "preme" il tasto power |
| R1, R6 | 100k | R1 tiene Q1 spento di default; R6 tiene Q2 spento al boot |
| R2, R3 | 1k | da GPIO4 → Q2, da GPIO5 → LED U2 |
| R4, R5, R7, R8 | 10k | pull-up EN, GPIO9, GPIO8, GPIO2 (pin di boot) |
| C1, C6 | 100 nF | |
| C2, C3, C4, C7 | 10 µF 0805 | C7 vicino a U1 (picchi WiFi) |
| C5 | 1 µF | ritardo reset su EN |
| J1, J2, J3 | KF301-5.0-2P | morsetti a vite |
| J4 | strip 1×6 2,54 mm | UART/boot per il primo flash |

## Collegamenti

| Morsetto | Pin | Collegare a |
|---|---|---|
| **J1** (lato destro) | 1 (quadrato, in basso) = +5V | 5 V sempre acceso dall'alimentatore |
| | 2 (in alto) = GND | GND alimentatore |
| **J2** (lato sinistro, sotto) | 1 (quadrato, in alto) = +5V_OPI | VBUS del cavo USB-C verso la OPi |
| | 2 = GND | GND del cavo |
| **J3** (lato sinistro, sopra) | 1 (quadrato) = collettore PC817 | pad **del segnale** del tasto power OPi (quello non a massa) |
| | 2 = emettitore PC817 | pad **GND** del tasto power |
| **J4** | 1=3V3 2=GND 3=TX 4=RX 5=IO9 6=EN | adattatore USB-seriale **3,3 V** (solo primo flash) |

J3 è polarizzato: se invertito il "tasto" non funziona (non si rompe niente). Verifica col tester quale pad del tasto è a GND.
Le etichette dei morsetti sono serigrafate anche sul retro, lungo il bordo.

## Montaggio a mano (ordine consigliato)

Attrezzi: saldatore a punta fine, flussante, treccia dissaldante, pinzette. Tutti i componenti piccoli hanno pad allungati "hand solder".

1. **U3, Q1, U2, Q2** (pad grandi, facili per prendere mano).
2. Resistenze e condensatori 0603/0805 (`output/powerctl-montaggio-top.pdf` per i riferimenti: alcuni non sono in serigrafia per mancanza di spazio).
3. **U1 (modulo)**: allinea, fissa due pad opposti, salda tutti i 18 pad laterali. Poi dal **retro** riempi di stagno il foro da 1 mm al centro: salda il pad GND centrale del modulo.
4. J1–J3 (morsetti, ingresso filo verso il bordo), J4.
5. Controlli prima di alimentare: col tester **nessun corto** tra +5V/GND (J1) e tra 3V3/GND (J4 pin 1-2).
6. Prima accensione **senza OPi**: 5 V su J1 → J4 pin 1 deve dare 3,3 V; J2 deve dare 0 V (Q1 spento finché il firmware non accende GPIO4).

## Primo flash (poi OTA)

Adattatore USB-seriale a 3,3 V: GND→J4.2, RX adattatore→J4.3 (TX), TX adattatore→J4.4 (RX). Alimenta la scheda da J1 (5 V).
Per entrare in download: collega **J4.5 (IO9) a GND**, tocca **J4.6 (EN) a GND** per un attimo (reset), poi stacca IO9.
Flash con ESPHome (`esphome run powerctl.yaml`, porta seriale) — firmware nel README del modulo (`../README.md`). Dopo il primo flash gli aggiornamenti vanno via WiFi (OTA).

Pin usati: **GPIO4** = alimentazione OPi (alto = acceso), **GPIO5** = tasto power (impulso 0,5 s = soft, >5 s = spegnimento forzato).

## Note di progetto

- Al boot dell'ESP32 la OPi resta **spenta** (R1/R6) finché il firmware non porta GPIO4 alto: in ESPHome usare `restore_mode: ALWAYS_ON` o `RESTORE_DEFAULT_ON` sullo switch (accensione ~1 s dopo il 5 V).
- Antenna del modulo sul bordo superiore, nessun rame sotto (zona keepout del footprint): non coprire con parti metalliche.
- Il footprint di U1 è quello di libreria KiCad modificato (pad GND centrale con foro da 1 mm al posto delle via da 0,2 mm, troppo piccole per JLCPCB 2 layer standard): il DRC lo segnala solo come avviso "footprint diverso dalla libreria".
- Il case `../enclosure.scad` è aggiornato per questa scheda (fori M3 a 3,5 mm dagli angoli, distanziali 5 mm).
