#!/usr/bin/env python3
"""PIANO-DOMINANTE-VALENZA, Task 6 (D5, l'utente 16/12): la dominante dei ricordi che ci sono con la regola a due tempi.
Nel meta le firme sono percentili (formato "percentile-1"): la regola gira sugli z (firma_chiaro.in_z). I ricordi che
hanno gia' dominante_nascita (spostati di notte da lux_notte.avvicina) si ricalcolano dalla carica di oggi, con la
formula di avvicina (revisione 16/12: dalla firma della nascita la deriva delle notti si annullava). Si scrivono solo
"dominante" e, se manca, "dominante_nascita"; "firma" non si tocca.
Uso: migra_dominante_valenza.py            a secco: conteggi vecchia -> nuova, niente scritto
     migra_dominante_valenza.py --scrivi   SOLO a servizio lux-engrammi fermo e una volta sola: copia del meta, poi
                                           scrittura atomica"""
import collections
import glob
import json
import os
import shutil
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # memoria.py
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import memoria  # noqa: E402  (prima di lux_base, che mette /data/memoria-episodica-affettiva in testa: vale anche dal worktree)
import firma_chiaro as FC  # noqa: E402
import lux_base as B  # noqa: E402
import numpy as np  # noqa: E402


def carica(nids):
    """{nid: firma dalla carica di oggi sui 44 assi} come lux_notte.avvicina (C / (W x fattore), engrammi con C0)"""
    import lux_richiamo as RI
    z, L = B.carica_npz(), RI.Lux.struttura(B.DIR)
    fat = z["fattore"] if "fattore" in z else np.ones(len(B.EMOZIONI), np.float32)
    out = {}
    for n in nids:
        js = [j for j in L.per_ricordo.get(n, ()) if L.C0[j].any()]
        if js:
            v = np.mean(z["C"][js] / (L.W[js, None] * fat), 0)
            out[n] = {e: float(v[i]) for i, e in enumerate(B.EMOZIONI)}
    return out


def migra(scrivi=False):
    """{"ricordi", "cambiate", "coppie": {"vecchia -> nuova": n}, "copia"}"""
    if scrivi and glob.glob(f"{B.META}.pre-valenza-*"):   # una volta sola: dopo, i migrati hanno dominante_nascita e
        raise SystemExit("migrazione gia' fatta (c'e' la copia pre-valenza)")   # passerebbero dalla carica
    with B.lucchetto():
        m = json.load(open(B.META))
        FC.controlla_formato(m)
        coppie = collections.Counter()
        n = 0
        spostati = carica([int(k) for k, r in m["ricordi"].items() if "dominante_nascita" in r and r.get("firma")])
        for k, r in m["ricordi"].items():
            if not r.get("firma"):
                continue
            n += 1
            f = FC.in_z(r["firma"])
            if int(k) in spostati:   # stessi assi della firma, valori della carica (come avvicina)
                f = {e: spostati[int(k)][e] for e in f if e in spostati[int(k)]}
            nuova = memoria.dominante(f)
            if nuova != r.get("dominante"):
                coppie[f"{r.get('dominante')} -> {nuova}"] += 1
                if scrivi:
                    r.setdefault("dominante_nascita", r.get("dominante"))
                    r["dominante"] = nuova
        copia = None
        if scrivi and coppie:
            copia = f"{B.META}.pre-valenza-{time.strftime('%Y%m%d-%H%M%S')}"
            shutil.copyfile(B.META, copia)
            json.dump(m, open(B.META + ".tmp", "w"), ensure_ascii=False)
            os.replace(B.META + ".tmp", B.META)
    return {"ricordi": n, "cambiate": sum(coppie.values()), "coppie": dict(coppie.most_common()), "copia": copia}


if __name__ == "__main__":
    print(json.dumps(migra("--scrivi" in sys.argv[1:]), ensure_ascii=False, indent=1))
