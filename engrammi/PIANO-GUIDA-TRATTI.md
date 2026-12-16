# PIANO: la guida della ricombinazione fra i ricordi consegnati (16/12/2026)

16/12: "Bisogna sistemare il problema ... trova la fottuta dannata causa e applica la soluzione senza fare
disastri". Iter di upgrade (analisi prima). Produzione col suo via ("applica la soluzione").

## Problema (riprodotto in sola lettura)

Consegna del 16/12, un messaggio dell'utente: tratti di tre ricordi
(disapprovazione [codice], estasi [codice], gioia [codice]), vettore ORGOGLIO, impronta
sull'umore orgoglio 2,68, vergogna 2,46, disperazione 2,45 (avatar: disperazione). Nessuno dei tre ricordi ha quei valori
(disperazione 0,84 / 0,23 / 0,18; vergogna 1,01 / 0,27 / -0,41).

Causa (lux_ricombina.py, ricombina -> _guida(att, Fa, col)): l'engramma guida (vettore + impronta) si sceglie fra TUTTI
gli engrammi accesi dall'indizio (att), non fra quelli dei ricordi consegnati, e la sua firma e' la media di TUTTI i suoi
archi. Rifatto oggi: guida = "se ti va" (acceso 0,373 da "ti va"), che sta solo nel ricordo 1087 (orgoglio), mai
consegnato; impronta rifatta identica (2,68 / 2,46 / 2,45). Il servizio mette la
dominante della guida sulla prima voce dei ricordi (servizio_lux.py, "tratti") e il riflesso ne fa il vettore.
Frequenza: dall'11/12 26 consegne a tratti su 67 col vettore di un'emozione che nessun ricordo consegnato ha come
dominante (stima: la migrazione delle dominanti del 16/12 ne cambia qualcuna).

## Scienza

Al richiamo si riattiva lo stato dell'episodio richiamato (recapitulation / reinstatement: Danker e Anderson 2010;
rassegna in PMC5433925); un indizio parziale riattiva un ricordo in modo graduato, debole se l'indizio e' debole
(pattern completion, PMC8754331). Un ricordo non richiamato non riporta la sua emozione intera.

## Correzione (minima)

Anche la dominante della guida (il vettore) va sul ricordo che contiene l'engramma guida (servizio_lux, "tratti"):
prima andava sempre sulla prima voce e il riflesso calcolava la dose (/forza) su un ricordo che quell'emozione poteva non
averla.


In ricombina la guida si cerca solo fra gli engrammi degli archi dei ricordi mostrati (tratti e immagini, `archi`), con
la loro accensione (acc, come i tratti), e la sua firma usa solo quegli archi (`_guida(..., solo=archi)`). Nessun
dato cambia, nessuna costante nuova. Se nessun engramma dei mostrati e' acceso (solo ricordi dalla coda): niente guida,
quindi niente vettore e niente impronta in quel turno (oggi verrebbero da un ricordo non mostrato).

Dipendenze (schemi): W4.03 lux_ricombina (ricombina, _guida), W4 servizio_lux /consegna "tratti" (legge impronta e
dominante, invariato), W1 riflesso (vettore da "dominante", invariato), barra-prefill (impronta, invariato).

## Task
- [x] G1 test_guida_tratti.py (copia del Lux, LUX_DIR): col messaggio vero di quel turno la guida sta negli
  archi dei ricordi mostrati e l'impronta non e' quella del ricordo 1087; rosso su master.
- [x] G2 codice in lux_ricombina.py (poche righe).
- [x] G3 test esistenti uguali (test_lux_minuscolo, test_riconsolida, test_riconsolida_128, test_contatori_117,
  test_carica_116, test_divisione_lux); revisione del codice (agente); schemi.
- [x] G4 produzione: backup, merge, riavvio di lux-engrammi (il servizio carica il codice all'avvio), /salute,
  sentinella, schemi su master.
Rollback: git revert del commit, riavvio di lux-engrammi.

## Stato
16/12 sera: analisi fatta, piano scritto.
16/12 sera: G1-G4 fatti. Test rosso su master (guida "se ti va" dal ricordo 1087), verde dopo. Test esistenti uguali
(test_lux_minuscolo 20 voci identiche, togliendo la chiave nuova "guida"; test_lux_immagini identico; test_ricombina_122
fallisce uguale anche su master). Revisione del codice (agente): niente bug. Produzione: backup posto 2, merge
43e119d + 6af5153, lux-engrammi riavviato (/salute 1.28.0, 1061 ricordi, sentinella ok), schemi 0 avvisi gravi.
Si vede dal prossimo messaggio dell'utente: vettore e impronta vengono solo dai ricordi consegnati.
