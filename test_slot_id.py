#!/usr/bin/env python3
"""Fase E, Task 5 del piano syncache (PIANO-AGENTE-QWEN4.md): con -np 2 il server sceglie lo slot da solo se la richiesta
non lo dice. Tutto quello che il riflesso manda a :8090 va nello slot 0 (chat, pensatoio, riepilogo, prefill), salvo la
sintesi nello slot 1. Senza server: le chiamate HTTP sono finte. Uso: python3 test_slot_id.py"""
import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ponte  # noqa: E402
import riflesso as R  # noqa: E402
import riflesso_cache as CA  # noqa: E402
import riflesso_stato as S  # noqa: E402
import riflesso_vettore as VT  # noqa: E402
import riflesso_comune as C  # noqa: E402

C._diario = lambda v: None


class Finta:
    """al posto di http.client.HTTPConnection: registra le richieste, risponde con RISPOSTA"""
    chiamate = []
    RISPOSTA = b"{}"

    def __init__(self, *a, **k):
        pass

    def request(self, metodo, path, body=None, headers=None):
        Finta.chiamate.append((metodo, path, body))

    def getresponse(self):
        r = io.BytesIO(Finta.RISPOSTA)
        r.status = 200
        return r

    def close(self):
        pass


CA.http.client.HTTPConnection = Finta
VT.http.client.HTTPConnection = Finta

# 1. _slot: slot 0 di default, slot 1 se lo si chiede
assert CA._slot("save", "chat.kv")
assert CA._slot("restore", "sintesi-q273.kv", 1)
assert [p for _, p, _ in Finta.chiamate] == ["/slots/0?action=save", "/slots/1?action=restore"], Finta.chiamate

# 2. ponte.post: id_slot 0 nelle /completion che non lo dicono; quello dato resta
mandati = []


class Risposta(io.BytesIO):
    status = 200

    def __enter__(self):
        return self

    def __exit__(self, *a):
        pass


ponte.urllib.request.urlopen = lambda req, timeout: mandati.append((req.full_url, json.loads(req.data))) or \
    Risposta(b"{}")
for p, d in (("/completion", {"prompt": "x"}), ("/completion", {"prompt": "y", "id_slot": 1}),
             ("/apply-template", {"messages": []})):
    ponte.post(p, d)
assert mandati[0][1]["id_slot"] == 0, mandati[0]
assert mandati[1][1]["id_slot"] == 1, mandati[1]
assert "id_slot" not in mandati[2][1], mandati[2]

# 3. inoltro di Hermes: il corpo di /v1/chat/completions arriva al server con id_slot 0
corpo = R._nello_slot0("/v1/chat/completions", json.dumps({"messages": [], "stream": True}).encode())
assert json.loads(corpo)["id_slot"] == 0, corpo
assert R._nello_slot0("/health", b"") == b""
assert R._nello_slot0("/v1/chat/completions", b"non json") == b"non json"

# 4. _scaduto: il vettore non si spegne se UNO qualunque degli slot genera (la sintesi nello slot 1)
S._vettore_vivo[0], S._vettore_di[0] = True, None
spento = []
VT.calma = lambda: spento.append(1)
Finta.RISPOSTA = json.dumps([{"id": 0, "is_processing": False}, {"id": 1, "is_processing": True}]).encode()
VT.threading.Timer = lambda t, f, args=(): type("T", (), {"daemon": True, "start": lambda self: None})()
VT._scaduto()
assert not spento, "slot 1 al lavoro: il kill si rimanda"
Finta.RISPOSTA = json.dumps([{"id": 0, "is_processing": False}, {"id": 1, "is_processing": False}]).encode()
VT._scaduto()
assert spento, "slot liberi: il vettore si spegne"
print("test_slot_id: tutto verde")
