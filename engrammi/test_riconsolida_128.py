#!/usr/bin/env python3
"""test della 1.28.0 (PIANO-1.28-RESCORLA-WAGNER, D6-D8 del 16/12): umore di base, errore = momento - umore di base,
passo dell'umore del momento, un momento una volta per ricordo, soglia iniziale e taratura (5 notti, p90, plateau,
fissa). Su una COPIA del Lux in una cartella temporanea (LUX_DIR), diario e registro finti.
Uso: cd engrammi && /data/venv-spacy/bin/python test_riconsolida_128.py"""
import json
import os
import shutil
import tempfile

T = tempfile.mkdtemp(prefix="ric128-", dir=os.environ.get("TMPDIR"))
os.environ["LUX_DIR"] = f"{T}/lux"
import numpy as np  # noqa: E402

import lux_engrammi as X  # noqa: E402

X.PRECEDENTE = "/data/memoria-episodica-affettiva/engrammi/lux-1.20.0"
X.DIARIO_RIFLESSO, X.GIORNATA = f"{T}/diario.jsonl", f"{T}/giornata.jsonl"
X.da_precedente()
z = dict(X.carica_npz(X.NPZ))
z["M"] = np.zeros((0, 4 + len(X.EMOZIONI)))
for k in ("atteso", "atteso_ts", "taratura", "soglie", "soglia_fissa"):
    assert k not in z, k
np.savez(X.NPZ + ".tmp.npz", **z)
os.replace(X.NPZ + ".tmp.npz", X.NPZ)
FATT = z["fattore"].astype(np.float64)
AG = "@agente:localhost"
ASSI = X.EMOZIONI[:44]


def scrivi(f, voci):
    with open(f, "a") as h:
        for v in voci:
            h.write(json.dumps(v) + "\n")


def salva(**kw):
    zz = dict(X.carica_npz(X.NPZ))
    zz.update(kw)
    np.savez(X.NPZ + ".tmp.npz", **zz)
    os.replace(X.NPZ + ".tmp.npz", X.NPZ)


vec = lambda f: np.array([f.get(e, np.nan) for e in X.EMOZIONI]) * FATT
L = X.Lux.struttura(X.DIR)
n1, n2 = [n for n in sorted(L.ricordi) if any(L.C[j].any() for j in L.per_ricordo.get(n, ()))][:2]
FA = {e: 0.2 for e in ASSI}
FB = {e: -0.2 for e in ASSI}
FM = {e: (1.5 if i % 2 else -1.5) for i, e in enumerate(ASSI)}

# 1. prima notte: nessun umore di base -> errore grezzo (momento - carica), niente passi anche acceso; poi atteso = media
salva(rodaggio_da=np.float64(10.0))
scrivi(X.GIORNATA, [{"ts": 100.0, "autore": AG, "testo": "a", "firma": FA, "flusso": "chat"},
                    {"ts": 200.0, "autore": AG, "testo": "b", "firma": FB, "flusso": "chat"},
                    {"ts": 250.0, "autore": AG, "testo": "forzato", "firma": FM, "forzato": True},
                    {"ts": 260.0, "autore": "@utente:localhost", "testo": "l", "firma": FM}])
scrivi(X.DIARIO_RIFLESSO, [{"ts": 150.0, "memorinvolontaria": ["x"], "nid": [n1], "flusso": "chat"}])
prima = X.carica_npz(X.NPZ)["C"].copy()
r = X.riconsolida(oggi=50.0)
assert r["momenti"] == 1 and r["spostati"] == 0 and r["soglia"] == X.SOGLIA_INIZIALE, r
z = X.carica_npz(X.NPZ)
assert np.array_equal(z["C"], prima), "senza umore di base nessun passo"
j1 = next(j for j in L.per_ricordo[n1] if L.C0[j].any())
mb = vec(FB)
k = ~np.isnan(mb)
assert abs(z["M"][0, 3] - np.sqrt(np.mean((mb[k] - L.C[j1][k] / L.W[j1]) ** 2))) < 1e-9, "errore grezzo come prima"
assert np.allclose(z["atteso"], (vec(FA) + vec(FB)) / 2, equal_nan=True) and z["atteso_ts"] == 200.0, "media di tutte (forzati e l'utente fuori)"

# 2. media mobile: emivita EMIVITA_UMORE giorni
scrivi(X.GIORNATA, [{"ts": 200.0 + X.EMIVITA_UMORE * 86400, "autore": AG, "testo": "c", "firma": FA, "flusso": "pensatoio"}])
X.riconsolida(oggi=50.0)
z = X.carica_npz(X.NPZ)
atteso0 = (vec(FA) + vec(FB)) / 2
assert np.allclose(z["atteso"], atteso0 + 0.5 * (vec(FA) - atteso0), equal_nan=True), "dopo un'emivita a meta' strada"
t0 = os.path.getmtime(X.NPZ)
assert X.riconsolida(oggi=50.0)["momenti"] == 0 and os.path.getmtime(X.NPZ) == t0, "niente di nuovo: niente scrittura"

# 3. errore = momento - umore di base; sotto soglia niente, sopra: passo dell'umore del momento, una volta per ricordo
atteso = X.carica_npz(X.NPZ)["atteso"].copy()
T0 = 200.0 + X.EMIVITA_UMORE * 86400
scrivi(X.DIARIO_RIFLESSO, [{"ts": T0 + 10, "memorinvolontaria": ["y"], "nid": [n2], "flusso": "chat"}])
scrivi(X.GIORNATA, [{"ts": T0 + 20, "autore": AG, "testo": "vicino", "firma": FA, "flusso": "chat"}])
prima = X.carica_npz(X.NPZ)["C"].copy()
r = X.riconsolida(oggi=50.0)
z = X.carica_npz(X.NPZ)
e_vicino = np.sqrt(np.nanmean((vec(FA) - atteso) ** 2))
assert e_vicino < X.SOGLIA_INIZIALE and r["spostati"] == 0 and np.array_equal(z["C"], prima), (e_vicino, r)
assert abs(z["M"][-1, 3] - e_vicino) < 1e-9, "colonna 3 = errore contro l'umore di base"

atteso = z["atteso"].copy()
stato = {q: np.load(X.STATO)[q] for q in ("S", "S0")}
T1 = T0 + 1000
scrivi(X.DIARIO_RIFLESSO, [{"ts": T1, "memorinvolontaria": ["m1"], "nid": [n1], "flusso": "chat"},
                           {"ts": T1 + 1, "memorinvolontaria": ["m2"], "nid": [n1], "flusso": "chat"},   # stesso momento
                           {"ts": T1 + 2, "memorinvolontaria": ["m3"], "nid": [n1], "flusso": "chat"}])
scrivi(X.GIORNATA, [{"ts": T1 + 50, "autore": AG, "testo": "forte", "firma": FM, "flusso": "chat"}])
prima = X.carica_npz(X.NPZ)["C"].copy()
r = X.riconsolida(oggi=50.0)
assert r["momenti"] == 3 and r["effetto"] == X._rodaggio(40.0), r
z = X.carica_npz(X.NPZ)
js = [j for j in L.per_ricordo[n1] if L.C0[j].any()]
cambiati = np.nonzero((z["C"] != prima).any(1))[0].tolist()
assert cambiati and set(cambiati) <= set(js), "spostati archi di altri ricordi (o niente)"
mm = vec(FM)
d = np.where(np.isnan(mm) | np.isnan(atteso), 0.0, mm - atteso)
for j in js:
    alfa = X.ALFA / (1 + max(0.0, np.log(stato["S"][j] / stato["S0"][j])))
    passo = X._rodaggio(40.0) * alfa * d * L.W[j]   # una volta sola, non tre
    att = prima[j] + np.clip(passo / L.W[j], -X.PASSO_MAX, X.PASSO_MAX) * L.W[j]
    assert np.allclose(z["C"][j], att), j
assert np.allclose(z["F"], X.firme_engrammi(z["A"], z["C"], len(z["V"]))), "F non ricalcolata"

# 4. spento (rodaggio_da NaN): solo M e umore di base
salva(rodaggio_da=np.float64(np.nan))
scrivi(X.DIARIO_RIFLESSO, [{"ts": T1 + 5000, "memorinvolontaria": ["s"], "nid": [n1], "flusso": "chat"}])
scrivi(X.GIORNATA, [{"ts": T1 + 5050, "autore": AG, "testo": "forte2", "firma": FM, "flusso": "chat"}])
prima = X.carica_npz(X.NPZ)["C"].copy()
r = X.riconsolida(oggi=50.0)
assert r["momenti"] == 1 and r["spostati"] == 0 and r["effetto"] == 0.0 and np.array_equal(X.carica_npz(X.NPZ)["C"], prima), r

# 5. taratura: 8 firme = 28 coppie; prima della 5a notte soglia iniziale; poi p90 delle ultime 5 notti
rng = np.random.default_rng(1)
def firme(scala):
    return [{e: float(x) for e, x in zip(ASSI, rng.normal(0, scala, len(ASSI)))} for _ in range(8)]
for g in range(4):
    r = X.taratura(firme(0.3), oggi=100.0 + g)
    assert r["coppie"] == 28 and r["notti"] == g + 1 and r["soglia"] == X.SOGLIA_INIZIALE and not r["fissa"], r
r = X.taratura(firme(0.3), oggi=104.0)
z = X.carica_npz(X.NPZ)
TT = z["taratura"]
assert len(TT) == 140 and r["notti"] == 5
assert abs(r["soglia"] - round(float(np.percentile(TT[:, 1], 90)), 4)) < 1e-9 and len(z["soglie"]) == 1, r
assert X.soglia(z) == z["soglie"][-1, 1]
assert X.taratura([FA], oggi=105.0)["coppie"] == 0 and len(X.carica_npz(X.NPZ)["soglie"]) == 1, "una firma: niente"
# la 6a notte usa solo le ultime 5
r6 = X.taratura(firme(3.0), oggi=105.0)
z = X.carica_npz(X.NPZ)
TT = z["taratura"]
ult = TT[np.isin(TT[:, 0], [101.0, 102.0, 103.0, 104.0, 105.0]), 1]
assert abs(z["soglie"][-1, 1] - np.percentile(ult, 90)) < 1e-9 and len(z["soglie"]) == 2

# 6. plateau: 3 notti di fila entro il 5% -> fissa; poi la soglia non cambia piu'
salva(taratura=np.zeros((0, 2)), soglie=np.zeros((0, 2)), soglia_fissa=np.float64(0))
uguali = [{e: (0.1 * (i % 3)) for e in ASSI} for i in range(8)]
for g in range(5):
    r = X.taratura(uguali, oggi=200.0 + g)
for g in range(5, 8):
    r = X.taratura(uguali, oggi=200.0 + g)
assert r["fissa"] and len(X.carica_npz(X.NPZ)["soglie"]) == 4, r   # 4 valori = 3 notti entro il 5%
s = X.carica_npz(X.NPZ)["soglie"].copy()
r = X.taratura(firme(5.0), oggi=300.0)
assert r["fissa"] and np.array_equal(X.carica_npz(X.NPZ)["soglie"], s), "fissa: non si ricalcola"

# 7. al massimo TARATURA_MAX ricalcoli
salva(taratura=np.zeros((0, 2)), soglie=np.zeros((0, 2)), soglia_fissa=np.float64(0))
for g in range(X.TARATURA_NOTTI - 1 + X.TARATURA_MAX):
    r = X.taratura(firme(0.3 * (1.5 ** g)), oggi=400.0 + g)   # sempre diversa: niente plateau
assert r["fissa"] and len(X.carica_npz(X.NPZ)["soglie"]) == X.TARATURA_MAX, r

# 8. un ricordo nuovo del giorno (_aggiungi, embedder :8094) tiene le chiavi nuove (revisione dei danni 16/12, punto 1)
NUOVE = ("atteso", "atteso_ts", "taratura", "soglie", "soglia_fissa")
prima = {k: X.carica_npz(X.NPZ)[k].copy() for k in NUOVE}
X._aggiungi([(999999, "Oggi al mare con l'utente abbiamo visto un delfino saltare vicino alla barca.", json.dumps({"joy": 2.0}),
              "vissuto", 1.8e9)])
zz = X.carica_npz(X.NPZ)
assert all(np.array_equal(zz[k], prima[k], equal_nan=True) for k in NUOVE), "chiavi 1.28 perse da _aggiungi"
shutil.rmtree(T)
print("test_riconsolida_128: TUTTO VERDE")
