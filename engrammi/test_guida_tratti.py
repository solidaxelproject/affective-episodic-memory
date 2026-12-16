#!/usr/bin/env python3
"""PIANO-GUIDA-TRATTI (16/12): la guida della ricombinazione (vettore e impronta) viene dai ricordi consegnati, non da
un ricordo che l'indizio accende senza che affiori. Caso vero del 16/12. Su una COPIA del Lux (LUX_DIR).
Uso: cd engrammi && /data/venv-spacy/bin/python test_guida_tratti.py"""
import os
import shutil
import tempfile

T = tempfile.mkdtemp(prefix="guida-", dir=os.environ.get("TMPDIR"))
os.environ["LUX_DIR"] = f"{T}/lux"
import numpy as np  # noqa: E402

import lux_engrammi as X  # noqa: E402

X.PRECEDENTE = "/data/memoria-episodica-affettiva/engrammi/lux-1.28.0"
X.da_precedente()
L = X.Lux()
L.salva_stato = lambda: None
presa = {}
vera = L._guida


def spia(att, Fa, col, *a, **k):
    r = vera(att, Fa, col, *a, **k)
    presa["guida"] = r[0]
    return r


L._guida = spia
c = L.ricombina(os.environ["INDIZIO"], 1,   # il messaggio vero del 16/12 (non pubblicato)
                oggi=X.orologio() if hasattr(X, "orologio") else None)
assert c and c["nid"], c
g = presa["guida"]
archi_g = np.nonzero((L.A[:, 2] == g) | (L.A[:, 3] == g))[0] if g is not None else []
ricordi_g = {int(L.A[j, 0]) for j in archi_g}
assert g is None or ricordi_g & set(c["nid"]), f"guida {g} {L.testi[g]!r} da ricordi {ricordi_g} non consegnati {c['nid']}"
assert c["impronta"] is None or round(c["impronta"]["pride"], 2) != 2.68, "impronta del ricordo 1087 (mai consegnato)"
assert (g is None) == (c["guida"] is None) and (g is None or c["guida"] in ricordi_g & set(c["nid"])), c["guida"]
shutil.rmtree(T)
print("test_guida_tratti: TUTTO VERDE")
