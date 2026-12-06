# Lista della spesa e ordini — progetto opi5plus-power

**Soluzione scelta (2026-12-06):** versione **ECONOMICA** in fondo a questo file: 2 cavi DIY + PCB powerctl **solo PCB da JLCPCB** (Gerber: `opi5plus-5v6a-fusibile/esp32c3-powerctl/kicad/output/powerctl-gerber-JLCPCB.zip`) con **assemblaggio a mano**; tutti i componenti da LCSC con `BOM_LCSC.csv`; case 3D-printato.

> Le sezioni "Ordine 1–3" qui sotto sono la variante originale (cavo da LCSC Cables + PCBA JLCPCB) e restano solo come riferimento: per la PCB vale `BOM_LCSC.csv` (modulo **ESP32-C3-WROOM-02**, non più MINI-1; niente POS/PCBA).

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

---

## Variante MINIMA (1–2 cavi, 1 modulo powerctl, spesa contenuta)

Perché costa poco a pezzo: LCSC Cable/JLCPCB sono produzione di massa senza brand — il costo è quasi solo materiale + setup ammortizzato. A qty 1–2 il setup pesa, ma il totale resta basso.

| Ordine | Pezzo | Qty | Prezzo realistico |
|---|---|---|---|
| LCSC Cables | cavo custom 5V/6A (come spec, housing heat-shrink) | **2** | ~15–25 €/pz (setup incluso) + spedizione → **~40–60 €** |
| LCSC | componenti per 1 PCB (BOM_PCBA.csv, senza scorta extra) | 1 set | ~5–10 € + spedizione (~10–15 €) |
| JLCPCB | **solo PCB** 60×40 mm, no assemblaggio (saldatura a mano tua: ESP32-C3 castellato + SMD semplici) | 5 (minimo d'ordine; 4 restano di scorta) | ~2–5 € + spedizione (~10–15 €) |
| Casa | case 3D (PETG) + 2× PG7 | 1 | ~1 € filamento + ~1 € ghiere |

**Totale minimo: ~60–90 €** per 2 cavi + 5 PCB (1 usato + 4 scorta) + componenti. Se fai anche PCBA a 1 pz il minimo JLCPCB non lo permette quasi mai: meglio PCB-only + saldatura a mano (ESP32-C3 con piedini sotto si salda bene a mano).

**Taglio estremo (~40–60 €):** 1 solo cavo (~20–25 € + sped), componenti minimi, 5 PCB. Il secondo cavo resta optional come ricambio.

---

## Versione ECONOMICA (DIY, spedizioni escluse) — totals ~15–25 €

Idea: niente ordine su lcsccable.com (a qty 2 il setup costa più del materiale). Il cavo lo assembli tu: stessi componenti, stessa spec elettrica, zero setup fee.

### BOM cavo DIY (per 1 cavo) — compro su LCSC/AliExpress

| Pezzo | Qty | Prezzo ~ |
|---|---|---|
| Connettore SATA power 15 pin MASCHIO (crimp o saldabile) | 1 | 0,30 € |
| Connettore USB-C maschio (plug con PCB breakout, o a saldare fili) | 1 | 0,40–0,80 € |
| Filo 20 AWG (rosso VBUS + nero GND) + 28 AWG (CC) | 0,5 m | 0,50 € |
| PTC 2920L600/16MR (6A hold) | 1 | 0,30 € |
| Resistenza 56k 0603 (una sola, VBUS→CC su A5) | 1 | 0,02 € |
| Guaina termorestringente dual-wall + stagno | 1 set | 0,30 € |
| **Totale per cavo** | | **~2–3 €** → **2 cavi ≈ 5–6 €** |

Assemblaggio: salda PTC in serie su VBUS a metà cavo, copri con termorestringente dual-wall; 5V su pin 7-8-9 SATA, GND su 4-5-6-10-12 (12V/3.3V **vuoti**); lato USB-C: VBUS A4/A9/B4/B9, GND A1/A12/B1/B12, CC (A5)→56k→VBUS, B5 scollegato. Test: continuità + no-contatto 12V + 5V/3A a carico fittizio.

### PCB + componenti (1 modulo powerctl)

| Pezzo | Qty | Prezzo ~ (no spedizione) |
|---|---|---|
| 5 PCB 60×40 mm da JLCPCB (solo PCB, no assembly — saldi tu) | 5 | ~2–5 € |
| Set componenti 1× da `BOM_LCSC.csv` (ESP32-C3-WROOM-02, AMS1117, AO4435, 2N7002, PC817, R, C, 3× KF301, header) | 1 | ~6–10 € |
| Case 3D + 2× PG7 | 1 | ~1–2 € |

### Totale economico (spedizioni a parte)

- 2 cavi DIY: **~5–6 €**
- 5 PCB: **~2–5 €**
- componenti: **~5–10 €**
- case + ghiere: **~1–2 €**
- **TOTALE: ~13–23 €** (spedizioni LCSC/JLCPCB a parte, unico ordine componenti su LCSC donde possibile)

Se un giorno passi a qty 10+, allora conviene l'ordine factory su LCSC Cables (~8–15 €/pz).
