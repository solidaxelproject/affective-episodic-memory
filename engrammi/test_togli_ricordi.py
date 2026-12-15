"""l'utente 14/12 (PIANO-TOGLI-RICORDI.md): togli_ricordi su un Lux minuscolo (niente dati veri, niente embedder).
Uso: cd engrammi && /data/venv-spacy/bin/python test_togli_ricordi.py"""
import glob
import json
import os
import sys
import time

import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import lux_minuscolo  # noqa: E402

time.time = lambda: lux_minuscolo.T0 + 86400 * 3
X = lux_minuscolo.prepara()
X.Lux().salva_stato()   # lo stato su disco, come dopo il primo servizio
L0 = X.Lux.struttura(X.DIR)
nids = sorted(L0.ricordi)
via = [nids[2], nids[-1]]   # uno in mezzo e l'ultimo
resta = [n for n in nids if n not in via]
prima = {n: L0.ricomponi(n) for n in resta}
# revisione 14/12: richiami, archi fra ricordi e ponti che toccano un tolto (nel minuscolo sono vuoti)
st = dict(np.load(X.STATO))
st["R_nid"], st["R_ts"] = np.append(st["R_nid"], [via[0], resta[0]]).astype(np.int64), np.append(st["R_ts"], [1.0, 2.0])
st["RA"] = np.vstack([st["RA"].reshape(-1, 2), [[resta[0], via[0]], [resta[0], resta[1]]]]).astype(np.int64)
for k in ("RA_S", "RA_U", "RA_N", "RA_P"):
    st[k] = np.append(st[k], [1.0, 1.0])
st["PO"] = np.vstack([st["PO"].reshape(-1, 2), [[0, 1], [2, 3]]]).astype(np.int64)
st["PO_R"] = np.vstack([st["PO_R"].reshape(-1, 2), [[via[1], resta[0]], [resta[0], resta[1]]]]).astype(np.int64)
for k in ("PO_W", "PO_ST", "PO_US"):
    st[k] = np.append(st[k], [1.0, 1.0])
st["FO_OK"] = np.append(st["FO_OK"], [via[0], resta[0]]).astype(np.int64)
np.savez(X.STATO, **st)
z0, s0 = X.carica_npz(), dict(np.load(X.STATO))
arco0 = {(int(a[0]), int(a[1]), int(a[2]), int(a[3])): (s0["S"][j], z0["C"][j].tobytes(), z0["C0"][j].tobytes(), z0["W"][j])
         for j, a in enumerate(z0["A"]) if a[0] in resta}
sal0 = {int(z0["sal_ids"][d]): [] for d in range(len(z0["sal_ids"]))}
for f, d in enumerate(z0["sal_di"]):
    sal0[int(z0["sal_ids"][d])].append(z0["sal_F"][f].tobytes())

r = X.togli_ricordi(via)
assert r["tolti"] == via and r["archi"] > 0, r
L = X.Lux.struttura(X.DIR)
z, s = X.carica_npz(), dict(np.load(X.STATO))
assert set(L.ricordi) == set(resta) and not np.isin(z["A"][:, 0], via).any()
assert len({len(z["A"]), len(z["C"]), len(z["C0"]), len(z["W"]), len(s["S"]), len(s["S0"]), len(s["U"])}) == 1
assert len(z["V"]) == len(z["F"]) == len(z0["F"]), "engrammi invariati (orfani compresi)"
assert {n: L.ricomponi(n) for n in resta} == prima, "i ricordi rimasti si ricompongono uguali"
arco = {(int(a[0]), int(a[1]), int(a[2]), int(a[3])): (s["S"][j], z["C"][j].tobytes(), z["C0"][j].tobytes(), z["W"][j])
        for j, a in enumerate(z["A"])}
assert arco == arco0, "archi dei rimasti con carica, stato e peso uguali"
sal = {int(z["sal_ids"][d]): [] for d in range(len(z["sal_ids"]))}
for f, d in enumerate(z["sal_di"]):
    sal[int(z["sal_ids"][d])].append(z["sal_F"][f].tobytes())
assert sal == {n: v for n, v in sal0.items() if n not in via}, "frasi della salienza dei rimasti uguali"
m = json.load(open(X.META))
assert set(m["tolti"]) == {str(n) for n in via}
assert set(s["R_nid"].tolist()) == {resta[0]} and s["RA"].tolist() == [[resta[0], resta[1]]]
assert s["PO_R"].tolist() == [[resta[0], resta[1]]] and len(s["PO"]) == len(s["PO_W"]) == 1 and s["FO_OK"].tolist() == [resta[0]]
copia = sorted(glob.glob(f"{X.NPZ}.pre-togli-*.npz"))[-1]
# il primo salva_npz dopo rimette C0 e sal_F in un blocco unico, contenuto uguale
X.salva_npz(X.carica_npz())
z2 = X.carica_npz()
for k in ("C0", "sal_F", "V", "A", "C"):
    assert np.array_equal(z2[k], z[k]), k
assert len(glob.glob(f"{X.DIR}/lux-C0-*.npy")) == 1 and len(glob.glob(f"{X.DIR}/lux-salF-*.npy")) == 1
# rollback dopo il primo salva_npz: la copia completa torna uguale al Lux di prima
import shutil
shutil.copyfile(X.NPZ, X.NPZ + ".dopo")
shutil.copyfile(copia, X.NPZ)
zr = X.carica_npz()
for k in ("A", "C", "C0", "W", "V", "sal_F", "sal_di", "sal_ids", "F"):
    assert np.array_equal(zr[k], z0[k]), k
shutil.copyfile(X.NPZ + ".dopo", X.NPZ)
# i nid tolti non si riusano e la lapide sopravvive a un ricordo nuovo
nid = X.aggiungi_ricordo({"testo": "\x1eimg:" + "a" * 64, "firma": None, "classe": "vissuto", "ts": time.time()})
assert nid == max(nids) + 1, (nid, max(nids))
assert set(json.load(open(X.META))["tolti"]) == {str(n) for n in via}
# rifiuti: sconosciuto, gia' tolto
for x in ([99999], [via[0]]):
    try:
        X.togli_ricordi(x)
        raise AssertionError(f"togli_ricordi({x}) doveva rifiutare")
    except ValueError:
        pass
# rifiuti: correzione, ricordo corretto, ricordo legato a un'immagine che resta
L = X.Lux.struttura(X.DIR)
cod = X.correggi(L.ricordi[resta[0]]["codice"], "correzione di prova del ricordo")
L = X.Lux.struttura(X.DIR)
corr = L.da_codice[cod]
img = X.aggiungi_ricordo({"testo": "\x1eimg:" + "c" * 64, "firma": None, "classe": "vissuto", "ts": time.time(),
                         "legati": [resta[1]]})
for x in ([corr], [resta[0]], [resta[1]]):
    try:
        X.togli_ricordi(x)
        raise AssertionError(f"togli_ricordi({x}) doveva rifiutare")
    except ValueError:
        pass
print("test_togli_ricordi: TUTTO VERDE")
