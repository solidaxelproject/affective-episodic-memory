#!/usr/bin/env python3
"""test della 1.28.0 (D7): taratura_sorpresa.py con riflesso, Lux e lettore finti.
Uso: cd engrammi && /data/jspace/venv/bin/python test_taratura_sorpresa.py"""
import io
import urllib.error

import taratura_sorpresa as TS

chiamate = []
TS.FS.registro = lambda: {"r": 1}
TS.FS._vivi = lambda reg, ts: (chiamate.append(("vivi", ts)), [{"testo": "[utente] ciao"}, {"testo": "ciao l'utente"}])[1]
TS.FS.firma = lambda ctx, testo: (chiamate.append(("firma", ctx, testo)), ({"joy": len(testo)}, 1.0, "joy"))[1]


def post(url, corpo, attesa):
    chiamate.append((url, corpo))
    if url.endswith(":8091/taratura"):
        return {"arrivo": 100.0, "risposte": [{"testo": "uno"}, {"testo": "due!"}, {"testo": "  "}]}
    return {"coppie": 1, "notti": 1, "soglia": 0.56, "fissa": False}


TS._post = post
r = TS.main()
assert r == {"rigenerate": 3, "firmate": 2, "coppie": 1, "notti": 1, "soglia": 0.56, "fissa": False}, r
assert ("vivi", 101.0) in chiamate, "contesto della risposta vera: registro prima del messaggio dell'utente"
ctx = TS.T.contesto_di(["[utente] ciao", "ciao l'utente"])
assert ("firma", ctx, "uno") in chiamate and ("firma", ctx, "due!") in chiamate
assert chiamate[-1] == ("http://127.0.0.1:8132/taratura", {"firme": [{"joy": 3}, {"joy": 4}]}), chiamate[-1]
assert chiamate[0] == ("http://127.0.0.1:8091/taratura", {"n": 8})


def post_errore(codice):
    def f(url, corpo, attesa):
        raise urllib.error.HTTPError(url, codice, "x", {}, io.BytesIO())
    return f


for codice, motivo in ((404, "nessun turno della chat"), (409, "slot occupato"), (500, "HTTP 500")):
    TS._post = post_errore(codice)
    assert TS.main() == {"taratura": "saltata", "motivo": motivo}


def una_sola(url, corpo, attesa):
    return {"arrivo": 1.0, "risposte": [{"testo": "sola"}]}


TS._post = una_sola
assert TS.main()["taratura"] == "saltata"


def firma_occupata(ctx, testo):
    if testo == "uno":
        raise TS.FS.Aspetta("lettore occupato")
    return {"joy": 1.0}, 1.0, "joy"


TS.FS.firma = firma_occupata
TS._post = post
assert TS.main()["taratura"] == "saltata", "una sola firma riuscita: niente distanze"


def spento(url, corpo, attesa):
    raise TimeoutError("timed out")


TS._post = spento
assert TS.main()["taratura"] == "saltata"
print("test_taratura_sorpresa: TUTTO VERDE")
