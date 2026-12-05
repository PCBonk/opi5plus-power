# Lista della spesa — progetto opi5plus-power

Quantità per 1 sistema (cavo in qty 10 per ordine LCSC). Prezzi indicativi, da verificare.

## A. Cavo custom 5V/6A (ordine su https://lcsccable.com/customize, qty 10)

| # | Pezzo | Qty | Note | Prezzo indic. |
|---|---|---|---|---|
| A1 | Assemblaggio cavo custom (SATA power M → USB-C M, 40 cm, 2x20AWG, PTC inline, etichetta) | 10 | drawing `schema-cablaggio.svg` + `BOM.csv` + note `ordine_note.txt` | ~8–15 €/pz |
| A2 | (in BOM del cavo) PTC 2920 Ihold 6A Vmax 16V, es. Littelfuse 2920L600/16MR | 10 | vedi nota problemi: valutare 8A (2920L800/16MR) contro scatti spuri | ~0,30 €/pz |
| A3 | (in BOM) USB-C maschio 24 pin | 10 | | ~0,40 €/pz |
| A4 | (in BOM) SATA power 15 pin maschio | 10 | | ~0,30 €/pz |
| A5 | (in BOM) filo UL2464 20AWG | 10×0,5 m | | ~0,10 €/pz |
| A6 | (in BOM) Rp 56 kΩ 0402 | 20 | 2 per cavo | ~0,01 €/pz |

## B. Modulo ESP32-C3 power/reset (da saldare in proprio, qty 2–3 per scorta)

| # | Pezzo | Qty | MPN / spec | Dove | Prezzo indic. |
|---|---|---|---|---|---|
| B1 | ESP32-C3 SuperMini | 2 | VIN tollerante 5V (LDO onboard), WiFi | AliExpress/LCSC | ~3–5 €/pz |
| B2 | P-MOSFET Q1 | 3 | AO4435 / AOD4184 / IRLML6401, Vds ≤ -30V, Rds ≤ 15 mΩ, ≥ 10A | LCSC | ~0,20 €/pz |
| B3 | N-MOSFET Q2 | 3 | 2N7002 SOT-23 | LCSC | ~0,03 €/pz |
| B4 | Optocoupler U2 | 3 | PC817 / EL817, isolamento ≥ 2500V | LCSC | ~0,15 €/pz |
| B5 | Resistenze | 10 | 100k + 1k (0603/0805) | LCSC | ~0,01 €/pz |
| B6 | Condensatori | 6 | 10 µF ≥ 10V + 100 nF | LCSC | ~0,05 €/pz |
| B7 | Pin header 2.54 mm + cavetti Dupont | 1 set | connessioni PSU/OPi/PWRKEY | LCSC | ~1 € |
| B8 | Mini PCB prototipo 50x70 mm + stagnatura | 3 | per il modulo powerctl | LCSC | ~0,50 €/pz |

## C. Già in possesso / opzionali

| # | Pezzo | Note |
|---|---|---|
| C1 | PSU Thermaltake TR-TGFX850 550W | già in uso; rail +5V ~20A (verifica etichetta) |
| C2 | WITRN K2 | misura V/A in linea; opzionale, escludibile dal power path |
| C3 | Cavi SATA power PSU → dischi | già presenti, mai interrotti dal modulo powerctl |

## Totale stimato

- Ordine cavo (10 pz): ~80–150 €
- Modulo powerctl (2–3 pz, componenti sciolti): ~15–30 €
- **Totale: ~100–180 €** per 10 cavi + 2–3 moduli powerctl.
