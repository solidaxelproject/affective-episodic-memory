# Ristrutturazione della lettura delle attivazioni emotive nello spazio latente

*[English](RISTRUTTURAZIONE-LETTURA-EMOTIVA.md)*

Dicembre 2026. Modello: Qwen4-35B-A3B in locale. Il codice e le misure li ha fatti Claude Code (Opus 5.5) su mie indicazioni.

## Cosa ho osservato

A metà dicembre ho visto un progressivo "avvelenamento" del Lux: i ricordi si stavano contaminando con firme emotive
scorrelate dal loro contenuto. Rabbia, terrore e cordoglio comparivano su testi neutri o allegri, e da lì passavano ad altri
ricordi. Cercando la causa ne ho trovate cinque, tutte nello stesso punto: il modo in cui la firma di un ricordo veniva letta e
poi usata.

1. **La firma sottraeva il contesto.** L'emozione di un messaggio era lo stato del messaggio letto nel contesto della giornata,
   meno lo stato del contesto. Dopo una conversazione arrabbiata ogni messaggio successivo usciva [...], dopo una gioia una
   vincita usciva "paura". Nessuno studio sulla memoria umana registra l'emozione come differenza dal contesto: nei modelli del
   richiamo tarati su dati umani (CMR3, eCMR) l'emozione dell'evento e l'umore del contesto sono due cose separate, e l'umore
   sposta poco l'emozione dell'evento.
2. **La firma di un engramma era la media di tutti i ricordi che lo contengono.** Una parola comune sta in centinaia di ricordi
   e ne portava le emozioni mescolate.
3. **La dose del vettore emotivo veniva dagli engrammi**, quindi anche dagli altri ricordi.
4. **La guida della ricombinazione prendeva l'emozione dall'engramma** e non dal ricordo mostrato.
5. **Di notte due ricordi affiorati insieme si avvicinavano**, in tutte e due le direzioni e sempre: una firma sbagliata si
   spargeva.

## I principi

Ho deciso di rifattorizzare il funzionamento del richiamo, delle firme dei ricordi e del riconsolidamento mnemonico partendo da
quattro principi:
- l'emozione di un ricordo è lo stato interno del modello quando lo vive, non una valutazione del testo fatta da fuori;
- un giudice può insegnare a leggere, ma la lettura viene solo dagli stati interni;
- meglio un ricordo senza emozione che uno con l'emozione sbagliata;
- l'emozione di un ricordo viene dal suo episodio, non dagli altri ricordi che condividono le sue parole.

## La lettura nuova

Prima ho cercato un lettore migliore degli stati interni. Ho provato le sonde lineari, la lente di Jacobi senza addestramento
(Gurnee, Lindsey, Sofroniew et al. 2026) e infine un lettore addestrato che legge gli stati token per token, con un'evoluzione automatica delle
ricette e giudici ciechi come insegnanti. Il risultato si chiama emolens. Sui ricordi emotivi trova l'emozione giusta nel
90,2% dei casi sui 600 usati nella ricerca e nel 78,3% su 277 mai visti. I dettagli, e videolens, la stessa lettura per le
immagini, sono in [VIDEOLENS-EMOLENS.it.md](VIDEOLENS-EMOLENS.it.md).

## Cosa cambia nel Lux

- **Nascita.** Emolens legge il messaggio a turno chiuso, dentro il server del modello. Sotto la soglia (0,26) il ricordo nasce
  neutro, senza vettore emotivo.
- **Salienza.** Quanto un messaggio merita di diventare ricordo dipende dalla sua intensità emotiva: uno meno la probabilità
  che sia neutro (McGaugh 2004). Le soglie sono ritarate perché diventi ricordo la stessa quota di messaggi di prima.
- **Archi.** Ogni arco porta le probabilità delle 9 famiglie (le 8 di Plutchik più curiosità/interesse). Un ricordo neutro
  tiene le sue probabilità deboli come tono, senza emozione dominante.
- **Forza.** La dose del vettore emotivo di un ricordo si calcola solo dalle cariche del ricordo stesso, che nascono, sbiadiscono
  e si riconsolidano con lui (Dolcos, LaBar e Cabeza 2005; Walker e Skowronski 2009; Nader 2000). Niente più soglia fissa:
  decide emolens se il ricordo è emotivo.
- **Una sola misura.** Omeostato, avatar, via emotiva del richiamo e umore di base del riconsolidamento passano alle stesse 9
  famiglie. Anche la risposta dell'agente si legge con emolens.
- **Notte.** L'avvicinamento fra ricordi affiorati insieme va in una sola direzione, come il condizionamento valutativo
  (De Houwer 2001): si muove solo un ricordo neutro verso un ricordo di emozione sicura. Il ricordo emotivo non cambia, e due
  ricordi emotivi non si mescolano: cambiano solo col riconsolidamento. Un ricordo che torna in mente mentre si è arrabbiati non
  si colora della rabbia.
- **Ricordi già nati.** Tutti i ricordi del Lux vengono rifirmati con emolens; le firme vecchie restano conservate accanto.

## Stato

Dicembre 2026: progetto completo, decisioni prese, codice di produzione non ancora toccato. Restano aperte la firma delle foto
(videolens in addestramento) e la pulizia dei danni già fatti dall'avvelenamento.

## Fonti

1. Dolcos F., LaBar K. S., Cabeza R. (2005). Remembering one year later: role of the amygdala and the medial temporal lobe
   memory system in retrieving emotional memories. PNAS 102(7), 2626-2631.
2. Walker W. R., Skowronski J. J. (2009). The fading affect bias: but what the hell is it for? Applied Cognitive Psychology
   23(8), 1122-1136.
3. Nader K., Schafe G. E., LeDoux J. E. (2000). Fear memories require protein synthesis in the amygdala for reconsolidation
   after retrieval. Nature 406, 722-726.
4. De Houwer J., Thomas S., Baeyens F. (2001). Association learning of likes and dislikes: a review of 25 years of research on
   human evaluative conditioning. Psychological Bulletin 127(6), 853-869.
5. McGaugh J. L. (2004). The amygdala modulates the consolidation of memories of emotionally arousing experiences. Annual
   Review of Neuroscience 27, 1-28.
6. Talmi D., Lohnas L. J., Daw N. D. (2019). A retrieved context model of the emotional modulation of memory. Psychological
   Review 126(4), 455-485. (eCMR)
7. Cohen R. T., Kahana M. J. (2022). A memory-based theory of emotional disorders. Psychological Review 129(4), 742-776. (CMR3)
8. Gurnee W., Lindsey J., Sofroniew N. et al. (2026). Verbalizable Representations Form a Global Workspace in Language Models.
   Anthropic, https://transformer-circuits.pub/2026/workspace
