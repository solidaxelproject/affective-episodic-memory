# La gestione della cache KV

*[English](KV-CACHE.md)*

Il modello gira su una GPU consumer sola, con un server llama.cpp e due slot: lo slot 0 per le conversazioni
dell'agente, lo slot 1 di servizio. Rifare il prefill di una finestra di contesto da 100.000 token costa minuti. Per
questo nessuna cache KV si butta: ogni finestra di contesto ha il suo file, e il riflesso la rimette nello slot quando
serve, con il save/restore di llama-server (`--slot-save-path` in `/dev/shm`, quindi in RAM). A luglio, su una cache da
797 MB (35.000 token), il save ha impiegato 185 ms e il restore 122 ms.

## Le cache

| File | Slot | Cosa contiene | Quando entra nello slot |
|---|---|---|---|
| `chat.kv` | 0 | la conversazione con l'utente | a ogni richiesta della chat, se nello slot c'è altro |
| `pensatoio.kv` | 0 | il pensatoio, il flusso autonomo dell'agente | quando la chat è ferma da un minuto |
| `riepilogo.kv` | 0 | le righe di sintesi di ogni scambio, in fila | al cambio di finestra: diventa la chat nuova |
| `riepilogo-base.kv` | 0 | la parte fissa del riepilogo, senza righe | punto di partenza di un riepilogo nuovo |
| `sintesi-q273.kv`, `sintesi-q272.kv` | 1 | il prefisso con la skill di sintesi | prima della sintesi di ogni scambio |

Dimensioni vere con Qwen4-35B-A3B (cache f16): `chat.kv` 1,25 GB, `pensatoio.kv` 1,39 GB, `riepilogo.kv` 1,15 GB,
`riepilogo-base.kv` 0,7 GB, `sintesi-q272.kv` 0,4 GB.

## Lo slot 0: chat e pensatoio

La chat e il pensatoio hanno due finestre di contesto separate, che si danno il cambio nello stesso slot. Il riflesso,
il proxy fra Hermes e il server, riconosce il flusso dal primo messaggio della richiesta (`_flusso`): un messaggio della
stanza Matrix è chat, un blocco degli appunti è pensatoio, il resto (cron, richieste estranee) passa senza toccare le
cache. Se nello slot c'è un altro flusso, salva la cache di chi esce e carica quella di chi entra (`_scambia`,
`_cambia_cw`). La chat ha la precedenza: interrompe il pensatoio a metà generazione, e il pensatoio riprende lo slot
solo quando l'utente non scrive da un minuto (`_chat_ferma`, `AFK_S`).

Le cache crescono solo in coda: Hermes rimanda ogni volta tutta la conversazione, e il server ricalcola solo la parte
nuova. Tutto quello che il riflesso aggiunge al prompt (metadati, ricordi) sta in fondo, mai in mezzo, altrimenti la
cache si rompe da quel punto in poi.

## La copia in RAM a fine risposta

A fine di ogni risposta lo slot si salva sul suo file in RAM (`_salva_kv`): un crash del server costa al massimo
l'ultima risposta. Se il server riparte (crash o riavvio), lo slot è vuoto ma il riflesso crederebbe di avere ancora
la cache di prima: per questo guarda il PID di chi ascolta sulla porta del server, e se è cambiato ricarica la cache
dal file invece di rifare il prefill (`_controlla_server`).

La copia automatica su SSD ogni cinque risposte c'è nel codice ma è spenta (`KV_SSD_ATTIVO`): scrivere 1 GB cosi'
spesso consuma l'NVMe, e l'ho spenta il giorno di un errore di bit-rot sul disco del modello. Su SSD si copia nei
momenti descritti sotto.

## Su disco: spegnimento, accensione, quiete

- **Allo spegnimento** `agente-kv salva` copia `chat.kv` e `riepilogo.kv` su SSD, con l'impronta della sessione: l'id
  della sessione e lo SHA-256 del prompt di sistema, letti dal database di Hermes.
- **All'accensione** `agente-kv ripristina` rimette `chat.kv` nello slot SOLO se l'impronta è la stessa: stessa
  sessione e stesso prompt di sistema. Se è cambiato qualcosa la cache non vale più, e il prefill si rifà.
- **Nella quiete** quando il pensatoio entra nello slot e per 60 secondi non arriva nessuna richiesta, le cache della
  chat e del riepilogo si copiano su disco una volta (`_copia_dopo_quiete`, `QUIETE_S`): un blackout non costa la chat.

Ogni copia è atomica (file temporaneo e poi `mv`) e conserva la data del file: altri processi usano la data di
`pensatoio.kv` come segnale.

## Il riepilogo e il cambio di finestra

Dopo ogni scambio una riga ne riassume il succo, e le righe si accodano in una finestra di contesto a parte,
`riepilogo.kv`, che parte da `riepilogo-base.kv` (la parte fissa: prompt di sistema e istruzioni). Quando la chat
arriva a 100.000 token avviene il cambio di finestra: `riepilogo.kv`, già in cache, diventa la chat nuova, e l'agente
riparte dal succo della conversazione invece che dal vuoto. Se la parte fissa cambia (un prompt di sistema nuovo),
il riepilogo riparte dalla base, perché una cache che diverge a metà non vale.

## Lo slot 1: la sintesi di servizio

La riga di ogni scambio la scrive il modello nello slot 1, che vede solo lo scambio e non la conversazione intera.
Lo slot tiene in cache il prefisso con la skill di sintesi (`sintesi-<versione>.kv`): per ogni scambio si calcola solo
lo scambio. Accanto al file c'è un'impronta del prefisso: se la skill cambia, la cache si rifà da sola
(`_prefisso_sintesi`). Le skill stanno in [`sintesi/`](sintesi/): `q273` finché la chat resta entro 50.000 token dalla
fine dell'ultimo riepilogo, `q272` oltre.

## I checkpoint dei modelli ibridi

Qwen4-35B-A3B e Occamy-1.0 hanno, oltre all'attenzione, strati il cui stato non si ricostruisce da una cache troncata.
llama-server tiene per questi strati dei checkpoint a certe posizioni. Due cose ne seguono:

- ogni `.kv` viaggia con il suo `.ckpt`, quando il server ne ha scritto uno; un `.ckpt` più vecchio della sua `.kv`
  appartiene a un'altra cache e si toglie;
- per riusare un prefisso fisso (la skill dello slot 1) serve un checkpoint esattamente alla fine del prefisso:
  la richiesta lo chiede con `checkpoint_at`, un parametro aggiunto in [luxifer](luxifer/), le patch di llama.cpp su
  cui gira l'agente.

## Componenti

- [`riflesso_cache.py`](riflesso_cache.py): scambio dei flussi nello slot 0, copia in RAM a fine risposta, ripartenza del
  server, copia nella quiete.
- [`riflesso_stato.py`](riflesso_stato.py): quale flusso occupa lo slot, nomi dei file (`KV_FLUSSO`), token per flusso.
- [`riflesso_riepilogo.py`](riflesso_riepilogo.py): `riepilogo.kv`, `riepilogo-base.kv`, sintesi nello slot 1.
- [`riflesso_metadati.py`](riflesso_metadati.py): avviso e cambio di finestra.
- [`bin/agente-kv`](bin/agente-kv): salva e ripristina con l'impronta della sessione.
- [`sintesi/`](sintesi/): le skill della sintesi di servizio.
- [`luxifer/`](luxifer/): le patch di llama.cpp (`checkpoint_at`, `checkpoint_tag`, salvataggio dei checkpoint con lo slot).
- [`test_kv_disco.py`](test_kv_disco.py), [`test_riflesso.py`](test_riflesso.py): prove senza GPU e senza server.

## Adattarla al proprio ambiente

- Il server: due slot (`-np 2`), `--slot-save-path` su una cartella in RAM (`/dev/shm/...`), cache f16. La
  quantizzazione della cache è stata provata e scartata: rumore sulle generazioni lunghe.
- I percorsi: `KV_RAM` e `KV_SSD` in `riflesso_cache.py`, `RAM` e `SSD` in `bin/agente-kv`.
- Il riconoscimento dei flussi (`_flusso`) dipende da come il proprio agente marca i messaggi: va riscritto.
- L'impronta della sessione in `agente-kv` legge il database di Hermes: con un altro agente serve un altro modo di
  dire "stessa sessione, stesso prompt di sistema".
- Con un modello senza strati ricorrenti i `.ckpt` non servono e `checkpoint_at` si può togliere.
