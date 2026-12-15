#!/usr/bin/env python3
"""Lux 1.27.0 fase 4 (PIANO-1.27-IMMAGINI.md): il Lux 3D mostra i ricordi-immagine. COPIA della 1.26.0 (LUX_DIR
temporanea) e lux3d.py su LUX3D_PORTA=8134; serve l'embedder (:8094). Uso: cd engrammi &&
/data/venv-spacy/bin/python test_lux3d_immagini.py"""
import json
import os
import shutil
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

import numpy as np

T = tempfile.mkdtemp(prefix="l3d127-")
shutil.copytree("/data/memoria-episodica-affettiva/engrammi/lux-1.26.0", f"{T}/lux")
os.makedirs(f"{T}/arch")
os.environ.update(LUX_DIR=f"{T}/lux", LUX_IMG_ARCHIVIO=f"{T}/arch", LUX3D_PORTA="8134")
import lux_engrammi as X  # noqa: E402

# il venv di spacy non ha PIL: la foto la scrive il venv di jspace (WebP senza perdita, nome = impronta dei pixel)
PX = subprocess.run(["/data/jspace/venv/bin/python", "-c", f"""
import hashlib, numpy as np
from PIL import Image
im = Image.fromarray(np.random.default_rng(7).integers(0, 255, (30, 40, 3), np.uint8))
px = hashlib.sha256(np.asarray(im).tobytes()).hexdigest()
im.save("{T}/arch/" + px + ".webp", "WEBP", lossless=True)
print(px)"""], capture_output=True, text=True, check=True).stdout.strip()
k = [0]


def nuovo(testo, legati=()):
    k[0] += 1
    return X.aggiungi_ricordo({"testo": testo, "firma": {"joy": 2.5}, "classe": "vissuto", "ts": 1.9e9 + k[0],
                               "fonte": "@utente:localhost", "legati": list(legati)})


d = nuovo("Un golden retriever sdraiato sul prato, con la bocca aperta e l'erba sfocata dietro.")
m = nuovo("Guarda che bel cane ho incontrato oggi al parco vicino a casa.")
i1 = nuovo(X.MARCA + PX, legati=[d, m])
srv = subprocess.Popen(["/data/venv-spacy/bin/python", "lux3d.py"], env=os.environ)
U = "http://127.0.0.1:8134"
try:
    for _ in range(120):
        try:
            urllib.request.urlopen(U + "/ricordo?id=1", timeout=2)
            break
        except OSError:
            time.sleep(1)
    r = urllib.request.urlopen(f"{U}/immagine?px={PX}")
    assert r.headers["Content-Type"] == "image/webp" and r.read() == open(f"{T}/arch/{PX}.webp", "rb").read()
    for cattivo in ("../lux/lux-meta.json", "a" * 64, PX[:-1]):
        try:
            urllib.request.urlopen(f"{U}/immagine?px={cattivo}")
            raise AssertionError(f"doveva essere 404: {cattivo}")
        except urllib.error.HTTPError as e:
            assert e.code == 404, e.code
    ri = json.load(urllib.request.urlopen(f"{U}/ricordo?id={i1}"))
    assert ri["immagine"] == PX, ri
    rd = json.load(urllib.request.urlopen(f"{U}/ricordo?id={d}"))
    assert rd["immagini"] == [PX] and rd["testo"].startswith("Un golden"), rd
    D = json.load(urllib.request.urlopen(f"{U}/dati.json"))
    L = X.Lux()
    e = L.visivi[PX]
    primi = [X._primo(L.A, n) for n in (d, m)]
    atteso = np.mean([D["pos"][p] for p in primi], 0)
    assert np.allclose(D["pos"][e], atteso, atol=0.11), (D["pos"][e], atteso)
    print("test_lux3d_immagini: verde")
finally:
    srv.terminate()
    srv.wait()
