#!/usr/bin/env python3
"""Lux 1.27.0 fase 3 (PIANO-1.27-IMMAGINI.md): ricordi-immagine. Tutto su una COPIA della 1.26.0 (LUX_DIR temporanea);
serve l'embedder (:8094). Uso: cd engrammi && /data/venv-spacy/bin/python test_lux_immagini.py"""
import os
import shutil
import tempfile

T = tempfile.mkdtemp(prefix="img127-")
shutil.copytree("/data/memoria-episodica-affettiva/engrammi/lux-1.26.0", f"{T}/lux")
os.environ["LUX_DIR"] = f"{T}/lux"
os.environ["LUX_IMG_ARCHIVIO"] = f"{T}/arch"
import numpy as np  # noqa: E402

import lux_engrammi as X  # noqa: E402

FIRMA = {"joy": 2.5, "trust": 0.8}
PX1, PX2 = "a1" * 32, "b2" * 32


def nuovo(testo, legati=(), ts=None):
    nuovo.k += 1
    return X.aggiungi_ricordo({"testo": testo, "firma": FIRMA, "classe": "vissuto", "ts": ts or 1.9e9 + nuovo.k,
                               "fonte": "@utente:localhost", "legati": list(legati)})


nuovo.k = 0
L0 = X.Lux()
fot0 = {n: L0.ricomponi(n) for n in list(L0.ricordi)[:50]}

# 1. ricordo-immagine: un engramma (testo intero, vettore zero), arco su se stesso, archi {visivo} verso i legati
d = nuovo("Un golden retriever sdraiato sul prato, con la bocca aperta e l'erba sfocata dietro.")
m = nuovo("Guarda che bel cane ho incontrato oggi al parco vicino a casa.")
i1 = nuovo(X.MARCA + PX1, legati=[d, m])
L = X.Lux()
L.salva_stato = lambda: None
assert L.ricomponi(i1) == X.MARCA + PX1
e = L.chiavi[X.chiave(X.MARCA + PX1)]
assert not L.V[e].any(), "l'engramma visivo deve avere vettore zero"
assert L.visivi[PX1] == e and L.legati_di[i1] == {d, m} and L.immagini_di[d] == {i1} and L.immagini_di[m] == {i1}
js = np.nonzero((L.A[:, 0] == i1) & (L.A[:, 1] == -1))[0]
assert len(js) == 2 and all(X.param_testo(int(L.P[L.A[j, 4]]), L.altri) == X.VISIVO for j in js)
assert all(L.ricomponi(n) == t for n, t in fot0.items()), "i ricordi di prima devono restare identici"
assert L.ricomponi(d).startswith("Un golden retriever")
print("1 engramma visivo e archi {visivo}: ok", flush=True)

# 2. la stessa foto rivista: stesso ricordo, arco nuovo verso la risposta nuova
d2 = nuovo("Di nuovo il golden: oggi sembra stanco, sdraiato all'ombra di un albero.")
assert nuovo(X.MARCA + PX1, legati=[d2]) == i1
L = X.Lux()
assert L.legati_di[i1] == {d, m, d2} and L.immagini_di[d2] == {i1}
print("2 stessa foto, risposta nuova: ok", flush=True)
# 3. consegna: la descrizione porta l'immagine nello stesso posto, l'immagine ha numero e codice suoi
L = X.Lux()
L.salva_stato = lambda: None
c = L.consegna(L.ricomponi(d), quanti=4, soglia=0)   # il testo intero di d: nei primi 4 anche nel Lux vero
nids = [n for n, _, _ in c]
assert d in nids and nids[nids.index(d) + 1] == i1, nids
risp = L.risposta_tool(nids)
assert X.MARCA + PX1 in risp and f"{L.ricordi[i1]['codice']}\n{X.MARCA}{PX1}" in risp, risp
assert i1 not in [n for n, _, _ in L.consegna(L.ricomponi(d), quanti=4, soglia=0,
                                              esclusi=[L.ricordi[i1]["codice"]])], "gia' nella conversazione"
print("3 consegna con l'immagine: ok", flush=True)

# 4. la stessa foto come indizio (D16): l'immagine e i suoi legati, anche senza parole; predisposizione dei legati
L = X.Lux()
L.salva_stato = lambda: None
c = [n for n, _, _ in L.consegna("", quanti=4, immagini=[PX1])]
assert c[0] == i1 and {d, m} <= set(c), c
assert not L.consegna("", quanti=4, immagini=[PX2]), "foto sconosciuta: niente"
coda = [L.ricordi[d]["codice"]]   # revisione 13/12: nemmeno la coda affiora con una foto sconosciuta
assert not L.consegna("", quanti=4, immagini=[PX2], coda=coda) and L.ricombina("", 1, immagini=[PX2], coda=coda) is None
L = X.Lux()
L.salva_stato = lambda: None
L.consegna(L.ricomponi(d), quanti=4, soglia=0)   # d + i1: gli altri legati di i1 (m, d2) predisposti
ora = __import__("time").time()
assert L.spinta(m, ora) > 0 and L.spinta(d2, ora) > 0, "legati non predisposti"
print("4 foto come indizio e predisposizione: ok", flush=True)

# 5. ricombinazione mnemonica: l'immagine su una riga dopo il tratto del suo ricordo, e con la foto come indizio
L = X.Lux()
L.salva_stato = lambda: None
r = L.ricombina(L.ricomponi(d), 1)
assert r and i1 in r["nid"] and r["nid"][r["nid"].index(i1) - 1] in (d, d2, m), r   # subito dopo il tratto del legato
assert r["risposta"].split("\n")[1 + r["nid"].index(i1)] == X.MARCA + PX1, r
r = L.ricombina("", 1, immagini=[PX1])
assert r and r["risposta"].split("\n")[1] == X.MARCA + PX1 and (d in r["nid"] or m in r["nid"]), r
print("5 ricombinazione: ok", flush=True)

# 6. non si dimentica (D17): facilita' piena dopo anni, carica ferma allo sbiadimento; riaccendi salta le voci visive
L = X.Lux()
fa = L.facilita_archi(oggi=L.U.max() + 3650)
k = L.eterni & L.vivi
assert k.any() and np.all(fa[k] >= 1.0), fa[k]
assert np.median(fa[~L.eterni & L.vivi]) < 1.0   # gli altri si dimenticano
z = X.carica_npz()
if "sbiadimento_da" in z:
    C0 = z["C"].copy()
    X.sbiadisci(oggi=float(z["sbiadito_fino"]) + 1)
    z1 = X.carica_npz()
    assert np.array_equal(z1["C"][L.eterni], C0[L.eterni]) and not np.array_equal(z1["C"], C0)
print("6 l'immagine non si dimentica: ok", flush=True)
# 7. costruisci porta gli archi {visivo} (versione nuova dalla copia)
import lux_costruzione as CO  # noqa: E402
T2 = f"{T}/lux-ricostruito"
X.PRECEDENTE, X.DIR = os.environ["LUX_DIR"], T2
X.NPZ, X.META, X.STATO = f"{T2}/lux.npz", f"{T2}/lux-meta.json", f"{T2}/lux-stato.npz"
CO.costruisci()
Lr = X.Lux.struttura(T2)
assert Lr.legati_di[i1] == {d, m, d2} and not Lr.V[Lr.visivi[PX1]].any()
X.PRECEDENTE, X.DIR = "/data/memoria-episodica-affettiva/engrammi/lux-1.25.0", os.environ["LUX_DIR"]
X.NPZ, X.META, X.STATO = f"{X.DIR}/lux.npz", f"{X.DIR}/lux-meta.json", f"{X.DIR}/lux-stato.npz"
print("7 costruisci: ok", flush=True)

# 8. sentinella: ricordo-immagine senza WebP nell'archivio = CRITICO; col file = ok
import subprocess  # noqa: E402
env = {**os.environ, "GIORNATA_FIRMA": f"{T}/vuota.jsonl"}
out = subprocess.run(["/data/venv-spacy/bin/python", "sentinella_lux.py"], env=env, capture_output=True, text=True)
assert out.returncode == 1 and "senza immagine" in out.stdout, out.stdout
os.makedirs(f"{T}/arch", exist_ok=True)
open(f"{T}/arch/{PX1}.webp", "wb").close()
out = subprocess.run(["/data/venv-spacy/bin/python", "sentinella_lux.py"], env=env, capture_output=True, text=True)
assert out.returncode == 0, out.stdout
print("8 sentinella: ok", flush=True)
