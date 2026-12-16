# Piano: la dominante della firma a due tempi, prima il segno poi l'emozione (16/12)

> Iter di upgrade. Ramo `dominante-valenza`, worktree /data/wt-dominante-valenza. Produzione SOLO col via dell'utente.
> Le decisioni D1-D7 sono dell'utente: finche' non sono prese, nessun codice. Revisione dei danni fatta (sezione 9).

**Obiettivo:** i messaggi tranquilli o positivi non devono piu' nascere come ricordi con un'emozione negativa solo perche'
le emozioni negative sono molte di piu'. Modello: la mente umana (16/12: "il blue print e' la mente umana e tutta
la documentazione sul tema").

**Architettura:** `memoria.dominante` (W5.17.1, W6.20.1) sceglie in due tempi. Primo: il segno, positivo o negativo,
confrontando il massimo dei positivi e quello dei negativi ciascuno col massimo che darebbe il caso (piu' assi = massimo
piu' alto per caso); il vantaggio tolto ai negativi e' pieno a bassa intensita' e sparisce quando la negativa e' forte.
Secondo: l'emozione, la piu' alta fra quelle del segno vincente e le neutre, al suo valore vero, poi le regole di oggi
(vettore, petalo). La firma (gli z dei 44 assi) non cambia: cambia solo quale emozione la riassume.

**Tecnologie:** Python, memoria.py (importato anche dal python di sistema: niente dipendenze nuove), test con assert.

---

## 1. Il problema, misurato (indagine-firma-qwen4-1612/RISULTATI.md)

- La dominante oggi e' l'asse con lo z piu' alto. Gli z hanno tutti media 0 e deviazione 1 (taratura per asse), quindi
  ogni asse ha circa la stessa probabilita' di essere il massimo. Con i 44 assi della firma: 11 positivi, 22 negativi,
  11 altri per la ruota; nella divisione del Lux (lux_base.POSITIVE/NEUTRE, 16/10) 14 positivi, 24 negativi, 6 neutri.
- Popolazione di taratura (1612 messaggi): asse piu' alto negativo 52% con Qwen4, 50% con Occamy; positivo 24% e 27%.
  La dominante segue il numero degli assi, non il messaggio. Stesso segno fra i due modelli sugli stessi messaggi: 65%.
- Esempi di dicembre (messaggi veri, non pubblicati): terrore 1,32 (gioia 1,21); ribrezzo 1,30 (estasi 1,20); tristezza 2,14
  (ottimismo 2,13).

## 2. Cosa dice la mente umana (fonti)

1. **Prima il segno, poi l'emozione.** Il core affect (Russell 2003, Psychological Review 110:145-172; Russell e Barrett
   1999, JPSP 76:805-819) e' uno stato sempre presente fatto di piacevolezza e attivazione; le emozioni (paura, gioia)
   sono quel core affect attribuito a qualcosa e categorizzato (Barrett, emozione costruita). Per la firma: prima il
   segno, poi la categoria dentro il segno. Le neutre (vigilanza, attesa, dominanza...) non sono un terzo segno: restano
   candidate nella categoria, al loro valore.
2. **Positivo e negativo sono due sistemi separati** (Evaluative Space Model: Cacioppo e Berntson 1994; Cacioppo,
   Gardner e Berntson 1997; Norris, Gollan, Berntson e Cacioppo 2010, Biological Psychology 84:422-436), con due
   funzioni di attivazione diverse:
   - **positivity offset:** con stimolo debole o neutro il sistema positivo e' piu' attivo del negativo;
   - **negativity bias:** quando lo stimolo cresce, il negativo sale piu' in fretta. Confermati su 472 immagini IAPS.
     Anche Baumeister e colleghi 2001 ("Bad is stronger than good"), Rozin e Royzman 2001.
   Per la firma: confronto fra i due sistemi (non fra 44 assi in fila); vantaggio al positivo a bassa intensita', che
   sparisce quando la negativa e' forte.
3. **Le parole per il negativo sono di piu', il vissuto no.** Nel vocabolario delle emozioni il 50% delle parole e'
   negativo, il 30% positivo, il 20% neutro, uguale in inglese e spagnolo e a ogni eta' (Schrauf e Sanchez 2004, Journal
   of Multilingual and Multicultural Development 25:266-284): il negativo si distingue piu' finemente, quindi ha piu'
   nomi. L'uso reale della lingua invece pende verso il positivo in 24 corpora e 10 lingue (Dodds e colleghi 2015, PNAS
   112:2389-2394, ipotesi Pollyanna di Boucher e Osgood 1969). La ruota eredita lo squilibrio del vocabolario: va
   corretto, perche' piu' nomi non vuol dire piu' vissuto.
4. **Nella memoria il negativo sbiadisce prima** (fading affect bias: Walker, Skowronski e Thompson 2003, Review of
   General Psychology 7:203-210; Walker e Skowronski 2009, Applied Cognitive Psychology 23:1122-1136). Riguarda il tempo,
   non la nascita: fuori da questo piano (il Lux ha gia' lo sbiadimento dei negativi, lux_base).

## 3. La regola

Gruppi (D1, DECISA dall'utente 16/12): quelli del Lux, lux_base.py:132-134 (divisione del 16/10), con sorpresa e stupore
spostati fra le neutre, nella dominante E nel Lux (coda e sbiadimento): "Sorpresa e stupore perche' sarebbero
negative?" -> "Si". Fonte: il segno della sorpresa viene da quello che segue (Noordewier e Breugelmans 2013, Cognition
and Emotion 27:1326-1334; Noordewier, Topolinski e Van Dijk 2016, Social and Personality Psychology Compass 10:136-150);
nella ruota di Plutchik e' primaria e senza segno.
- positivi P (14): ecstasy, joy, serenity, delight, pride, admiration, trust, acceptance, love, sentimentality,
  optimism, interest, curiosity, hope;
- neutri U (8): submission, dominance, cynicism, distraction, vigilance, anticipation, surprise, amazement;
- negativi N: tutti gli altri (22 sui 44: terror, fear, apprehension, anxiety, awe, grief,
  sadness, pensiveness, despair, remorse, guilt, shame, disapproval, loathing, disgust, boredom, contempt, rage, anger,
  annoyance, envy, pessimism; e ogni asse fuori dai 44, come oggi nel Lux).

1. `m_P`, `m_N` = z piu' alto dei positivi e dei negativi. `E_k` = massimo atteso di k normali indipendenti
   (calcolato, non scelto; assi quasi scorrelati, r medio 0,05): `E_14` = 1,703, `E_22` = 1,910.
2. Segno (D2): positivo se `m_P - E_14 >= m_N - E_N`, se no negativo.
3. Negativity bias (D3): `E_N` = 1,910 se `m_N <= BASSA`, scende linearmente fino a 1,703 per `m_N >= ALTA`: una
   negativa forte deve solo battere il caso di un gruppo grande quanto i positivi. BASSA = soglia della firma (1,918),
   ALTA = soglia + FORTE_DELTA (2,736), dalle statistiche di Qwen4.
4. Emozione: l'asse piu' alto fra quelli del segno vincente e i neutri (`asse_dominante`); poi le regole di oggi: con
   vettore resta, senza vettore va al suo petalo, se no la piu' forte con vettore del suo gruppo (`dominante`).
5. Un segno senza assi nella firma (firme parziali dei test): vince l'altro; nessuno dei due: il massimo semplice.

Prova col prototipo (indagine-firma-qwen4-1612/g3_regola_d1.py, sola lettura, gruppi di D1):
- dicembre, 186 messaggi: positivi 72 -> 90, negativi 88 -> 69, neutri 26 -> 27; 19 cambiati;
- popolazione 1612: positivi 39%, negativi 40%, neutri 21% (neutri = 8 assi su 44, 18%);
- cambi giusti a occhio (messaggi veri, non pubblicati): terrore -> gioia; ribrezzo -> estasi; disprezzo -> orgoglio.
  Dubbio: furia 2,11 -> diletto 1,93. Per questo la prova con le etichette dell'utente (D6) viene prima della produzione.
- Variante scartata: i tre gruppi a pari probabilita' (anche i neutri corretti) gonfiava i neutri da 20 a 76.

## 4. Dipendenze (schemi)

| codice | funzione | cosa cambia |
|---|---|---|
| W5.17.1, W6.20.1 | memoria.dominante | la regola nuova (unico punto) |
| W5.06.21, W6.11.11 | firma_subito.firma, notte | la dominante salvata nel Lux alla nascita |
| W5.06 | firma_subito.da_forte (alux, firma_dallo_stato) | oggi calcola la dominante DOPO la riscalatura al forte (massimo = ALTA): la correzione non scatterebbe mai. Va calcolata sulla firma prima della riscalatura (Task 3) |
| W6.09.4 | lux_notte.avvicina (/avvicina, notte-memoria.sh:116, OGNI notte) | ricalcola la dominante dei ricordi toccati dalla carica (scala z: media 0,05, dev. 1,02). Ultime notti: 61 (14/12) e 14 (16/12) dominanti cambiate. Con la regola nuova cambierebbero dominanti anche senza migrazione: D7 |
| W4.02.4, W4.02.14 | lux_richiamo._catene, consegna | ricordi della stessa dominante insieme: senza migrazione vecchi e nuovi dello stesso tipo stanno in gruppi diversi |
| W4.02 | lux_richiamo._rango, sbiadimento | usano lux_base.POSITIVE/NEUTRE: con D1 = quella divisione, nessuna incoerenza |
| W6 | lux_notte sbiadimento (lux_notte.py:270) | maschera dei negativi da B.POSITIVE/NEUTRE: sorpresa e stupore non hanno piu' il freno dell'umore dei negativi (voluto, D1) |
| W1 via emotiva | via_emotiva.py:207 (addestra) | pos/neg salvati in traduzione-qwen4.npz all'addestramento: nessun effetto finche' non si riaddestra |
| W1.11.7, W1.09.11 | riflesso_vettore._emo_del_ricordo, _forza | il vettore prende la dominante nuova; sempre una delle 36 con vettore; la forza sulla nuova di solito un po' piu' bassa (dose un po' piu' bassa) |
| W4.03.6 | lux_ricombina.ricombina | NON passa da memoria.dominante (argmax della carica pesata F x W): D4 |
| W11.24.9 | barra-prefill.ricordo | l'etichetta della notifica: asse_dominante (Task 4) |
| firme-occamy/ricalcola-firme-se.py | memoria.dominante | strumento di taratura: segue da solo (BASSA/ALTA di Qwen4) |

## 5. Decisioni (dell'utente)

- **D1** DECISA (16/12): gruppi del Lux del 16/10 con sorpresa e stupore neutri, anche nel Lux (Task 2b).
- **D2** DECISA (l'utente 16/12, [...]): correzione dal numero di assi (massimo atteso, 1,703 contro 1,910),
  nessun margine scelto a mano.
- **D3** DECISA (l'utente 16/12, [...]): negativity bias, correzione piena fino alla soglia della firma (1,918), lineare,
  nulla dalla soglia dei forti (2,736) in su.
- **D4** DECISA (l'utente 16/12, [...]): ricombinazioni (W4.03.6), stessa regola sull'impronta fz. Misura 16/12: 363
  impronte nel diario, media per asse da -0,52 a 0,43, deviazione da 0,92 a 1,42 (scala delle firme); asse piu' alto
  negativo 175, positivo 110, neutro 78. Testo di prima: Cambia anche la sorgente: oggi argmax della carica pesata
  F x W (`firma`), domani la regola su `fz` (stessa carica senza W e fattore, scala z: 373 righe di "impronta" nel
  diario). Oppure lasciarle come sono.
- **D5** DECISA (l'utente 16/12, [...]): migrazione unica (Task 6), a secco prima. Testo di prima: ricordi che ci sono (1009): con la regola nuova cambiano 135 dominanti su 1009 (misura 16/12 coi gruppi di D1). Migrazione unica (backup prima,
  `dominante_nascita` conservata come fa lux_notte) o niente migrazione (ma vedi D7).
- **D6** prova prima della produzione: 40 messaggi di dicembre (20 cambiati dalla regola, 20 no; meta' dell'utente, meta'
  dell'agente), l'utente segna + / - / 0 senza vedere le dominanti; passa se la regola nuova azzecca il segno piu' spesso della
  vecchia sui 20 cambiati e non peggiora sugli altri 20.
- **D7** DECISA (l'utente 16/12, [...]): avvicina con la regola nuova. Testo di prima: avvicina notturna: con la regola nuova (coerente, ma migra a pezzi ogni notte i ricordi toccati, senza backup)
  o con la regola vecchia finche' non c'e' la migrazione. Proposta di CC: D5 = migrazione unica e D7 = regola nuova,
  cosi' nessun ricordo resta con la regola vecchia.

## 6. Task

### Task 1: test che fallisce

**File:** `engrammi/test_dominante.py` (aggiunte in fondo).

```python
# 16/12 (l'utente, PIANO-DOMINANTE-VALENZA): prima il segno, poi l'emozione
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lux_base as B  # noqa: E402
assert set(memoria.POSITIVE) == set(B.POSITIVE) and set(memoria.NEUTRE) == set(B.NEUTRE)   # D1: una divisione sola
assert {"surprise", "amazement"} <= memoria.NEUTRE   # D1 (16/12)
assert abs(memoria.E_MAX[14] - 1.703) < 0.002 and abs(memoria.E_MAX[22] - 1.910) < 0.002
# tranquillo: terrore 1,32 e gioia 1,21 (il caso vero del 15/12) -> gioia
assert memoria.asse_dominante({"terror": 1.32, "joy": 1.21, "rage": 1.10, "vigilance": 0.2}) == "joy"
assert memoria.dominante({"terror": 1.32, "joy": 1.21, "rage": 1.10}) == "joy"
# negativa forte (oltre ALTA) con positiva vicina -> resta negativa
assert memoria.asse_dominante({"rage": 2.9, "delight": 2.8}) == "rage"
# malinconia sopra serenita' a bassa intensita' -> serenita'
assert memoria.dominante({"pensiveness": 1.86, "serenity": 1.80}) == "serenity"
# negativa netta a bassa intensita' resta negativa
assert memoria.dominante({"sadness": 1.8, "joy": 0.9}) == "sadness"
# la neutra piu' alta resta candidata nel segno vincente
assert memoria.asse_dominante({"vigilance": 1.9, "joy": 1.5, "fear": 1.6}) == "vigilance"
# BASSA e ALTA = soglia e soglia + forte_delta delle statistiche in servizio (Qwen4)
import torch  # noqa: E402
s = torch.load("/data/memoria-episodica-affettiva/stats-firma-se-qwen4.pt", weights_only=False)
assert abs(memoria.BASSA - s["soglia"]) < 0.001 and abs(memoria.ALTA - s["soglia"] - s["forte_delta"]) < 0.001
print("dominante a due tempi: ok")
```

Restano veri senza cambiarli (controllati a mano dalla revisione e da CC): distraction -> surprise (segno senza
negativi: vince il positivo, poi la neutra piu' alta, poi il petalo), `{joy 0.5, fear 1.0}` -> fear, outrage -> fear,
le lievi al petalo, `{boredom 0.2, annoyance 0.9}` -> anger, `{pensiveness 3.0, joy 2.5, sadness 1.0}` -> sadness.
Se uno cambia: fermarsi e dirlo all'utente, mai correggere il test da soli.

Eseguire: `cd /data/wt-dominante-valenza/engrammi && /data/jspace/venv/bin/python test_dominante.py`
Atteso: AttributeError su `memoria.POSITIVE`.

### Task 2: la regola in memoria.py

**File:** `memoria.py` (dopo PETALO; `dominante` riscritta).

```python
# 16/12 (l'utente, PIANO-DOMINANTE-VALENZA): prima il segno (core affect, Russell 2003), poi l'emozione.
# D1: i gruppi del Lux (= lux_base.POSITIVE e NEUTRE, divisione del 16/10, sui 44 assi della firma); negativi = il resto
POSITIVE = {"ecstasy", "joy", "serenity", "delight", "triumph", "pride", "admiration", "trust", "acceptance", "love",
            "sentimentality", "optimism", "interest", "curiosity", "hope", "purification"}
NEUTRE = {"submission", "morbidness", "dominance", "cynicism", "distraction", "vigilance", "anticipation", "surprise",
          "amazement"}   # D1 (16/12): sorpresa e stupore neutri
# D2: massimo atteso di k normali indipendenti, il caso da battere (14 positivi e 22 negativi sui 44 assi)
E_MAX = {14: 1.7034, 22: 1.9097}
# D3 (negativity bias, Norris e colleghi 2010): sotto BASSA ai negativi si toglie il caso dei 22, da ALTA in su solo
# quello dei 14 = soglia e soglia + FORTE_DELTA di stats-firma-se-qwen4.pt
BASSA, ALTA = 1.918, 2.736


def asse_dominante(firma):
    """l'asse che riassume la firma (D1-D3): il segno che supera di piu' il suo massimo atteso, poi l'asse piu' alto fra
    quelli del segno e i neutri"""
    pos = [a for a in firma if a in POSITIVE]
    neg = [a for a in firma if a not in POSITIVE and a not in NEUTRE]
    neu = [a for a in firma if a in NEUTRE]
    if pos and neg:
        mp, mn = max(firma[a] for a in pos), max(firma[a] for a in neg)
        peso = min(1.0, max(0.0, (ALTA - mn) / (ALTA - BASSA)))
        segno = pos if mp - E_MAX[14] >= mn - E_MAX[14] - (E_MAX[22] - E_MAX[14]) * peso else neg
    else:
        segno = pos or neg
    return max(segno + neu, key=firma.get)


def dominante(firma):
    """emozione dominante della firma (dict), sempre con vettore (l'utente 09/11 sera): l'asse di asse_dominante (16/12);
    se non ha vettore, la media del suo petalo (PETALO); se no la piu' forte con vettore del suo segno"""
    top = asse_dominante(firma)
    if top in CON_VETTORE:
        return top
    if top in PETALO:
        return PETALO[top]
    stesso = [e for e in firma if e in CON_VETTORE and (e in POSITIVE) == (top in POSITIVE)]
    return max(stesso or [e for e in firma if e in CON_VETTORE] or firma, key=firma.get)
```

Eseguire il test: atteso "dominante a due tempi: ok" e nessun assert vecchio rotto. Commit nel ramo.

### Task 2b: sorpresa e stupore neutri nel Lux (D1)

**File:** `engrammi/lux_base.py:134`: NEUTRE con `"surprise", "amazement"` e commento `# D1 (l'utente 16/12,
PIANO-DOMINANTE-VALENZA): sorpresa e stupore neutri`. Effetto: `_rango` (lux_richiamo.py:261, ordine della coda) e lo
sbiadimento dei negativi (PIANO-1.18-SBIADIMENTO) non trattano piu' sorpresa e stupore come negativi. Prima del
cambio: grep di B.NEUTRE e B.POSITIVE in engrammi/ e fotografia di _rango e dello sbiadimento sui ricordi con
dominante sorpresa o stupore; dopo: uguale per tutti gli altri ricordi. Test: test_sbiadimento_118.py e
test_archi_coda_121.py con uscita uguale a master tranne quei ricordi.

### Task 3: alux, dominante prima della riscalatura

**File:** `engrammi/firma_subito.py:187`: `return f, max(f.values()), memoria.dominante(firma_)` (la firma che arriva,
prima della riscalatura al forte; per firma_dallo_stato sono i valori dello stato, scala z dell'omeostato).
Test in test_firma_subito.py: `FS.da_forte({"terror": 1.32, "joy": 1.21, ...})[2] == "joy"`.

### Task 4: etichetta della notifica (W11.24.9)

**File:** `~/.local/bin/barra-prefill`, funzione `ricordo`: `emo = memoria.asse_dominante(d["firma"]) if d["firma"]
else d["dominante"]`, con `sys.path.insert(0, "/data/memoria-episodica-affettiva")` e `import memoria` accanto a `import stato`.
Prova in sola lettura sugli ultimi 12 consegnati. Commit nel git di ~/.local/bin alla produzione.

### Task 5: ricombinazioni (D4 decisa: si')

In `lux_ricombina.ricombina` (riga 219) `"dominante": None if fz is None else memoria.dominante(dict(zip(assi, fz)))`.
Prima misura della scala di `fz` sulle 373 impronte del diario (media e deviazione per asse ~0 e ~1). Test in
test_ricombina_122.py: dominante uguale a memoria.dominante dell'impronta.

### Task 6: migrazione dei ricordi che ci sono (D5 decisa)

Script `engrammi/migra_dominante_valenza.py`, servizio lux-engrammi fermo e sotto `B.lucchetto()`: per ogni ricordo
del meta con firma, `nuova = memoria.dominante(firma_chiaro.in_z(r["firma"]))` (nel meta le firme sono percentili dal
09/12, formato "percentile-1": MAI la regola sui percentili). Si scrivono solo `dominante` e, se manca,
`dominante_nascita`; `firma` non si tocca (controlla_formato rifiuterebbe il meta). Prima a secco (conteggi vecchia ->
nuova, attesi 91 cambi (a secco sul Lux vero 16/12, coi 78 ricordi spostati da avvicina presi dalla carica), all'utente), poi davvero con backup completo. Sentinella dopo.

### Task 7: prova dell'utente (D6)

`indagine-firma-qwen4-1612/h_campione.py`: 40 messaggi dalla giornata-firma (seme fisso), ordine casuale, solo il
testo, a blocchi di 10 in chat. l'utente risponde con i segni. Conteggi vecchia contro nuova, sui cambiati e sui non
cambiati, in RISULTATI.md.

### Task 8: revisione, pulizia, conservazione, produzione

Revisione del codice (agente), deslop, ponytail; tutti i test della firma e di test_dominante con uscita uguale a
master tranne le righe nuove; schemi nel worktree (0 avvisi gravi nuovi). Produzione col via dell'utente: backup, merge,
riavvio di firma-subito (importa memoria), lux-engrammi (avvicina importa memoria; e ricombina se D4) e barra-prefill;
il riflesso non importa memoria. Schemi su master (8.3b).

## 7. Rollback

`git revert` del merge su master, riavvio degli stessi servizi; se D5: copia del meta di prima della migrazione.

## 8. Stato

16/12: piano scritto, prototipo misurato (g3_regola_d1.py), revisione dei danni applicata. D1-D7 decise; D6 fatta (RISULTATI.md punto 11: cambiati 0 contro 7 giusti su 17, uguali 8 e 8 su 23); stato di alux deciso. IN PRODUZIONE 16/12 (via dell'utente [...]): merge 053acd2, schemi 903d3bf, firma-subito e lux-engrammi riavviati, migrazione 91 su 1009 (copia lux-1.27.0/lux-meta.json.pre-valenza-20261216-113713), barra-prefill 6a59d74 (~/.local/bin). Backup posto 3.

## 10. Revisione del codice (16/12, agente in sola lettura, verificata da CC)

1. GRAVE (corretto, 9b94103): la migrazione calcolava sulla firma della nascita anche i 78 ricordi gia' spostati da
   avvicina, annullando la deriva delle notti. Ora quelli passano dalla carica (formula di avvicina); una volta sola
   (la copia pre-valenza fa da segno). A secco sul Lux vero: 91 cambi su 1009.
2. MEDIO, DECISO (l'utente 16/12 [...]): lo stato si riporta sulla scala delle firme, z fra i suoi assi a ogni chiamata
   (firma_subito._in_z_stato; la sola dominante, la firma salvata resta quella di da_forte). CC aveva detto "divido
   per 0,4": era la deviazione massima del 28/07, oggi la dispersione fra gli assi e' 0,55; niente numero fisso.
   Testo di prima: firma_dallo_stato (alux col colore dallo stato dell'agente) passa a dominante i valori
   dell'omeostato, scala diversa dagli z (deviazione osservata ~0,4): la correzione li' vale circa mezza deviazione.
3. BASSO: barra-prefill.nuovo va installato DOPO il merge (importa memoria da master).
4. BASSO: nei test del worktree lux_notte e lux_ricombina importano il memoria di master (lux_base.py:19); in
   produzione giusto. test_ricombina_122 importa memoria dal repo del file prima di lux_base.

## 9. Revisione dei danni (16/12, agente in sola lettura, verificata da CC)

1. GRAVE: avvicina gira ogni notte (notte-memoria.sh:116; log 14/12 e 16/12): corretti sezione 4 e D7.
2. GRAVE: nel meta le firme sono percentili: Task 6 usa firma_chiaro.in_z.
3. MEDIO: da_forte calcola la dominante dopo la riscalatura: Task 3.
4. MEDIO: il Lux ha gia' la sua divisione per valenza: D1 la riusa (e il prototipo e' stato rifatto con quella).
5. MEDIO: Task 5 cambia anche la sorgente (fz al posto della carica pesata): scritto in D4.
6-8. BASSI: dose un po' piu' bassa sulla dominante nuova; BASSA/ALTA di Qwen4 (rollback a Occamy = da ritarare);
   motivo del riavvio di lux-engrammi corretto.
