"""PIANO-DOMINANTE-VALENZA Task 6: la migrazione su una copia del meta vero. Uso: /data/venv-spacy/bin/python
test_migra_dominante_valenza.py"""
import json
import os
import shutil
import sys
import tempfile

D = tempfile.mkdtemp()
VERO = "/data/memoria-episodica-affettiva/engrammi/lux-1.27.0/lux-meta.json"
shutil.copyfile(VERO, f"{D}/lux-meta.json")
os.environ["LUX_DIR"] = D
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import migra_dominante_valenza as MD  # noqa: E402

prima = json.load(open(f"{D}/lux-meta.json"))
# la copia ha solo il meta: la carica dei ricordi spostati dalla notte la finge il test (gioia netta)
spostati = {int(k) for k, r in prima["ricordi"].items() if "dominante_nascita" in r and r.get("firma")}
assert spostati, "nel meta vero ci sono ricordi spostati da avvicina"
MD.carica = lambda nids: {n: {e: (3.0 if e == "joy" else 0.0) for e in MD.B.EMOZIONI} for n in nids}
secco = MD.migra()
assert secco["copia"] is None and json.load(open(f"{D}/lux-meta.json")) == prima, "a secco non scrive"
fatto = MD.migra(scrivi=True)
assert fatto["cambiate"] == secco["cambiate"] > 0 and os.path.exists(fatto["copia"])
dopo = json.load(open(f"{D}/lux-meta.json"))
MD.FC.controlla_formato(dopo)
for k, r in dopo["ricordi"].items():
    v = prima["ricordi"][k]
    assert r["firma"] == v["firma"] and {x: r[x] for x in r if x not in ("dominante", "dominante_nascita")} == \
        {x: v[x] for x in v if x not in ("dominante", "dominante_nascita")}, k
    if r["dominante"] != v.get("dominante"):
        assert r["dominante_nascita"] == v.get("dominante_nascita", v.get("dominante")), k
assert all(dopo["ricordi"][str(n)]["dominante"] == "joy" for n in spostati), "spostati: dalla carica, non dalla nascita"
assert all(dopo["ricordi"][str(n)]["dominante_nascita"] == prima["ricordi"][str(n)]["dominante_nascita"] for n in spostati)
try:
    MD.migra(scrivi=True)
    raise AssertionError("la seconda migrazione deve rifiutarsi")
except SystemExit:
    pass
print(f"migrazione: ok ({secco['cambiate']} su {secco['ricordi']})")
shutil.rmtree(D)
