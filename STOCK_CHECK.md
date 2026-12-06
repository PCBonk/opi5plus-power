# Verifica codici LCSC (2026-12-06, rev. 2)

Ogni C-number in `BOM_LCSC.csv` è stato verificato su lcsc.com / jlcpcb.com (pagina prodotto indicizzata, MPN coincidente).
Stock e prezzi cambiano: ricontrollare nel carrello. LCSC arrotonda da solo al minimo d'ordine (es. KF301 a multipli di 5, 2N7002 min 50, 1uF min 50).

| LCSC | MPN | Esito |
|---|---|---|
| C2840398 | XUNPU TYPEC-952-ACP24 | ok: USB-C maschio 24P, 5A, SMD verticale |
| C3762635 | Littelfuse 2920L600/16MR | ok: stock basso (~280), ~1,18 $ |
| C23206 | UNI-ROYAL 0603WAF5602T5E (56k) | ok |
| C2934560 | ESP32-C3-WROOM-02-N4 | ok: pad castellati, saldabile a mano (sostituisce il MINI-1) |
| C6186 | AMS1117-3.3 SOT-223 | ok, ~1,9M pz |
| C3025164 | GOODWORK PC817C SMD-4 | ok |
| C5122006 | TECH PUBLIC AO4435 SOP-8 | ok, 9,5 mΩ @10V |
| C8545 | JSCJ 2N7002 SOT-23 | ok |
| C25803 / C21190 / C25804 | UNI-ROYAL 100k / 1k / 10k 0603 | ok |
| C1591 | Samsung CL10B104KB8NNNC 100nF | ok |
| C15850 | Samsung CL21A106KAYNNNE 10uF 25V 0805 | ok |
| C15849 | Samsung CL10A105KB8NNNC 1uF 50V | ok |
| C474881 | Kefa KF301-5.0-2P | ok, 17A |
| C2337 | BOOMELE strip 1x40 2.54 | ok |

## Codici rimossi dal BOM precedente

- C2838502 (ESP32-C3-MINI-1-N4): pad sotto il modulo (tipo LGA), non saldabile a saldatore; inoltre NRND.

- C19188863 (SOFNG PCIE-67C32H): connettore PCIe, non SATA.
- C474882: è il KF301 **3P**; serve il 2P = C474881.
- C4748736 (HXY AO4435): non verificato; inoltre il BOM lo indicava SOT-223, l'AO4435 è SOP-8.
- C22466619 (GOODWORK PC817A): non verificato → sostituito con C3025164.
- C3008370 (2N7002 UMW): non verificato → C8545.

## Da comprare fuori LCSC (non disponibili o non sensati su LCSC)

| Articolo | Qty | Dove / come |
|---|---|---|
| Connettore SATA power 15p **maschio** lato cavo | 2 | LCSC non ha un plug volante adatto. Comprare 2 prolunghe SATA power M→F (Amazon/negozio) e usare il lato maschio |
| Filo 18AWG silicone rosso+nero | 1 m | Amazon/negozio |
| Termorestringente dual-wall (adesivo) | kit | Amazon/negozio |
| Pressacavo PG7 | 2 | Amazon/negozio (case) |
| PCB powerctl | 5 | JLCPCB (solo PCB): `opi5plus-5v6a-fusibile/esp32c3-powerctl/kicad/output/powerctl-gerber-JLCPCB.zip` |
