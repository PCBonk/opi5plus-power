# HANDOFF — progetto opi5plus-power (per altre LLM / sessioni future)

Repo: `PCBonk/opi5plus-power` (locale: `/home/marco/opi5plus-power`). Ultimo commit: `aef413d`.

## STATO: IN PAUSA (2026-12-06)

- Decisione: si tiene la **versione PCB** del modulo powerctl, **PCB nudo da JLCPCB + assemblaggio a mano** (no PCBA, per risparmiare). Variante millefori valutata e scartata per ora.
- Il PCB va ordinato al **prossimo ordine JLCPCB** dell'utente: **pronto**, caricare `opi5plus-5v6a-fusibile/esp32c3-powerctl/kicad/output/powerctl-gerber-JLCPCB.zip` (2 layer, 1.6 mm, 1 oz, qty 5, no assembly).
- Progetto KiCad 10 in `esp32c3-powerctl/kicad/` (schema + PCB sbrogliato, ERC/DRC 0 errori, parità schema-PCB ok). Generato da `kicad/tools/` (`design.py` = unica fonte; `build.sh` rigenera tutto con freerouting e **sovrascrive** schema/PCB).
- BOM componenti pronto: `BOM_LCSC.csv` (rev. 3, C-number verificati, vedi `STOCK_CHECK.md`).
- I vecchi `pcb/{schematic,layout}.svg`, `POS.csv`, `BOM_PCBA.csv` e `esp32c3-powerctl/BOM.csv` sono stati rimossi (superati dal progetto KiCad).

## Contesto e diagnosi (Orange Pi 5 Plus @ 192.168.88.11, user `marco`, ssh key `~/.ssh/id_ed25519`)

- Problema: dischi SATA (su ASM1166 PCIe nello slot M.2) e NVMe cadevano ~2,5 min dopo il boot sotto carico, a volte reboot completo della board.
- Causa confermata: **alimentazione insufficiente**. Nexode 65W via USB-A dà max 5V/3A=15W; OPi5+ richiede 5V/4A (manuale) e **non negozia PD** (resta a 5V). A 20W (5V/4A) lo storage cadeva comunque a load ~20.
- Fix: PSU ATX (Thermaltake TR-TGFX850 550W) rail 5V (~20A) → cavo custom 5V/6A → USB-C OPi. I dischi (2×12TB NAS + 1TB SSD) restano sui SATA power diretti del PSU.
- Tampone temporaneo attivo sulla board: governor `schedutil` + docker ritardato (systemd drop-in), che ha fatto sopravvivere il boot a 20W.
- Da fare quando arriva l'hardware: `sudo fsck -y /dev/sdb1` (journal abortito), smartctl sui dischi, rimuovere il tampone (`sudo systemctl disable governor.service; sudo systemctl revert docker`).

## Decisioni prese

- Cavo custom 5V/6A: SATA power M (solo pin 5V 7-8-9, GND 4-5-6-10-12; **12V/3.3V vuoti**) → 40 cm 2×20AWG (o 18AWG singolo) → **PTC 2920L600/16MR inline** (autoreset) → USB-C M (Rp 56k su CC, no PD). ΔV ≤ 0,15V a 6A.
- Housing PTC: heat-shrink dual-wall (default), alternative in `OVERMOLD_ALTERNATIVE.md`.
- Versione economica scelta: **cavo DIY** (~2–3 €/pz) invece di ordine LCSC Cables (conviene solo da 10 pz). Totale ~13–23 € senza spedizioni (`LISTA_SPESA.md`).
- Modulo power/reset remoto: **PCB all-in-one 60×40 mm** con ESP32-C3-WROOM-02-N4 (pad castellati, saldabile a mano), PC817 su pad tasto power OPi (unico reset disponibile: la 40 pin non ha pin RESET — vedi docs), P-MOS high-side su 5V (taglia solo la OPi), morsetti KF301. Case 3D (`enclosure.scad`). GPIO4=switch 5V, GPIO5=opto PWRKEY. Watchdog: ping → soft → hard power-cycle.
- JLCPCB solo PCB (no PCBA), qty 5 min. Componenti da LCSC (`BOM_LCSC.csv` con C-number e stock verificati in `STOCK_CHECK.md`).

## Correzioni al progetto (rev. BOM 2026-12-06)

- **Il modulo ESP32 non ha LDO a bordo** (VDD 3.0–3.6 V): il vecchio schema lo alimentava a 5 V. Aggiunto U3 AMS1117-3.3 + C3/C4 10uF + C7 10uF bulk vicino al modulo.
- **ESP32-C3-MINI-1 → ESP32-C3-WROOM-02-N4** (C2934560): il MINI-1 ha i pad sotto il corpo (non saldabile a mano), il WROOM-02 ha pad castellati. Pad GND centrale saldato dal retro tramite foro da 1 mm.
- Aggiunti R4 10k + C5 1uF su EN, pull-up 10k su GPIO9/GPIO8/GPIO2 (strapping), R6 100k pull-down gate Q2, J4 header 1x6 per il flash via UART.
- Q1 AO4435 è **SOP-8** (non SOT-223/DPAK).
- Cavo: **una sola** 56k da VBUS a CC (A5) per cavo; B5 (VCONN) non collegato (prima erano indicate 2).
- Attenzione: le spec SATA danno 1,5 A per pin → 3 pin da 5V = 4,5 A, sotto i 6 A di progetto. Con i ~4 A reali della OPi va bene; per avere margine usare il 5V di un connettore Molex 4 pin (periferica) del PSU.

## File chiave

- `README.md` — illustrato con render/schemi embedded
- `LISTA_SPESA.md` — 3 varianti di spesa; `BOM_LCSC.csv` — ordine LCSC; `STOCK_CHECK.md` — disponibilità
- `opi5plus-5v6a-fusibile/` — spec cavo (README EN, schema SVG, ordine_note.txt per LCSC Cables se qty≥10), render, docs manuale OPi5+
- `opi5plus-5v6a-fusibile/esp32c3-powerctl/` — `kicad/` (progetto + `output/` Gerber/schema/montaggio/BOM + `README.md` montaggio e flash), `enclosure.scad` (case aggiornato 60x40), README con firmware ESPHome

## Prossimi passi

1. Ordine LCSC componenti (BOM_LCSC.csv) + JLCPCB 5 PCB nudi; assemblare 2 cavi DIY; stampare case.
2. Test a banco modulo: J2 0/5V con GPIO4, J3 chiude con GPIO5.
3. Collegare PSU 5V → cavo → OPi; flash ESPHome; verificare boot stabile senza cadute (dmesg pulito, nessun `AHCI controller unavailable`).
4. Rimuovere tampone software sulla OPi (governor performance + docker senza sleep), fsck/smartctl.
