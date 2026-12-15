#!/usr/bin/env python3
"""Fase E (piano syncache) senza server: versione per la regola dei 50kt, scambi lunghi divisi, slot 1 riportato al
prefisso prima e dopo, messaggio dell'utente come nei sintetici (D11), token dalla fine del riepilogo. Il prompt e'
controllato contro il banco del ciclo a parte (registrazione delle richieste, 10/12). Uso: python3 test_sintesi.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import riflesso_cache as CA  # noqa: E402
import riflesso_comune as C  # noqa: E402
import riflesso_riepilogo as RP  # noqa: E402
import riflesso_stato as S  # noqa: E402

C._diario = lambda v: None
CA.KV_RAM = Path(tempfile.mkdtemp())
slot, chiesti = [], []


def chiedi(path, payload):
    chiesti.append((path, payload))
    if path == "/tokenize":   # un token a parola
        return {"tokens": payload["content"].split()}
    if path == "/apply-template":
        return {"prompt": "<|im_start|>system\n" + payload["messages"][0]["content"] + "<|im_end|>\n<|im_start|>user\n"
                          + payload["messages"][1]["content"] + "<|im_end|>\n<|im_start|>assistant\n<think>"}
    n = payload["n_predict"]
    return {} if n == 1 else {"content": "pensa"} if n == RP.PENSIERO_TOKEN else \
        {"content": " riga %d " % sum(1 for p, x in chiesti if x.get("n_predict") == RP.RIGA_TOKEN)}


C._chiedi = chiedi
CA._slot = lambda az, nome, s=0: slot.append((az, nome, s)) or True

# regola dei 50kt (09/12): entro 50.000 q273, oltre anche di un token q272
assert RP._sintesi("[utente] ciao", "ciao l'utente", 50_000)[1] == "q273"
assert RP._sintesi("[utente] ciao", "ciao l'utente", 50_001)[1] == "q272"
assert all(s == 1 for _, _, s in slot), "la sintesi tocca solo lo slot 1"
assert all(x["id_slot"] == 1 for p, x in chiesti if p == "/completion")

# prefisso: con impronta giusta si ripristina, senza file (restore fallito) si calcola e si salva
slot.clear(); chiesti.clear()
for f in CA.KV_RAM.glob("*.impronta"):
    f.unlink()
CA._slot = lambda az, nome, s=0: slot.append((az, nome, s)) or az == "save"
RP._sintesi("[utente] ciao", "ciao l'utente", 0)
assert slot[0] == ("save", "sintesi-q273.kv", 1), slot
assert [x["n_predict"] for p, x in chiesti if p == "/completion"] == [1, RP.PENSIERO_TOKEN, RP.RIGA_TOKEN]
CA._slot = lambda az, nome, s=0: slot.append((az, nome, s)) or True
slot.clear(); chiesti.clear()
RP._sintesi("[utente] ciao", "ciao l'utente", 0)
assert slot == [("restore", "sintesi-q273.kv", 1)] * 2, "restore prima e dopo, niente save: %s" % slot
assert [x["n_predict"] for p, x in chiesti if p == "/completion"] == [RP.PENSIERO_TOKEN, RP.RIGA_TOKEN]

# scambio oltre SCAMBIO_MAX (09/12): la risposta dell'agente a paragrafi, una chiamata per pezzo, righe unite
RP.SCAMBIO_MAX = 11
agente = "uno due tre quattro\n\ncinque sei sette otto\n\nnove dieci"
assert RP._pezzi("[utente] ciao", agente) == [("[utente] ciao", "uno due tre quattro\n\ncinque sei sette otto"),
                                         ("[utente] ciao", "nove dieci")]
assert RP._pezzi("[utente] ciao", "corto") == [("[utente] ciao", "corto")]
# R38 (l'utente 10/12 [...]): messaggio dell'utente oltre meta' dello spazio = diviso anche lui a
# paragrafi; pezzi dell'utente e dell'agente (al massimo SCAMBIO_MAX // 2 l'uno) in ordine; chi finisce prima lascia il vuoto
lungo = "[utente] a b c\n\nd e f\n\ng h i"
assert RP._pezzi(lungo, "x y\n\nz") == [("[utente] a b c", "x y\n\nz"), ("[utente] d e f", ""), ("[utente] g h i", "")], \
    RP._pezzi(lungo, "x y\n\nz")
slot.clear(); chiesti.clear()
riga, v = RP._sintesi("[utente] ciao", agente, 0)
assert riga == "riga 1 riga 2", riga
assert slot == [("restore", "sintesi-q273.kv", 1)] * 3, slot   # prefisso, fra i due pezzi, dopo
utente_viste = [x["messages"][1]["content"] for p, x in chiesti if p == "/apply-template"]
assert utente_viste.count("[utente] ciao") == 2, "ogni pezzo col messaggio dell'utente"
RP.SCAMBIO_MAX = 4_847

# un errore a meta': lo slot 1 torna comunque al prefisso
slot.clear()
C._chiedi = lambda p, x: (_ for _ in ()).throw(OSError("giu'")) if x.get("n_predict") == RP.RIGA_TOKEN else chiedi(p, x)
try:
    RP._sintesi("[utente] ciao", "ciao", 0)
    raise AssertionError("l'errore deve uscire")
except OSError:
    pass
assert slot[-1] == ("restore", "sintesi-q273.kv", 1), slot
C._chiedi = chiedi

# D11: "[utente] " + testo, senza ora; l'ultimo messaggio user anche dopo i giri di tool
msgs = [{"role": "user", "content": "[utente] vecchio"}, {"role": "assistant", "content": "x"},
        {"role": "user", "content": "[10/12/2026|15:04] [utente] come stai?"}, {"role": "assistant", "content": ""},
        {"role": "tool", "content": "risultato"}]
assert RP._utente_sintesi(msgs) == "[utente] come stai?", RP._utente_sintesi(msgs)

# token dalla fine dell'ultimo riepilogo: chat meno il system fino alla fine del blocco
S._tok_cw["chat"] = 1000
blocco = RP._blocco(["r1", "r2"])
sistema = "parte fissa di sei parole qui\n" + blocco + "informazioni aggiornate coda"
assert RP._dopo_riepilogo(sistema, "", []) == 1000, "senza blocco conta tutta la chat"
# revisione G3: un messaggio dell'utente con un'immagine (content a lista): solo il testo
msgs_img = [{"role": "user", "content": [{"type": "text", "text": "[utente] guarda"}, {"type": "image_url", "image_url": {}}]}]
assert RP._utente_sintesi(msgs_img) == "[utente] guarda", RP._utente_sintesi(msgs_img)

# revisione G3: nel template di Qwen4 i tools stanno in un system a parte PRIMA di quello di Hermes: il conto dalla
# fine del riepilogo si misura sul prompt reso (con i tools), non sul solo testo del system
resi = []
C._chiedi = lambda p, x: resi.append(x) or ({"prompt": "TOOLS " * 50 + x["messages"][0]["content"] + " ."}
                                            if p == "/apply-template" else chiedi(p, x))
S._tok_cw["chat"] = 1000
fino = len(("TOOLS " * 50 + sistema[:sistema.find(blocco) + len(blocco)]).split())
assert RP._dopo_riepilogo(sistema, blocco, [{"t": 1}]) == 1000 - fino, RP._dopo_riepilogo(sistema, blocco, [{"t": 1}])
assert [x for x in resi if "messages" in x][-1]["tools"] == [{"t": 1}]
C._chiedi = chiedi
print("test_sintesi: tutto verde")
