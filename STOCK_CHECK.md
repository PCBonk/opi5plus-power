# Stock check componenti su LCSC (2026-12-06)

Verificato via ricerca web (l'API pubblica lcsc.com/api/* richiede sessione/CSRF ed è bloccata da Akamai; i dati sotto vengono dalle pagine prodotto LCSC indicizzate).

| Componente | LCSC Part # | Stock | Prezzo ~ | Note |
|---|---|---|---|---|
| ESP32-C3-MINI-1-N4 | C2838502 (verificare) / datasheet C5224444 | ~350 | $1.60–2.28 | disponibile |
| AO4435-HXY (P-MOS) | C4748736 | 1.835 | $0.053 | min 5 pz |
| 2N7002 (UMW) | C3008370 | 14.650 | $0.009 | ok |
| PC817A (GOODWORK) | C22466619 | 4.060 | $0.021 | ok |
| USB-C maschio 24p (XUNPU TYPEC-952-ACP24) | C2840398 | 4.573 | $0.41 | ok |
| 56k 0603 (UNI-ROYAL 0603WAF5602T5E) | C23206 | disp. | ~$0.003 | ok |
| KF301 morsetto vite 5.08 (Kefa) | C474882 (3P; prendere 2P) | 21.720 | $0.071 | ok |
| SATA power 15p maschio | candidato C19188863 — **verificare** che sia SATA e non PCIe | disp. | ~$0.31 | caut verify |
| PTC 2920L600/16MR | ricerca "2920L600 16V PTC" su LCSC | disp. | ~$0.10–0.30 | ok |

Conclusione: tutti i componenti sono disponibili su LCSC, nessuno in shortage critica. Da verificare a ordine: il connettore SATA 15 pin (scegliere il C-number giusto) e il C-number esatto del PTC 2920.
