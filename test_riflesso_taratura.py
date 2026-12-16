#!/usr/bin/env python3
"""test della 1.28.0 (PIANO-1.28-RESCORLA-WAGNER, D7): riflesso_taratura con server, slot e vettore finti.
Uso: cd /data/memoria-episodica-affettiva && python3 test_riflesso_taratura.py"""
import json
import os
import sys
import tempfile
from pathlib import Path

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
sys.path.append(os.path.join(QUI, "engrammi"))
import riflesso_taratura as TA  # noqa: E402
import riflesso_stato as S  # noqa: E402

T = tempfile.mkdtemp(prefix="tar128-")
TA.CA.KV_RAM = Path(T)
FILE = Path(T) / TA.NOME
(Path(T) / "chat.kv").write_text("kv")
attivi = [True]
TA.C.vettori_attivi = lambda: attivi[0]
diario, chiamate = [], []
TA.C._diario = diario.append
TA.steering.strati = lambda emo, dose: f"strati {emo} {dose}"


def accendi(corpo, vettore):
    chiamate.append(("accendi", vettore))

    class W:
        def cancel(self):
            chiamate.append("cancel")
    return json.dumps({**json.loads(corpo), "cvec_solo_ragionamento": True}).encode(), W()


TA.VT._accendi_ricordo = accendi
TA.VT.calma = lambda: chiamate.append("calma")
TA.VT._applica_flusso = lambda fl: chiamate.append(("flusso", fl))
TA.CA._controlla_server = lambda: False
TA.CA._scambia = lambda fl: (chiamate.append(("scambia", fl)), S._cw.__setitem__(0, fl))
risposte = iter(range(100))


def post(path, payload, timeout=600):
    assert "stream_options" not in payload and S._altro_in_volo[0] == 1
    chiamate.append(("post", path, payload.get("stream"), payload.get("id_slot"), payload.get("cvec_solo_ragionamento")))
    i = next(risposte)
    return 200, {"choices": [{"message": {"content": f"risposta {i}", "reasoning_content": f"penso {i}"}}]}


TA.ponte.post = post
FINE = {"testo": "ciao l'utente", "finish": "stop", "tool_calls": False}
CORPO = json.dumps({"messages": [{"role": "user", "content": "[utente] ciao"}], "stream": True,
                    "stream_options": {"include_usage": True}}).encode()
IMG = json.dumps({"messages": [{"role": "user", "content": [{"type": "image_url", "image_url": {"url": "x"}}]}]}).encode()

# salva: solo il turno finale della chat a un messaggio con handle
for fl, ult, es in (("pensatoio", "[utente] ciao", FINE), ("chat", "senza handle", FINE),
                    ("chat", "[utente] ciao", {**FINE, "finish": "tool_calls"}), ("chat", "[utente] ciao", {**FINE, "tool_calls": True}),
                    ("chat", "[utente] ciao", {**FINE, "interrotta": True}), ("chat", "[utente] ciao", {**FINE, "testo": " "}),
                    ("chat", "[utente] ciao", None)):
    TA.salva(fl, ult, es, CORPO, None, 1.0)
    assert not FILE.exists(), (fl, ult, es)
TA.salva("chat", "[utente] ciao", {**FINE, "testo": "[OUT-OF-BAND] x"}, CORPO, None, 1.0)
assert not FILE.exists(), "fuori banda: niente taratura"
TA.salva("chat", "[utente] ciao", FINE, IMG, None, 1.0)
assert not FILE.exists(), "con immagini niente taratura"
TA.salva("chat", "[utente] ciao", FINE, CORPO, ("gioia", 0.03, [[1.0]]), 5.0)
d = json.loads(FILE.read_text())
assert d == {"arrivo": 5.0, "corpo": CORPO.decode(), "vettore": ["gioia", 0.03]}, d

# rigenera: slot del pensatoio fermo -> scambio; vettore riacceso uguale a ogni rigenerazione e spento dopo
S._cw[0], S._chat_in_volo[0] = "pensatoio", 0
S._pens_vivi.clear()
r = TA.rigenera(3)
assert r["arrivo"] == 5.0 and [x["testo"] for x in r["risposte"]] == ["risposta 0", "risposta 1", "risposta 2"], r
assert r["risposte"][0]["ragionamento"] == "penso 0"
assert chiamate.count(("scambia", "chat")) == 1 and S._cw[0] == "chat"
assert chiamate.count(("accendi", ("gioia", 0.03, "strati gioia 0.03"))) == 3 and chiamate.count("calma") == 3
assert chiamate.count(("post", "/v1/chat/completions", False, 0, True)) == 3, chiamate
assert not FILE.exists(), "il turno si usa una volta"
assert S._altro_in_volo[0] == 0 and not S._cw_lock.locked() and not S._vettore_lock.locked()
assert TA.rigenera(3) is None

# senza vettore: niente accensione, calma lo stesso
chiamate.clear()
TA.salva("chat", "[utente] ciao", FINE, CORPO, None, 6.0)
assert len(TA.rigenera(2)["risposte"]) == 2
assert not any(isinstance(c, tuple) and c[0] == "accendi" for c in chiamate) and chiamate.count("calma") == 2
assert chiamate.count(("post", "/v1/chat/completions", False, 0, None)) == 2

# chat in volo prima della prima: Occupato e il turno resta; dopo la prima: si ferma con quelle che ha
TA.salva("chat", "[utente] ciao", FINE, CORPO, None, 7.0)
S._chat_in_volo[0] = 1
try:
    TA.rigenera(3)
    raise AssertionError("doveva fermarsi")
except TA.Occupato:
    pass
assert FILE.exists()
S._chat_in_volo[0] = 0
vero_post = TA.ponte.post


def post_poi_chat(path, payload, timeout=600):
    S._chat_in_volo[0] = 1   # l'utente scrive durante la prima rigenerazione
    return vero_post(path, payload, timeout)


TA.ponte.post = post_poi_chat
r = TA.rigenera(3)
assert len(r["risposte"]) == 1 and not FILE.exists(), r
S._chat_in_volo[0] = 0
TA.ponte.post = vero_post

# errore del server: niente vettore lasciato acceso
TA.salva("chat", "[utente] ciao", FINE, CORPO, ("gioia", 0.03, None), 8.0)
TA.ponte.post = lambda *a, **k: (500, {})
chiamate.clear()
try:
    TA.rigenera(2)
    raise AssertionError("doveva fallire")
except RuntimeError:
    pass
assert chiamate.count("calma") == 1

# vettori spenti dalla dashboard: niente accensione
TA.ponte.post = vero_post
attivi[0] = False
chiamate.clear()
TA.salva("chat", "[utente] ciao", FINE, CORPO, ("gioia", 0.03, None), 9.0)
assert len(TA.rigenera(1)["risposte"]) == 1 and not any(isinstance(c, tuple) and c[0] == "accendi" for c in chiamate)
attivi[0] = True

# slot "altro" senza chat.kv in RAM: Occupato, niente scambio
(Path(T) / "chat.kv").unlink()
S._cw[0] = "altro"
TA.salva("chat", "[utente] ciao", FINE, CORPO, None, 10.0)
try:
    TA.rigenera(1)
    raise AssertionError("senza chat.kv non si rigenera")
except TA.Occupato:
    pass

# lucchetto preso da altri oltre la scadenza: Occupato, lucchetti liberi
S._cw[0] = "chat"
(Path(T) / "chat.kv").write_text("kv")
TA.salva("chat", "[utente] ciao", FINE, CORPO, None, 10.5)
TA.SCADENZA = 0.3
S._cw_lock.acquire()
try:
    TA.rigenera(1)
    raise AssertionError("doveva fermarsi sul lucchetto")
except TA.Occupato:
    pass
S._cw_lock.release()
assert not S._vettore_lock.locked() and FILE.exists()

# scadenza: oltre SCADENZA niente rigenerazioni nuove
S._cw[0] = "chat"
TA.SCADENZA = -1
assert TA.rigenera(3)["risposte"] == []

# CW nuova: il turno salvato si dimentica
TA.salva("chat", "[utente] ciao", FINE, CORPO, None, 11.0)
assert FILE.exists()
TA.dimentica()
assert not FILE.exists()
TA.dimentica()
(Path(T) / "chat.kv").unlink(missing_ok=True)
os.rmdir(T)
print("test_riflesso_taratura: TUTTO VERDE")
