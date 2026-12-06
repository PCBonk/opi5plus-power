# HANDOFF — progetto opi5plus-power (per altre LLM / sessioni future)

Repo: `PCBonk/opi5plus-power` (locale: `/home/marco/opi5plus-power`). Ultimo commit: `aef413d`.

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
- Modulo power/reset remoto: **PCB all-in-one 60×40 mm** con ESP32-C3-MINI-1 (pad castellate, saldabile a mano), PC817 su pad tasto power OPi (unico reset disponibile: la 40 pin non ha pin RESET — vedi docs), P-MOS high-side su 5V (taglia solo la OPi), morsetti KF301. Case 3D (`enclosure.scad`). GPIO4=switch 5V, GPIO5=opto PWRKEY. Watchdog: ping → soft → hard power-cycle.
- JLCPCB solo PCB (no PCBA), qty 5 min. Componenti da LCSC (`BOM_LCSC.csv` con C-number e stock verificati in `STOCK_CHECK.md`).

## File chiave

- `README.md` — illustrato con render/schemi embedded
- `LISTA_SPESA.md` — 3 varianti di spesa; `BOM_LCSC.csv` — ordine LCSC; `STOCK_CHECK.md` — disponibilità
- `opi5plus-5v6a-fusibile/` — spec cavo (README EN, schema SVG, ordine_note.txt per LCSC Cables se qty≥10), render, docs manuale OPi5+
- `opi5plus-5v6a-fusibile/esp32c3-powerctl/` — `pcb/{schematic,layout}.svg`, `BOM_PCBA.csv`, `POS.csv`, `enclosure.scad`, README con firmware ESPHome

## Prossimi passi

1. Ordine LCSC componenti (BOM_LCSC.csv) + JLCPCB 5 PCB nudi; assemblare 2 cavi DIY; stampare case.
2. Test a banco modulo: J2 0/5V con GPIO4, J3 chiude con GPIO5.
3. Collegare PSU 5V → cavo → OPi; flash ESPHome; verificare boot stabile senza cadute (dmesg pulito, nessun `AHCI controller unavailable`).
4. Rimuovere tampone software sulla OPi (governor performance + docker senza sleep), fsck/smartctl.
