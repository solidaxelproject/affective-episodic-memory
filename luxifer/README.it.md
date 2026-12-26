# luxifer: le patch di llama.cpp su cui gira l'agente

*[English](README.md)*

luxifer è llama.cpp con quello che serve alla memoria dell'agente: vettori di steering nel forward, lettura degli
stati nascosti, checkpoint con nome e in posizioni scelte, immagini lette dal modello. Sono 17 commit sopra una
versione precisa di llama.cpp, qui come patch.

## Versione di llama.cpp

Le patch partono dalla build **b12974** di llama.cpp, commit `72a780e6a6b5e64aee96379f67765760003d7948`
(3 dicembre 2026). Su un'altra versione non sono provate e possono non applicarsi.

## Applicarle

```bash
git clone https://github.com/ggml-org/llama.cpp luxifer
cd luxifer
git checkout -b luxifer b12974
git am /percorso/di/questo/repo/luxifer/patches/*.patch
```

`git am` tiene autore e messaggio di ogni commit. Per applicarle senza creare commit:
`git apply /percorso/.../luxifer/patches/*.patch`.

Verificato il 15/12/2026: le 12 patch si applicano su b12974 pulito, e il codice risultante è quello in produzione,
a parte i commenti anonimizzati.

## Compilarla

Come llama.cpp. Le opzioni usate per l'agente, su una RTX 5060 Ti (architettura CUDA 12.0):

```bash
cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=120 -DGGML_NATIVE=ON -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release -j
```

## Cosa aggiungono

| Patch | Cosa |
|---|---|
| 0001 | Il nucleo, portato da luxifer v3: steering con vettori relativi alla norma dello stato e acceso solo durante il ragionamento; rotta `/lux-read` per leggere gli stati nascosti; checkpoint protetti con un nome (`checkpoint_tag`) salvati insieme allo slot; checkpoint in posizioni chieste dalla richiesta (`checkpoint_at`); agganci per Qwen4 (`qwen4exp`) |
| 0002 | Il vettore si spegne a fine ragionamento anche con i token accettati dalla bozza MTP |
| 0003 | `/lux-read` con `"stato": "intero"`: le quattro correnti del residuo di Qwen4 intere, invece della media |
| 0004 | Correzioni della revisione: stati letti solo in `/lux-read` (in generazione occupavano ~840 MB), nome dei checkpoint al massimo 64 byte |
| 0005 | Su Qwen4 il vettore di uno strato può essere largo quanto tutte le correnti (una parte per corrente); un vettore normale va uguale su ognuna |
| 0006-0011 | Immagini: impronta SHA-256 dei pixel, vettori dell'encoder salvati a 8 bit e riusati, `/lux-read` che legge lo stato davanti a un'immagine (`immagine`, `prima`), vettori rifatti se cambia il proiettore |
| 0012 | Un `<think>` mai chiuso a fine generazione, senza testo e senza strumenti, diventa la risposta: Qwen4 a volte risponde senza chiudere il ragionamento e l'agente vedeva una risposta vuota |
| 0013-0017 | Solo per la ricerca, non usate dall'agente in produzione: `/lux-read` scrive uno stato dato (`"patch"`) in uno o più strati, intero o relativo alla norma come un vettore di steering, e legge con davanti una finestra di token esatti (`"token_prima"`), i segni del template (`"speciali"`) e solo le ultime righe (`"ultimi"`). Servono alla prova dell'etichetta sul volto riconosciuto (sezione 5 della pagina della lente). Verificate il 19/12/2026 in fila alle 12 su b12974 |

## Le rotte nuove

- `POST /control-vector`: `{"layers": {"25": [...], "31": [...]}}` oppure `{"vector": [...], "il_start": a,
  "il_end": b}`, con `"scale"`, `"relative": true` (h += rms(h) * dir per token) e `"clear": true` per spegnerlo.
  Gli strati sono quelli di llama.cpp, contati da 0; lo strato 0 non si può toccare.
- `POST /lux-read`: `{"content": "...", "layer": 34}` oppure `"layers": [...]`, con `"stato": "media" | "intero"`,
  `"per_token"`, `"immagine"` (base64) e `"prima"` (il testo che precede l'immagine). Torna gli stati nascosti, senza
  generare. Con le patch 0013-0017 anche `"patch"`: `[{"layer": L, "stato": [...], "modo": "relativo"}]`,
  `"token_prima"`, `"speciali"` e `"ultimi"`.
- In `/completion`: `"checkpoint_tag": "nome"` (l'ultimo checkpoint della richiesta prende quel nome e non viene buttato
  per far posto) e `"checkpoint_at": [posizioni]` (checkpoint esattamente in quelle posizioni, in token).

Come li usa l'agente: [la gestione della cache KV](../KV-CACHE.it.md), `steering.py`, `riflesso_vettore.py`,
`riflesso_riepilogo.py`.

## Il server dell'agente

Le opzioni con cui gira, oltre a modello, bozza MTP, proiettore e campionamento:

```
-np 2 --kv-unified --no-cache-idle-slots -c 113000 --slot-save-path /dev/shm/agente-kv
--ctx-checkpoints 8 --checkpoint-min-step 0 --flash-attn on
--n-cpu-moe 40 --moe-cache-mib 3584 --moe-cache-cpu-share 0.95 --no-mmproj-offload
```

Due slot (conversazione e sintesi di servizio), cache salvate in RAM, 8 checkpoint per slot. Le variabili
`LUX_IMG_TMP` e `LUX_IMG_ARCHIVIO` dicono dove tenere i vettori delle immagini (area temporanea e archivio).

## Licenza

Le patch sono distribuite con la stessa licenza MIT di llama.cpp.
