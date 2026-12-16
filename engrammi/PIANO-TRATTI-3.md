# Lux: al massimo 3 ricordi per turno (TRATTI_MAX 4 -> 3)

> Iter di upgrade. Ramo `tratti-3`, worktree `/data/wt-tratti-3`. Sempre in italiano.

**Origine (l'utente 16/12 notte):** [...].

## Decisioni

| | Decisione |
|---|---|
| D1 | (16/12) Ricordi massimi per consegna: da 4 a 3. E' `TRATTI_MAX` di lux_base.py (frasi della ricombinazione mnemonica, una per ricordo, lux_ricombina.py:174). Le righe delle foto legate restano fuori dal conto (1.27.0 D16). |
| D2 | (CC) Nessun cambio di VERSIONE del Lux: e' un parametro della consegna, i dati del Lux non cambiano (nessuna cartella nuova, notturna non toccata). |
| D3 | (CC, corretto dalla revisione) `"quanti": 4` del riflesso (riflesso_memoria.py:130) resta: il riflesso passa sempre "numero", quindi il Lux va nel ramo "tratti" (servizio_lux.py:188-191) e ricombina() non usa "quanti". CONSEGNA_MAX = 4 (lux_base.py:84) resta: e' la quota della coda e la consegna classica. La pagina di prova del 13/11 (prova-interfase-23-emozione/prova.py:43) ha un suo 4 e non si tocca. Nella storia dell'agente c'e' [...] (frase dell'utente del 14/11): dirglielo e' una frase da decidere a registro. |

## Dipendenze controllate

| Chi | Cosa cambia | Rischio |
|---|---|---|
| lux_ricombina.ricombina | al massimo 3 tratti | test_ricombina_122.py usa X.TRATTI_MAX: si adegua da solo |
| servizio_lux (lux-engrammi.service) | va riavviato per caricare il valore | riavvio all'agente ferma, poi /salute |
| commenti "fino a 4" (riflesso_memoria.py:27, 287; lux_base.py:67) | testo dei commenti | nessuno (l'agente non li vede) |

## Task

- [ ] T1 test: assert TRATTI_MAX == 3 in engrammi/test_ricombina_122.py (fallisce), poi il valore, poi i test del Lux e del
  riflesso uguali a prima.
- [ ] T2 revisione del codice (agente), schemi nel worktree + confronta.

## Produzione (solo col via dell'utente)

Backup, merge in master, schemi, riavvio di lux-engrammi.service all'agente ferma, /salute. Effetto alla consegna dopo.

## Rollback

`git revert` del merge e riavvio di lux-engrammi.

## Stato

16/12 notte: piano scritto; codice 15946dc, test uguali; revisione del codice: nessun bug, D3 corretta, commenti aggiornati.
16/12 notte: IN PRODUZIONE (merge, schemi 346bf82, backup nel posto 4); lux-engrammi riavviato all'agente ferma, /salute: 1006 ricordi, 26426 engrammi.
