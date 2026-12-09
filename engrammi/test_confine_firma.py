#!/usr/bin/env python3
"""Test del confine della firma (PIANO-FIRMA-IN-CHIARO.md, Task 3): stesso Lux in memoria da un meta in z e dallo
stesso meta in chiaro; /ricordo con la firma in chiaro; un ricordo nuovo non entra in un meta in z.
Uso: LUX_DIR=<copia in z> python test_confine_firma.py <copia in z> <stessa copia migrata in chiaro>"""
import json
import sys

import lux_base as B
import lux_costruzione as CO
import lux_richiamo as RI

z_dir, chiaro_dir = sys.argv[1:3]
Lz, Lc = RI.Lux.struttura(z_dir), RI.Lux.struttura(chiaro_dir)
assert set(Lz.ricordi) == set(Lc.ricordi)
peggio = 0.0
for n, r in Lz.ricordi.items():
    fz, fc = r.get("firma"), Lc.ricordi[n].get("firma")
    assert (fz is None) == (fc is None) and (fz is None or set(fz) == set(fc)), n
    for e in fz or {}:
        peggio = max(peggio, abs(fz[e] - fc[e]))
assert peggio < 1e-9, peggio
assert (Lz.formato_firma, Lc.formato_firma) == ("z", B.FORMATO_FIRMA)
print(f"stesso Lux in memoria: {len(Lz.ricordi)} ricordi, scarto massimo delle firme {peggio:.1e}")

cod = next(r["codice"] for r in Lc.ricordi.values() if r.get("firma"))
r = Lc.ricordo(cod)
assert r["firma_chiaro"] == B.in_chiaro(r["firma"]) and all(0 < v < 100 for v in r["firma_chiaro"].values())
assert all(abs(v) < 10 for v in r["firma"].values())   # "firma" di /ricordo resta in z (barra-prefill, omeostato)
print("/ricordo: firma in z e firma_chiaro in percentuale")

m = json.load(open(f"{chiaro_dir}/lux-meta.json"))
assert m["formato_firma"] == B.FORMATO_FIRMA and all(0 < v < 100 for r in m["ricordi"].values() for v in (r.get("firma") or {}).values())

# un ricordo nuovo in un meta in z: tutto il meta passa in chiaro (copia usa e getta della cartella in z)
import shutil, tempfile  # noqa: E402
t = tempfile.mkdtemp(prefix="confine-")
shutil.copytree(z_dir, f"{t}/lux")
B.DIR, B.NPZ, B.META, B.STATO = f"{t}/lux", f"{t}/lux/lux.npz", f"{t}/lux/lux-meta.json", f"{t}/lux/lux-stato.npz"
CO._aggiungi([(max(Lz.ricordi) + 1, "Prova del confine: un ricordo nuovo in un meta in z.", {"joy": 1.0}, "vissuto", 1.8e9, {})])
m2 = json.load(open(B.META))
B.controlla_formato(m2)
assert m2["formato_firma"] == B.FORMATO_FIRMA
L2 = RI.Lux.struttura(B.DIR)
assert max(abs(L2.ricordi[n]["firma"][e] - v) for n, r in Lz.ricordi.items() for e, v in (r.get("firma") or {}).items()) < 1e-9
assert abs(L2.ricordi[max(Lz.ricordi) + 1]["firma"]["joy"] - 1.0) < 1e-9
shutil.rmtree(t)
print("un ricordo nuovo in un meta in z: meta convertito tutto in chiaro, firme vecchie invariate")
print("test_confine_firma: ok")
