# Piano: il segnaposto delle immagini non si firma neanche dalla notturna (16/12)

## Obiettivo
l'utente 14/12 (a2c9bf2, PIANO-SEGNAPOSTO-IMMAGINI.md): il segnaposto di Hermes "[Image attached at: ...][screenshot]" non
si firma come messaggio dell'utente. Il riflesso lo salta, ma la notturna (firma_subito.recupera) rimette in coda i
messaggi dell'estratto della giornata che il riflesso non ha passato, segnaposto compreso: 10 segnaposto firmati dal
13/12, 2 ricordi nel Lux nati il 15/12 (1166 7pory8v0ymuke4ud, 1168 qhxmsi1pdted68vp, disgusto). Indagine:
indagine-firma-qwen4-1612/RISULTATI.md punto 7. 16/12: "procedi".

## Architettura
prepara_messaggi.pulisci (la usano elabora, _pronto di recupera, _legato, _immagine) toglie anche il segnaposto, con la
stessa regola di riflesso_immagini._ALLEGATO (copiata: prepara_messaggi non importa il riflesso, che porta PIL e
riflesso_comune). Un messaggio fatto solo di segnaposto diventa vuoto -> None -> recupera non lo accoda, elabora lo
segna "corto". Testo + segnaposto -> resta il testo, come nel riflesso.

## Dipendenze (schemi)
| codice | cosa | effetto |
|---|---|---|
| W5 (firma_subito.elabora, _legato, _immagine) | pulisci | segnaposto tolto prima della firma |
| W6 (firma_subito.recupera, _pronto) | pulisci | segnaposto non accodato |
| D25 coda-firma.jsonl | nessuna scrittura nuova | |
| prepara_messaggi.carica_messaggi, firme-occamy/ricalcola-firme-se.py, misura-rumore-firma | pulisci | strumenti di taratura: una ritaratura futura salta i segnaposto (voluto) |

## Task
- [x] T1 test (test_firma_subito.py punto 13 + assert su pulisci) che fallisce
- [x] T2 pulisci con il segnaposto, test verdi, uscite uguali a prima
- [x] T3 revisione del codice, schemi nel worktree
- [x] T4 produzione (col via dell'utente, 16/12 [...]): backup, merge in master; firma-subito riavviato (carica
  prepara_messaggi); recupera e' un processo nuovo a ogni notturna. Schemi su master (8.3b).
- [x] T5 togliere 1166 e 1168 con togli-ricordi (copia prima, come il 14/12)

## Rollback
git revert del merge su master e riavvio di firma-subito; i ricordi tolti tornano dalla copia *.pre-togli-*.

## Stato
16/12: IN PRODUZIONE (merge 5f9d350, schemi bdb3073, firma-subito riavviato). 1166 e 1168 tolti (copia lux-1.27.0/*.pre-togli-20261216). Revisione: residuo il tema 147 di temi-engrammi.npz (segnaposto), si spegne da solo in ~15 giorni.
