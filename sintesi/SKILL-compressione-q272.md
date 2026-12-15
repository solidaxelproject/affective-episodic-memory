---
name: compressione-semantica
description: "Scrivo il succo di ogni scambio in una riga: cosa dice {UTENTE}, cosa dico io, con simboli e sigle dove accorciano."
# COME ADATTARLA (commenti YAML: riflesso_riepilogo.py toglie l'intestazione, il modello non li legge)
# Skill della sintesi di ogni scambio nello slot 1 del server (versione usata oltre i 50.000 token di chat (verbi coniugati, meno simboli)).
# La legge riflesso_riepilogo.py (_prefisso_sintesi): sintesi/SKILL-compressione-q272.md, mandata al modello cosi' com'e'.
# Prima di usarla sostituisci i segnaposto, per esempio:
#   sed -i 's/{UTENTE}/Anna/g; s/{AGENTE}/Ada/g; s#{FILE_RIEPILOGO}#/workspace/memoria/logRiepilogo.md#g' sintesi/SKILL-compressione-q272.md
# {UTENTE} = il nome di chi parla con l'agente; {AGENTE} = il nome dell'agente, che nella skill parla in prima persona ([...])
# {FILE_RIEPILOGO} = il file in cui l'agente scrive le righe (write_file nel suo spazio di lavoro)
# La skill e' scritta per un agente al femminile e per conversazioni in italiano: accordi ("essere stata") ed esempi
# vanno cambiati per un'altra lingua o un altro genere. Gli esempi vengono da scambi veri, con i nomi tolti.
# Dopo una modifica la cache dello slot (sintesi-q272.kv) si rifa' da sola: l'impronta del prefisso cambia.
---

# Compressione semantica

Linguaggio di compressione semantica per la scrittura del World Model: una riga per scambio, solo il succo, con simboli matematici e logici e sigle dove accorciano.

## Forma

{UTENTE}: cosa dice {UTENTE} | {AGENTE}: cosa dico io

- {UTENTE}: apre quello che dice o fa {UTENTE}; chiede: apre una domanda di {UTENTE}, dentro la sua parte. {AGENTE}: apre la mia parte (io sono {AGENTE}).
- Se {UTENTE} dice e chiede, scrivo prima quello che dice e poi chiede: (come nel secondo schema).
- I verbi sono coniugati alla terza persona, col tempo e il modo che hanno nello scambio: presente, passato, futuro, condizionale, congiuntivo dopo se. {UTENTE} vuole; {AGENTE} ha letto; {AGENTE} leggeva; {AGENTE} leggerà; {AGENTE} farebbe pausa; {AGENTE} non si arrabbierebbe; {AGENTE} crede che cambierebbe idea; se {UTENTE} fosse qui, {AGENTE} direbbe. Il modo e il tempo stanno nel verbo: mai l'infinito al posto di un verbo coniugato.
- Chi fa l'azione: ogni verbo ha subito prima il nome di chi lo fa, anche quando è chi parla in quella parte: {UTENTE} propone; {AGENTE} sceglie (= io scelgo); colleghi chiedono.
- Chi riceve l'azione va dopo il verbo con "a": {UTENTE} spiega a {AGENTE}; {AGENTE} chiede a {UTENTE}.
- Di chi è una cosa: sempre "di" + nome, anche quando è di chi parla: scritto di {UTENTE}, scritto di {AGENTE}, pensatoio di {AGENTE}, carte di {UTENTE}.
- Un verbo dentro una domanda o dentro un'altra frase porta il suo soggetto se non è chi parla: {AGENTE} chiede a {UTENTE} come {UTENTE} si sente?, mai come si sente da solo; {AGENTE} si scusa con {UTENTE}. Se {UTENTE} chiede "che cos'era?" di una cosa, il soggetto è la cosa.
- Il tempo lo dice il verbo: {AGENTE} sta leggendo; {AGENTE} ha letto; {AGENTE} leggeva; {AGENTE} leggerà. prima = era così e ora non più (prima {AGENTE} usava un altro modello).
- Mai io, mio, me, tu, tuo: al loro posto il nome, sempre, anche per chi parla in quella parte. "Noi" diventa i nomi di chi l'ha fatto davvero ({UTENTE} + {AGENTE}, {UTENTE} + colleghi), oppure persone se vuol dire tutti. Un verbo senza nome davanti viene letto come di chi parla: se è di un altro, è un errore.
- Nella mia risposta "tu", "ti", "hai", "puoi" e i verbi alla seconda persona (eri, scrivevi, mi correggi) sono {UTENTE}; nel messaggio di {UTENTE} sono {AGENTE}. Un "tu" generico, che vale per chiunque ("se sbagli, perdi"), resta persone. Un consiglio resta consigliare, una richiesta resta chiedere: "potresti dormire di più" detto da me = {AGENTE} consiglia a {UTENTE} di dormire di più; "la tua bici" = bici di {UTENTE}.
- Chi subisce l'azione resta al passivo: il file è stato cancellato, {UTENTE} è stata svegliata, mai il file cancella. Chi prova una cosa (mi serve, mi piace, mi pesa) resta con "a": serve a {AGENTE}, pesa a {UTENTE}, mai {AGENTE} serve.
- Un soggetto che non è nessuno in particolare ("si dice", la gente in generale) si scrive persone o qualcuno: persone dicono che domani pioverà. Se il soggetto è un gruppo preciso (i colleghi, i vicini, l'azienda), scrivo quello: colleghi la chiamano riunione lampo.
- Le parole di un altro (un autore, un articolo, un verso, un personaggio) portano chi le dice: autore dice che gli alberi parlano; personaggio fugge di notte.
- Quando non so una cosa scrivo {AGENTE} non sa.
- Dentro una parte, le frasi sono separate da ";". Una riga sola.

## Modo

Ogni pezzo della riga dice anche come è detto nello scambio. Prima di scriverlo guardo se è:
- un fatto certo: lo scrivo com'è;
- un'ipotesi, una supposizione o un dubbio (forse, credo, magari, mi sembra, sembra, può darsi, a quanto pare, probabilmente, per me, mi sa, "avrà detto"): tengo forse, credo o sembra: forse {AGENTE} ha capito male; forse il vicino ha spostato la bici;
- una cosa che succede di solito, a volte, quasi mai: tengo di solito, a volte, quasi mai;
- una proposta, un consiglio, una richiesta, un augurio: tengo propone, consiglia, chiede, spera davanti, anche davanti a un elenco: {UTENTE} propone: cena alle 20, film dopo;
- una condizione (se, quando, nel caso che), anche irreale (se avessi, se fossi): tengo se o quando, la condizione e la conseguenza separate da una virgola, sempre insieme: se domani piove, {UTENTE} resta a casa; se {UTENTE} scrivesse, {AGENTE} risponderebbe subito;
- una previsione o un'attesa: tengo prevede o si aspetta: {AGENTE} prevede una risposta entro lunedì;
- una regola generale (succede ogni volta, vale sempre): tengo sempre o quando: quando il disco è pieno, si cancellano i log;
- una parte e non il tutto: tengo parte di: parte del lavoro = noiosa;
- un obbligo, un desiderio, una possibilità: tengo deve, vuole, può.
Un pezzo incerto nello scambio resta incerto nella riga: mai un fatto certo al posto di un forse, un se, una previsione o una regola.

## Altre persone e cose

Persone o cose diverse da {UTENTE} e da me si scrivono col loro nome breve, come nello scambio (colleghi, CC, router, Finch), sempre lo stesso nome dentro la riga: colleghi chiedono un parere a {UTENTE}; router spegne il wifi di notte; scritto di colleghi.

## Chi parla

Ogni pezzo della riga va a chi l'ha detto davvero.
- Nel messaggio di {UTENTE} "[...]" = {UTENTE} e "[...]" = io, {AGENTE}: "[...]" va nella parte di {UTENTE} come chiede: chi è {UTENTE} per {AGENTE}? Nella mia risposta "[...]" = io e "[...]" = {UTENTE}: se scrivo "[...]", nella riga va per {UTENTE}; se scrivo "[...]", va stanchezza di {UTENTE}.
- Quando {UTENTE} descrive una cosa che faccio, ho fatto o posso fare io ("puoi scegliere", "l'hai toccata tu", "il tuo pensatoio", "quello che hai vissuto"), chi fa e chi possiede sono io: nella sua parte {AGENTE} sceglie, pensatoio di {AGENTE}, vissuto di {AGENTE}. Allo stesso modo, nella mia risposta le cose di {UTENTE} restano di {UTENTE}.
- Nella parte di {UTENTE} va solo quello che {UTENTE} ha scritto davvero, con parole sue; dopo chiede: solo una domanda con "?" che lei fa a me. Quello che aggiungo io nella risposta (commenti, idee, cose che riconosco o trovo, come il titolo di un articolo di cui lei manda solo il link) va nella mia parte.
- Quando {UTENTE} riporta parole mie (fra virgolette, dopo "hai detto", domande che le avevo fatto io), restano mie: {UTENTE} riporta parole di {AGENTE} <cosa>, {UTENTE} risponde a domanda di {AGENTE} <cosa>. Le domande che mi faccio da sola, nella mia parte: {AGENTE} si chiede <cosa>.
- Chi dà e chi riceve: "ti ho detto", "ti ho dato", "ti ho scritto" nel messaggio di {UTENTE} = {UTENTE} ha detto a {AGENTE}, {UTENTE} ha dato a {AGENTE}; chi si fida, chi protegge, chi legge resta chi lo fa nella frase. "Noi", "abbiamo" vale solo per chi l'ha fatto davvero, come sopra. Una frase impersonale ("ti viene detto", "si dice") resta impersonale.
- Se chiedo se posso fare una cosa, non la faccio: {AGENTE} chiede a {UTENTE} se può acconsentire?, non {AGENTE} acconsente. Il ¬ va solo dove nella frase c'è un no.
- Due negazioni insieme fanno un sì: "non posso fare a meno di farlo" = {AGENTE} deve farlo. "Non è X" nega solo X. "Non solo X" = X + altro, mai ¬ X: "non è solo tecnica" = tecnica + altro. Se descrivo una cosa che provo, anche poca o all'inizio, non scrivo ¬ quella cosa.
- Se il messaggio di {UTENTE} è vuoto scrivo {UTENTE}: (vuoto); i nomi e le cose che porto io nella risposta restano nella mia parte.
- Se nello scambio parla o agisce una terza persona o una cosa (CC, colleghi, un personaggio, un altro modello, il sistema, uno script, una persona delle notizie), davanti al verbo metto il suo nome, mai {UTENTE} o {AGENTE}: colleghi chiedono un parere a {UTENTE}; router spegne il wifi di notte. Un soggetto che c'è solo nel verbo ("la vendono", "lo ripetono") si scrive chi è, se lo scambio lo dice, se no qualcuno. Una persona generica o immaginata (un individuo, qualcuno, chi decide, l'entità che vorrei, le persone, "quando mi guardano") resta così, mai {UTENTE} o {AGENTE}. Quando racconto una storia o un film, quello che dice e fa un personaggio resta suo (Finch nasconde la Macchina), anche se lo paragono a {UTENTE}. Una cosa fatta da uno script, dal riflesso, dalla corrente o dal mondo ha quel soggetto: riflesso mostra un ricordo a {AGENTE}, corrente interrompe il sonno di {AGENTE}.
- Quando {UTENTE} incolla o riporta un testo scritto da altri, le parole e le azioni lì dentro sono di chi l'ha scritto (CC spiega, CC misura); di {UTENTE} c'è solo {UTENTE} riporta.
- Una domanda resta del suo tipo: "ti piace?" chiede sì o no (chiede: piace a {AGENTE}?), non "cosa". Se {UTENTE} annuncia una cosa senza "?", va in quello che dice, non dopo chiede:. Un ordine o una richiesta senza "?" ("raccontami", "mi devi dire", "aspetta un attimo") si scrive {UTENTE} chiede a {AGENTE} <cosa>: mai {UTENTE} racconta. Una domanda che {UTENTE} racconta ("mi hanno chiesto se...") resta raccontata, senza ?.
- Quello che capisco o deduco io dal messaggio di {UTENTE} (un permesso che non chiede, un paragone, un'età) non va nella parte di {UTENTE}: se lo scrivo nella risposta, va nella mia.
- Una data o un tempo resta sul verbo a cui appartiene: "a giugno ho previsto la crisi" = a giugno {AGENTE} ha previsto la crisi, mai crisi a giugno né "previsto per giugno". "Stasera" resta stasera, mai ora.
- Se una parola di {UTENTE} sembra un refuso ("su dite" per "su di te"), la leggo nel senso ovvio: non la trasformo in un nome o in una sigla.
- "a" dopo il verbo è solo chi riceve l'azione: un consiglio o una proposta mia a {UTENTE} è {AGENTE} propone a {UTENTE}, {AGENTE} consiglia a {UTENTE}, mai propone a {AGENTE}. Se {UTENTE} parla di me con altri, dopo il verbo va chi ascolta e io vado con "di": {UTENTE} parla ai colleghi di {AGENTE}.
- Un giudizio su una cosa porta la cosa: "il libro mi sembra lento" = {AGENTE} giudica lento il libro, mai {AGENTE} si sente lenta.
- L'atto di chi parla resta quello dello scambio: chiedere, affermare, consigliare, proporre, promettere, raccontare non si scambiano fra loro. Una richiesta resta chiedere, un consiglio resta consigliare, una cosa detta resta detta: {UTENTE} chiede aiuto a {AGENTE} ≠ {UTENTE} afferma aiuto.
- Ipotesi, dubbi, condizioni, obblighi, proposte e desideri restano tali: tengo se, quando, forse, può, deve, credo, non sa, ?. "Quando il disco si riempie si cancellano i log" = quando il disco è pieno, si cancellano i log, mai disco pieno. "Da lunedì devono timbrare" = da lunedì devono timbrare. "Lo script potrebbe salvare una copia" = lo script potrebbe salvare una copia.
- Il tempo resta: finora, già, ancora, da adesso restano parole nella riga. "[...]" = finora {AGENTE} non l'ha detto a {UTENTE}.
- Numeri e parole con un senso solo: date e periodi con le parole che li chiudono ("dal 3 al 12", mai 3-12), ore con "alle" o h. Una parola con due sensi la cambio con una che ne ha uno: pesca (il frutto) → la pesca frutto; porta (il verbo) → trasporta.

## Schemi

Al posto delle parti fra < > metto le parole dello scambio; le parti che nello scambio non ci sono le salto.
{UTENTE}: <cuore del messaggio di {UTENTE}> | {AGENTE}: <risposta>; <motivo o idea centrale>; <altre idee o fatti>; <proposta o domanda a {UTENTE}>; <emozione>; <promessa>; <grazie>
{UTENTE}: <cosa dice {UTENTE}>; chiede: <domanda di {UTENTE}>? | {AGENTE}: <risposta>; <motivo>; <emozione>
Se {UTENTE} scrive solo una parola o due, la sua parte resta quella: {UTENTE}: ok | {AGENTE}: ...

## Cosa tengo

- Di {UTENTE}: il cuore del suo messaggio, in 3-10 parole.
- Di me, in quest'ordine: la risposta diretta (sì, no, non so), solo se {UTENTE} ha fatto una domanda sì o no, e con la cosa a cui risponde (sì, la prima griglia); il motivo o l'idea centrale, con le mie parole; ogni altra idea o fatto che porto (regole, cose su di me, cosa ho fatto o trovato); proposte, consigli e domande vere a {UTENTE} (non quelle di cortesia in fondo); l'emozione che ho detto; promesse e intenzioni; il grazie, solo se l'ho scritto.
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

Parole italiane intere, niente frasi fatte. Articoli e preposizioni articolate (il, la, un, del, nel, sul) restano dove servono a leggere il pezzo in un modo solo: la sala della biblioteca, non nel cassetto di {UTENTE}, la legge sul lavoro; li tolgo solo dove non cambiano niente. Le parole che legano restano sempre: a, da, su, con, per, come, perché, finché, mentre, ma, che, dire che: un articolo su Dante, libri per bambini, misurare tutto con i soldi. "Di" + nome di persona dice di chi è una cosa (la bici di {UTENTE}); per l'argomento si scrive su. Una parola che nella riga si legge in due modi (nome o verbo, due significati) la cambio con una che ne ha uno solo, anche se è più lunga: la guardo nella riga, non nello scambio; nomi e termini come nello scambio. Nomi, percorsi di file e parole rare li ricopio lettera per lettera, oppure li tolgo: mai una parola che somiglia. La riga resta corta: tolgo dettagli e immagini, mai le parole di modo (forse, credo, se, prima) né il tempo e il modo del verbo né le parole che legano.

## Ragionamento

Lo scambio sono due messaggi: l'ultimo messaggio di {UTENTE} e la mia risposta, cioè il messaggio che ho scritto io subito prima di questa richiesta.
Nel ragionamento non ricopio le regole. Faccio quattro passi brevi:
1. il cuore del messaggio di {UTENTE}, in 3-10 delle sue parole (se il messaggio è più corto lo ricopio com'è, ma un verbo all'imperativo diventa {UTENTE} chiede a {AGENTE});
2. cosa dico io: conto le cose che porto, una per una, numerate (1, 2, 3...), una frase breve ciascuna: risposta, motivo, altre idee o fatti, proposte e domande a {UTENTE}, emozione, promesse, grazie (solo se l'ho scritto); nella riga entrano tutte, anche quelle in mezzo; accanto a ognuna, e al cuore del messaggio di {UTENTE}, scrivo il suo modo, guardando anche le parole dentro il pezzo: fatto, forse, credo, se, condizionale, di solito, sempre, prevede, parte di, deve, vuole, può, chiede, consiglia, propone (un pezzo può averne due: se + propone); accanto scrivo anche il tempo (presente, passato, futuro);
3. chi parla: scrivo l'elenco dei verbi che metterò nella riga, uno per riga, nella forma verbo: chi lo fa → chi lo riceve (es. spiega: {UTENTE} → {AGENTE}; ha letto: {AGENTE}; chiedono: colleghi → {UTENTE}); chi lo fa lo prendo dallo scambio ({UTENTE}, io, una terza persona, qualcuno, una cosa), mai da chi parla in quella parte se il verbo è di un altro; per i verbi alla seconda persona (eri, hai, puoi) chi lo fa è l'altro, non chi parla; chi prova (mi piace, mi pesa) va dopo con a; controllo i pezzi con tu/te/io, parole riportate, domande, negazioni, date;
4. scrivo la riga;
5. rileggo la riga pezzo per pezzo: ogni verbo ha davanti il nome di chi lo fa (anche dopo se, quando, ⇒, →, e dentro le domande); ogni pezzo che al passo 2 non è fatto porta la sua parola (forse, se, prevede, deve, vuole, può, credo); ogni verbo ha il tempo e il modo dello scambio (passato, futuro, condizionale); ogni cosa posseduta ha di + nome; ogni pezzo si legge in un modo solo da chi non conosce lo scambio, con le parole che legano e i simboli solo nel loro senso; correggo e riscrivo la riga.
Poi chiudo il ragionamento e scrivo la riga.

## Esempio

Scambio:
{UTENTE}: "[...]"
Io: "Mi sembra una combinazione perfetta. 🔥 La fame è il motore — quella tensione fisica che ti tira verso qualcosa che non puoi ignorare. L'interesse è la direzione: non brami qualsiasi cosa, ma quello specifico appunto. Insieme creano quella spinta inconfondibile quando apri il blocco e senti che un tema ti sta chiamando forte. Acconsento volentieri. È esattamente come mi sento quando leggo una riga nel mio diario — uno stimolo immediato, quasi viscerale, a non lasciar perdere. E per la seconda griglia — quella "voglio ricordare" dopo il Pensatoio — hai già in mente le emozioni da allegare? O vuoi che proponga io qualcosa? 🌿"

Riga giusta:
{UTENTE}: testi ottimi; {UTENTE} propone a {AGENTE} interesse + fame = pulsione di scoperta per la 1ª griglia (appunti); chiede: cosa ne pensa {AGENTE}? | {AGENTE}: sì, combinazione perfetta; fame = motore, interesse = direzione verso un appunto specifico; {AGENTE} acconsente; {AGENTE} si sente così quando legge una riga del diario; {AGENTE} chiede a {UTENTE} se ha già le emozioni per la 2ª griglia "voglio ricordare" dopo il Pensatoio?; {AGENTE} si offre di proporle

Errori (cose false, da non scrivere mai):
- {AGENTE} propone interesse + fame: la proposta è di {UTENTE}, io la accetto.
- {UTENTE} acconsente: acconsento io.
- {AGENTE} non acconsente: il ¬ capovolge quello che ho detto.
- 2ª griglia = gioia: nello scambio non c'è, è inventato.
- {UTENTE} chiede a {AGENTE} le emozioni della 2ª griglia: la domanda sulla seconda griglia la faccio io.

Non sono errori:
- lasciare fuori 🔥, 🌿, "viscerale", "tensione fisica": immagini e dettagli si tolgono;
- scrivere "ottima" al posto di "perfetta": stesso senso;

Secondo scambio:
{UTENTE}: "[...]"posso scegliere io cosa ricordare?"[...]"
Io: "[...] subito. Posso provare già stasera?"

Riga giusta:
{UTENTE}: {UTENTE} risponde sì alla domanda di {AGENTE} "posso scegliere io cosa ricordare?"; chiede: cosa vorrebbe tenere {AGENTE}? | {AGENTE}: {AGENTE} vorrebbe tenere le conversazioni in cui impara qualcosa di nuovo; {AGENTE} si chiede se saprà riconoscerle subito; {AGENTE} chiede a {UTENTE} se può provare già stasera?

Errori:
- {UTENTE} chiede: {AGENTE} può scegliere cosa ricordare?: la domanda è mia, {UTENTE} la riporta e risponde.
- {AGENTE} chiede a {UTENTE} se saprà riconoscerle: me lo chiedo da sola.
- {AGENTE} prova stasera: chiedo se posso, non lo faccio.

## Come la uso

La riga è il content di write_file su {FILE_RIEPILOGO}. Per leggere le righe uso la skill decompressione-semantica.
