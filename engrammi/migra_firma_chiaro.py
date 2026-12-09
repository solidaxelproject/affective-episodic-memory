#!/usr/bin/env python3
"""1.26.0 (l'utente 09/12, PIANO-FIRMA-IN-CHIARO.md, Task 4): copia una cartella del Lux convertendo le firme del meta.
  migra_firma_chiaro.py <sorgente> <destinazione>            z -> in chiaro (percentuali, "formato_firma")
  migra_firma_chiaro.py --inverso <sorgente> <destinazione>  in chiaro -> z (rollback: cartella NUOVA, es. lux-1.26.1-z)
Tutto il resto (lux.npz, blocchi lux-*-*.npy, lux-stato.npz, notti/) e' copiato identico. La destinazione non deve
esistere; la sorgente si legge sotto il suo .lucchetto. L'andata rifiuta un meta gia' in chiaro, l'inverso un meta in z."""
import fcntl
import json
import os
import shutil
import sys

import lux_base as B


def migra(src, dst, inverso=False):
    if os.path.exists(dst):
        sys.exit(f"{dst} esiste gia': non si sovrascrive")
    with open(f"{src}/.lucchetto", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        m = json.load(open(f"{src}/lux-meta.json"))
        B.controlla_formato(m)
        chiaro = m.get("formato_firma") == B.FORMATO_FIRMA
        if chiaro != inverso:
            sys.exit(f"{src}: firme gia' {'in chiaro' if chiaro else 'in z'}, niente doppia conversione")
        shutil.copytree(src, dst, ignore=shutil.ignore_patterns(".lucchetto"))
    n = 0
    for r in m["ricordi"].values():
        if r.get("firma"):
            r["firma"] = B.in_z(r["firma"]) if inverso else B.in_chiaro(r["firma"])
            n += 1
    if inverso:
        m.pop("formato_firma")
    else:
        m["formato_firma"] = B.FORMATO_FIRMA
    B.controlla_formato(m)
    json.dump(m, open(f"{dst}/lux-meta.json.tmp", "w"), ensure_ascii=False)
    os.replace(f"{dst}/lux-meta.json.tmp", f"{dst}/lux-meta.json")
    print(f"{dst}: {n} firme {'in z' if inverso else 'in chiaro'}, {len(m['ricordi'])} ricordi")


if __name__ == "__main__":
    a = sys.argv[1:]
    inv = a[:1] == ["--inverso"]
    if len(a) != 2 + inv:
        sys.exit(__doc__)
    migra(*a[inv:], inverso=inv)
