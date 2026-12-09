#!/usr/bin/env python3
"""Test della firma in chiaro (PIANO-FIRMA-IN-CHIARO.md, Task 2): in_chiaro / in_z / controlla_formato di lux_base.
Uso: LUX_DIR=<copia> python test_firma_chiaro.py [meta.json delle firme vere]"""
import json
import math
import sys

import lux_base as B

# ritorno esatto su valori tipici ed estremi
for z in (-6.0, -5.3, -5.0, -4.543, -1.0, -1e-9, 0.0, 0.029, 1.904, 2.664, 4.013, 5.0, 6.0):
    p = B.in_chiaro({"joy": z})["joy"]
    assert 0.0 < p < 100.0, (z, p)
    assert abs(B.in_z({"joy": p})["joy"] - z) < 1e-6, (z, p, B.in_z({"joy": p}))
# oltre il taglio: z = +-6
assert abs(B.in_z(B.in_chiaro({"joy": -9.0}))["joy"] + 6.0) < 1e-6
assert abs(B.in_z(B.in_chiaro({"joy": 12.0}))["joy"] - 6.0) < 1e-6
# percentuali: 50 = neutro, crescente
assert abs(B.in_chiaro({"joy": 0.0})["joy"] - 50.0) < 1e-12
assert B.in_chiaro({"a": 1.0})["a"] < B.in_chiaro({"a": 1.1})["a"]
assert abs(B.in_chiaro({"a": 1.0})["a"] - 84.13447460685429) < 1e-9
# None e asse mancante passano
assert B.in_chiaro(None) is None and B.in_z(None) is None
assert B.in_chiaro({}) == {} and set(B.in_z({"joy": 70.0, "trust": 10.0})) == {"joy", "trust"}

# un valore non finito non passa
for bad in (float("nan"), float("inf")):
    try:
        B.in_chiaro({"joy": bad})
    except ValueError:
        pass
    else:
        raise AssertionError(f"in_chiaro ha accettato {bad}")
try:
    B.controlla_formato({"ricordi": {"1": {"firma": {"joy": float("nan")}}}})
except ValueError:
    pass
else:
    raise AssertionError("controlla_formato ha accettato NaN")

# guardia del formato
B.controlla_formato({"ricordi": {"1": {"firma": {"joy": 4.5, "terror": -4.5}}}})   # z: ok
B.controlla_formato({"formato_firma": "percentile-1", "ricordi": {"1": {"firma": {"joy": 99.9}}, "2": {"firma": None}}})
for m in ({"ricordi": {"1": {"firma": {"joy": 55.0}}}},                                   # percentuali senza marcatore
          {"formato_firma": "percentile-1", "ricordi": {"1": {"firma": {"joy": -1.2}}}},  # z in un meta marcato
          {"formato_firma": "altro", "ricordi": {}}):                                     # formato sconosciuto
    try:
        B.controlla_formato(m)
    except ValueError:
        continue
    raise AssertionError(f"guardia passata: {m}")

# ritorno su tutte le firme vere
if len(sys.argv) > 1:
    m = json.load(open(sys.argv[1]))
    peggio, n = 0.0, 0
    for r in m["ricordi"].values():
        f = r.get("firma")
        if f:
            g = B.in_z(B.in_chiaro(f))
            for e, v in f.items():
                peggio, n = max(peggio, abs(g[e] - v)), n + 1
    assert peggio < 1e-6 and math.isfinite(peggio), peggio
    print(f"firme vere: {n} valori, errore massimo di andata e ritorno {peggio:.2e}")
print("test_firma_chiaro: ok")
