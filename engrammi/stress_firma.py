#!/usr/bin/env python3
"""Stress test della firma (PIANO-FIRMA-IN-CHIARO.md, Task 1, 09/12: "fai stress test per verificare che funzioni
tutto dopo ogni blocco di modifiche"). Solo su COPIE: LUX_DIR, GIORNATA_FIRMA, DIARIO_RIFLESSO e OMEOSTATO devono puntare
dentro engrammi/firma-chiaro/ (o STRESS_COPIE), altrimenti esce senza fare niente.
Uso: stress_firma.py foto <uscita.json>          -> fotografia (ricordi, forza, dose, S0, richiamo, notte, aggiunta)
     stress_firma.py confronta <a.json> <b.json>  -> differenze (tolleranza 1e-6 sui numeri)"""
import json
import math
import os
import random
import shutil
import subprocess
import sys

QUI = os.path.dirname(os.path.abspath(__file__))
COPIE = os.environ.get("STRESS_COPIE", os.path.join(QUI, "firma-chiaro"))   # le copie stanno accanto al Lux
OGGI = 5   # giorno vissuto fisso per richiamo e notte (lux.orologio() il 09/12 = 4: la notte dopo)
TS = 1796857200.0   # 10/12/2026 00:00 CET, il momento del ricordo di prova
TOLL = 1e-6


def _controlla_copie():
    for k in ("LUX_DIR", "GIORNATA_FIRMA", "DIARIO_RIFLESSO", "OMEOSTATO"):
        v = os.environ.get(k, "")
        if not os.path.abspath(v).startswith(COPIE + "/"):
            sys.exit(f"{k}={v!r}: deve puntare dentro {COPIE} (mai i dati veri)")


def _numero(x):
    return None if x is None or (isinstance(x, float) and not math.isfinite(x)) else round(float(x), 9)


def foto_lux():
    """ricordi, firma_ora, forza e dose sulla dominante, S0 dalla firma, richiamo su 50 indizi"""
    sys.path.insert(0, QUI)
    sys.path.insert(0, os.path.dirname(QUI))
    import lux_engrammi as X
    import riflesso_vettore as RV
    L = X.Lux()
    L.salva_stato = lambda: None
    nids = sorted(L.ricordi)
    firme = {n: L.ricordi[n].get("firma") for n in nids}
    s0 = X.s0_ricordi(firme, {}, nids)
    out = {"ricordi": {}}
    for n in nids:
        r = L.ricordi[n]
        dom = r.get("dominante")
        fo = L.forza(n, dom) if dom else None
        d = RV._dose(dom, fo) if dom else None
        fn = L.firma_ora(n)
        out["ricordi"][str(n)] = {
            "dominante": dom, "salienza": _numero(r.get("salienza")),
            "firma": {e: _numero(v) for e, v in (r.get("firma") or {}).items()},
            "firma_ora": None if fn is None else {e: _numero(v) for e, v in (fn.items() if isinstance(fn, dict) else enumerate(fn))},
            "forza": _numero(fo), "dose": None if d is None else [d[0], _numero(d[1]), _numero(d[2])],
            "s0": _numero(s0.get(n))}
    rng = random.Random(912)
    indizi = [" ".join((L.ricordi[n].get("testo") or "").split()[:8]) for n in rng.sample(nids, 50)]
    out["richiamo"] = {i: [[int(a), _numero(b)] for a, b in L.richiama(i, 3, oggi=OGGI)] for i in indizi if i.strip()}
    return out


def foto_notte():
    """riconsolida, avvicina, sbiadisci e un ricordo nuovo su una copia nuova di LUX_DIR; impronta di C, S, M e meta"""
    import numpy as np
    sys.path.insert(0, QUI)
    sys.path.insert(0, os.path.dirname(QUI))
    import lux_engrammi as X
    out = {"riconsolida": X.riconsolida(OGGI), "avvicina": X.avvicina(OGGI), "sbiadisci": X.sbiadisci(OGGI)}
    v = {"testo": "Prova dello stress test della firma: oggi l'utente ha deciso la firma in chiaro.", "classe": "vissuto",
         "ts": TS - 3600.0, "firma": {"joy": 1.234, "trust": 0.5, "sadness": -0.75, "interest": 2.1},
         "dominante": "joy", "fonte": "prova", "cattura": None, "salienza": 2.1, "voluto": None, "siti": None}
    out["nuovo"] = int(X.aggiungi_ricordo(v))
    z, s = X.carica_npz(), dict(np.load(X.STATO))
    m = json.load(open(X.META))
    out["impronte"] = {k: _numero(float(np.nansum(np.asarray(z[k], np.float64) ** 2)))
                       for k in ("C", "C0", "F", "M") if k in z}
    out["impronte"].update({f"stato_{k}": _numero(float(np.nansum(np.asarray(v_, np.float64) ** 2)))
                            for k, v_ in s.items() if np.asarray(v_).dtype.kind == "f"})
    out["meta_firme"] = {k: r.get("firma") for k, r in m["ricordi"].items()}
    out["formato_firma"] = m.get("formato_firma")
    return out


def foto(uscita):
    _controlla_copie()
    if os.environ.get("STRESS_NOTTE"):   # figlio: la notte gira sulla sua copia
        json.dump(foto_notte(), open(uscita, "w"), ensure_ascii=False, default=str)
        return
    risultato = {"lux": foto_lux()}
    copia = os.path.join(COPIE, "notte-" + os.path.basename(uscita).replace(".json", ""))
    shutil.rmtree(copia, ignore_errors=True)
    shutil.copytree(os.environ["LUX_DIR"], copia)
    dati = os.path.join(copia, "_dati")
    os.makedirs(dati)
    env = dict(os.environ, LUX_DIR=copia, STRESS_NOTTE="1")
    for k in ("GIORNATA_FIRMA", "DIARIO_RIFLESSO", "OMEOSTATO"):
        shutil.copy(os.environ[k], dati)
        env[k] = os.path.join(dati, os.path.basename(os.environ[k]))
    tmp = uscita + ".notte.json"
    subprocess.run([sys.executable, __file__, "foto", tmp], env=env, check=True)
    risultato["notte"] = json.load(open(tmp))
    os.remove(tmp)
    json.dump(risultato, open(uscita, "w"), ensure_ascii=False, indent=0, default=str)
    lx = risultato["lux"]
    print(f"foto {uscita}: {len(lx['ricordi'])} ricordi, {sum(r['forza'] is not None for r in lx['ricordi'].values())} con "
          f"forza, {sum(r['dose'] is not None for r in lx['ricordi'].values())} con dose, {len(lx['richiamo'])} indizi; "
          f"notte {risultato['notte']['riconsolida']}; nuovo ricordo {risultato['notte']['nuovo']}")


def _diff(a, b, via, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{via}/{k}: solo in {'b' if k not in a else 'a'}")
            else:
                _diff(a[k], b[k], f"{via}/{k}", out)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            _diff(x, y, f"{via}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(a - b) > TOLL * max(1.0, abs(a)):
            out.append(f"{via}: {a} -> {b}")
    elif a != b:
        out.append(f"{via}: {str(a)[:80]} -> {str(b)[:80]}")


def confronta(fa, fb, ignora=()):
    a, b = json.load(open(fa)), json.load(open(fb))
    out = []
    _diff(a, b, "", out)
    out = [d for d in out if not any(d.startswith(i) for i in ignora)]
    print(f"{len(out)} differenze")
    for d in out[:40]:
        print(" ", d)
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["foto"]:
        foto(sys.argv[2])
    elif sys.argv[1:2] == ["confronta"]:
        sys.exit(1 if confronta(sys.argv[2], sys.argv[3], tuple(sys.argv[4:])) else 0)
    else:
        sys.exit(__doc__)
