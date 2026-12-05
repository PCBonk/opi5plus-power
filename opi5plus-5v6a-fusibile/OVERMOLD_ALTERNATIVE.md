# Overmold: cos'è e alternative per l'housing del PTC inline

## Cos'è un overmold

L'**overmold** è una sovrainiezione di plastica (PVC/TPU) fusa direttamente sopra il punto in cui il cavo entra nel connettore o sopra una giunzione intermedia: fa da strain relief (anti-trazione), isolamento, guarnizione e protezione meccanica in un pezzo unico. Nel nostro cavo l'overmold intermedio conterrebbe il PTC saldato in linea su VBUS.

## Alternative (confronto)

| # | Alternativa | Pro | Contro | Costo @ qty 10 |
|---|---|---|---|---|
| 1 | **Overmold iniettato** (spec attuale) | Massima robustezza, sigillato, professionale | Serve stampo (costo NRE), tempi; da confermare con LCSC su punto intermedio cavo | alto (stampo) |
| 2 | **Termorestringente dual-wall con colla** (adhesive-lined heat-shrink) | Baratta, sigilla, irrigidisce la giunzione; LCSC la sa fare (già usata per le giunzioni BC-250) | Estetica spartana, strain relief più debole | ~0,05 €/pz |
| 3 | **Scatola clamshell + pressacavi (gland PG7)** | Apribile/riparabile, robusto, sigillabile | Più ingombrante, assemblaggio manuale | ~0,50 €/pz |
| 4 | **Potting** (resina epossidica/PU in scatolina) | IP68, antivibrazione | Non riapribile, peso, tempi di cura | ~0,30 €/pz |
| 5 | **Mini-PCB** con PTC onboard dentro termorestringente/scatolina | Testabile, PTC sostituibile, si può aggiungere LED/K2 | Serve progettare il PCB | ~1–2 €/pz |
| 6 | **Porta-fusibile inline standard** (ATO/mini, 5x20) | Fusibile sostituibile, standard | Ingombrante, contatti a vista; NON è "non sostituibile" (requisito di progetto) | ~0,40 €/pz |
| 7 | **Guscio 3D-printed in 2 metà** | DIY, riapribile, personalizzabile | FDM non sigilla bene | ~0,20 €/pz |
| 8 | Nastro vulcanizzante + fascette | — | Non professionale | sconsigliato |

## Raccomandazione per qty 10

- **Default: opzione 2** (termorestringente dual-wall con colla sopra la giunzione PTC) — economica, sigillante, fattibile da qualsiasi assemblatore cavi.
- **Opzione 3 (clamshell + gland)** se serve riaprire/riparare il PTC.
- **Overmold vero (opzione 1)** solo se il progetto scala a centinaia di pezzi e vale lo stampo.
- **Opzione 5 (mini-PCB)** la più pulita se in futuro si integra anche il K2 o un LED di stato.

Da precisare in `ordine_note.txt` a LCSC quale opzione si sceglie (default: opzione 2).
