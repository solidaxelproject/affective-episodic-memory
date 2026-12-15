# Piano: la foto si colora con la firma del ragionamento (l'utente 13/12/2026 notte)

## Obiettivo

Decisioni dell'utente (13/12 notte, dopo indagine-foto-1312): [...].
Oggi (1.27.0, D2) la firma di un'immagine e' lo stato dell'agente mentre legge l'immagine (firma(contesto, None, png)).
Dopo: firma(contesto, ragionamento del turno) e, senza ragionamento, firma(contesto, risposta). Stessa soglia, stesso
resto (archivio, legati, scarto). Misura del 13/12 (indagine-foto-1312/risultati.json): foto 1,57, ragionamento vero
2,36 (serenita'), risposta 3,17 (dominanza); su 5 rigenerazioni il ragionamento c'era 1 volta.

## Architettura

- riflesso_firma._accoda_firma: sulla riga dell'agente con immagini anche [...] (esito["ragionamento"], strip),
  solo se non vuoto. Righe senza immagini invariate.
- engrammi/firma_subito._immagine: f, sal, dom = firma(contesto, m["ragionamento"] se c'e', se no la risposta pulita
  (T.pulisci, come elabora)). I vettori .emb li scrive luxifer gia' con la richiesta della chat (FASE-1.27-1, riga 17):
  l'archivio non dipende dalla lettura dell'immagine in firma.
- Nessun testo che il modello vede cambia. VERSIONE del Lux invariata (nessun dato nuovo nel Lux).

## Dipendenze controllate

| chi | dove | effetto |
|---|---|---|
| _accoda_firma | riflesso_firma.py | campo nuovo sulla riga con immagini |
| giro/immagini/_immagine | engrammi/firma_subito.py | firma del testo al posto della png |
| test_firma_immagini.py | engrammi | firma finta: z["img"] sul ragionamento "RAG" |
| firma(png=...) | firma_subito.firma | resta (nessun chiamante in produzione dopo questo) |

## Task

- [x] T1 Test che falliscono: (a) col ragionamento la firma si fa sul ragionamento, mai sulla png; (b) senza, sulla
  risposta; (c) _accoda_firma mette "ragionamento" solo con immagini e solo non vuoto.
- [x] T2 Codice minimo.
- [x] T3 test_firma_immagini, test_firma_subito, test_riflesso verdi; py_compile.
- [x] T4 Revisione del codice (agente), deslop, ponytail.
- [x] T5 Produzione (solo col via dell'utente): backup-ruota.sh; merge; restart firma-subito e riflesso (slot: memoria
  riavvio-riflesso-slot; 35B spento = niente da sistemare).

## Rollback

git revert in master, restart di firma-subito e riflesso.

## Stato

13/12: piano scritto, worktree /data/wt-foto-ragionamento (ramo foto-ragionamento da master). Test prima: verdi.
T1-T4 fatti (8879f1f + test): revisione del piano applicata (risposta che pulisci scarta = immagine scartata "nessun
testo da firmare", ragionamento rifiutato = ripiego sulla risposta); revisione del codice senza bug, test rinforzati;
test_firma_immagini verde, test_firma_subito e test_riflesso con la stessa uscita. Manca T5: via dell'utente.
APERTO (decisione dell'utente, revisione del piano punto 2): nei turni con strumenti esito tiene solo il ragionamento
dell'ultima richiesta (quella finale, dopo il risultato dello strumento), non quello fatto davanti alla foto.
Gia' su master (non toccato): nel ramo "errore" di immagini() png ed emb restano in /dev/shm/agente-img.
14/12 IN PRODUZIONE (via dell'utente): backup engrammi/backup/2, master 8fdeb61 (riallineato su ea518dd, test tutti
verdi), firma-subito e riflesso riavviati.
