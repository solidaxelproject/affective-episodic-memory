#!/usr/bin/env python3
"""12/12: se il server dell'agente riparte (crash, riavvio) lo slot e' vuoto ma S._cw dice ancora [...]: il riflesso
non ricaricava chat.kv e il turno rifaceva il prefill di tutta la CW; un flusso estraneo avrebbe salvato lo slot vuoto
sopra chat.kv. Con un PID nuovo sulla porta del server lo slot va segnato "altro". Senza server: PID e slot finti.
Uso: python3 test_server_ripartito.py"""
import tempfile
from pathlib import Path

import riflesso as R  # noqa: F401  (percorsi e moduli come in produzione)
import riflesso_cache as CA
import riflesso_stato as S
import riflesso_comune as C

T = Path(tempfile.mkdtemp())
(T / "chat.kv").write_text("x")
CA.KV_RAM = T
diario, chiamate, pid = [], [], [111]
C._diario = diario.append
CA._slot = lambda azione, nome, slot=0: chiamate.append((azione, nome)) or True
CA._pid_upstream = lambda: pid[0]
CA._pid_server[0] = None

# primo controllo: si annota il PID, niente cambia
S._cw[0] = "chat"
assert CA._controlla_server() is False and S._cw[0] == "chat"
# stesso PID: niente cambia
assert CA._controlla_server() is False and S._cw[0] == "chat"
# server giu' (nessun PID): niente cambia, il PID vecchio resta
pid[0] = None
assert CA._controlla_server() is False and S._cw[0] == "chat"
# PID nuovo: slot vuoto, segnato "altro", nel diario
pid[0] = 222
assert CA._controlla_server() is True and S._cw[0] == "altro"
assert any("ripartito" in str(d) for d in diario)
# la chat dopo: _scambia NON salva lo slot vuoto e ricarica chat.kv
chiamate.clear()
CA._scambia("chat")
assert chiamate == [("restore", "chat.kv")], chiamate
assert S._cw[0] == "chat"
# PID nuovo con lo slot gia' "altro": nessun cambio, nessun diario in piu'
n = len(diario)
S._cw[0] = "altro"
pid[0] = 333
assert CA._controlla_server() is False and S._cw[0] == "altro" and len(diario) == n
# _pid_upstream vero: legge la porta del server (stringa o None, mai eccezioni)
import importlib
vero = importlib.reload(CA)._pid_upstream()
assert vero is None or vero.isdigit(), vero
print("test_server_ripartito: verde")
