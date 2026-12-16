# riflesso_taratura.py: 1.28.0 (PIANO-1.28-RESCORLA-WAGNER, D7 dell'utente 16/12): la taratura della soglia del
# riconsolidamento. Il riflesso tiene l'ultimo turno finale della chat; la notturna (POST /taratura) lo fa rigenerare
# piu' volte nello slot della chat, dalla cache gia' pronta, con lo stesso vettore del ricordo se c'era.
import json
import os
import time

import ponte
import steering
import riflesso_stato as S
import riflesso_comune as C
import riflesso_cache as CA
import riflesso_vettore as VT

NOME = "taratura-ultimo.json"   # revisione 16/12: fuori dal workspace dell'agente; in RAM come le cache (riavvio = prefisso perso)


def _file():
    """nella cartella delle cache di adesso (i test la spostano in una temporanea)"""
    return CA.KV_RAM / NOME
SCADENZA = 500    # secondi: dopo, niente rigenerazioni nuove (+ una da al massimo 900 s: entro i 1500 della notturna)


class Occupato(Exception):
    """la chat o il pensatoio stanno usando lo slot: la taratura si ferma (la notte dopo ci riprova)"""


def salva(flusso, ultimo, esito, corpo, vettore, arrivo):
    """a fine turno (stesse condizioni della lettura della risposta, riflesso_via_emotiva._leggi_risposta): il corpo
    inoltrato SENZA vettore, [emozione, dose] del vettore o None, l'ora di arrivo. Scrittura atomica"""
    if flusso != "chat" or not esito or esito.get("finish") != "stop" or esito.get("tool_calls") or esito.get("interrotta"):
        return
    m = C._HANDLE.match(ultimo.strip()) if isinstance(ultimo, str) else None
    testo = (esito.get("testo") or "").strip()
    if not m or not m.group(2).strip() or not testo or testo.startswith("[OUT-OF-BAND]") or corpo is None:
        return
    if b'"image_url"' in (corpo if isinstance(corpo, bytes) else corpo.encode()):
        return   # revisione 16/12: con immagini il server non fa checkpoint, ogni rigenerazione rifarebbe tutta la CW
    d = {"arrivo": arrivo, "corpo": corpo.decode() if isinstance(corpo, bytes) else corpo,
         "vettore": [vettore[0], vettore[1]] if vettore else None}
    tmp = _file().with_suffix(".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, _file())


def dimentica():
    """CW nuova (riflesso_riepilogo._promuovi): il prefisso del turno salvato non e' piu' nello slot"""
    _file().unlink(missing_ok=True)


def _una(corpo, vettore, fine):
    """una rigenerazione, come _inoltra della chat: lucchetti nell'ordine del riflesso (_vettore_lock poi _cw_lock, come
    riflesso_riepilogo._slot_libero) tenuti fino alla fine; lo slot deve avere la chat (scambio se c'e' altro, fermo)"""
    if not S._vettore_lock.acquire(timeout=max(0.0, fine - time.time())):
        raise Occupato("lucchetto del vettore preso oltre la scadenza")
    try:
        if not S._cw_lock.acquire(timeout=max(0.0, fine - time.time())):
            raise Occupato("lucchetto della CW preso oltre la scadenza")
        try:
            return _nello_slot(corpo, vettore)
        finally:
            S._cw_lock.release()
    finally:
        S._vettore_lock.release()


def _nello_slot(corpo, vettore):
    """dentro i due lucchetti: lo slot con la chat, poi la rigenerazione"""
    if S._chat_in_volo[0] or S._pens_vivi:
        raise Occupato("chat o pensatoio in volo")
    CA._controlla_server()
    if S._cw[0] != "chat":
        if not (CA.KV_RAM / S.KV_FLUSSO["chat"]).exists():
            raise Occupato("chat.kv non c'e': lo slot non ha la chat")
        CA._scambia("chat")
        C._diario({"cw": "scambio -> chat (taratura)"})
    with S._altro_lock:
        S._altro_in_volo[0] += 1   # la copia su disco e il riepilogo aspettano
    try:
        VT._applica_flusso("chat")
        d = json.loads(corpo)
        if vettore and C.vettori_attivi():
            emo, dose = vettore
            b, watchdog = VT._accendi_ricordo(corpo, (emo, dose, steering.strati(emo, dose)))
            watchdog.cancel()
            d = json.loads(b)
        d.pop("stream_options", None)
        st, r = ponte.post("/v1/chat/completions", {**d, "stream": False, "id_slot": 0}, timeout=900)
    finally:
        VT.calma()
        with S._altro_lock:
            S._altro_in_volo[0] -= 1
    if st != 200:
        raise RuntimeError(f"rigenerazione: HTTP {st}")
    msg = r["choices"][0]["message"]
    return {"testo": msg.get("content") or "", "ragionamento": msg.get("reasoning_content") or ""}


def rigenera(n):
    """POST /taratura: n rigenerazioni dell'ultimo turno della chat -> {"arrivo", "risposte"}; None senza turno.
    Si ferma alla prima volta che lo slot e' occupato (Occupato se non ce n'e' nessuna). Il turno si usa una volta"""
    if not _file().exists():
        return None
    d = json.loads(_file().read_text(encoding="utf-8"))
    risposte, fine = [], time.time() + SCADENZA
    try:
        for _ in range(n):
            if time.time() > fine:
                break
            risposte.append(_una(d["corpo"].encode(), d["vettore"], fine))
    except Occupato:
        if not risposte:
            raise
    _file().unlink(missing_ok=True)
    C._diario({"taratura": f"{len(risposte)} rigenerazioni dell'ultimo turno della chat"})
    return {"arrivo": d["arrivo"], "risposte": risposte}
