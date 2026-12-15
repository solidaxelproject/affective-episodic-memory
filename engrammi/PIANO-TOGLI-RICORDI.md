# Piano: togliere ricordi interi dal Lux (14/12/2026)

## Obiettivo

l'utente 14/12 ([...], poi "[...]"): fuori dal Lux i 6 ricordi nati dal segnaposto
di Hermes per le immagini ("[Image attached at: ...][screenshot]"): 908, 953, 1060, 1063, 1064, 1065. La firma del
segnaposto e' gia' tolta (PIANO-SEGNAPOSTO-IMMAGINI.md, a2c9bf2). Nel codice non c'era modo di togliere un ricordo
(correggicordo / /correggi aggiunge una correzione e l'originale resta).

## Architettura (inventario dell'agente del 14/12, verificato nel codice e su una copia)

lux_costruzione.togli_ricordi(nids), sotto B.lucchetto():
- archi del ricordo: via da A, C, C0, W (lux.npz) e S, S0, U (lux-stato.npz) con la stessa maschera; F ricalcolata;
- salienza: via le righe per ricordo (sal_ids, sal_dist_raw, sal_se_raw, sal_nf, sal_dist, sal_se) e le frasi
  (sal_F, sal_di); sal_di rinumerato; sal_mu, sal_cen, sal_rif restano;
- stato: via R_nid/R_ts, archi fra ricordi RA_* e ponti PO_* che toccano un tolto, FO_OK; FO (fiducia dei siti) resta;
- restano: P (parametri non piu' puntati), V, E_*, engrammi (14 orfani: senza archi non portano punti, il prossimo
  costruisci li butta), M (riconsolida deduplica sulle consegne del diario: tolte, la notte le riscriverebbe);
- meta: via da "ricordi", codice in "tolti" (lapide): aggiungi_ricordo, _aggiungi e costruisci la portano avanti, i nid
  tolti non si riusano; sentinella_lux.py non li conta fra i mancanti;
- rifiuta: nid sconosciuti, correzioni, ricordi corretti, ricordi legati ({visivo}) a uno che resta;
- C0 e sal_F scritti DENTRO lux.npz (salva_npz presume blocchi che crescono solo in coda): il primo salva_npz dopo li
  rimette in un blocco unico; copia di lux.npz, lux-stato.npz e lux-meta.json in *.pre-togli-<ts>.
- Va lanciata col servizio lux-engrammi FERMO (il servizio tiene lo stato in RAM e lo riscriverebbe).

## Prove

- test_togli_ricordi.py (Lux minuscolo): rimasti ricomposti uguali, archi con carica, stato e peso uguali, frasi della
  salienza uguali, blocchi rimessi uguali dal salva_npz dopo, nid non riusato, lapide che sopravvive, rifiuti. VERDE.
- Copia del Lux vero (lux-1.27.0 senza notti/): 905 -> 899 ricordi, 44.679 -> 44.634 archi (45), sal_F 8.185 -> 8.177;
  899 ricomposti uguali, archi dei rimasti identici, Lux con stato aperto, blocchi rimessi uguali, nid nuovo 1066,
  sentinella senza "fuori". 0,6 s.
- test_lux_minuscolo (20 voci identiche), test_lux_immagini, test_qlux_lux, test_fonti_lux_124, test_riconsolida: verdi.

## Produzione (via dell'utente)

1. backup-ruota.sh; 2. systemctl --user stop lux-engrammi (firma-subito aspetta: Aspetta); 3. merge in master;
4. cd engrammi && /data/venv-spacy/bin/python -c "import lux_engrammi as X; print(X.togli_ricordi([908,953,1060,1063,1064,1065]))";
5. systemctl --user start lux-engrammi; /salute; sentinella_lux.py.
Rollback: servizio fermo, rimettere i tre *.pre-togli-<ts> al loro nome, git revert, servizio acceso.

## Stato

14/12: codice, prove e revisione (copia completa per il rollback, rifiuto col servizio acceso, test su stato, rollback e rifiuti) fatti; comando ~/.local/bin/togli-ricordi (engrammi/togli-ricordi.sh).
