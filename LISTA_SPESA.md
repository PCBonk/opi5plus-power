# Lista della spesa e ordini — progetto opi5plus-power

**Soluzione scelta:** PCB all-in-one (modulo ESP32-C3-MINI-1 con pad castellate sotto, saldabile a mano) assemblato via **JLCPCB PCBA**; componenti sciolti da **LCSC**; cavo custom da **LCSC Cables**; case 3D-printato in casa.

## Ordine 1 — LCSC Cables (cavo custom 5V/6A)

Sito: https://lcsccable.com/customize — carica `opi5plus-5v6a-fusibile/schema-cablaggio.svg` + `BOM.csv`, qty **10**, incolla `ordine_note.txt` nel campo note.

| Pezzo | Qty | Prezzo indic. |
|---|---|---|
| Assemblaggio cavo SATA-power M → USB-C M, 40 cm, PTC 6A inline (housing: heat-shrink dual-wall, default) | 10 | ~8–15 €/pz |

## Ordine 2 — LCSC (componenti per PCB, vedi BOM_PCBA.csv)

| Designator | Pezzo | Qty (x 5 PCB + scorta) | Ricerca LCSC |
|---|---|---|---|
| U1 | ESP32-C3-MINI-1-N4 (o S3-MINI-1), pad castellate | 6 | "ESP32-C3-MINI-1" |
| Q1 | P-MOSFET AO4435/AOD4184, ≥10A, Rds ≤15 mΩ | 6 | "AO4435" |
| Q2 | 2N7002 SOT-23 | 6 | "2N7002" |
| U2 | PC817 / EL817 SMD | 6 | "PC817 SMD" |
| R1 | 100k 1% 0603 | 6 | "100k 0603 1%" |
| R2,R3 | 1k 1% 0603 | 12 | "1k 0603 1%" |
| C1 | 100nF 50V 0603 | 6 | "100nF 0603" |
| C2 | 10µF ≥10V X5R 0805 | 6 | "10uF 0805" |
| J1,J2,J3 | morsetto a vite 2P 5.08 mm (KF301) | 18 | "KF301-5.08-2P" |

## Ordine 3 — JLCPCB PCBA (assemblaggio PCB powerctl)

Sito: jlcpcb.com — carica Gerber (da EasyEDA, board 60×40 mm 2-layer 1.6 mm) + `pcb/BOM_PCBA.csv` + `pcb/POS.csv`, qty **5**, PCBA type: economic, top side. U1 (ESP32 MINI) può essere montato in assembly oppure **saldato a mano da te** (pad castellate sotto) — in tal caso escludilo dal BOM di assembly e metti "DNP"/hand-solder.

| Pezzo | Qty | Prezzo indic. |
|---|---|---|
| PCB 60×40 mm + assemblaggio (SMD) | 5 | ~5–15 €/pz |

## In casa

| Pezzo | Qty | Note |
|---|---|---|
| Case 3D (clamshell) | 2 | `enclosure.scad` → STL, PETG |
| Ghiere pressacavo PG7 | 4 | per i fori del case |
| Cavi e cavetti Dupont | — | cablaggio esterno |

## Già in possesso

- PSU Thermaltake TR-TGFX850 550W
- WITRN K2 (solo misura, non nel power path)
- Cavi SATA power PSU → dischi
- MCU di ricambio / ESP32-C3 sciolto (se saldi tu U1)

## Totale stimato

~**100–180 €** complessivi (10 cavi + 6 set componenti + 5 PCB assemblati).

## Workflow ordini

1. **LCSC Cables**: ordine cavo qty 10 → verifica foto pre-spedizione (pin 12V vuoti, PTC presente, etichetta).
2. **LCSC**: componenti da BOM_PCBA.csv (qty con scorta).
3. **JLCPCB**: Gerber + BOM_PCBA.csv + POS.csv, qty 5, PCBA economic; U1 hand-solder se lo saldi tu.
4. Stampa case 3D, assembla, flash ESPHome, test a banco (senza OPi): J2 a vuoto deve dare 0V/5V comandando GPIO4; J3 deve chiudere il contatto con GPIO5.
