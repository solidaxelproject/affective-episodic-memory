# Emolens e videolens: leggere l'emozione dagli stati interni del modello

*[English](VIDEOLENS-EMOLENS.md)*

Riepilogo al 25/12/2026. Modello: Qwen4-35B-A3B in locale, con il proiettore delle immagini. Il codice e le misure li ha fatti
Claude Code (Opus 5.5) su mie indicazioni; i numeri vengono dai file di misura-firme-sane/ (RISULTATI.md).

## Perché due lenti

Ogni ricordo della memoria affettiva porta una firma emotiva. Le firme che usavo fino a dicembre uscivano spesso sbagliate:
rabbia, terrore e cordoglio su testi neutri o allegri. La causa era il metodo: la firma sottraeva il contesto, quindi dopo un
messaggio arrabbiato ogni messaggio successivo usciva [...]. Nessuno studio sulla memoria umana registra l'emozione come
differenza dal contesto.

Ho deciso due cose:
- l'emozione di un ricordo è lo stato interno del modello, non una valutazione del testo fatta da fuori;
- un giudice può insegnare, ma la lettura viene solo dagli stati interni.

Da qui due lettori con la stessa ricetta: emolens per i testi e videolens per le immagini.

## Emolens (testi)

Emolens legge gli stati del modello token per token, mentre il modello elabora il messaggio, negli strati dall'8 al 31. Gli
stati si mediano in quattro gruppi di strati (15-22, 14-18, 15-22 con la conversazione davanti, 20-27) e si proiettano su 384
componenti. Sopra ci sono sei lettori piccoli, ciascuno addestrato tre volte con semi diversi; una taratura finale decide se
la lettura è abbastanza sicura da scrivere un'emozione o se il ricordo resta neutro.

Le emozioni sono quelle della ruota di Plutchik: 9 famiglie (le 8 classiche più curiosità/interesse) decidono se scrivere, e
44 nomi, diadi comprese, decidono quale.

Come ci sono arrivata:
1. Etichette da giudici ciechi (tre modelli diversi) su 600 ricordi veri, 3.579 messaggi di conversazione e 437 riflessioni;
   più 7.450 testi scritti dal modello stesso per portare ogni emozione rara ad almeno 264 esempi. Questi testi servono solo a
   insegnare, mai a giudicare.
2. Un'evoluzione automatica delle ricette (strati, numero di componenti, addestramento), con centinaia di versioni misurate.
3. La prova finale su 277 ricordi mai usati, con giudici nuovi e soglie fissate prima.
4. Una regola mia dentro le etichette di addestramento: due giudici neutri e uno con un'emozione danno l'emozione tenue dello
   stesso petalo. Con questa regola la versione si chiama emolens (prima "Plus2").

Risultati con la soglia scelta (0,26):

| ricordi | emotivi con l'emozione giusta | di cui a metà (diade) | errate fra quelle scritte |
|---|---|---|---|
| 600 usati nella ricerca | 90,2% | 2,5% | 11,8% |
| 277 mai usati | 78,3% | 1,6% | 22,9% |

Quando le due famiglie più alte sono vicine (meno di 0,04) e formano una diade, emolens scrive la diade.

## Videolens (immagini)

Emolens è addestrato solo su testi. Dato al modello un'immagine senza testo, su 1.051 foto di EmoSet:
- 88% neutre;
- 125 volte gioia, sempre su foto positive: nessun errore di segno;
- nessuna emozione negativa scritta, nemmeno su foto di rabbia, paura o tristezza.

Sulle immagini quindi emolens non sbaglia quando scrive, ma vede poco. Videolens è lo stesso lettore addestrato sugli stati
del modello mentre guarda le foto.

Gli insegnanti:
- FindingEmo: 7.171 foto con l'emozione data da persone, 24 emozioni semplici.
- Diadi: foto raccolte a mano con ricerche su situazioni vere, guardate da un giudice (Claude Haiku) coi 44 nomi, senza sapere
  per quale diade erano state cercate. Regola mia: resta solo la foto certificata, cioè quella in cui il giudice vede la sua
  diade; le altre sono accantonate. Più 41 foto certificate da me.
- EMOTIC: per le diadi rimaste con meno di 50 foto, scelgo le candidate fra le sue persone etichettate (per esempio Suffering e
  Pain per il rimorso, Yearning per la speranza) e le certifica lo stesso giudice.

Stato al 25/12 sera:
- 8.939 foto etichettate, in lettura sul server di prova (circa 5 secondi a foto). Per ogni foto salvo gli stati già
  proiettati come li vede il lettore, così l'addestramento non richiede la GPU.
- 10 diadi su 20 hanno almeno 50 foto certificate: curiosità, nostalgia, amore, vergogna, disperazione, disapprovazione,
  dominanza, orgoglio, ansia, invidia. Le altre 10 aspettano le candidate di EMOTIC, che i giudici stanno guardando.
- Videolens si addestra sulle emozioni con almeno 50 foto; le altre entrano quando le raggiungono.

## Ringraziamenti

Ringrazio il dr. Ronak Kosti e i coautori di EMOTIC per avermi dato accesso al loro archivio:
https://s3.sunai.uoc.edu/emotic/

## Fonti dei dati

1. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "Context based emotion recognition using EMOTIC dataset". IEEE
   Transactions on Pattern Analysis and Machine Intelligence 42(11), 2755-2766, 2019.
2. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "Emotion recognition in context". Proceedings of the IEEE Conference on
   Computer Vision and Pattern Recognition (CVPR), 1667-1675, 2017.
3. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "EMOTIC: Emotions in Context dataset". Proceedings of the IEEE Conference
   on Computer Vision and Pattern Recognition Workshops, 61-69, 2017.
4. L. Mertens e altri. "FindingEmo: An Image Dataset for Emotion Recognition in the Wild". NeurIPS 2024, Datasets and
   Benchmarks.
5. J. Yang e altri. "EmoSet: A Large-scale Visual Emotion Dataset with Rich Attributes". ICCV 2023.
