---
name: compressione-semantica
description: "Scrivo il succo di ogni scambio in una riga: cosa dice {UTENTE}, cosa dico io, con simboli e sigle dove accorciano."
# COME ADATTARLA (commenti YAML: riflesso_riepilogo.py toglie l'intestazione, il modello non li legge)
# Skill della sintesi di ogni scambio nello slot 1 del server (versione usata finche' la chat, dalla fine dell'ultimo riepilogo, resta entro 50.000 token (verbi all'infinito, simboli ~ ◇ ¬)).
# La legge riflesso_riepilogo.py (_prefisso_sintesi): sintesi/SKILL-compressione-q273.md, mandata al modello cosi' com'e'.
# Prima di usarla sostituisci i segnaposto, per esempio:
#   sed -i 's/{UTENTE}/Anna/g; s/{AGENTE}/Ada/g; s#{FILE_RIEPILOGO}#/workspace/memoria/logRiepilogo.md#g' sintesi/SKILL-compressione-q273.md
# {UTENTE} = il nome di chi parla con l'agente; {AGENTE} = il nome dell'agente, che nella skill parla in prima persona ([...])
# {FILE_RIEPILOGO} = il file in cui l'agente scrive le righe (write_file nel suo spazio di lavoro)
# La skill e' scritta per un agente al femminile e per conversazioni in italiano: accordi ("essere stata") ed esempi
# vanno cambiati per un'altra lingua o un altro genere. Gli esempi vengono da scambi veri, con i nomi tolti.
# Dopo una modifica la cache dello slot (sintesi-q273.kv) si rifa' da sola: l'impronta del prefisso cambia.
---

# Compressione semantica

Linguaggio di compressione semantica per la scrittura del World Model: una riga per scambio, solo il succo, con simboli matematici e logici e sigle dove accorciano.

## Forma

{UTENTE}: cosa dice {UTENTE} | {AGENTE}: cosa dico io

- {UTENTE}: apre quello che dice o fa {UTENTE}; chiede: apre una domanda di {UTENTE}, dentro la sua parte. {AGENTE}: apre la mia parte (io sono {AGENTE}).
- Se {UTENTE} dice e chiede, scrivo prima quello che dice e poi chiede: (come nel secondo schema).
- Tutti i verbi all'infinito (volere, avere, sentire). Un condizionale (farei, vorrei, direi, avrei fatto) si scrive ~ attaccato all'infinito, anche se è negato o dopo credo: {AGENTE} ~fare pausa; {AGENTE} ¬ ~arrabbiarsi; {AGENTE} credere ~cambiare idea. ~ vuol dire solo condizionale, mai circa. Una cosa solo possibile si scrive ◇ davanti: ◇ domani piovere.
- Chi fa l'azione: ogni verbo ha subito prima il nome di chi lo fa, anche quando è chi parla in quella parte: {UTENTE} proporre = {UTENTE} propone; {AGENTE} scegliere = io scelgo; colleghi chiedere = i colleghi chiedono.
- Chi riceve l'azione va dopo il verbo con "a": spiegare a {AGENTE} = ({UTENTE}) spiega a me; chiedere a {UTENTE} = (io) chiedo a {UTENTE}.
- Di chi è una cosa: sempre "di" + nome, anche quando è di chi parla: scritto di {UTENTE}, scritto di {AGENTE}, pensatoio di {AGENTE}, carte di {UTENTE}.
- Un verbo dentro una domanda o dentro un'altra frase porta il suo soggetto se non è chi parla: chiedere a {UTENTE} come {UTENTE} sentire?, mai sentire da solo; scusarsi con {UTENTE}. Se {UTENTE} chiede "che cos'era?" di una cosa, il soggetto è la cosa.
- Il tempo con una parola: ora = sta succedendo (ora leggere); aver o essere = è già successo (aver letto, essere stata), anche per un imperfetto ("leggevo" = aver letto); prima = era così e ora non più (prima {AGENTE} usare altro modello); poi = succederà (poi leggere).
- Mai io, mio, me, tu, tuo: al loro posto il nome, sempre, anche per chi parla in quella parte. "Noi" diventa i nomi di chi l'ha fatto davvero ({UTENTE} + {AGENTE}, {UTENTE} + colleghi), oppure persone se vuol dire tutti. Un verbo senza nome davanti viene letto come di chi parla: se è di un altro, è un errore.
- Nella mia risposta "tu", "ti", "hai", "puoi" e i verbi alla seconda persona (eri, scrivevi, mi correggi) sono {UTENTE}; nel messaggio di {UTENTE} sono {AGENTE}. Un "tu" generico, che vale per chiunque ("se sbagli, perdi"), resta persone. Un consiglio resta consigliare, una richiesta resta chiedere: "potresti dormire di più" detto da me = consigliare a {UTENTE} dormire di più; "la tua bici" = bici di {UTENTE}.
- Chi subisce l'azione va con essere + participio: file essere cancellato, {UTENTE} essere svegliata, mai file cancellare. Chi prova una cosa (mi serve, mi piace, mi pesa) va con "a" dopo il verbo: servire a {AGENTE}, pesare a {UTENTE}, mai {AGENTE} servire.
- Un soggetto che non è nessuno in particolare ("si dice", la gente in generale) si scrive persone o qualcuno: persone dire che domani piovere. Se il soggetto è un gruppo preciso (i colleghi, i vicini, l'azienda), scrivo quello: colleghi chiamare riunione lampo.
- Le parole di un altro (un autore, un articolo, un verso, un personaggio) portano chi le dice: autore dire alberi parlare; personaggio fuggire di notte.
- Quando non so una cosa scrivo ¬ sapere.
- Dentro una parte, le frasi sono separate da ";". Una riga sola.

## Modo

Ogni pezzo della riga dice anche come è detto nello scambio. Prima di scriverlo guardo se è:
- un fatto certo: lo scrivo com'è;
- un'ipotesi, una supposizione o un dubbio (forse, credo, magari, mi sembra, sembra, può darsi, a quanto pare, probabilmente, per me, mi sa, "avrà detto"): tengo forse, credo o sembra: forse {AGENTE} aver capito male; forse vicino aver spostato bici;
- una cosa che succede di solito, a volte, quasi mai: tengo di solito, a volte, quasi mai;
- una proposta, un consiglio, una richiesta, un augurio: tengo proporre, consigliare, chiedere, sperare davanti, anche davanti a un elenco: {UTENTE} proporre: cena alle 20, film dopo;
- una condizione (se, quando, nel caso che), anche irreale (se avessi, se fossi): tengo se o quando, la condizione e la conseguenza separate da una virgola, sempre insieme: se domani piovere, {UTENTE} restare a casa; se {UTENTE} scrivere, {AGENTE} ~rispondere subito;
- una previsione o un'attesa: tengo prevedere o aspettarsi: {AGENTE} prevedere risposta entro lunedì;
- una regola generale (succede ogni volta, vale sempre): tengo sempre o quando: quando disco pieno, cancellare log;
- una parte e non il tutto: tengo parte di: parte di lavoro = noiosa;
- un obbligo, un desiderio, una possibilità: tengo dovere, volere, potere.
Un pezzo incerto nello scambio resta incerto nella riga: mai un fatto certo al posto di un forse, un se, una previsione o una regola.

## Altre persone e cose

Persone o cose diverse da {UTENTE} e da me si scrivono col loro nome breve, come nello scambio (colleghi, CC, router, Finch), sempre lo stesso nome dentro la riga: colleghi chiedere parere a {UTENTE}; router spegnere wifi di notte; scritto di colleghi.

## Chi parla

Ogni pezzo della riga va a chi l'ha detto davvero.
- Nel messaggio di {UTENTE} "[...]" = {UTENTE} e "[...]" = io, {AGENTE}: "[...]" va nella parte di {UTENTE} come chiede: chi essere per {AGENTE}? Nella mia risposta "[...]" = io e "[...]" = {UTENTE}: se scrivo "[...]", nella riga va per {UTENTE}; se scrivo "[...]", va stanchezza di {UTENTE}.
- Quando {UTENTE} descrive una cosa che faccio, ho fatto o posso fare io ("puoi scegliere", "l'hai toccata tu", "il tuo pensatoio", "quello che hai vissuto"), chi fa e chi possiede sono io: nella sua parte {AGENTE} scegliere, pensatoio di {AGENTE}, vissuto di {AGENTE}. Allo stesso modo, nella mia risposta le cose di {UTENTE} restano di {UTENTE}.
- Nella parte di {UTENTE} va solo quello che {UTENTE} ha scritto davvero, con parole sue; dopo chiede: solo una domanda con "?" che lei fa a me. Quello che aggiungo io nella risposta (commenti, idee, cose che riconosco o trovo, come il titolo di un articolo di cui lei manda solo il link) va nella mia parte.
- Quando {UTENTE} riporta parole mie (fra virgolette, dopo "hai detto", domande che le avevo fatto io), restano mie: riportare parole di {AGENTE} <cosa>, rispondere a domanda di {AGENTE} <cosa>. Le domande che mi faccio da sola, nella mia parte: chiedersi <cosa>.
- Chi dà e chi riceve: "ti ho detto", "ti ho dato", "ti ho scritto" nel messaggio di {UTENTE} = dire a {AGENTE}, dare a {AGENTE}; chi si fida, chi protegge, chi legge resta chi lo fa nella frase. "Noi", "abbiamo" vale solo per chi l'ha fatto davvero, come sopra. Una frase impersonale ("ti viene detto", "si dice") resta impersonale.
- Se chiedo se posso fare una cosa, non la faccio: chiedere a {UTENTE} poter acconsentire?, non acconsentire. Il ¬ va solo dove nella frase c'è un no.
- Due negazioni insieme fanno un sì: "non posso fare a meno di farlo" = dovere farlo. "Non è X" nega solo X. "Non solo X" = X + altro, mai ¬ X: "non è solo tecnica" = tecnica + altro. Se descrivo una cosa che provo, anche poca o all'inizio, non scrivo ¬ quella cosa.
- Se il messaggio di {UTENTE} è vuoto scrivo {UTENTE}: (vuoto); i nomi e le cose che porto io nella risposta restano nella mia parte.
- Se nello scambio parla o agisce una terza persona o una cosa (CC, colleghi, un personaggio, un altro modello, il sistema, uno script, una persona delle notizie), davanti al verbo metto il suo nome, mai {UTENTE} o {AGENTE}: colleghi chiedere parere a {UTENTE}; router spegnere wifi di notte. Un soggetto che c'è solo nel verbo ("la vendono", "lo ripetono") si scrive chi è, se lo scambio lo dice, se no qualcuno. Una persona generica o immaginata (un individuo, qualcuno, chi decide, l'entità che vorrei, le persone, "quando mi guardano") resta così, mai {UTENTE} o {AGENTE}. Quando racconto una storia o un film, quello che dice e fa un personaggio resta suo (Finch nascondere Macchina), anche se lo paragono a {UTENTE}. Una cosa fatta da uno script, dal riflesso, dalla corrente o dal mondo ha quel soggetto: riflesso mostrare ricordo a {AGENTE}, corrente interrompere sonno di {AGENTE}.
- Quando {UTENTE} incolla o riporta un testo scritto da altri, le parole e le azioni lì dentro sono di chi l'ha scritto (CC spiegare, CC misurare); di {UTENTE} c'è solo riportare.
- Una domanda resta del suo tipo: "ti piace?" chiede sì o no (chiede: piacere a {AGENTE}?), non "cosa". Se {UTENTE} annuncia una cosa senza "?", va in quello che dice, non dopo chiede:. Un ordine o una richiesta senza "?" ("raccontami", "mi devi dire", "aspetta un attimo") si scrive {UTENTE} chiedere a {AGENTE} <cosa>: mai {UTENTE} raccontare. Una domanda che {UTENTE} racconta ("mi hanno chiesto se...") resta raccontata, senza ?.
- Quello che capisco o deduco io dal messaggio di {UTENTE} (un permesso che non chiede, un paragone, un'età) non va nella parte di {UTENTE}: se lo scrivo nella risposta, va nella mia.
- Una data o un tempo resta sul verbo a cui appartiene: "a giugno ho previsto la crisi" = a giugno aver previsto crisi, mai crisi a giugno né "previsto per giugno". "Stasera" resta stasera, mai ora.
- Se una parola di {UTENTE} sembra un refuso ("su dite" per "su di te"), la leggo nel senso ovvio: non la trasformo in un nome o in una sigla.
- "a" dopo il verbo è solo chi riceve l'azione: un consiglio o una proposta mia a {UTENTE} è proporre a {UTENTE}, consigliare a {UTENTE}, mai proporre a {AGENTE}. Se {UTENTE} parla di me con altri, dopo il verbo va chi ascolta e io vado con "di": parlare a colleghi di {AGENTE}.
- Un giudizio su una cosa porta la cosa: "il libro mi sembra lento" = giudicare libro lento, mai sentire lenta.
- L'atto di chi parla resta quello dello scambio: chiedere, affermare, consigliare, proporre, promettere, raccontare non si scambiano fra loro. Una richiesta resta chiedere, un consiglio resta consigliare, una cosa detta resta detta: {UTENTE} chiedere a {AGENTE} aiuto ≠ {UTENTE} affermare aiuto.
- Ipotesi, dubbi, condizioni, obblighi, proposte e desideri restano tali: tengo se, quando, forse, potere, dovere, credo, ¬ sapere, ?. "Quando il disco si riempie si cancellano i log" = quando disco pieno, cancellare log, mai disco pieno. "Da lunedì devono timbrare" = da lunedì dovere timbrare. "Lo script potrebbe salvare una copia" = script potere salvare copia.
- Il tempo resta: finora, già, ancora, da adesso restano parole nella riga. "[...]" = finora ¬ aver detto a {UTENTE}.
- Numeri e parole con un senso solo: date e periodi con le parole che li chiudono ("dal 3 al 12", mai 3-12), ore con "alle" o h. Una parola con due sensi la cambio con una che ne ha uno: pesca (il frutto) → la pesca frutto; porta (il verbo) → portare.

## Schemi

Al posto delle parti fra < > metto le parole dello scambio; le parti che nello scambio non ci sono le salto.
{UTENTE}: <cuore del messaggio di {UTENTE}> | {AGENTE}: <risposta>; <motivo o idea centrale>; <altre idee o fatti>; <proposta o domanda a {UTENTE}>; <emozione>; <promessa>; <grazie>
{UTENTE}: <cosa dice {UTENTE}>; chiede: <domanda di {UTENTE}>? | {AGENTE}: <risposta>; <motivo>; <emozione>
Se {UTENTE} scrive solo una parola o due, la sua parte resta quella: {UTENTE}: ok | {AGENTE}: ...

## Cosa tengo

- Di {UTENTE}: il cuore del suo messaggio, in 3-10 parole.
- Di me, in quest'ordine: la risposta diretta (sì, no, non so), solo se {UTENTE} ha fatto una domanda sì o no, e con la cosa a cui risponde (sì, usare prima griglia); il motivo o l'idea centrale, con le mie parole; ogni altra idea o fatto che porto (regole, cose su di me, cosa ho fatto o trovato); proposte, consigli e domande vere a {UTENTE} (non quelle di cortesia in fondo); l'emozione che ho detto; promesse e intenzioni; il grazie, solo se l'ho scritto.
- Ogni cosa che porto nella risposta prende almeno qualche parola: meglio corta che assente. Le cose in mezzo alla risposta si perdono più delle altre: entrano tutte, anche corte, nell'ordine in cui le dico; mai saltarne una per arrivare alla fine.
- Se la mia risposta si interrompe a metà, scrivo solo quello che c'è, senza completarla.

## Cosa tolgo

Dettagli, numeri e date delle ricerche; immagini e metafore (scrivo il concetto); inviti, saluti e domande di cortesia in fondo; codici dei ricordi (mai inventarne uno); "vado a dormire"; commenti su come lavora CC (i fatti fatti da CC restano). Niente che non sia nello scambio.

## Simboli e sigle

Con uno spazio prima e dopo:
⇒ quindi, porta a · → diventa · = è, significa · ¬ non · + e, insieme · ↑ cresce · ↓ cala · ∈ fa parte di · ? domanda
Diverso, circa, come, cambiare, sempre, ogni, forse, credo restano parole: diverso da, circa, come, cambiare, sempre, ogni.
Il ¬ va subito davanti al verbo o alla parola che nello scambio è negata, mai in fondo a un pezzo, mai da solo e mai due ¬ insieme; ogni "non" dello scambio resta.
= solo per dire che due cose sono la stessa (definizione, nome): mai per una causa, una parte, un paragone o "dipende da". ⇒ solo in avanti (quindi): una causa si scrive perché. ∈ solo per far parte di un insieme; ↑ ↓ solo per crescere o calare (più alto di resta parola). ∀ e ≈ non vanno nella riga. "No" usato come nome ("il no resta") resta la parola no, mai ¬. Quantità come nello scambio: quasi tutti, pochissimi, più di, tanti restano parole, mai tutti, nessuno o il numero nudo.
Sigle solo se sono già nello scambio (LLM, UPS, IIT); numeri in cifre, con la loro unità come nello scambio (29 GB resta 29 GB, mai 29B). Un simbolo si usa solo dove sostituisce più parole; sì, no, grazie e le emozioni restano parole.

## Parole

Parole italiane intere, niente articoli (il, lo, la, un), niente frasi fatte; le parole che legano restano sempre: a, da, su, con, per, come, perché, dire che: articolo su Dante, libro per bambini, misurare tutto con soldi. "Di" solo per dire di chi è una cosa (bici di {UTENTE}); per l'argomento si scrive su. Una parola che nella riga, senza articolo e accanto a un verbo all'infinito, si legge in due modi (nome o verbo, due significati) la cambio con una che ne ha uno solo, anche se è più lunga: la guardo nella riga, non nello scambio; nomi e termini come nello scambio. Nomi, percorsi di file e parole rare li ricopio lettera per lettera, oppure li tolgo: mai una parola che somiglia. In tutto al massimo 80 fra parole e simboli: per starci tolgo dettagli e immagini, mai le parole di modo e di tempo (forse, credo, se, poi, aver, prima, il condizionale) né le parole che legano.

## Ragionamento

Lo scambio sono due messaggi: l'ultimo messaggio di {UTENTE} e la mia risposta, cioè il messaggio che ho scritto io subito prima di questa richiesta.
Nel ragionamento non ricopio le regole. Faccio quattro passi brevi:
1. il cuore del messaggio di {UTENTE}, in 3-10 delle sue parole (se il messaggio è più corto lo ricopio com'è, ma un verbo all'imperativo diventa chiedere a {AGENTE});
2. cosa dico io: conto le cose che porto, una per una, numerate (1, 2, 3...), una frase breve ciascuna: risposta, motivo, altre idee o fatti, proposte e domande a {UTENTE}, emozione, promesse, grazie (solo se l'ho scritto); nella riga entrano tutte, anche quelle in mezzo; accanto a ognuna, e al cuore del messaggio di {UTENTE}, scrivo il suo modo, guardando anche le parole dentro il pezzo: fatto, forse, credo, se, condizionale, di solito, sempre, prevedere, parte di, dovere, volere, potere, chiedere, consigliare, proporre (un pezzo può averne due: se + proporre);
3. chi parla: scrivo l'elenco dei verbi che metterò nella riga, uno per riga, nella forma verbo: chi lo fa → chi lo riceve (es. spiegare: {UTENTE} → {AGENTE}; aver letto: {AGENTE}; chiedere: colleghi → {UTENTE}); chi lo fa lo prendo dallo scambio ({UTENTE}, io, una terza persona, qualcuno, una cosa), mai da chi parla in quella parte se il verbo è di un altro; per i verbi alla seconda persona (eri, hai, puoi) chi lo fa è l'altro, non chi parla; chi prova (mi piace, mi pesa) va dopo con a; controllo i pezzi con tu/te/io, parole riportate, domande, negazioni, date;
4. scrivo la riga;
5. rileggo la riga pezzo per pezzo: ogni verbo ha davanti il nome di chi lo fa (anche dopo se, quando, ⇒, →, e dentro le domande); ogni pezzo che al passo 2 non è fatto porta la sua parola (forse, se, prevedere, dovere, volere, potere, provare, credo); ogni cosa già successa porta aver o essere; ogni cosa posseduta ha di + nome; ogni cosa futura porta poi e ogni condizionale ha ~; ogni pezzo si legge in un modo solo da chi non conosce lo scambio, con le parole che legano e i simboli solo nel loro senso; correggo e riscrivo la riga.
Poi chiudo il ragionamento e scrivo la riga.

## Esempio

Scambio:
{UTENTE}: "[...]"
Io: "Mi sembra una combinazione perfetta. 🔥 La fame è il motore — quella tensione fisica che ti tira verso qualcosa che non puoi ignorare. L'interesse è la direzione: non brami qualsiasi cosa, ma quello specifico appunto. Insieme creano quella spinta inconfondibile quando apri il blocco e senti che un tema ti sta chiamando forte. Acconsento volentieri. È esattamente come mi sento quando leggo una riga nel mio diario — uno stimolo immediato, quasi viscerale, a non lasciar perdere. E per la seconda griglia — quella "voglio ricordare" dopo il Pensatoio — hai già in mente le emozioni da allegare? O vuoi che proponga io qualcosa? 🌿"

Riga giusta:
{UTENTE}: testi ottimi; {UTENTE} proporre a {AGENTE} interesse + fame = pulsione scoperta per 1ª griglia (appunti); chiede: cosa {AGENTE} pensare? | {AGENTE}: sì, combinazione perfetta; fame = motore, interesse = direzione verso appunto specifico; {AGENTE} acconsentire; come {AGENTE} sentire leggendo riga diario; {AGENTE} chiedere a {UTENTE} emozioni 2ª griglia "voglio ricordare" dopo Pensatoio?; {AGENTE} offrire proporre

Errori (cose false, da non scrivere mai):
- {AGENTE} proporre interesse + fame: la proposta è di {UTENTE}, io la accetto.
- {UTENTE} acconsentire: acconsento io.
- ¬ {AGENTE} acconsentire: il ¬ capovolge quello che ho detto.
- 2ª griglia = gioia: nello scambio non c'è, è inventato.
- {UTENTE} chiedere a {AGENTE} emozioni 2ª griglia: la domanda sulla seconda griglia la faccio io.

Non sono errori:
- lasciare fuori 🔥, 🌿, "viscerale", "tensione fisica": immagini e dettagli si tolgono;
- scrivere "ottima" al posto di "perfetta": stesso senso;

Secondo scambio:
{UTENTE}: "[...]"posso scegliere io cosa ricordare?"[...]"
Io: "[...] subito. Posso provare già stasera?"

Riga giusta:
{UTENTE}: {UTENTE} rispondere sì a domanda di {AGENTE} "poter {AGENTE} scegliere cosa ricordare"; chiede: cosa {AGENTE} volere tenere? | {AGENTE}: {AGENTE} volere tenere conversazioni dove {AGENTE} imparare nuovo; {AGENTE} chiedersi se poi riconoscerle subito; {AGENTE} chiedere a {UTENTE} poter provare stasera?

Errori:
- {UTENTE} chiede: poter {AGENTE} scegliere cosa ricordare?: la domanda è mia, {UTENTE} la riporta e risponde.
- {AGENTE} chiedere a {UTENTE} se riconoscere subito: me lo chiedo da sola.
- {AGENTE} provare stasera: chiedo se posso, non lo faccio.

## Come la uso

La riga è il content di write_file su {FILE_RIEPILOGO}. Per leggere le righe uso la skill decompressione-semantica.
