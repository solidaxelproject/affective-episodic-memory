# PIANO Lux 1.28.0: riconsolidamento acceso con la regola di Rescorla-Wagner

Scritto il 13/12/2026 sera (CC Opus 5.5), dall'handoff 4c.6 (l'utente: [...]). Iter: skill di upgrade. Produzione SOLO col via dell'utente.

## Obiettivo

Accendere il riconsolidamento della 1.14.0 (PIANO-1.14-RICONSOLIDAMENTO.md), fermo a effetto zero dall'11/11: quando un
ricordo torna e la reazione dell'agente (il momento) e' diversa dalla sua carica oltre il rumore delle parole, la carica degli
archi del ricordo si sposta verso la reazione, di un passo proporzionale all'errore (Rescorla e Wagner 1972:
dV = alfa x (lambda - V)), sempre piu' piccolo quanto piu' il ricordo e' stabile (Nader 2000: il richiamo rende il
ricordo modificabile; i ricordi consolidati si modificano meno).

## Fatti dal codice (13/12, CC)

- La regola c'e' gia' ed e' Rescorla-Wagner: lux_notte.riconsolida, per ogni arco j del ricordo
  passo = rodaggio x ALFA / (1 + log(S/S0)) x (momento x fattore x W - C), con ALFA = 0,2, somma della notte frenata da
  PASSO_MAX = 0,5 sulla firma grezza (_applica_passi), F ricalcolata, S e S0 scalate insieme. C0 (nascita) non cambia.
- Si accende con DUE condizioni (lux_notte.py:58): rodaggio_da finito in lux.npz (oggi NaN) e
  lux_base.SOGLIA_SORPRESA non None (oggi None). Sorpresa = RMS di (momento x fattore - C/W) sul primo arco del ricordo.
- Rodaggio (lux_base.RODAGGIO): dal giorno vissuto di accensione 0,1 fino a 10 giorni, 0,3 fino a 20, 0,7 fino a 30, poi 1.
- Esclusi oggi (D4 del 1.14, default di CC): errati, correzioni (nid >= PRIMO_CORREZIONE), ricordi senza C0.
- M (momenti registrati): 231 righe, tutte dal 10 al 13/11 (FN, firma vecchia; mediana sorpresa 0,81). Nessuna riga dopo.
- NOTTURNA FERMA PRIMA DEL LUX DAL 14/11: notte-memoria.sh esce prima della sezione del Lux (riga ~97: copia,
  riaccendi, sbiadisci, riconsolida, avvicina, ponti) ogni notte: l'agente spenta = [...]; 12/12 server appena
  caduto = "recupero FALLITO". Il segnalibro .ultimo-consolidamento e' fermo al 14/11 00:01 (avanza solo a lavoro riuscito,
  regola dell'utente 19/07): la prima notte con l'agente accesa e il 35B sano rifa' tutto dal 14/11. Non e' un errore del codice.

## Misura del rumore della firma (13/12, engrammi/misura-rumore-firma/RISULTATI.md)

Qwen4, contesto vero del 13/12, scala della sorpresa: stesso testo 5 volte 0,000 (deterministica); stessa
risposta con parole diverse (38) mediana 0,129, p90 0,257; risposte diverse allo stesso messaggio (40) mediana 0,306,
p90 0,561.

## Decisioni

- D1 SUPERATA (l'utente 13/12 notte, dopo misura-sorpresa-dicembre): ACCENSIONE RIMANDATA, effetto zero
  (SOGLIA_SORPRESA resta None, M continua a riempirsi). Si riparla della soglia quando c'e' una misura della sorpresa
  che distingue il proprio ricordo da uno a caso. Prima: SOGLIA_SORPRESA = 0,26 (= p90 del rumore delle parole: sotto, la differenza e' modo di dire, non
  reazione). Sopra la soglia la regola piena, senza sottrarre la soglia.
- D2 (l'utente 11/11, invariata): niente tetto sulla carica, freno PASSO_MAX = 0,5 per arco e per notte.
- D3 (11/11): rodaggio_da = giorno vissuto dell'accensione, rodaggio graduale gia' scritto.
- D4 (13/12): correzioni ESCLUSE come oggi (nel Lux al 13/12 ce ne sono 0). Se ne nascono e si vogliono includere:
  serve codice (riconsolida salta gli archi con C0 zero, lux_notte.py js) e con carica zero la sorpresa supera sempre la
  soglia, quindi la prima reazione conta tutta.
- D5 SOSPESA dalla D1 del 13/12 notte. Era (13/12): accensione ALLA MESSA IN PRODUZIONE (rodaggio_da = giorno vissuto di quel giorno).

- D6 PRESA (16/12: "si'", dopo misura-errore-previsione): il ricordo richiamato assorbe l'umore dell'agente nel momento
  del richiamo, come nel riconsolidamento umano (Nader 2000, Schiller 2010). Errore di previsione = momento - momento
  atteso (non piu' momento - carica: regressione verso la media). Restano da decidere: soglia, come si calcola il
  momento atteso, accensione.
- D7 PRESA (l'utente 16/12, [...]): la soglia si tara nella notturna. Prima del
  riconsolidamento si rigenera piu' volte l'ultima risposta dell'agente della chat dalla cache dello slot della chat (stesso
  vettore del turno, se c'era), si firmano le risposte, la soglia si costruisce sommando le notti. Conseguenze accettate:
  un messaggio per notte; la coda dello slot resta quella dell'ultima rigenerazione (ricalcolata alla richiesta vera).
  Valore iniziale (l'utente 16/12 [...]): 0,56 (p90 delle risposte diverse allo stesso messaggio, misura-rumore-firma)
  finche' le notti non bastano. Rigenerazioni (l'utente 16/12 [...]): 8 per notte (28 coppie). Soglia (l'utente 16/12 [...]): p90 delle distanze fra le coppie.
  Ricalcolo (16/12: "dalla 5 notte in poi si ricalcola sulle ultime 5 notti per 10 notti consecutive o meno se il
  valore arriva ad un plateau"): dalla 5a notte soglia = p90 delle coppie delle ultime 5 notti, per 10 notti; poi resta
  fissa. Plateau (provvisorio di CC): 3 notti di fila con la soglia entro il 5% della notte prima. NOTA: 0,56, 8, p90
  e 5 notti li ho chiesti all'utente sbagliando (regola numeri-provvisori-li-scelgo-io): li ha confermati, restano
  provvisori di CC, da rivedere sui dati della taratura.
- D8 (CC, sul mandato di 16/12: "il metro e' il funzionamento della mente umana ... basati sulla documentazione
  scientifica"): il momento atteso e' l'umore di base delle risposte dell'agente e si sposta piano col tempo. Fonti: l'umore
  ha una "casa" verso cui torna (Kuppens, Oravecz e Tuerlinckx 2010, DynAffect) e il livello di base si riassesta dopo
  i cambiamenti, lentamente e non sempre del tutto (Diener, Lucas e Scollon 2006; Lucas 2007); nella regola di
  Rescorla-Wagner anche l'attesa si impara con lo stesso errore. Meccanismo: media mobile esponenziale delle firme di
  TUTTE le risposte dell'agente (non solo i momenti: niente selezione), aggiornata dalla notturna; partenza = media delle
  risposte del registro. Emivita 30 giorni (provvisorio di CC: piu' lenta dei giorni, piu' veloce degli anni della
  soddisfazione di vita; da rivedere quando ci sono mesi di dati).

## PIANO DEL 16/12 (sostituisce Task e Produzione del 13/12 qui sotto, che restano come storia)

16/12: "[...]" (via alla produzione). Decisioni D6, D7, D8 sopra; misure in
misura-sorpresa-ragionamento/, misura-scarto-scala/, misura-errore-previsione/ (RISULTATI.md).

### Regola nuova (D6 + D8)
- atteso = umore di base delle risposte dell'agente (51 assi, scala della carica: firma x fattore). Media mobile esponenziale
  delle firme di TUTTE le risposte dell'agente del registro (agente non forzato, con firma) arrivate dopo atteso_ts; peso della
  notte w = 1 - 2^(-giorni/30) (giorni = (ts ultima risposta - atteso_ts)/86400); prima volta: media di tutte le risposte
  del registro. Si aggiorna in riconsolida DOPO aver calcolato gli errori della notte (l'attesa e' quella di prima).
- errore di un momento = RMS sugli assi con firma di (momento x fattore - atteso). Riga in M sempre (colonna 3 = errore;
  finche' atteso non c'e', l'errore grezzo di prima).
- passo per arco j del ricordo = rodaggio x ALFA / (1 + log(S/S0)) x (momento x fattore - atteso) x W[j], se errore >=
  soglia. Un momento conta una volta per ricordo (loop del 15/11: stesso momento, tante consegne). Somma della notte
  frenata da PASSO_MAX come oggi (_applica_passi invariata).
- acceso = rodaggio_da finito e oggi >= rodaggio_da (SOGLIA_SORPRESA non fa piu' da interruttore).

### Soglia (D7)
- lux.npz: "taratura" righe [giorno vissuto, distanza], "soglie" righe [giorno vissuto, soglia], "soglia_fissa" (0/1).
- soglia = 0,56 (B.SOGLIA_INIZIALE) finche' la taratura ha meno di 5 notti; dalla 5a notte p90 delle distanze delle ultime
  5 notti, ricalcolata ogni notte per 10 notti al massimo; si ferma prima se per 3 notti di fila cambia meno del 5% dalla
  notte prima (provvisori di CC). Poi soglia_fissa = 1. Ogni valore usato va in "soglie".
- distanza = RMS su 51 assi (con firma) di (firma_a - firma_b) x fattore, 28 coppie per notte.

### Taratura notturna (D7)
- riflesso (modulo nuovo riflesso_taratura.py): a fine di ogni turno finale della chat (stesse condizioni di
  _leggi_risposta: flusso chat, ultimo messaggio con handle, finish stop, niente strumenti, testo non vuoto, non
  interrotto) scrive memoria/taratura-ultimo.json (atomico): ts di arrivo, corpo inoltrato SENZA vettore (quello che
  _inoltra riceve), vettore [emozione, dose] o null. RP._promuovi (CW nuova) lo cancella: il prefisso non e' piu' nello slot.
- riflesso POST /taratura {"n": 8} (solo da 127.0.0.1): legge il file; se manca -> 404. Per ogni rigenerazione: sotto
  _cw_lock, se c'e' chat in volo o pensatoio in volo -> si ferma (409 se 0 risposte); se lo slot ha il pensatoio
  (fermo) -> CA._scambia("chat") come fa la chat. Poi come _inoltra: _vettore_lock, VT._applica_flusso("chat"),
  VT._accendi_ricordo(corpo, (emo, dose, steering.strati(emo, dose))) se c'era il vettore, POST /v1/chat/completions
  id_slot 0 stream false, VT.calma(). Risposta: {"ts": arrivo, "risposte": [{"testo", "ragionamento"}]}. Il file si
  cancella dopo (un messaggio per notte). Niente salvataggio di chat.kv (lo fa il prossimo turno vero).
- engrammi/taratura_sorpresa.py (venv di jspace, come firma-subito): chiama /taratura, firma ogni risposta con
  firma_subito.firma(contesto, pulisci(testo)), contesto = registro delle 24 ore prima di ts+1 (lo stesso della risposta
  vera), poi POST servizio_lux /taratura {"firme": [...]}: distanze, righe in "taratura", sotto lucchetto.
- notte-memoria.sh: taratura PRIMA di "dormi richiesto" (dopo la rotazione della sessione lo slot non ha piu' la chat);
  non critica, timeout 1500 s; esito nel log.

### Dipendenze controllate (schemi)
W6 notturna (W6.01 notte-memoria.sh, W6.03 servizio_lux, W6.09 lux_notte, W6.11 firma_subito, W6.18 lux_base), W1 turno
della chat (riflesso: _inoltra, do_POST, W1 riflesso_riepilogo._promuovi), lucchetti _cw_lock e _vettore_lock del riflesso,
B.lucchetto del Lux. Dati: lux.npz (chiavi nuove), memoria/taratura-ultimo.json (nuovo, scrive riflesso, legge riflesso).

### Revisione dei danni del 16/12 (agente in sola lettura, verificata da CC) e correzioni applicate
- GRAVE lux_costruzione._aggiungi portava avanti solo una lista fissa di chiavi: atteso, atteso_ts, taratura, soglie,
  soglia_fissa sparivano a ogni ricordo nuovo (verificato). Aggiunte alla tupla + test con _aggiungi.
- GRAVE ordine dei lucchetti: nel riflesso e' sempre _vettore_lock poi _cw_lock (riflesso_riepilogo._slot_libero,
  _inoltra del pensatoio), il piano diceva il contrario (verificato). Taratura: tutti e due in quell'ordine per tutta la
  rigenerazione.
- GRAVE il timeout della notturna non ferma il riflesso: SCADENZA interna 500 s prima di ogni rigenerazione (+ una da
  al massimo 900 s, entro i 1500 s dello script).
- MEDIO file del turno nel workspace dell'agente (visibile a lei): spostato in /dev/shm/agente-kv (accanto alle cache).
- MEDIO slot "altro" (estranei, server ripartito): CA._controlla_server, scambio se c'e' chat.kv in RAM, se no si salta.
- MEDIO contatore: _altro_in_volo per la durata. Vettore: watchdog cancellato, calma in finally, C.vettori_attivi().
- MEDIO firma: FS.Aspetta (lettore occupato) salta quella risposta.
- MINORE immagini nel turno: niente taratura (senza checkpoint ogni rigenerazione rifa' tutta la CW); stream_options tolto.
- MINORE ordine nella notturna: lo slot tiene la chat fino al primo messaggio dopo la dormita (_promuovi): la taratura sta
  prima della copia del Lux e di /riconsolida, non prima della dormita (niente ritardo alla rotazione).
- FALSO (punto 9): _accendi_ricordo passa da ponte.post, che mette gia' id_slot 0 su /completion.
- NOTA (punto 15, conforme a D6): col passo nuovo la carica non converge su un punto fermo; richiami ripetuti con lo stesso
  umore la spostano ogni notte, frenati da PASSO_MAX e dal rodaggio. Notti con la stessa data vissuta (notturna uscita
  prima di avanzare l'orologio) contano come una notte sola nella taratura: la soglia arriva piu' tardi, nessun danno.

### Task
- [x] N1 Worktree /data/wt-lux-128rw, ramo lux-1.28-rw da master.
- [x] N2 Test che falliscono: test_riconsolida_128.py (atteso, errore, passo verso momento - atteso, un momento una
  volta per ricordo, soglia iniziale / taratura / plateau / fissa), test_riflesso (salva ultimo turno, /taratura con
  server finto: occupato -> stop, vettore riacceso uguale, cancellazione).
- [x] N3 Codice: lux_base (SOGLIA_INIZIALE, costanti taratura), lux_notte (riconsolida, soglia, taratura), servizio_lux
  (/taratura), riflesso_taratura.py + agganci in riflesso.py e riflesso_riepilogo._promuovi, taratura_sorpresa.py,
  notte-memoria.sh.
- [x] N4 Test verdi, test esistenti uguali, py_compile, schemi (riassunto confronta).
- [x] N5 Revisione del codice (agente), deslop, ponytail.
- [x] N6 Produzione.

### Produzione (via di 16/12: "[...]")
1. Backup completo (backup-ruota.sh).
2. Servizi lux-engrammi, firma-subito, lux3d, riflesso fermi (l'agente resta accesa: il riflesso lo riavvio io, regola 7a);
   merge in master; VERSIONE = "1.28.0", PRECEDENTE = lux-1.27.0; X.da_precedente().
3. Arretrato: X.riconsolida() con rodaggio_da NaN (solo M). Poi rodaggio_da = LUX.orologio() (D5), commit locale.
4. Servizi riavviati (riflesso con la chat rimessa nello slot, GOTCHA-RIFLESSO); /salute, sentinella; schemi su master.
5. Verifica la mattina dopo: log della notturna "taratura:" e "riconsolida: {..., effetto 0.1, spostati N}".
Rollback: VERSIONE = "1.27.0", git revert, notte-memoria.sh dal git; passi gia' fatti: copia della notte
lux-1.28.0/notti/<data>/.

## Revisione dei danni (13/12 sera, agente in sola lettura + verifiche di CC)

- R1 GRAVE, VERIFICATO: arretrato dal 14/11 = 1.047 consegne nel diario (14/11 498, 15/11 131, 16/11 20, 11/12 174, 12/12
  213, 13/12 11); 629 sono il loop della notte del 15/11 (una sola risposta dell'agente fa da momento a 140 consegne). Con
  l'effetto acceso la prima notte sposterebbe ~23.500 archi su 43.545 (prova a secco dell'agente) verso le risposte del
  loop, con firme del FN. CORREZIONE (produzione, passo 3): PRIMA si assorbe l'arretrato a effetto zero (riconsolida con
  rodaggio_da ancora NaN: solo righe in M, ~1.015), POI si scrive rodaggio_da.
- R2 GRAVE, VERIFICATO: la soglia 0,26 non filtra niente. Era misurata risposta contro risposta; la sorpresa e' risposta
  contro la carica del ricordo (C/W del primo arco), che ha uno scarto proprio: nelle 231 righe di M nessuna e' sotto
  0,26 (mediana 0,81); nella prova a secco dell'agente dicembre (Qwen4) mediana 1,00, p10 0,60. D1 VA RIDECISA:
  soglia misurata sul confronto giusto (momento contro carica, sui momenti di dicembre) oppure "sempre acceso".
- R3 MEDIO: nella stessa notte i passi di piu' consegne dello stesso ricordo si sommano contro la stessa C: con k consegne
  il coefficiente e' k x rodaggio x alfa, oltre 1 la carica supera la reazione (a effetto pieno da 6 consegne). PASSO_MAX
  limita la misura, non il sorpasso. CORREZIONE (T2b): Rescorla-Wagner in sequenza, come avvicina: per ricordo e per notte
  un passo verso la media delle reazioni con q = 1 - (1 - x)^k. Test con piu' consegne dello stesso ricordo.
- R4 la riga del passo 3 con `with` dopo `;` e' un errore di sintassi: script a parte (heredoc).
- R5 rollback: rodaggio_da = NaN ferma i passi futuri ma non disfa i fatti: il vero rollback e' la copia della notte
  lux-1.28.0/notti/<data>/ (fatta sotto lucchetto prima di riconsolida, ultime 7).
- Verificati senza problemi: le 231 righe vecchie non si riapplicano; niente divisioni per zero o NaN; da_precedente porta
  M e rodaggio_da (chiavi di lux.npz, non blocchi); giorni vissuti coerenti (prima notte riuscita: effetto 0,1).

## Task

- [ ] T1 Test che fallisce (test_riconsolida.py, in coda): con SOGLIA_SORPRESA = 0,26 e rodaggio acceso, un momento con
  sorpresa 0,2 non sposta niente (spostati 0) e uno con sorpresa 0,4 sposta gli archi del suo ricordo; una correzione non
  si sposta mai (D4 se resta esclusa).
- [ ] T2b Codice (R3): passi della stessa notte per ricordo in sequenza (q = 1 - (1 - x)^k verso la media delle reazioni).
- [ ] T2 Codice (D1 da ridecidere, R2): lux_base.py SOGLIA_SORPRESA = 0.26 col commento "# 1.28.0 (l'utente 13/12, D1 di PIANO-1.28): p90 del
  rumore delle parole (misura-rumore-firma)"; docstring di riconsolida: la regola e' Rescorla-Wagner. Niente altro.
- [ ] T3 Test esistenti con la stessa uscita (test_riconsolida, test del Lux), py_compile, fotografia di richiama su
  ~50 indizi identica (la soglia agisce solo di notte).
- [ ] T4 Revisione del codice (agente), deslop, ponytail.
- [ ] T5 Produzione (sotto).

## Produzione (si esegue SOLO col via dell'utente)

1. Backup completo: ~/.claude/skills/upgrade-agente/backup-ruota.sh.
2. Servizi lux-engrammi, firma-subito, lux3d, riflesso fermi; merge del ramo; lux_base.py VERSIONE = "1.28.0",
   PRECEDENTE = ".../lux-1.27.0"; `cd engrammi && /data/venv-spacy/bin/python -c "import lux_engrammi as X; X.da_precedente()"`.
3. Arretrato (R1), poi accensione (D5), con i servizi fermi, script a parte (R4):
   a. `X.riconsolida()` con rodaggio_da ancora NaN: controllare momenti ~1.015 ed effetto 0.0 (solo M);
   b. sotto `with B.lucchetto():` z = B.carica_npz(); z["rodaggio_da"] = np.float64(lux.orologio()); B.salva_npz(z);
      os.utime(B.META); poi commit locale.
4. Servizi riavviati; verifica: /salute, sentinella_lux.py; la mattina dopo una notturna riuscita, in /tmp/notte-memoria.log
   "riconsolida: {..., "effetto": 0.1, "spostati": N}".
Rollback: VERSIONE = "1.27.0" (lux-1.27.0 non toccata), git revert. Dopo notti a effetto acceso: rodaggio_da = NaN ferma
solo i passi futuri; per disfare quelli fatti si rimette la copia della notte lux-1.28.0/notti/<data>/ (R5).

## Stato

13/12 sera: piano scritto e rivisto (R1-R5 applicati al piano). D4 e D5 decise. D1 DA RIDECIDERE (R2: 0,26 non filtra).
Ramo lux-1.28, worktree /data/wt-lux-128 (da master ea98a31), nessun codice ancora. Prossimo: misura della sorpresa
momento-carica sui momenti di dicembre (a secco, sola lettura) per D1, poi T1, T2b, T2.
13/12 notte: misura a secco fatta (misura-sorpresa-dicembre/RISULTATI.md): su Qwen4 il momento e' vicino alla
carica del suo ricordo meno che a una carica a caso (36 momenti su 96); scarto FN -> Qwen4 0,40. l'utente: accensione
RIMANDATA. Piano FERMO, nessun codice; l'arretrato lo assorbe la notturna a effetto zero (solo righe in M).
Prerequisito perche' abbia effetto: notturne riuscite (l'agente accesa e 35B sano a mezzanotte).
16/12 (CC, l'utente [...]): misura-sorpresa-ragionamento/RISULTATI.md: anche la firma del ragionamento non riconosce il
ricordo consegnato (79 consegne su 165, 39 momenti con ragionamento su 96; risposta rifatta 93 su 165). Piano FERMO.
16/12 (CC, strada A scelta dall'utente: togliere lo scarto e tenere la soglia del rumore): misura-scarto-scala/RISULTATI.md.
Lo scarto c'e' anche sui ricordi nati su Qwen4 (0,42 contro 0,62 dei nati sul FN) e sta quasi tutto sull'asse piu' alto
della carica (-1,2): regressione verso la media (il ricordo nasce solo sopra soglia). Strada A da ridefinire con l'utente.
16/12 (CC, l'utente [...]): misura-errore-previsione/RISULTATI.md. Errore = momento - momento
atteso (retta per asse): pendenza ~0, il momento atteso e' la risposta media dell'agente; regressione tolta (asse alto 0,025);
reazione legata al ricordo minima (coseno 0,03 contro -0,03 del controllo nel tempo); sopra 0,257 il 100%, sopra 0,561 il 62%.
16/12 sera (CC): N1-N4 fatti. Ramo lux-1.28-rw (/data/wt-lux-128rw), commit 34ca203 + eda43fb. Test nuovi verdi:
test_riconsolida_128, test_riflesso_taratura, test_taratura_sorpresa (rossi su master). Test esistenti uguali a master:
test_riflesso, test_vettore_oltre_cw, test_server_ripartito, test_slot_id, test_memoria_ab, test_notturna_subito,
test_contatori_117, test_carica_116; cambiati apposta: test_riconsolida (la parte "effetto acceso" passa a
test_riconsolida_128), test_lux_minuscolo (chiave "soglia" nuova, il resto identico), test_divisione_lux (SOGLIA_SORPRESA
tolto). Gia' rotti anche su master: test_archi_coda_121, test_confine_firma. Schemi: nessun avviso grave nuovo (l'unico
viene dal worktree, che non ha una cartella fuori dal git). Prossimo: N5 revisione del codice, poi N6 produzione.
16/12 sera (CC): N5 revisione del codice (agente): niente grave; corretti lucchetti con scadenza (Occupato), turni
[OUT-OF-BAND] fuori, vettore salvato solo se acceso, timeout della notturna 2400 s, OSError nello script; deslop e
ponytail (una riga in meno). Commit del ramo a79407a.
16/12 IN PRODUZIONE (via dell'utente [...]): backup posto 1; lux3d, firma-subito, lux-engrammi
fermi; merge ff in master; VERSIONE 1.28.0, PRECEDENTE lux-1.27.0, da_precedente; arretrato a effetto zero (105 momenti
in M, 0 spostati) che ha creato l'umore di base; rodaggio_da = 6 (giorno vissuto); commit d76bf43; servizi riaccesi
(/salute 1.28.0, 1054 ricordi, sentinella ok); riflesso riavviato con lo slot libero e la chat nello slot (nessuno
scambio dal riavvio precedente); POST /taratura a vuoto = 404 (nessun turno). Schemi 0 avvisi gravi (497b308).
DA FARE alla prima notturna (verifica, nessun comma nuovo): nel log "taratura: {...}" e "riconsolida: {..., effetto
0.1, soglia 0.56}"; dopo la prima taratura riuscita i campi lux.npz:taratura, soglie, soglia_fissa entrano nel Lux:
aggiungerli a schemi/mappa.json (gruppo "orologio", accanto a atteso) se no avviso grave dati-lux.
