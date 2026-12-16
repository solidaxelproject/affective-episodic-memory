#!/usr/bin/env python3
"""PIANO-VETTORE-OLTRE-CW (16/12): al pisolino le consegne si svuotano tranne il ricordo che ha acceso l'ultimo
vettore, che e' la prima consegna della CW nuova col suo vettore. Senza server ne' Lux. Uso: python3 test_vettore_oltre_cw.py"""
import json
import tempfile
from pathlib import Path

import riflesso as R  # noqa: F401  (percorsi e moduli come in produzione)
import riflesso_comune as C
import riflesso_memoria as M
import riflesso_vettore as VT
import riflesso_via_emotiva as RVE
import steering

D = Path(tempfile.mkdtemp())
diario = []
C._diario = diario.append
C.DIARIO = str(D / "diario.jsonl")
M.CONSEGNE = D / "consegne.json"
CHIUSA = D / M.CW_CHIUSA
RVE._via_emotiva = lambda *a: (None, None)
VT._usa_profilo = lambda: None
M._sam_accesa = lambda *a: True
C.vettori_attivi = lambda: True
steering.strati = lambda emo, dose: {"emo": emo, "dose": dose}   # niente vettori veri: si guarda cosa arriva
chiesti = []
M._lux_consegna = lambda *a, **k: chiesti.append(a) or {"codici": ["nuovo1"], "risposta": "1° ricombinazione mnemonica\nil lago",
                                                        "ricordi": []}
VOCE = {"dopo": "x", "indice": 1, "codici": ["aa", "bb"], "tratti": True,
        "risposta": "3° ricombinazione mnemonica\n1° aa · gioia · \"il mare\"\n2° bb · gioia · \"la sabbia\""}


def diario_su_disco(righe):
    Path(C.DIARIO).write_text("".join(json.dumps(r) + "\n" for r in righe), encoding="utf-8")


def corpo(testo):
    return json.dumps({"messages": [{"role": "system", "content": "s"}, {"role": "user", "content": testo}]}).encode()


# 1. portata: dal diario l'ultima consegna della chat CON vettore, dalla CW chiusa la sua voce, prima riga rinumerata
diario_su_disco([{"memorinvolontaria": ["aa", "bb"], "vettore": ["gioia", 0.031], "flusso": "chat"},
                 {"memorinvolontaria": ["cc"], "vettore": None, "flusso": "chat"},
                 {"memorinvolontaria": ["dd"], "vettore": ["paura", 0.05], "flusso": "pensatoio"},
                 {"vettore": "non acceso: prova"}])
CHIUSA.write_text(json.dumps({"k": {"ts": 1.0, "voci": [VOCE], "coda": []}}), encoding="utf-8")
p = M._portata()
assert p == {"codici": ["aa", "bb"], "vettore": ["gioia", 0.031],
             "risposta": "1° ricombinazione mnemonica\n1° aa · gioia · \"il mare\"\n2° bb · gioia · \"la sabbia\""}, p

# 2. prima richiesta della chat nella CW nuova: la consegna e' la portata, niente Lux, vettore esatto, salvata, cw-chiusa via
fuori = {}
out = json.loads(M.memoria(corpo("[utente] ciao"), "chat", None, fuori))["messages"]
assert not chiesti, "con la portata il Lux non si chiama (D2)"
assert fuori["vettore"] == ("gioia", 0.031, {"emo": "gioia", "dose": 0.031}), fuori
assert any("1° ricombinazione mnemonica" in json.dumps(m, ensure_ascii=False) for m in out), out
assert not CHIUSA.exists(), "la CW chiusa si consuma una volta sola"
salvate = json.loads(M.CONSEGNE.read_text(encoding="utf-8"))
assert [v["codici"] for c in salvate.values() for v in c["voci"]] == [["aa", "bb"]], salvate
riga = [r for r in diario if r.get("memorinvolontaria")][-1]
assert riga["portata"] is True and riga["vettore"] == ["gioia", 0.031] and "nid" not in riga and not riga.get("impronta"), riga

# 3. il turno dopo nella stessa CW: consegna normale dal Lux, la portata non torna
M.memoria(json.dumps({"messages": [{"role": "system", "content": "s"}, *out[1:],
                                   {"role": "assistant", "content": "ciao!"},
                                   {"role": "user", "content": "[utente] e poi?"}]}).encode(), "chat", None, {})
assert len(chiesti) == 1, chiesti

# 4. senza CW chiusa o senza voce trovata: come oggi (il Lux sceglie)
chiesti.clear()
M.CONSEGNE.unlink()
assert M._portata() is None
CHIUSA.write_text(json.dumps({"k": {"ts": 1.0, "voci": [], "coda": []}}), encoding="utf-8")
M.memoria(corpo("[utente] buongiorno"), "chat", None, {})
assert len(chiesti) == 1 and not CHIUSA.exists(), "voce non trovata: Lux come sempre, CW chiusa consumata (M3)"
assert {"portata": "ricordo dell'ultimo vettore non trovato"} in diario, "D3: il non trovato si scrive"

# 5. il pensatoio non porta niente (D5)
chiesti.clear()
M.CONSEGNE.unlink()
CHIUSA.write_text(json.dumps({"k": {"ts": 1.0, "voci": [VOCE], "coda": []}}), encoding="utf-8")
M.memoria(corpo("[utente] pensiero"), "pensatoio", None, {})
assert len(chiesti) == 1 and CHIUSA.exists(), "il pensatoio non consuma la CW chiusa"

# 6. vettori spenti (D7): il ricordo passa, senza vettore
M.CONSEGNE.unlink()
C.vettori_attivi = lambda: False
chiesti.clear()
fuori = {}
M.memoria(corpo("[utente] di nuovo"), "chat", None, fuori)
assert not chiesti and "vettore" not in fuori, fuori
print("test_vettore_oltre_cw: tutto verde")
